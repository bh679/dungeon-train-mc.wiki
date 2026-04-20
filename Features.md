# Features

## Train — `/dungeontrain spawn [count]`

**Since:** [v0.3.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.3.0) — [PR #6](https://github.com/bh679/dungeon-train-mc/pull/6) — linked carriages, kinematic drive (supersedes the single-carriage MVP shipped in [v0.2.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.2.0), [PR #5](https://github.com/bh679/dungeon-train-mc/pull/5))
**[v0.5.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.5.0)** — [PR #8](https://github.com/bh679/dungeon-train-mc/pull/8) — four carriage types (standard, windowed, solid-roof, flatbed)
**[v0.6.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.6.0)** — [PR #10](https://github.com/bh679/dungeon-train-mc/pull/10) — rolling-window carriages: the train follows the player and stays the same length forever

Spawns an N-carriage train 10 blocks in front of the player as a **single Valkyrien Skies ship** moving at 2 m/s along the +X world axis. Carriages sit end-to-end with their door gaps aligned, so the player can walk from the first carriage through to the last uninterrupted (flatbed carriages have no walls and are walked across directly). The train carries entities standing on it — walk around inside while it moves, summon a mob, ride the roof.

### Usage

```
/dungeontrain spawn           # default count = 5
/dungeontrain spawn <count>   # count ∈ [1, 20]
```

- Requires permission level 2 (OP or singleplayer cheats on).
- Must be run by a player (uses the player's look direction for spawn placement).
- **Respawning replaces any existing Dungeon Train in the same level.** Every `/dungeontrain spawn` deletes prior trains before placing the new one — you never have to clean up by hand.
- **The bounding volume of the new train is cleared to air before placement** so terrain inside the carriage box cannot wedge the ship.
- Tested in single-player creative. Dedicated server and multiplayer are untested.

### Carriage blueprint

Every carriage is 9 × 5 × 4 (length × width × height) and sits end-to-end with its neighbours along +X at X-offsets of `i * 9` — end walls touch and door gaps align, so the interior is one continuous corridor (except where a flatbed interrupts the walls).

The block layout inside that 9 × 5 × 4 footprint varies by carriage type — see [Carriage types](#carriage-types).

### Carriage types

| # | Type | Floor | Walls | Roof | Door gaps |
|---|---|---|---|---|---|
| 0 | `STANDARD` | stone bricks | stone bricks | glass | yes |
| 1 | `WINDOWED` | stone bricks | stone bricks with a **glass strip** on each long wall at y=2 | glass | yes |
| 2 | `SOLID_ROOF` | stone bricks | stone bricks | **stone bricks** (opaque) | yes |
| 3 | `FLATBED` | stone bricks | none | none | n/a — no walls to gap |

An N-carriage train deterministically cycles through the types as `CarriageType.values()[i % 4]`, so any train of length ≥ 4 shows one of each, and the order is stable for a given spawn: standard → windowed → solid-roof → flatbed → standard → …

Door gaps (on Standard, Windowed, Solid-roof) sit at the middle column of each end wall, y=1–2 — a 1 × 2 opening. They align across carriages so you can walk the full length of any run of walled types. Flatbeds have no end walls, so walk-through is trivial.

### How it moves

The whole train is one VS ship driven kinematically: a `TrainTransformProvider` implementing `ServerShipTransformProvider` is attached to the ship at assembly time. On every physics tick (60 Hz) the provider computes:

```
nextPos = currentPos + velocity × (1/60)
```

and returns a new `BodyTransform` with that position plus the target velocity and zero angular velocity. VS uses the returned velocity to carry ride-along entities.

Kinematic drive (prescribe the transform) replaced force-based drive (`applyInvariantForce` with a PD controller) after the force-based variant silently froze at count=20 — see [Compatibility § Force-based drive silently gates above ~3–6M kg](Compatibility) for the finding.

### Rolling-window carriages (the train goes on forever)

**Since:** [v0.6.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.6.0) — [PR #10](https://github.com/bh679/dungeon-train-mc/pull/10)

As each player walks along the train, new carriages materialise in the direction they're moving and stale ones behind are erased — **total count stays constant around each player**. Stand still and nothing changes; run toward the front and the track extends ahead of you; walk backward and a new carriage appears behind. The illusion is that the train has no end.

**Per-player window.** With spawn count N, each player "owns" a window of N carriages centred on their ship-local X position: `halfBack = (N - 1) / 2` behind, `halfFront = N - halfBack - 1` ahead. The active carriage set is the **union of all player windows**, so:

- Two players standing together → one shared window → still N carriages total.
- Two players at opposite ends of the train → two non-overlapping windows → up to 2 × N carriages.
- Players regroup → the union collapses back toward N.

**Range filter.** Players beyond 128 blocks (world distance) from the train's center-of-mass are ignored. If no player is in range, the window freezes — the train keeps drifting at 2 m/s but no carriages are added or removed.

**Safety rule.** A carriage currently containing a player is never erased, even if it falls outside every other player's window. Worst case: a stale carriage hangs around one extra tick until the player moves off it.

**Implementation.** Every server tick, [`TrainWindowManager`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainWindowManager.java) iterates each `TrainTransformProvider`-marked ship, projects nearby players into ship-local space via `ship.getTransform().getWorldToShip()`, unions their carriage windows, diffs against the provider's recorded `activeIndices`, and calls `CarriageTemplate.placeAt` / `CarriageTemplate.eraseAt` at the ship's shipyard coordinates. Added carriages cycle through the same STANDARD → WINDOWED → SOLID_ROOF → FLATBED pattern via `CarriageTemplate.typeForIndex(i)`, so carriage index N always renders the same variant regardless of when in the session it appears.

**Relies on VS block mutation.** The manager never re-assembles the ship; it modifies the existing ship's blocks in place by calling `level.setBlock` at shipyard coordinates. See [Compatibility § Shipyard blocks can be added and removed at runtime](Compatibility) for the VS interaction notes.

### Internal layout

All VS API usage is confined to two files so a future VS version bump touches a minimal surface area:

- [`TrainAssembler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainAssembler.java) — deletes existing Dungeon Train ships, clears the footprint, places blocks, calls `ShipAssembler.assembleToShip`, attaches the transform provider
- [`TrainTransformProvider.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) — the per-tick kinematic driver; also the marker class used by `deleteExistingTrains` to identify our ships

Supporting files use only vanilla MC + Forge types:

- `CarriageTemplate` — the blueprint (`placeAt` for one carriage, `placeTrainAt` for N, `eraseAt` for the rolling-window remover, `typeForIndex` for the deterministic variant selector)
- `TrainWindowManager` — the per-tick rolling-window driver
- `TrainCommand` — Brigadier registration
- `CommandEvents` — Forge `RegisterCommandsEvent` subscriber
- `TrainTickEvents` — Forge `LevelTickEvent` subscriber (tunnels through terrain, drives the window manager)
- `DungeonTrain` — Forge mod entry point

### Known limitations

- **Rolling window depends on at least one player in range.** If everyone is more than 128 blocks from the train's center of mass, no carriages are added or removed. The train still drifts but will not extend.
- **Does not persist across world reload.** The transform provider is not serialized; a restarted world sees the ship blocks but no driver, so the train stops and the rolling window stops with it. Future board item: proper persistence.
- **Kinematic drive cannot be bumped.** External collisions don't push the train — desired for "train on rails" but means you can't TNT-bump it.
- **Single rigid body.** Cannot destroy or decouple a single carriage — the whole train is one VS ship.
- **Hardcoded velocity and direction.** No `speed` / `direction` args on the command yet.
- **Fixed type distribution.** Carriage type cycles deterministically by position; no command arg yet to force a specific type or a custom sequence.
- **No per-carriage procgen interior.** Carriages differ only in walls/roof shape — no furniture, mobs, or procgen content inside yet.
- **Flatbed has no safety rails.** Players and mobs can fall off a moving flatbed. Intentional for the "open car" look.
- **Spawn location uses horizontal look direction only.** Looking straight up or down still spawns at your own Y level.

## Version + branch overlay

**[v0.7.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.7.0)** — [PR #11](https://github.com/bh679/dungeon-train-mc/pull/11) — in-game HUD overlay (top-left)
**[v0.8.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.8.0)** — [PR #12](https://github.com/bh679/dungeon-train-mc/pull/12) — mirrored onto the main menu (`TitleScreen`)

Displays `Dungeon Train v<version> (<branch>)` in the top-left corner both in-game and on the Minecraft title screen — useful for spot-checking which build is installed before loading a world.

- **Values are baked at build time.** `build.gradle`'s `processResources` task expands `mod_version` and the current git branch (short SHA on detached HEAD) into `src/main/resources/dungeontrain_version.properties`. The overlay loads that once on class init and caches the formatted string.
- **In-game HUD** (`VersionHudOverlay`) registers via Forge's `RegisterGuiOverlaysEvent` on the MOD bus. Respects F1 (`hideGui`); F3 draws over it, which is intentional.
- **Main menu** (`VersionMenuOverlay`) subscribes to `ScreenEvent.Render.Post` on the FORGE bus and renders only when the current screen is `TitleScreen`.
- Both overlays share a single `VersionInfo.DISPLAY` constant so the text, coordinates `(4, 4)`, colour `0xFFFFFFFF`, and shadowed rendering are identical everywhere.

### Files

- [`VersionInfo.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionInfo.java) — shared properties loader + `DISPLAY` constant
- [`VersionHudOverlay.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionHudOverlay.java) — in-game HUD (MOD bus)
- [`VersionMenuOverlay.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionMenuOverlay.java) — title screen (FORGE bus)

## Versioning

`mod_version` lives in `gradle.properties`. Follows [SemVer](https://semver.org):

| Change | Example |
|---|---|
| Dev commits on a branch | PATCH (`0.3.1`, `0.3.2`, …) |
| Feature merged via Gate 3 | MINOR, reset PATCH (`0.3.x` → `0.4.0`) |
| Breaking save format | MAJOR (`0.x.x` → `1.0.0`) |

Every MINOR/MAJOR bump gets a `v<version>` tag on the merge commit.
