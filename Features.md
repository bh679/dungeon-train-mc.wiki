# Features

## Train — `/dungeontrain spawn [count]`

**Since:** [v0.3.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.3.0) — [PR #6](https://github.com/bh679/dungeon-train-mc/pull/6) — linked carriages, kinematic drive (supersedes the single-carriage MVP shipped in [v0.2.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.2.0), [PR #5](https://github.com/bh679/dungeon-train-mc/pull/5))
**[v0.5.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.5.0)** — [PR #8](https://github.com/bh679/dungeon-train-mc/pull/8) — four carriage types (standard, windowed, solid-roof, flatbed)
**[v0.6.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.6.0)** — [PR #10](https://github.com/bh679/dungeon-train-mc/pull/10) — rolling-window carriages: the train follows the player and stays the same length forever
**[v0.11.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.11.0)** — [PR #16](https://github.com/bh679/dungeon-train-mc/pull/16) — settings page and `/dungeontrain speed` command (configurable carriages + speed)
**[v0.15.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.15.0)** — [PR #19](https://github.com/bh679/dungeon-train-mc/pull/19) — auto-spawn starter train on login + configurable spawn Y (default 78)

Spawns an N-carriage train 10 blocks in front of the player as a **single Valkyrien Skies ship** moving at 2 m/s along the +X world axis. Carriages sit end-to-end with their door gaps aligned, so the player can walk from the first carriage through to the last uninterrupted (flatbed carriages have no walls and are walked across directly). The train carries entities standing on it — walk around inside while it moves, summon a mob, ride the roof.

### Usage

```
/dungeontrain spawn             # default count from config (5)
/dungeontrain spawn <count>     # count ∈ [1, 50]
/dungeontrain speed <value>     # speed m/s ∈ [0.0, 20.0]; persists + applies to live trains
```

- Requires permission level 2 (OP or singleplayer cheats on).
- `spawn` must be run by a player (uses look direction for placement); `speed` can be run from any command source.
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
- **Hardcoded direction.** Speed is now configurable (see [Settings page and `/dungeontrain speed`](#settings-page-and-dungeontrain-speed)), but the train still moves along the +X axis only.
- **Carriage-count changes only apply with a player in range.** Due to the 128-block rolling-window filter, saving a new carriage count while the train is far away writes the value but defers the actual carriage placement until a player returns near the ship.
- **Fixed type distribution.** Carriage type cycles deterministically by position; no command arg yet to force a specific type or a custom sequence.
- **No per-carriage procgen interior.** Carriages differ only in walls/roof shape — no furniture, mobs, or procgen content inside yet.
- **Flatbed has no safety rails.** Players and mobs can fall off a moving flatbed. Intentional for the "open car" look.
- **Spawn location uses horizontal look direction only.** Looking straight up or down still spawns at your own Y level.

## Settings page and `/dungeontrain speed`

**Since:** [v0.11.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.11.0) — [PR #16](https://github.com/bh679/dungeon-train-mc/pull/16)

Two knobs on every train — **rolling-window carriage count** and **target speed** — are now editable from an in-game settings screen and persisted per-world. The `speed` value also has its own OP command for quick runtime tweaks.

### Settings screen

Accessed via **Esc → Mods → Dungeon Train → Config** (Forge's Mods menu registers the button automatically). Two fields:

| Field | Range | Default |
|---|---|---|
| Carriages | `[1, 50]` | `5` |
| Speed (m/s) | `[0.0, 20.0]` | `2.0` |
| Train Y | `[-64, 320]` | `78` |

Clicking **Save**:

1. Writes the new values to the current world's ServerConfig toml file.
2. Iterates every active `TrainTransformProvider` and calls `setTargetVelocity` / `setCount` on the integrated server. Live trains accelerate/decelerate immediately and the window resizes on the next tick (if a player is within 128 blocks — see the rolling-window range filter).

**Clicking Cancel** returns without saving. Out-of-range values are silently clamped on save.

### `/dungeontrain speed <value>`

```
/dungeontrain speed 0.5    # 0.5 m/s, visibly slow
/dungeontrain speed 20.0   # max
```

Sets the target speed, persists it to the world's ServerConfig, and applies it to every active Dungeon Train in every server level. Responds with `Train speed set to <value> m/s (<N> active train(s) updated)`.

### Persistence

Values are stored as a Forge `ServerConfig` at:

```
saves/<world>/serverconfig/dungeontrain-server.toml
```

```toml
[train]
    numCarriages = 5
    speed = 2.0
    trainY = 78
```

Each world has its own file — changing speed in World A does **not** affect World B. The file is written atomically on every `Save` / `/dungeontrain speed` invocation.

### Files

- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — the `ForgeConfigSpec` + safe accessors (returns defaults when spec is unloaded, e.g. title screen before any world is opened)
- [`DungeonTrainSettingsScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DungeonTrainSettingsScreen.java) — the `Screen` with two `EditBox` widgets and Save/Cancel buttons
- [`TrainCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/TrainCommand.java) — `spawn` + `speed` Brigadier subcommands, all defaults sourced from `DungeonTrainConfig`

### Known limitations

- **Carriage-count changes need a nearby player to take effect** (see the rolling-window range filter). The saved value is authoritative, but visible carriages only update when a player comes within 128 blocks of the ship.
- **Settings screen live-update only runs on the integrated server.** A dedicated-server client opening Esc → Mods → Config will see and edit the values, but the live-update call finds no trains because `Minecraft.getInstance().getSingleplayerServer()` returns null. The `/dungeontrain speed` command works from a dedicated server console.
- **Direction is still hardcoded to +X.** Speed is just a scalar multiplier on the velocity vector `(speed, 0, 0)`.

## Starter train on login + configurable spawn Y

**Since:** [v0.15.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.15.0) — [PR #19](https://github.com/bh679/dungeon-train-mc/pull/19)

The mod now **starts itself** — no `/dungeontrain spawn` needed. The first overworld login with no Dungeon Train ship present auto-spawns a 10-carriage train at `(0, trainY, 0)`, and every joining player (including the first) is teleported to a random position alongside the current train, camera aimed at it.

### Player placement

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

### `trainY` config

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

### Dev/admin override

The existing `/dungeontrain spawn [count]` command keeps working — it still spawns 10 blocks in front of the player's look direction, independent of `trainY`. Treat auto-spawn as the default path and `/dungeontrain spawn` as the admin/testing override.

### Files

- [`PlayerJoinEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) — `PlayerLoggedInEvent` handler, target picking, teleport + lookAt
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `TRAIN_Y` `IntValue` + `getTrainY` / `setTrainY`
- [`DungeonTrainSettingsScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DungeonTrainSettingsScreen.java) — "Train Y:" edit row with signed-integer filter

### Known limitations

- **Overworld only.** Joining the nether or the end is a no-op — the player stays where they were.
- **Login event only.** Respawning after death fires `PlayerRespawnEvent`, which is not hooked. A dying player respawns at their bed or world spawn — they can walk back to the train or re-login to get a fresh placement. Potential follow-up.
- **No cross-dimension teleport.** If the player's last-logged-in dimension is nether/end, they stay there. Teleporting them to overworld on login would change their saved dimension, which felt invasive for MVP.
- **Placement randomness uses `level.getRandom()`.** Two players joining near-simultaneously may end up at the same spot by coincidence — rare and harmless.
- **Does not re-aim after world tick drift.** The initial `player.lookAt` fires once on login; by the time the client renders, the train may have moved a block or two. The offset is tiny (≤ 0.1 block at 2 m/s) but strictly the camera lags a frame behind the ship's current position.

## Per-world train toggle + Y at world creation

**Since:** [v0.17.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.17.0) — [PR #23](https://github.com/bh679/dungeon-train-mc/pull/23)

Promotes the auto-spawn behavior and `trainY` from server-wide TOML config to **per-world choices made on the Create World screen**. Each world records its own values; changing the choice in one world doesn't affect any other.

### Usage

1. **Singleplayer → Create New World → World tab** — a new "**Dungeon Train Options…**" button sits as a row beneath Bonus Chest.
2. Clicking it opens a small sub-screen with two controls:

   | Field | Default | Range |
   |---|---|---|
   | Starts with train (checkbox) | checked | — |
   | Train Y (integer) | `78` | `[-64, 320]` |

3. **Done** captures the values into a static client-side holder; **Cancel** returns without changing them.
4. Click **Create New World**. On integrated-server start, the choices are committed to the world's `data/dungeontrain_world.dat` file. On player login, `PlayerJoinEvents` reads them and either auto-spawns at the chosen Y or skips auto-spawn entirely.

Applies to ALL world types — vanilla, Dungeon Train preset, custom — not just our preset.

### Persistence

Values live in a Forge `SavedData` file:

```
saves/<world>/data/dungeontrain_world.dat
```

NBT shape:

```
CompoundTag {
    "trainY": int,
    "startsWithTrain": boolean
}
```

The file is created on first integrated-server start after world creation. Worlds created before v0.17.0 have no file — the loader falls back to `DungeonTrainConfig.getTrainY()` (the existing TOML value) and defaults `startsWithTrain` to `true`, so legacy worlds preserve the operator's tuned TOML. The fallback values are written to disk on the next save.

### Dedicated servers

Dedicated servers never show the Create World UI. The entire `WorldLifecycleEvents` class is `Dist.CLIENT`-gated, so it isn't loaded on a dedicated server. The `dungeontrain_world.dat` loader returns the TOML defaults unchanged, preserving the dedicated-server admin's existing workflow (edit `dungeontrain-server.toml` before first launch).

### Files

- [`DungeonTrainWorldData.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/world/DungeonTrainWorldData.java) — the Forge `SavedData` subclass
- [`CreateWorldScreenMixin.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/CreateWorldScreenMixin.java) — `@Inject` into `CreateWorldScreen$WorldTab.<init>` that adds the button row (see [Compatibility § CreateWorldScreen$WorldTab inner-class mixin via LocalCapture](Compatibility))
- [`DungeonTrainOptionsScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DungeonTrainOptionsScreen.java) — the sub-screen
- [`PendingWorldChoices.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/PendingWorldChoices.java) — client-only static holder
- [`WorldLifecycleEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldLifecycleEvents.java) — `ServerStartedEvent` handler that commits the holder into SavedData
- [`PlayerJoinEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) — reads from SavedData; early-returns when `startsWithTrain` is false

### Known limitations

- **No in-game editor for live worlds.** Once a world is created, the values are baked into `dungeontrain_world.dat`. Changing the toggle or Y for an existing world means hand-editing the `.dat` file (it's vanilla NBT — open with NBTExplorer or similar). The in-game **Esc → Mods → Dungeon Train → Config** still shows the TOML `trainY`, but that value is now only consulted as a fallback default for legacy worlds.
- **Toggle gates the auto-spawn path only.** If a train already exists in the world (saved across reloads, manually placed, or via `/dungeontrain spawn`), the toggle has no effect — players are still teleported alongside the existing train on login.
- **Sub-screen choices are not pre-filled from the SavedData of any existing world** — the holder defaults to `(true, 78)` on each fresh Create World screen open. Only matters if you want to "copy" settings between worlds; for now, re-enter them.

## "Dungeon Train" world type (raised y=32 floor)

**Since:** [v0.16.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.16.0) — [PR #20](https://github.com/bh679/dungeon-train-mc/pull/20) — custom preset with raised y=32 floor
**[v0.18.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.18.0)** — [PR #24](https://github.com/bh679/dungeon-train-mc/pull/24) — 11-option **Floor Y dropdown** on the World tab (−64, −48, −32, −16, 0, 16, 32, 48, 64, 80, 96); y=32 remains the default
**[v0.19.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.19.0)** — [PR #25](https://github.com/bh679/dungeon-train-mc/pull/25) — preset is now default-selected when the Create World screen opens (via a client mixin into `CreateWorldScreen.<init>`)

Adds a custom world preset, **Dungeon Train**, selectable from the **Create New World → More → World Type** dropdown. It maps the overworld to a custom dimension whose floor sits at **y=32** instead of vanilla's y=-64. Build height stays at y=320, so only the unused basement is removed — about 6 of 24 sub-chunk sections per chunk are eliminated.

### Why

For a train-on-rails game where players spend their time on the surface or aboard a moving Valkyrien Skies ship, the deep underground is wasted simulation. Removing it gives:

- **CPU:** ~24% fewer noise samples per chunk-gen — the preset ships its own `noise_settings` with `noise.min_y=32`, so the noise pipeline stops sampling discarded layers (not just the chunk dropping empty sections after the fact).
- **Disk + RAM:** ~15-20% smaller region files; fewer non-empty sections in memory.

### Usage

1. Singleplayer → **Create New World** → **More** tab → **World Type** dropdown
2. Cycle through to **Dungeon Train** and create the world
3. Bedrock floor sits at y=32; everything above behaves like a vanilla overworld

For dedicated servers, set `level-type=dungeontrain:dungeon_train` in `server.properties` before first launch.

### What you keep, what you lose

| Kept | Lost |
|---|---|
| Surface terrain (mountains, rivers, oceans) | Deepslate ore zone (y=-64..0) — including diamonds and ancient-debris-equivalent ores |
| Iron, coal, copper, redstone (surface ore zones) | Lush + dripstone caves below y=32 |
| All vanilla biomes (multi_noise) | Strongholds and mineshafts anchored below y=32 |
| Vanilla nether and end (unchanged) | A small amount of cave detail near the new floor — hidden by the bedrock layer |

### Per-world Floor Y dropdown (v0.18.0)

[PR #24](https://github.com/bh679/dungeon-train-mc/pull/24) adds an 11-option Floor Y picker to the **Create New World → World** tab, visible **only when the Dungeon Train preset is selected**. The selection maps the world to one of eleven internal Y-variants at the moment the user clicks Create New World; the committed save then lives at the chosen floor height for its lifetime.

**Dropdown options (multiples of 16):**

| Y | World range | Use case |
|---|---|---|
| −64 | y=−64..320 | Vanilla height — keeps all deepslate/diamond, no perf gain |
| −48 | y=−48..320 | Clip the bottom 16 blocks of the deepslate zone |
| −32 | y=−32..320 | Keep most deepslate ores, mild perf gain |
| −16 | y=−16..320 | Keep top half of deepslate |
| 0 | y=0..320 | Keep surface ores only; sea-level floor |
| 16 | y=16..320 | Slightly above sea level |
| **32 (default)** | y=32..320 | **Shipped v0.16.0 default** — ~24% chunk-gen savings |
| 48 | y=48..320 | Raised floor, preserves surface biome detail |
| 64 | y=64..320 | Sea-level-equivalent floor |
| 80 | y=80..320 | High floor, best perf |
| 96 | y=96..320 | Extreme — most aggressive perf gain, smallest world |

World top stays at **y=320** for every option. Lower Y preserves more of the vanilla deepslate/diamond zone at the cost of chunk-gen savings; higher Y is cheaper but sacrifices ore layers.

**Usage:**

1. Singleplayer → **Create New World** → **World** tab
2. With **World Type: Dungeon Train** selected, the **Floor Y** row appears as a centered 150×20 CycleButton below **Bonus Chest**
3. Click through to the desired Y
4. Click **Create New World**

Dedicated servers: set `level-type=dungeontrain:dungeon_train_y{N}` (e.g. `dungeontrain:dungeon_train_y0`, `dungeontrain:dungeon_train_y96`) in `server.properties` before first launch. For the default y=32 use `dungeontrain:dungeon_train` (unchanged from v0.16.0).

The dropdown selection persists across Create-World screen entries within a single game launch, so re-opening the screen after a preset cycle restores the last chosen Y.

### Files (datapack + client mixins)

| File | Purpose |
|---|---|
| `data/dungeontrain/dimension_type/overworld.json` | Default DimensionType with `min_y=32`, `height=288` (y=32 preset) |
| `data/dungeontrain/dimension_type/overworld_y{N}.json` (10 files) | Y-variant DimensionTypes; `min_y=N`, `height=320-N` |
| `data/dungeontrain/worldgen/noise_settings/overworld.json` | Vanilla overworld noise_settings with `noise.min_y=32`, `noise.height=288` |
| `data/dungeontrain/worldgen/noise_settings/overworld_y{N}.json` (10 files) | Y-variant noise_settings (only `noise.min_y` + `noise.height` differ) |
| `data/dungeontrain/worldgen/world_preset/dungeon_train.json` | Default preset (y=32); nether/end reference vanilla |
| `data/dungeontrain/worldgen/world_preset/dungeon_train_y{N}.json` (10 files) | Y-variant presets referencing the matching DimensionType + noise |
| `data/minecraft/tags/worldgen/world_preset/normal.json` | Lists only `dungeontrain:dungeon_train` — Y-variants are intentionally **out** of the tag so the UI preset selector shows one "Dungeon Train" entry, while the registry still resolves Y-variants by key |
| `assets/dungeontrain/lang/en_us.json` | `generator.dungeontrain.dungeon_train*` keys all resolve to "Dungeon Train" so the preset button label stays consistent; `dungeontrain.floor_y.*` keys for the widget label/value/tooltip |
| `src/.../mixin/CreateWorldScreenWorldTabMixin.java` | `@Inject` at `<init>` TAIL of `CreateWorldScreen$WorldTab`; appends the Floor-Y row at hardcoded row index 5 |
| `src/.../mixin/CreateWorldScreenMixin.java` | `init` TAIL resolves the 11 preset holders into `FloorYState`; `tick` HEAD toggles widget visibility + re-applies the chosen Y on transitions back onto the plain DT preset |
| `src/.../mixin/CreateWorldScreenAccessor.java` | `@Accessor` exposing the package-private `uiState` field |
| `src/.../client/worldgen/FloorYState.java` | Client-side static holder for selected Y + per-screen widget + preset-holder map |

### Known limitations / follow-ups

- **Disk footprint:** ships 10 near-identical copies of the 2,541-line `noise_settings/overworld.json` (one per non-default Y), ~900 KB uncompressed. A refactor to dynamic runtime registration (approach b from the Gate 1 plan) is tracked as a follow-up if size becomes an issue.
- **Preset cycling quirk:** cycling the World Type button *forward* while a Y-variant is active falls back to the plain `dungeon_train` preset (vanilla's `values.indexOf(current)` returns −1 when the Y-variant isn't in the selector list, so it resets to index 0). From there, one more forward-cycle reaches Default. The `tick` handler explicitly does not re-apply Y when the user has just cycled from one DT variant to another — only on transitions from a non-DT preset back onto DT.
- **Vanilla density functions** still reference absolute Y, so the new floor may produce small swiss-cheese caves just above bedrock — visually hidden, no gameplay impact.
- **Existing worlds are unaffected.** Only new worlds created with the Dungeon Train preset get the raised floor. Vanilla saves continue to work normally. Worlds created with a non-default Y on v0.18.0+ require the mod at v0.18.0 or later to continue loading (normal mod-version behavior; no migration).

## In-world carriage template editor

**Since:** [v0.13.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.13.0) — [PR #17](https://github.com/bh679/dungeon-train-mc/pull/17)
**[v0.25.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.25.0)** — [PR #33](https://github.com/bh679/dungeon-train-mc/pull/33) — three-tier loader (config → bundled jar resource → hardcoded), `/editor devmode` + `/editor promote` for shipping authored templates with the mod, four canonical carriage NBTs bundled by default

Build your own carriage variants directly in Minecraft and save them as structure NBT files. Each of the four [carriage types](#carriage-types) gets its own editor plot in the overworld; the mod stamps your saved template whenever that type spawns (initial spawn or rolling-window addition). The loader walks a three-tier fallback chain — the per-install config-dir override wins, then the NBT bundled inside the mod jar, then the hardcoded `legacyPlaceAt` geometry — so authored templates committed to the repo become every fresh install's defaults.

### Usage

```
/dungeontrain editor enter [variant]      # teleport to plot (default STANDARD)
/dungeontrain editor save                 # capture the current world's footprint as NBT
/dungeontrain editor exit                 # return to pre-enter position
/dungeontrain editor list                 # show config + bundled status, dev-mode, source-tree writability
/dungeontrain editor reset <variant>      # delete the per-install config copy (fall back to bundled or hardcoded)
/dungeontrain editor devmode <on|off>     # session flag — when on, /editor save also writes to the source tree
/dungeontrain editor promote <variant>    # explicit copy: config-dir → src/main/resources (single variant)
/dungeontrain editor promote all          # explicit copy for every variant with a saved config copy
```

- Requires permission level 2 (same as `spawn` / `speed`).
- `variant` ∈ `{standard, windowed, solid_roof, flatbed}` (tab-complete).
- `enter` saves the player's previous dimension + position in RAM; `exit` restores it. Session is lost on server restart.

### Editor plots

Four plots sit along the overworld +X axis at y=250:

| Variant | Plot origin |
|---|---|
| `STANDARD` | `(0, 250, 0)` |
| `WINDOWED` | `(20, 250, 0)` |
| `SOLID_ROOF` | `(40, 250, 0)` |
| `FLATBED` | `(60, 250, 0)` |

On `enter` the mod clears the 9×5×4 footprint at the plot origin, pre-populates it with the variant's current content (saved template if present, otherwise hardcoded geometry), wraps it in a barrier-block cage (visible in creative, invisible in survival), and teleports the player into the middle. Anything you place or break inside the 9×5×4 becomes part of the saved template — the cage itself sits 1 block outside the footprint and is not captured.

### Storage — three-tier loader (v0.25.0)

Templates are resolved by walking three tiers in order; the first hit wins:

| Tier | Location | Who writes here |
|---|---|---|
| 1 — per-install override | `config/dungeontrain/templates/<type>.nbt` | `/dungeontrain editor save` (always) and `/editor reset` (deletes) |
| 2 — bundled mod default | `/data/dungeontrain/templates/<type>.nbt` (inside the jar) | `/editor save` while `devmode on`, OR `/editor promote <variant\|all>` |
| 3 — hardcoded fallback | `CarriageTemplate.legacyPlaceAt` | The mod itself, when both above tiers miss |

**Per-install override (Tier 1)** is the same as in v0.13.0: a single `StructureTemplate` NBT file per variant, global across every world on this Minecraft install. Block entities (chests, signs, banners) are preserved through save and load. Server admins can drop their own NBT here to override what the mod ships.

**Bundled mod default (Tier 2)** is shipped inside `dungeontrain-<version>.jar` at `/data/dungeontrain/templates/`. v0.25.0 ships authored NBT for all four variants — every fresh install now uses these instead of the hardcoded box. Add or replace these files via the editor commands described under [Authoring templates that ship with the mod](#authoring-templates-that-ship-with-the-mod-v0250) below; they only land on disk when the editor is run from a `./gradlew runClient` checkout.

**Loader caching.** Once a tier-1/tier-2 hit is resolved for a variant, the result is cached on `CarriageTemplateStore`. The cache is invalidated on `ServerStoppedEvent` so a switch between two single-player worlds with different [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) does not return a stale template.

### Authoring templates that ship with the mod (v0.25.0)

Two ways to push an in-game build into `src/main/resources/data/dungeontrain/templates/` so it lands in the next mod jar:

**Live dev mode** — auto-write on every save:

```
/dungeontrain editor devmode on
/dungeontrain editor enter standard
... build ...
/dungeontrain editor save        # writes BOTH config-dir AND source tree
```

Each save logs a green `Editor: also wrote bundled copy to source tree (will ship with next build).` line. Toggle off when you're done iterating with `/editor devmode off`. The flag resets to `off` on every server restart — by design, since it only makes sense in a checkout.

**Explicit promote** — copy a previously-saved template from config-dir to source tree:

```
/dungeontrain editor save         # config-dir only
/dungeontrain editor promote standard           # one variant
/dungeontrain editor promote all                # every variant that has a saved config copy
```

**Both paths only succeed in a `./gradlew runClient` checkout.** They resolve `<project>/src/main/resources/data/dungeontrain/templates/` by walking up from `FMLPaths.GAMEDIR` (= `<project>/run` in dev). On a packaged jar install the source tree is not on disk; both ops fail gracefully with a message pointing back to the dev workflow. `/editor list` reports `Source tree writable: yes/no` so you can verify before trying.

After the writes land, commit the new NBTs:

```bash
git add src/main/resources/data/dungeontrain/templates/*.nbt
git commit -m "feat(carriages): authored standard + windowed templates"
```

### How spawning uses templates

On every `CarriageTemplate.placeAt` call — both the initial spawn and every rolling-window addition — the mod looks up the variant's `StructureTemplate` via `CarriageTemplateStore.get(level, type, dims)`. If present and its bounds match the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java), the template is stamped via `StructureTemplate.placeInWorld`. Otherwise the loader falls through to the next tier; if all tiers miss, the legacy `stateAt()` hardcoded generator paints the carriage.

Templates with non-matching bounds are rejected with a warning per tier — the loader refuses to silently rescale, but the next tier gets a turn. So a config-dir 9×7×7 NBT in a world running 5×5×5 dims will be ignored, and the bundled default (also 9×7×7) will likewise be ignored, falling through to the hardcoded generator that always honours the active dims.

### `/dungeontrain debug scan`

Diagnostic command that walks every active carriage of every loaded Dungeon Train and enumerates any non-air block inside a padded scan region but outside the canonical 9×5×4 footprint. Prints a count to chat (green if clean, yellow if strays found) and logs each stray's offset to the server console. Introduced alongside the editor to catch sliver bugs — see [Compatibility § Round-to-nearest, not floor, when computing shipyard origin](Compatibility).

### Files

- [`CarriageTemplateStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageTemplateStore.java) — three-tier loader, NBT I/O for config-dir + source-tree + classpath, `promote`, `bundled`, `sourceTreeAvailable`, in-memory cache
- [`CarriageEditor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageEditor.java) — plot coordinates, enter/save/exit session, barrier cage, `SaveResult` (config + optional source-write outcome)
- [`EditorDevMode.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) — session-only flag toggled by `/editor devmode on|off` (resets on server restart)
- [`EditorCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/EditorCommand.java) — `/dungeontrain editor` Brigadier subtree (enter/save/exit/list/reset/devmode/promote)
- [`DebugCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/DebugCommand.java) — `/dungeontrain debug scan` subtree
- [`CarriageDebug.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/debug/CarriageDebug.java) — the scan utility
- [`src/main/resources/data/dungeontrain/templates/`](https://github.com/bh679/dungeon-train-mc/tree/main/src/main/resources/data/dungeontrain/templates) — the bundled defaults shipped with each release

### Known limitations

- **Footprint is per-world.** Templates must match the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) (default 9×7×7). The loader rejects mismatched bounds rather than stretching or cropping; a per-world dimension switch invalidates any template saved against the old dims.
- **Session state in RAM only.** `/dungeontrain editor exit` requires the same session the `enter` was issued in; a server restart orphans the barrier cage and the player must manually fly out. `/editor devmode` likewise resets to `off` on every restart.
- **Variants are the four enum values only** — no custom named templates.
- **Connected-block side effects.** Saving a block with neighbour-update behaviour (water, redstone, pistons) can cause `placeInWorld` to propagate changes beyond the carriage footprint when the template is stamped. Stick to inert blocks for reliable results.
- **Source-tree writes only succeed in a checkout.** `/editor devmode on` and `/editor promote` need `<project>/src/main/resources/` on disk and writable. On a packaged jar install both fail gracefully but cannot be used. Run from `./gradlew runClient`.
- **Two open sliver-adjacent issues** (tracked as future work): a "door frame" phantom occasionally appears at the front end of the train on initial assembly, and client-side ghost blocks (server collision, no client render) appear occasionally on rolling-window additions. The `Math.round` shipyard-origin fix in v0.13.0 eliminated the primary sliver but these secondary artifacts remain.

## Auto-generating static tracks beneath the train

**Since:** [v0.20.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.20.0) — [PR #26](https://github.com/bh679/dungeon-train-mc/pull/26) — initial 5-wide stone-brick deck + uniform-spaced pillars
**[v0.22.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.22.0)** — [PR #28](https://github.com/bh679/dungeon-train-mc/pull/28) — height-scaled pillar spacing and thickness; each column in a thick pillar descends to its own terrain

A 5-wide stone-brick bridge deck with two parallel east-west rails auto-generates in world space directly below every Dungeon Train, with stone-brick pillars dropping to solid terrain wherever the bed floats over air, water, or forest canopy. Short pillars sit on the legacy 8-block grid; tall pillars spread out and thicken along the train axis — see [Height-scaled pillars](#height-scaled-pillars-v0220). The bed extends to the server's view distance in both X directions and fills in as new chunks load. Once placed the blocks are plain world state, so they stay behind the train as it rolls past — fly back and the full bridge is still there.

### Layout

Anchored off the train carriage footprint (9×5×4), captured once at spawn:

| Layer | World Y | World Z | Block |
|---|---|---|---|
| Bed / bridge deck | `origin.y − 2` | full 5-wide carriage Z range | `minecraft:stone_bricks` |
| Rails (×2) | `origin.y − 1` | `trackZMin + 1`, `trackZMax − 1` (2-block gauge) | `minecraft:rail` with `SHAPE = east_west` |
| Pillars | descend from `origin.y − 2` to first motion-blocking terrain (per column) | every X row of the bed; spacing and thickness adapt to pillar height (see [below](#height-scaled-pillars-v0220)) | `minecraft:stone_bricks` |

Both bed and rails sit **below** the ship's world AABB, so the per-tick forward-clear pass in `TrainTickEvents.clearBlocksAhead` never destroys them as the train passes overhead.

### Pillar descent — why not a heightmap

Pillars scan downward manually from the bed, passing through `isAir`, any fluid state (so pillars reach the seafloor through ocean water), leaves, and vines; stopping at the first truly motion-blocking block. Every MC heightmap fails at least one biome:

- `MOTION_BLOCKING_NO_LEAVES` counts water surface as "ground" → pillars terminate 13 blocks above the seafloor in oceans.
- `OCEAN_FLOOR` counts leaves as ground → pillars sit on tree canopies in forests.

A single downward scan with the correct passable predicate handles both. "Bed sits on solid ground" is covered implicitly: first iteration finds non-passable terrain, returns without placing — no separate guard needed.

### Height-scaled pillars (v0.22.0)

Before v0.22.0 every pillar was 1 block thick on every base-grid X — fine over flat ground, spindly over ravines. v0.22.0 keeps the legacy shape for short pillars and scales spacing + thickness with pillar height for tall ones, so deep terrain reads as a proper viaduct instead of a row of toothpicks.

**Spacing (X between adjacent pillars):**

| Pillar height | Spacing |
|---|---|
| `< 5` blocks | `8` (base grid — unchanged from v0.20.0) |
| `≥ 5` blocks | `min(40, height + 8)` |

Examples: height 4 → 8, height 5 → 13, height 10 → 18, height 20 → 28. Clamped at 40 to match the per-chunk precompute scan margin.

**Thickness (X blocks occupied by a single pillar):**

| Spacing | Thickness |
|---|---|
| `8` | `1` |
| `13` | `2` |
| `18` | `3` |
| `24` | `4` |
| `30` | `5` |

Formula: `thickness = max(1, spacing / 6)`. Thickness grows along the X axis (train direction); Z stays the full 5-block corridor. Even-thickness pillars bias one block to the right of the centerline; odd-thickness pillars are symmetric around it.

**Per-column terrain descent.** Each column in a thick pillar's footprint descends independently to *its own* ground. On sloped or uneven terrain the whole footprint follows the slope — no more corner columns floating above the real ground. Height input to the spacing/thickness formulas is still the center-column probe, so the "tall pillar → wider spacing" rule stays deterministic per anchor X.

**How placement decisions are made.** `TrackGenerator.ensureTracksForChunk` precomputes a `NavigableMap<centerX, PillarSpec>` over `[chunkMinX − 40, chunkMaxX + 40]` — probing ground depth at every X in the expanded range and emitting a pillar entry wherever `worldX % spacing(height) == 0`. Column rendering then does O(log n) containment lookups against the map to decide whether a given (X, Z) is inside a pillar's footprint. The ±40-block margin is essential — it ensures thick pillars whose center sits just outside the current chunk still paint into this chunk.

Arches between tall pillars were scaffolded and deliberately removed in the same branch — the precompute + `PillarSpec` infrastructure stays in place so arches can be re-layered cleanly in a future iteration.

### Two async paths feed one FIFO queue

Synchronous `setBlock` on the `ChunkEvent.Load` tick was observed to wedge the server thread for 17+ seconds while VS was still settling a freshly-spawned ship (see [Compatibility § Deferring chunk-modification off the ChunkEvent.Load tick](Compatibility)). Both triggers now only **enqueue** — the actual block writes happen on a separate tick:

- **`TrackChunkEvents.onChunkLoad`** — for chunks loading after spawn. Prefilters out shipyard chunks (VS voxel coords) and chunks outside the Z corridor, then `offer()`s the chunk key onto the train's pending deque.
- **Spawn-time bootstrap** — `TrackGenerator.bootstrapPendingChunks`, called from `TrainAssembler.spawnTrain` right after `TrackGeometry` attaches. Walks all currently-loaded chunks in the corridor and enqueues them. Necessary because chunks loaded *before* the train existed already fired `ChunkEvent.Load` while no train was registered; without bootstrap they stay permanently unpainted as gaps in the bed.
- **`TrainTickEvents` drain** — every 10 ticks (phase-offset +5 from `clearBlocksAhead` so the two heavy ops never collide on the same tick), drains up to 4 chunks from the pending deque via `TrackGenerator.fillRenderDistance`. `ConcurrentLinkedDeque` so drain order matches load order → bed appears spatially contiguous outward from the player, not the hash-scattered patchwork a HashSet iteration produced.

Per-chunk work is ~80 bed + ~32 rail + up to ~240 pillar setBlocks (flag `UPDATE_CLIENTS` only — no neighbor cascades, which otherwise trigger `RailBlock.neighborChanged` → O(N²) rail-state rewrites). At budget 4 chunks × 2 calls/sec = 8 chunks/sec fill rate, averaging ~100 setBlocks/tick — well under the 50 ms tick budget.

### Idempotency and VS skip

- `filledChunks` set (ConcurrentHashMap-backed) on each `TrainTransformProvider` caches processed chunk keys; re-entering is O(1).
- Per-column: first check `level.getBlockState(bedPos).is(TrackPalette.BED)` — if already stone brick (neighbouring train, previous cache-cleared scan), skip the whole column.
- Per-setBlock: `VSGameUtilsKt.getShipObjectManagingPos(level, pos)` → if non-null, skip. Never overwrite voxels owned by our train or any other VS ship in the dimension.
- Shipyard chunks (|worldX| or |worldZ| > 10M blocks, which is where VS stores ship voxel data in the same dimension) are filtered by a coordinate cutoff before the drain even considers them.

### Usage

Per-world server config: `<save>/serverconfig/dungeontrain-server.toml` → `generateTracks = true|false` (default `true`). Turning the toggle off stops new generation; already-placed tracks stay in the world until the player breaks them.

### Files

- [`TrackGenerator.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/TrackGenerator.java) — bed/rail/pillar placement, pending drain, spawn bootstrap, shipyard filter, manual pillar descent
- [`TrackGeometry.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/TrackGeometry.java) — per-train layout record (bedY, railY, Z corridor)
- [`TrackPalette.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/TrackPalette.java) — block-state constants
- [`TrackChunkEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrackChunkEvents.java) — `ChunkEvent.Load` enqueue
- [`TrainTickEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainTickEvents.java) — tick drain (off-phase from `clearBlocksAhead`)
- [`TrainTransformProvider.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) — `TrackGeometry`, `filledChunks` cache, `pendingChunks` deque
- [`TrainAssembler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainAssembler.java) — attach geometry + bootstrap call on spawn
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `generateTracks` toggle

### Known limitations

- **Fill rate vs. flight speed.** A player flying faster than ~8 chunks/sec (creative flight) can outpace generation; tracks catch up as the FIFO drain processes the backlog. Walking or boat speed never sees a gap.
- **Natural terrain variation is honest.** Pillars over underwater hills are genuinely shorter than pillars over deep basins — that's the real terrain, not a bug. No aesthetic "minimum pillar depth" is enforced.
- **Z corridor is captured at spawn.** The axis-locked train (velocity hardcoded +X in `TrainCommand`) doesn't need re-capture. A future turning train would need `TrackGeometry` to become a function rather than a snapshot.
- **Bed is a terrain-replacer.** When the train flies through a mountain, the bed overwrites the mountain slice at `bedY`. That's intentional (the train is supposed to carve through the world), consistent with `clearBlocksAhead`, and the pillar's "stop at solid" guard prevents unnecessary stone-brick columns inside mountains.

## Auto-generating stone-brick tunnels through thick terrain

**Since:** [v0.23.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.23.0) — [PR #29](https://github.com/bh679/dungeon-train-mc/pull/29) — stone-brick tunnel with stepped arched roof, stepped pyramid portals at each entrance/exit, 20-block open-trench approach cutting so portals frame against sky, and sea-lantern lamp stations every 10 blocks on the walls

Wherever the train's +X corridor runs under **2+ blocks of natural underground material**, a proper stone-brick tunnel auto-generates: walls, arched ceiling, floor extension. Each entrance and exit gets a stepped pyramid portal on top and a 20-block open cutting on the non-tunnel side so the portal always reads against open sky instead of being buried in the hillside. Mirrors the [track-gen](#auto-generating-static-tracks-beneath-the-train) chunk-driven async pattern — per-train cache, deferred paint, 1 chunk/tick budget, phase-offset from `clearBlocksAhead` and the track drain.

### Detection — "is this column underground?"

For every X column the tunnel corridor crosses, the generator samples **6 blocks directly above the would-be tunnel ceiling** (`y = ceilingY + 1` and `y = ceilingY + 2`, at `z = trackZMin`, `trackCenterZ`, `trackZMax`). All 6 must be [natural underground material](#underground-material-qualification). If any is air / water / plant / wood, the column is disqualified and the tunnel falls back to the pre-tunnel rough carve.

This implements the "at least 2 blocks overhead deep (after digging)" rule — the check is against the *post-dig* ceiling, so a column qualifies only when the rock column is thick enough that cutting the tunnel leaves 2+ blocks of ceiling above.

### Layout (per qualified X column)

Anchored off the existing `TrackGeometry`; derived in `TunnelGeometry.from(g)`.

| Layer | World Y | World Z | Block |
|---|---|---|---|
| Floor extension | `bedY` (= `origin.y − 2`) | `[trackZMin − 3, trackZMax + 3]` (excluding existing 5-wide bed) | `minecraft:stone_bricks` |
| Air interior | `[railY, ceilingY − 1]` | `[airMinZ, airMaxZ]` — 11 wide | `minecraft:air` (rails at `z ∈ {trackZMin+1, trackZMax−1}` preserved) |
| Walls (×2) | `[floorY, ceilingY]` | `wallMinZ = trackZMin − 4`, `wallMaxZ = trackZMax + 4` | `minecraft:stone_bricks` |
| Arched roof | `[ceilingY + 1, ceilingY + 4]` | stepped inward 1 per tier + stair-smoothed outer edges + 5-wide stone-brick apex cap | `minecraft:stone_bricks` + `minecraft:stone_brick_stairs` |

`ceilingY = bedY + 9` — total tunnel depth is 10 blocks floor-to-wall-top, then the arch rises 4 more rows above that. Interior air column in the center is 11 wide × up to 11 tall (8 rectangular + 3 stepped arched).

### Stepped portal pyramid at entrance + exit

The first tunnel-qualified X whose predecessor is non-tunnel gets an **entrance portal**; the last qualified X whose successor is non-tunnel gets an **exit portal**. Both are the same 4-tier stone-brick pyramid sitting on top of the arched roof, overriding the arch's central air at just that column with a solid facade:

| Tier | Y | Half-width | Z span | Outer stairs (facing inward) |
|---|---|---|---|---|
| 0 | `ceilingY + 1` | 5 | `[centerZ − 5, centerZ + 5]` (11 wide) | `centerZ − 6`, `centerZ + 6` |
| 1 | `ceilingY + 2` | 4 | `[centerZ − 4, centerZ + 4]` (9 wide) | `centerZ − 5`, `centerZ + 5` |
| 2 | `ceilingY + 3` | 3 | `[centerZ − 3, centerZ + 3]` (7 wide) | `centerZ − 4`, `centerZ + 4` |
| 3 | `ceilingY + 4` | 2 | `[centerZ − 2, centerZ + 2]` (5 wide apex) | `centerZ − 3`, `centerZ + 3` |

Stairs face **inward** (toward `centerZ`) — same convention used for the arched roof. The pyramid placement runs *after* the arched-roof pass, so the pyramid's solid stonebrick overwrites the arch's middle air at just the portal column. Train passes through the solid portal wall and emerges into the vaulted arched interior.

### Approach cutting — 20-block open trench

For every non-tunnel X column within `APPROACH_MARGIN = 20` of a tunnel column (on either side), the generator paints an **open cutting**: floor extension + 13-wide × 15-tall air clear from `floorY + 1` up through `ceilingY + 4`. No walls, no roof — the trench is meant to read as "the train carved its way out of the hillside right up to the portal face". Pyramid portals always have open sky over them regardless of hill shape.

Qualification is precomputed once per chunk over `[chunkMinX − 20, chunkMaxX + 20]` (56 X columns, 6 block reads each) then consulted via array lookup per column — avoids redundant underground checks.

### Sea-lantern wall lamps

Every `LAMP_SPACING = 10` X columns (globally aligned via `Math.floorMod(worldX, 10) == 0`, same convention as track pillars), a pair of `minecraft:sea_lantern` blocks replace the stone-brick wall at `y = railY + 2` (walking eye height, ~2 blocks above the rails) — one per wall, on both `wallMinZ` and `wallMaxZ`. Light level 15 carries through the whole 11-wide interior. Adjacent tunnels share a unified global grid so lamp X positions don't shift between portals.

Portals and the approach cutting get no lamps — tunnel interior only.

### Underground-material qualification

`TunnelPalette.isUndergroundMaterial(BlockState)` accepts:

- **Stone family** — `BlockTags.BASE_STONE_OVERWORLD` (stone, granite, diorite, andesite, deepslate variants), `DEEPSLATE_ORE_REPLACEABLES`, `STONE_ORE_REPLACEABLES`
- **Dirt family** — `BlockTags.DIRT` (dirt, coarse dirt, rooted dirt, podzol, grass-block subsoil)
- **Common overworld fill** — `minecraft:tuff`, `minecraft:gravel`, `minecraft:clay`, `minecraft:sandstone`, `minecraft:red_sandstone`
- **Clay-based biomes** (via `isClayFamilyMaterial` helper) — `minecraft:terracotta` + all 16 colored variants (badlands layers), `minecraft:red_sand`, `minecraft:mud`, `minecraft:packed_mud` (mangrove swamps)
- **Ores** — coal / iron / copper / gold / redstone / lapis / diamond / emerald tags

Any air, fluid state, leaves, wood, plants, or un-recognised block disqualifies. Modded biomes with custom surface blocks aren't covered in v0.23.0 — a future `dungeontrain:underground_material` tag will let datapacks inject their own.

### Chunk scheduling

Same deferred pattern as [track-gen](#two-async-paths-feed-one-fifo-queue) with its own parallel queue on `TrainTransformProvider`:

- **`TunnelChunkEvents.onChunkLoad`** — enqueues chunks whose Z range intersects the 13-wide tunnel span onto `provider.getPendingTunnelChunks()`
- **`TrainTickEvents` tunnel drain** — every 10 ticks at phase offset 2 (track-fill uses 5, block-clear uses 0 — three heavy passes never collide on a single 10-tick cycle), drains up to `CHUNKS_PER_SCAN_BUDGET = 1` chunk via `TunnelGenerator.fillRenderDistance`
- **View-distance sweep fallback** — catches chunks loaded at spawn time that never re-fire `ChunkEvent.Load`; `Z_CHUNK_MARGIN = 2` covers the wider tunnel corridor (track corridor only needed 1)

Per-chunk cost worst case: 16 columns × (up to ~2000 tunnel writes OR ~3100 approach writes) = a few thousand `setBlock` calls at `UPDATE_CLIENTS` — comparable to a heavy track-gen chunk. `hasChunkAt` guards on every read/write mean neighbour-chunk work during approach clearing never force-loads an unloaded chunk.

### Config

Per-world server config: `<save>/serverconfig/dungeontrain-server.toml` → `generateTunnels = true|false` (default `true`). Sibling to the existing `generateTracks`. Turning off stops new tunnel generation; already-placed tunnels stay in the world.

### Files

- [`TunnelGenerator.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelGenerator.java) — qualification, per-column paint, arched roof, portal pyramid, approach cutting, tick-drained fill loop
- [`TunnelGeometry.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelGeometry.java) — derived layout record (`floorY`, `ceilingY`, `airMinZ/MaxZ`, `wallMinZ/MaxZ`, `centerZ`, `railY/ZMin/ZMax`)
- [`TunnelPalette.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelPalette.java) — block-state constants + `isUndergroundMaterial` + `isClayFamilyMaterial`
- [`TunnelChunkEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TunnelChunkEvents.java) — `ChunkEvent.Load` enqueue
- [`TrainTickEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainTickEvents.java) — tunnel-fill drain at phase offset 2
- [`TrainTransformProvider.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) — `tunnelFilledChunks` + `pendingTunnelChunks` sets
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `generateTunnels` toggle

### Known concerns / follow-ups

- **`ConcurrentModificationException` on chunk save under heavy paint load.** Non-fatal — one chunk fails to save per occurrence and re-paints on next load. Stack trace lands inside `CompoundTag.write` / `IOWorker.runStore`, suggesting an NBT-serialization race between the server thread's paint writes and the IO-worker thread's snapshot iteration. Surfaces sporadically when the tunnel paint volume coincides with the autosave cadence. Tracked as a follow-up investigation.
- **"Can't keep up!" server-thread stalls** (2–4 s) during initial chunk burst on fresh train spawn over heavy-rock terrain. Mitigated by the 1 chunk / tick budget but still visible.
- **Procedural paint, not model-stamped.** Every tunnel looks the same — the portal pyramid, arched roof, and wall lamps are all hardcoded geometry. Follow-up session will refactor into two editable NBT `StructureTemplate` models (entrance/exit + 10-block tunnel section) managed by the existing `CarriageTemplateStore` pattern, so players can customise tunnel appearance in the in-world editor the same way they already customise carriages.
- **No clearing ahead of train past entrance.** If the train is spawned *inside* a mountain, the initial carve uses `clearBlocksAhead`'s narrow 5-wide AABB while the tunnel paint catches up. Tunnel fill rate is 1 chunk/tick; creative-flight can outpace it briefly.
- **Modded biomes unsupported.** Only vanilla surface blocks qualify. A modded "crystal caverns" biome with custom stone would need its blocks added to `TunnelPalette` or (future) a `dungeontrain:underground_material` block tag.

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
