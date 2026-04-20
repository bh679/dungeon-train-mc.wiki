# Compatibility

Notes on interactions with Valkyrien Skies 2 and any quirks we've hit during development. This page is a running log — add an entry each time a non-obvious VS behavior bites us.

## Valkyrien Skies 2.4.11

All entries below apply to `valkyrienskies-120-forge:2.4.11` with `org.valkyrienskies.core:api:1.1.0+cf208d8b56`.

### Attachment registration is mandatory

**Symptom:** `IllegalArgumentException: setAttachment: attempted to set an attachment with unregistered class <YourClass>. Please register the attachment class.` — server tick loop crashes when trying to attach anything implementing `ShipPhysicsListener` / `ShipForcesInducer`.

**Cause:** VS 2.4+ requires every attachment class to be registered via `VsCoreApi.registerAttachment(...)` before `LoadedServerShip.setAttachment` is called. The attachment registry is new in the 2.4 migration (see the [VS 2.4 migration guide](https://github.com/ValkyrienSkies/ValkyrienSkiesDocs/blob/main/Writerside/topics/How-to-migrate-to-VS-2.4.md)).

**Fix:** register during `FMLCommonSetupEvent.enqueueWork(...)`:

```java
VsCoreApi core = ValkyrienSkiesMod.getVsCore();
AttachmentRegistration<TrainForcesInducer> reg = core
    .newAttachmentRegistrationBuilder(TrainForcesInducer.class)
    .useTransientSerializer()   // or useJacksonSerializer() / useLegacySerializer()
    .build();
core.registerAttachment(reg);
```

Transient attachments are dropped on world reload; Jackson/Legacy serializers persist them. MVP uses transient.

### `ShipAssembler.assembleToShip` returns `ShipData`, not `LoadedServerShip`

**Symptom:** `(LoadedServerShip) ship` throws `ClassCastException` right after assembly, and `ship instanceof LoadedServerShip` returns `false`.

**Cause:** `ShipAssembler.assembleToShip(level, blocks, scale)` returns the cold-storage form (`org.valkyrienskies.core.impl.game.ships.ShipData`). The live `LoadedServerShip` only becomes available after VS finishes the async chunk load at the ship's shipyard coordinates — typically on the next server tick, but potentially later.

**Fix:** defer the attachment. Queue the attach by ship id and resolve it from a `TickEvent.ServerTickEvent` handler that retries each tick until the ship shows up in `getLoadedShips()`:

```java
LoadedServerShip loaded = VSGameUtilsKt.getShipObjectWorld(level)
    .getLoadedShips()
    .getById(shipId);
if (loaded != null) {
    loaded.setAttachment(MyAttachment.class, new MyAttachment(...));
}
```

### `applyWorldForce(force, pos)` from Java applies force at **world origin** by default

**Symptom:** Ship spins violently and flies away after physics starts driving it.

**Cause:** In Kotlin, `PhysShip.applyWorldForce(force)` is 1-arg because `pos` has a default of null meaning "center of mass." From Java, only the 2-arg form `applyWorldForce(force, pos)` is visible — passing `new Vector3d()` for `pos` is NOT "zero offset from COM"; it's literally world origin `(0, 0, 0)`. With the ship typically tens of thousands of blocks away at its shipyard coordinates, the lever arm is enormous and every tick injects massive torque.

**Fix:** use one of:

- `applyInvariantForce(force)` — 1-arg, applies at COM. Marked `@Deprecated` in VS 2.4 but still works and is the simplest option.
- `applyWorldForceToBodyPos(force, new Vector3d())` — explicit "at body origin (COM in body frame)."

Same pitfall applies to `applyWorldForceToModelPos`, `applyBodyForce`, etc. when given a zero Vector3d.

### `ServerShip.saveAttachment(...)` is not callable from Java

**Symptom:** `error: cannot find symbol method saveAttachment(Class<X>, X)` even though `javap -p` shows the method exists on `ServerShip`.

**Cause:** The method is marked `ACC_SYNTHETIC` and `@Deprecated` with the message "Since VS 2.5, attachments can only be saved to a LoadedServerShip." Kotlin generated it as a synthetic bridge, so the Java compiler refuses to bind to it.

**Fix:** cast to `LoadedServerShip` (after timing the attach correctly per the previous entry) and call `setAttachment` instead.

### Force-based drive silently gates above mass ~3–6M kg

**Symptom:** A VS ship built from `ShipAssembler.assembleToShip` with ~1600+ blocks (e.g. a 20-carriage Dungeon Train, mass 6.25 M kg) sits at `vel=(0, 0, 0)` on every physics tick despite forces being applied from `ShipPhysicsListener.physTick` via `applyInvariantForce`. Smaller ships of the same shape (1, 2, 5, 10 carriages — mass up to ~3.1 M kg) accelerate to target velocity within a second.

**Rules out:**
- `PhysShip.isStatic()` is `false`.
- `PhysShip.isSleeping()` is `false`.
- `PhysShipImpl.canApplyWrenches(...)` returns `true` (forces do get queued, not rejected at the API boundary).
- The ship is not terrain-wedged — the behaviour persists with a fully-cleared bounding volume.

**Cause:** The gating happens inside the Bullet integration that VS layers on top of `applyQueuedForces`. Exact threshold unknown; observed: works at 3.125 M kg, fails at 6.25 M kg.

**Fix:** Don't drive heavy ships with forces. Use `ServerShip.setTransformProvider(ServerShipTransformProvider)` and prescribe the next transform directly. The provider returns a `NextTransformAndVelocityData(nextTransform, nextVel, nextOmega)` each physics tick; VS uses the returned `nextVel` to carry ride-along entities correctly, so passengers still work.

```java
ServerShip ship = ShipAssembler.assembleToShip(level, blocks, 1.0);
ship.setTransformProvider(new MyTransformProvider(velocity));
```

Trade-off: kinematic ships don't respond to external impulses (TNT pushes, rammed by a mob). For a "train on rails" this is desired; for free-moving vehicles it is not.

**Also useful:** `ShipAssembler.INSTANCE.deleteShip(level, ship, true, false)` removes an assembled ship (mirrors what the in-game Ship Remover item does).

### Kinematic `ServerShipTransformProvider` still drifts if you only prescribe position

**Symptom:** A train driven by a `ServerShipTransformProvider` that prescribes only the next position (`current.toBuilder().position(nextPos).build()`) visibly **tips and falls** when its blocks are not supported by terrain — e.g. spawned mid-air or crossing a pit. Angular velocity is set to zero on every returned `NextTransformAndVelocityData`, yet the ship still rotates over time.

**Cause:** Two compounding leaks when the provider only overrides `position` on the builder:

1. `current.getRotation()` is passed through the builder unchanged. Any rotation VS's physics introduced between ticks (from collision impulses against uneven block support, or from gravity acting on mass elements of the compound body) is carried forward and compounds each frame — zero angular velocity on the return value does not retroactively undo a rotation that was already applied.
2. `nextPos = current.getPosition() + targetVelocity·dt` re-reads VS's current position on every call, so any tiny Y-drift from gravity between ticks is baked into the next target and the train sinks.

The kinematic provider is only authoritative for the fields you explicitly set on the builder. Everything else is whatever VS's physics left behind.

**Fix:** prescribe the **full** transform, and track the canonical position internally instead of reading it from VS each tick. Lazily capture the spawn-time rotation and position on the first call:

```java
public final class TrainTransformProvider implements ServerShipTransformProvider {
    private static final double PHYSICS_DT = 1.0 / 60.0;
    private static final Vector3dc ZERO_OMEGA = new Vector3d();

    private final Vector3d targetVelocity;
    private Quaterniondc lockedRotation;   // captured on first tick
    private Vector3d canonicalPos;         // advanced by velocity·dt each tick

    @Override
    public NextTransformAndVelocityData provideNextTransformAndVelocity(
        ShipTransform prev, ShipTransform current
    ) {
        if (lockedRotation == null) {
            lockedRotation = new Quaterniond(current.getRotation());
            canonicalPos = new Vector3d(current.getPosition());
        }
        canonicalPos.add(
            targetVelocity.x() * PHYSICS_DT,
            targetVelocity.y() * PHYSICS_DT,
            targetVelocity.z() * PHYSICS_DT
        );
        BodyTransform next = current.toBuilder()
            .position(canonicalPos)
            .rotation(lockedRotation)
            .build();
        return new NextTransformAndVelocityData(next, targetVelocity, ZERO_OMEGA);
    }
}
```

`BodyTransform.Builder.rotation(Quaterniondc)` is the correct API (confirmed present in VS 2.4.11). `setStatic(true)` is not a substitute — it freezes the ship entirely. Entity ride-along continues to work because we still return `targetVelocity` as `nextVel`.

**Trade-off:** the train is now fully gravity-immune and orientation-locked, matching "train on rails" semantics. If you ever want the train to respond to terrain (tilt into a turn, sink on one side if the track is uneven), remove the rotation lock and let VS's physics drive orientation.

### Shipyard blocks can be added and removed at runtime

**Symptom (non-issue):** You want to mutate an assembled ship's block composition without destroying and re-creating the ship — for example, to extend or shrink a train as a player walks along it.

**Finding:** `level.setBlock(shipyardPos, state, 3)` at a ship's shipyard coordinates Just Works in VS 2.4.11. Blocks added this way become part of the ship immediately — they render attached, collide with entities riding the ship, and move with the ship's transform on every physics tick. Blocks set to air are removed from the ship the same way. No explicit "refresh AABB" call is required; VS observes the chunk mutations and recomputes what it needs.

**How to find the shipyard coordinate of a given world position:**

```java
Vector3d shipyardPos = new Vector3d(world.x, world.y, world.z);
ship.getTransform().getWorldToShip().transformPosition(shipyardPos);
// shipyardPos is now in ship-local space (= shipyard coords in the world)
```

Conversely, `getShipToWorld()` maps the other way. For a newly assembled ship, you can capture the shipyard origin by transforming the world origin you passed to `ShipAssembler.assembleToShip` through `worldToShip` immediately after assembly — VS moves the blocks to a shipyard chunk claim during assembly, so the shipyard coordinates are not the world coordinates you placed them at.

**Used by:** [`TrainWindowManager`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainWindowManager.java) (v0.6.0+) — the rolling-window driver that keeps a constant carriage count around each player by adding carriages ahead and erasing them behind. Adds/erases happen in place on the existing ship; the kinematic `TrainTransformProvider` and entity carry-along are untouched.

**Caveat:** If you erase the carriage a player is currently standing inside, they will fall through. The manager guards against this by never erasing a carriage whose ship-local X bracket contains any player on that tick — a stale carriage may hang around one extra tick until the player moves off it, which is the right trade-off.

### `ShipForcesInducer` is an empty marker interface in VS 2.4

**Symptom:** You implement `org.valkyrienskies.core.api.ships.ShipForcesInducer`, override `applyForces(PhysShip)`, and the override is never called — but no error either.

**Cause:** In VS 2.4 the public `ShipForcesInducer` interface was demoted to an empty marker (no methods). The actual per-tick callback now lives on `ShipPhysicsListener.physTick(PhysShip, PhysLevel)`. `applyForces` only works on older VS versions (or on the internal `org.valkyrienskies.core.impl.api.ShipForcesInducer`, which may not be present in this version).

**Fix:** implement `org.valkyrienskies.core.api.ships.ShipPhysicsListener` instead and override `physTick`.

## General testing guidance

Per project `CLAUDE.md`: **any change touching block physics, entity collision, or world interaction must be verified while the player is standing on a moving VS ship.** VS rewrites collision via mixins and many vanilla assumptions break on ships. Record the result in every Gate 2 report.
