# Login spawn placement

**Since:** [v0.83.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.83.0) — [PR #120](https://github.com/bh679/dungeon-train-mc/pull/120)

The first frame the player sees on a fresh world is already at the cached spawn placement next to the train — no vanilla `(0, ~64, 0)` flash, no visible jump, no rotation snap. This page covers the full pipeline that gets us there: cached `SpawnPlacement`, `PlayerFudgeSpawnMixin`, deferred-retry queue for the Sable race, buffered-X scan, perpendicular walk, and an on-train-roof last resort so the player never lands on the rails or in water.

The pre-v0.83.0 login flow (random `(x, z)` alongside the train, `lookAt` after teleport) is on [Feature-Starter-Train § Player placement — on login](Feature-Starter-Train#player-placement--on-login).

## What the player sees

> User-reported, fresh world: "looks great." Position perfect; only the camera rotates briefly from the default `(yaw=0, pitch=0)` to the cached look angle, which feels like turning your head — not teleporting.

## Pipeline

### Step 1 — bootstrap caches the placement (server-start time)

`TrainBootstrapEvents.onServerStarted` (running with `EventPriority.LOW` so per-world data is committed first) does two things:

1. Spawns the seed group of carriages via `TrainAssembler.spawnTrain(...)`.
2. Calls [`PlayerJoinEvents.computeAndCacheBootstrapPlacement(level, dims, trainY)`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) to compute and cache the player's eventual spawn placement, then writes the placement's `BlockPos` to the level's default spawn point via `level.setDefaultSpawnPos(blockPos, yaw)`.

The cached placement is a `SpawnPlacement` record:

```java
public record SpawnPlacement(double x, int y, double z, float yaw, float pitch, BlockPos blockPos) {}
```

The `(x, z)` are aligned to `(blockPos.x + 0.5, blockPos.z + 0.5)` so a `BlockPos` round-trip via `setDefaultSpawnPos` lands the player at exactly `(x, y, z)` — no half-block drift.

### Step 2 — mixin overrides vanilla's spawn-radius search (login time, before JOIN packet)

When a first-time player connects, `ServerPlayer`'s constructor calls `adjustSpawnLocation(level, sharedSpawnPos)`. Vanilla searches a `spawnRadius=10`-block square around `sharedSpawnPos` via `PlayerRespawnLogic.getOverworldRespawnPos` — which uses the `MOTION_BLOCKING` heightmap and stops on leaves. Our `findGroundY` descends *through* leaves to find the trunk top; the heuristics disagree, so vanilla would land the player 5–10 blocks off our cached placement.

[`PlayerFudgeSpawnMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PlayerFudgeSpawnMixin.java) injects at `@At("HEAD")` of `adjustSpawnLocation` with `cancellable = true` and short-circuits to the cached placement's `blockPos` when one is set. The constructor's `moveTo(blockPos.getBottomCenter(), 0F, 0F)` then places the player at exactly the cached `(x, y, z)`. The subsequent `ClientboundLoginPacket` carries those coords — so the client renders the final position from the very first frame.

### Step 3 — deferred retry confirms cache + applies rotation (first server tick after login)

The mixin's position match is exact, but it's only position. Yaw/pitch are still `(0, 0)` from the constructor. `PlayerJoinEvents` finishes the job:

1. `onPlayerLogin` (PlayerLoggedInEvent) adds the player UUID to a `PENDING` map. No teleport here — too early for Sable's `Shipyards.findAll()` to see the train (see [Compatibility § SubLevelContainer.getAllSubLevels() is asynchronous](Compatibility)).
2. `onLevelTick(LevelTickEvent.Post)` (overworld only, to avoid double-processing) drains the `PENDING` map. For each player:
   - If a cached `SpawnPlacement` exists AND the player is at it (within 2 blocks horizontal): teleport to the same `(x, y, z)` with the cached `yaw` / `pitch`. Position is unchanged → no visual position move; rotation updates.
   - Otherwise (subsequent login, player saved at a non-spawn position): run the live computation pipeline (Step 4).
3. `MAX_RETRY_TICKS = 100` (5 s at 20 TPS) bounds the retry. If the train still isn't resolvable after that, the placement is skipped with a warn log — never silently retries forever.

### Step 4 — live computation pipeline (subsequent logins, or first-login without a cache)

When the cache miss path runs, the pipeline computes a fresh placement:

#### Buffered reference X

`findBufferedReferenceX(level, trainX, tunnelGeometry)` walks `+X` first, then `−X` (each direction up to `MAX_ABOVEGROUND_SCAN = 128` blocks), looking for the first X with at least `X_BUFFER = 40` non-tunnel columns on each side. The chosen X is the **center of the first qualifying clear window** — so jittered spawns (`±X_JITTER_MAX = 30`) stay inside the clear window without leaking past a tunnel mouth.

If found, this X is BOTH the spawn anchor AND the look target. The 40-block buffer requirement guarantees the player isn't placed near a tunnel entrance, addressing user feedback on "I was still too close to a tunnel."

#### Fallback to lookX (above-ground but unbuffered)

If no buffered window exists in scan range, fall back to the first non-tunnel X (`findAboveGroundReferenceX`) for both anchor and look. Even unbuffered, the player spawns at a visible stretch of track — strictly better than spawning on top of the buried corridor at the train's X.

#### Random retry

`pickPlayerTarget(level, anchorX, geom, trainCenter)` runs up to `MAX_ATTEMPTS = 20` random samples around the anchor:

- `±X_JITTER_MAX = 30` blocks along corridor axis.
- Random `+Z` or `−Z` side, `PERP_MIN = 10` to `PERP_MAX = 40` blocks perpendicular to corridor.
- `findGroundY` walks down through air / fluid / leaves / vines until non-passable.
- `isSafePlayerPos` validates: above void clearance, below ceiling clearance, no fluid at body or head, **no leaves at body or head** (catches the "spawned inside a tree" case).

#### Widened perpendicular walk

If all 20 random attempts fail (typically deep ocean perpendicular), walk perpendicular outward from `PERP_MIN = 10` to `MAX_FALLBACK_PERP = 60` blocks on alternating sides. First column whose ground+1 passes `isSafePlayerPos` wins. Tightened from 256 to 60 in v0.83.0 patch; 256 was placing players hundreds of blocks from the train.

#### On-train-roof last resort

If neither the random retry nor the widened walk finds dry land within ±60 perpendicular (rare — happens on tiny-island biomes where the corridor is on a strip of land surrounded by deep ocean), spawn the player on top of the carriage roof at `(trainCenter.x, trainCenter.y + 8, trainCenter.z)`. Better than drowning on a seabed; the player can step off the roof when the train stops.

### Step 5 — yaw / pitch math

Computed explicitly from the `(target → referencePoint)` vector and passed through `teleportTo` in the same packet as the position, so there's no rotation race against a separate `lookAt` call:

```java
double dx = referencePoint.x - target.px;
double dy = referencePoint.y - (target.py + EYE_HEIGHT);   // EYE_HEIGHT = 1.62
double dz = referencePoint.z - target.pz;
double horizontal = Math.sqrt(dx * dx + dz * dz);
float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
float pitch = (float) Math.toDegrees(-Math.atan2(dy, horizontal));
```

The `referencePoint` Y is `bedY + 1.5` (rail surface). `EYE_HEIGHT` is the player's standing eye height, so the pitch math accounts for the player looking *from* their eyes, not their feet.

## Fallback chain (summary)

1. **Cached placement** (first-time login on a fresh world): exact match. Mixin lands the player there from frame 1.
2. **Buffered reference X + random retry**: 40-block clear window, jittered perpendicular spawn on natural ground. The common path for subsequent logins.
3. **Lookup-only fallback**: no buffered window — first non-tunnel X, accept that the player may be near a tunnel mouth.
4. **Widened perpendicular walk** (≤ 60 blocks): when random retry exhausts (deep ocean perpendicular).
5. **On-train roof**: tiny-island corner case. Player on the carriage roof, looking +X.

## Constants ([PlayerJoinEvents.java](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java))

| Constant | Value | Meaning |
|---|---|---|
| `X_JITTER_MAX` | 30.0 | ± along corridor axis from anchor X |
| `PERP_MIN` | 10.0 | min perpendicular distance from corridor centerline |
| `PERP_MAX` | 40.0 | max perpendicular distance |
| `X_BUFFER` | 40 | non-tunnel columns required on each side of buffered reference X |
| `MAX_ATTEMPTS` | 20 | random retry budget |
| `VOID_CLEARANCE` | 5 | min Y above `level.getMinBuildHeight()` |
| `CEILING_CLEARANCE` | 10 | min headroom below `level.getMaxBuildHeight()` |
| `MAX_ABOVEGROUND_SCAN` | 128 | each-direction scan budget for `findBufferedReferenceX` / `findAboveGroundReferenceX` |
| `MAX_FALLBACK_PERP` | 60 | each-side perpendicular walk budget after random retry exhausts |
| `EYE_HEIGHT` | 1.62 | standing eye height (blocks above feet) |
| `MAX_RETRY_TICKS` | 100 | 5 s at 20 TPS — tick budget for the deferred retry queue |

These are `private static final` in `PlayerJoinEvents.java`. Tunable via code edit; not currently exposed via config.

## Files

- [`PlayerJoinEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) — the whole pipeline: bootstrap caching, retry queue, cached-path no-op teleport, fresh-computation fallback chain.
- [`PlayerFudgeSpawnMixin.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PlayerFudgeSpawnMixin.java) — overrides `ServerPlayer.adjustSpawnLocation` to short-circuit to the cached placement.
- [`TrainBootstrapEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainBootstrapEvents.java) — calls `computeAndCacheBootstrapPlacement` after `spawnTrain` at server-start time.
- `dungeontrain.mixins.json` — registers `PlayerFudgeSpawnMixin` in the `mixins` array.

## Related compatibility notes

- [Compatibility § Vanilla `setSpawnPoint` / `adjustSpawnLocation` clashes with our cached placement](Compatibility) — why the mixin exists.
- [Compatibility § `SubLevelContainer.getAllSubLevels()` is asynchronous after assembly](Compatibility) — why we need the deferred retry queue.

## Known limitations

- **Cached placement is fixed at server start, not per-login.** All first-time players on the same world go to the same `(x, y, z, yaw, pitch)`. For multiplayer that means players initially stack on the cached spot and spread out manually. Acceptable trade-off for the zero-jump first-frame experience; per-player randomisation would require a Mixin signature different enough that the JOIN packet can't carry it.
- **Subsequent-login pipeline still has perceptible teleport.** Once a player has been in the world and logged out elsewhere, their saved position is wherever they were — the retry teleport from saved position to refined target is visible. Brief (~50 ms / ~3 frames at 60 FPS) but not zero.
- **Rotation update on first login is visible as a head turn.** Mixin only sets position; the `(yaw, pitch)` no-op teleport on the first server tick after login applies rotation. Feels like turning your head — much milder than the position jump it replaces, but not literally invisible.
- **Cached placement assumes the train hasn't moved much between bootstrap and login.** True for fresh-world first login (~1 s window). False if the server has been up for a while before the first player connects. The append-only `TrainCarriageAppender` extends the train back over the cached placement on the first tick anyway, so the player still spawns next to a carriage.
- **Non-overworld starting dimensions inherit the cached placement on the wrong dim.** The cache is global; if `startingDimension` is the Nether or End (see [Feature-World-Type](Feature-World-Type)), the placement is computed in that dim but vanilla's `adjustSpawnLocation` may run on overworld for first-time players. Edge case — confirm in-game if you hit it.
