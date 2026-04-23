# Starter train on login + configurable spawn Y

**Since:** [v0.15.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.15.0) — [PR #19](https://github.com/bh679/dungeon-train-mc/pull/19)
**Updated:** [v0.27.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.27.0) — [PR #37](https://github.com/bh679/dungeon-train-mc/pull/37): train assembled at world-gen time; player spawn avoids water and the void.

The mod **starts itself** — no `/dungeontrain spawn` needed. When the server starts, if no Dungeon Train ship is present, a 10-carriage train is auto-assembled at `(0, trainY, 0)` **before any player joins**, so the world's first frame already contains the train. Every joining player (including the first) is then teleported to a random position alongside the train, camera aimed at it.

## Train assembly — at server start

[`TrainBootstrapEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainBootstrapEvents.java) subscribes to `ServerStartedEvent` with `EventPriority.LOW` so the client-side [`WorldLifecycleEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldLifecycleEvents.java) handler commits any pending Create-World-screen choices (trainY, dims, startsWithTrain) into `DungeonTrainWorldData` first. The bootstrap then:

1. Reads per-world `DungeonTrainWorldData` from the overworld.
2. Skips if `startsWithTrain=false` or a train ship already exists.
3. Otherwise calls `TrainAssembler.spawnTrain(level, (0, trainY, 0), TRAIN_VELOCITY, 10, origin, dims)` — carriage window centered on `pIdx=0`. The rolling-window manager retargets around the first player on its first tick.

Common-scope (no `@Dist` guard), so dedicated servers also auto-spawn — previously the train only appeared on first player login.

## Player placement — on login

When a player joins the overworld, [`PlayerJoinEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) runs a `PlayerLoggedInEvent` handler:

1. Scans `VSGameUtilsKt.getShipObjectWorld(level).getLoadedShips()` for a ship whose transform provider is a `TrainTransformProvider`. No train → no-op (skip if `startsWithTrain=false`).
2. Picks a random `(x, z)` offset around the train centre and **force-loads** the target chunk via `level.getChunk(cx, cz, ChunkStatus.FULL, true)` so the block-state lookup is accurate on fresh terrain.
3. Runs a custom ground probe — walks down from `maxBuildHeight - 1` and skips air, fluids (water/lava), leaves, and vines. Ground Y is the first non-passable block; player Y = ground Y + 1. This mirrors `TrackGenerator.isPassable` and avoids both the water-surface issue of `Heightmap.WORLD_SURFACE` and the tree-canopy issue of `OCEAN_FLOOR`.
4. Validates the candidate: Y above `minBuildHeight + 5` (no void), below `maxBuildHeight − 10` (no ceiling), and no fluid at body or head level (no ocean spawn).
5. If validation fails, re-rolls a fresh `(x, z)` — up to **20 attempts**. Final fallback: stand on top of the train at `(trainCentre.x, trainY + dims.height + 2, trainCentre.z)` — always safe.
6. `player.teleportTo(...)` to the chosen position, then `player.lookAt(EntityAnchorArgument.Anchor.EYES, trainCentre)` — computes yaw *and* pitch so the train is dead-centre in the player's view regardless of terrain height or Y difference.

| Constant | Value | Meaning |
|---|---|---|
| `X_OFFSET_MAX` | 200 blocks | ± along train travel axis (X) |
| `PERP_MIN` | 10 blocks | minimum perpendicular distance (\|Z\|) |
| `PERP_MAX` | 40 blocks | maximum perpendicular distance (\|Z\|) |

These live as `private static final` in `PlayerJoinEvents.java` — tunable via code edit for now, may be promoted to Forge config later.

## `trainY` config

The spawn altitude is a server-scoped Forge config value (same config file as `numCarriages` / `speed`):

| Field | Range | Default |
|---|---|---|
| Train Y | `[-64, 320]` | `78` |

Default `78` is ~15 blocks above vanilla sea level (63) — high enough to clear most coastline terrain but low enough that the train visibly plows through hills and shorelines. Editable via **Esc → Mods → Dungeon Train → Config** (new "Train Y:" row) or directly in `<save>/serverconfig/dungeontrain-server.toml`:

```toml
[train]
    trainY = 78
```

**Applies to next spawn only.** Changing the config doesn't move an existing train — its Y is baked into the ship when it was assembled. To apply a new Y: delete the current train (e.g. `/dungeontrain spawn 10` re-assembles) or rejoin a world where no train is loaded.

## Dev/admin override

The existing `/dungeontrain spawn [count]` command keeps working — it still spawns 10 blocks in front of the player's look direction, independent of `trainY`. Treat auto-spawn as the default path and `/dungeontrain spawn` as the admin/testing override.

## Files

- [`TrainBootstrapEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainBootstrapEvents.java) — `ServerStartedEvent` handler that assembles the starter train before any player joins (since v0.27.0)
- [`PlayerJoinEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) — `PlayerLoggedInEvent` handler, ground probe + validation, teleport + lookAt
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `TRAIN_Y` `IntValue` + `getTrainY` / `setTrainY`
- [`DungeonTrainSettingsScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DungeonTrainSettingsScreen.java) — "Train Y:" edit row with signed-integer filter

## Known limitations

- **Overworld only.** Joining the nether or the end is a no-op — the player stays where they were.
- **Login event only.** Respawning after death fires `PlayerRespawnEvent`, which is not hooked. A dying player respawns at their bed or world spawn — they can walk back to the train or re-login to get a fresh placement. Potential follow-up.
- **No cross-dimension teleport.** If the player's last-logged-in dimension is nether/end, they stay there. Teleporting them to overworld on login would change their saved dimension, which felt invasive for MVP.
- **Placement randomness uses `level.getRandom()`.** Two players joining near-simultaneously may end up at the same spot by coincidence — rare and harmless.
- **Does not re-aim after world tick drift.** The initial `player.lookAt` fires once on login; by the time the client renders, the train may have moved a block or two. The offset is tiny (≤ 0.1 block at 2 m/s) but strictly the camera lags a frame behind the ship's current position.
- **Top-of-train fallback in full ocean biomes.** If 20 random `(x, z)` candidates all land in water (full-ocean spawn), the player is placed on top of the train. Not underwater, but also not on natural terrain — acceptable trade-off for never leaving the player submerged.
