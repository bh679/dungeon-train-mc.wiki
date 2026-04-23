# Starter train on login + configurable spawn Y

**Since:** [v0.15.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.15.0) — [PR #19](https://github.com/bh679/dungeon-train-mc/pull/19)

The mod now **starts itself** — no `/dungeontrain spawn` needed. The first overworld login with no Dungeon Train ship present auto-spawns a 10-carriage train at `(0, trainY, 0)`, and every joining player (including the first) is teleported to a random position alongside the current train, camera aimed at it.

## Player placement

When a player joins:

1. The mod scans `VSGameUtilsKt.getShipObjectWorld(level).getLoadedShips()` for a ship whose transform provider is a `TrainTransformProvider`.
2. **No train found** → compute the target player position first, then call `TrainAssembler.spawnTrain(level, origin, velocity, 10, spawnerPos)` so the initial carriage window is already centered where the player will stand — zero rolling-window churn on first tick.
3. Teleport the player to `(trainX ± rand([0, X_OFFSET_MAX]), heightmap(WORLD_SURFACE), trainZ ± rand([PERP_MIN, PERP_MAX]))`.
4. Call `player.lookAt(EntityAnchorArgument.Anchor.EYES, trainCentre)` — computes yaw *and* pitch so the train is dead-centre in the player's view regardless of terrain height or Y difference.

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

- [`PlayerJoinEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) — `PlayerLoggedInEvent` handler, target picking, teleport + lookAt
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `TRAIN_Y` `IntValue` + `getTrainY` / `setTrainY`
- [`DungeonTrainSettingsScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DungeonTrainSettingsScreen.java) — "Train Y:" edit row with signed-integer filter

## Known limitations

- **Overworld only.** Joining the nether or the end is a no-op — the player stays where they were.
- **Login event only.** Respawning after death fires `PlayerRespawnEvent`, which is not hooked. A dying player respawns at their bed or world spawn — they can walk back to the train or re-login to get a fresh placement. Potential follow-up.
- **No cross-dimension teleport.** If the player's last-logged-in dimension is nether/end, they stay there. Teleporting them to overworld on login would change their saved dimension, which felt invasive for MVP.
- **Placement randomness uses `level.getRandom()`.** Two players joining near-simultaneously may end up at the same spot by coincidence — rare and harmless.
- **Does not re-aim after world tick drift.** The initial `player.lookAt` fires once on login; by the time the client renders, the train may have moved a block or two. The offset is tiny (≤ 0.1 block at 2 m/s) but strictly the camera lags a frame behind the ship's current position.
