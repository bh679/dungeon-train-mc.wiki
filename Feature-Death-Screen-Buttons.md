# Death screen — New World / Same World / buggy-respawn confirmation

**Since:** [v0.177.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.177.0) — [PR #222](https://github.com/bh679/dungeon-train-mc/pull/222)

Adds two new buttons to the vanilla Minecraft `DeathScreen` (singleplayer Dungeon Train worlds only) and wraps the Respawn click in a confirmation dialog warning that respawn is currently buggy. Players can choose to keep playing the same generated world from a fresh start (**Same World**) or roll a new seed (**New World**), both inheriting every setting the dying world used.

## What the player sees

The death screen is reshuffled into three rows:

| Row | Slot | Action |
|---|---|---|
| Top (full width) | **New World** | Launch a fresh save with a random seed. |
| Middle (50 / 50) | **Respawn** \| **Same World** | Respawn opens a confirmation dialog (see below). Same World launches a fresh save reusing the current world's seed (terrain identical, player starts at a fresh spawn). |
| Bottom (full width) | **Title Screen** | Vanilla — shifted down one row to make room. |

Clicking **Respawn** opens a vanilla `ConfirmScreen`:

> ### Respawning is currently buggy
> You're better off making a new world
>
> **[ Continue anyway ]** **[ Okay ]**

**Continue anyway** performs the regular vanilla respawn (`player.respawn()` + close the death screen). **Okay** opens a dedicated **Choose a Fresh Start** screen with **New World**, **Same World**, and **Back** — Back returns to the original death screen (cause-of-death line preserved). Pressing **Esc** on the Choose-a-Fresh-Start screen does the same as Back.

## What's carried over

**New World** and **Same World** both reuse the dying world's settings:

| Setting | Source | Same? |
|---|---|---|
| World seed | `IntegratedServer.getWorldData().worldGenOptions().seed()` | **Same World**: same · **New World**: `WorldOptions.randomSeed()` |
| Game mode, difficulty, hardcore, allowCommands | `WorldData.getLevelSettings()` | Same |
| Data pack configuration | `WorldData.getDataConfiguration()` | Same |
| `generateStructures`, `generateBonusChest` | `WorldData.worldGenOptions()` | Same |
| Train Y, starts-with-train, carriage dims | `DungeonTrainWorldData` on the live overworld | Same (via `PendingWorldChoices`) |
| Generation mode, group size | `DungeonTrainConfig` (per-save TOML) | Same (via `PendingWorldChoices`) |
| Starting dimension preset | `DungeonTrainWorldData.startingDimension()` → `dungeon_train` / `_nether` / `_end` | Same (via `PendingStartingDimension`) |
| Per-world DT generation seed | re-seeded from new world's overworld random at `ServerStartedEvent` | **Different** — carriage variant selection re-rolls |
| Player spawn position | `PlayerJoinEvents.pickPlayerTarget` jitter | **Different** — see [known limitations](#known-limitations) |

## Buggy-respawn confirmation

Vanilla respawn in Dungeon Train currently has known issues — spawn placement near the train can land in odd states, train re-attachment isn't always clean, and the dimension routing in [Nether / End worlds](Feature-World-Type) can put the player in the overworld. Rather than ship a partial fix, the death screen now nudges players toward starting a fresh world instead.

"Continue anyway" performs the full vanilla respawn flow — same code path as before, no behavioural change. "Okay" routes to the choose-world screen so the player picks a fresh start path explicitly.

## Hardcore and multiplayer

- **Hardcore worlds:** vanilla `DeathScreen` doesn't have a Respawn button (the world is sealed). The handler bails when it can't find the Respawn button — death screen renders untouched, the player gets the vanilla Title Screen / Spectate buttons.
- **LAN / multiplayer:** `Minecraft.getInstance().getSingleplayerServer()` returns `null`. The handler bails — no New World / Same World / confirmation. We can't tear down and re-create someone else's server, and the buggy-respawn warning is singleplayer-specific anyway.

## How it works

[`DeathScreenLayoutHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java) hooks `ScreenEvent.Init.Post` on `DeathScreen` and:

1. Bails immediately on `getSingleplayerServer() == null` (LAN / multiplayer).
2. Finds the vanilla Respawn + Title Screen buttons by translation key (`deathScreen.respawn`, `deathScreen.titleScreen`). Missing either → logs and bails (hardcore, or another mod has rewritten the screen).
3. Captures the Respawn button's slot (`x`, `y`, `width`, `height`), computes `halfW = (width - GAP)/2` and `rowSpacing = height + GAP` (GAP = 4, matches [`TitleScreenLayoutHandler`](Feature-Main-Menu-Buttons)).
4. Removes the vanilla Respawn button (its `onPress` doesn't show the confirmation), shifts the Title Screen button down one row, and adds three new buttons — a full-width New World at the original Respawn slot, and a half-width Respawn + half-width Same World on the row below.

[`ChooseWorldScreen`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/ChooseWorldScreen.java) is a thin `Screen` subclass — three centred 200×20 buttons (New World, Same World, Back) and `isPauseScreen()` → `true` so the integrated server pauses while the player decides. `onClose()` routes to the originating death screen instance instead of the title screen, so the cause-of-death line stays.

### World launch

`DeathScreenLayoutHandler.launchWorld(Screen lastScreen, boolean sameSeed)` mirrors the [TitleScreen "New World" shortcut](Feature-Main-Menu-Buttons#train-editor-button) but reads the live `IntegratedServer` for vanilla settings instead of using `DevQuickWorldHandler` defaults:

1. Capture `LevelSettings` / `WorldOptions` / `WorldDataConfiguration` from the running server.
2. Read `DungeonTrainWorldData` from the overworld, populate `PendingWorldChoices` (trainY, startsWithTrain, dims, generation mode, group size) and `PendingStartingDimension` so [`WorldLifecycleEvents.onServerStarted`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldLifecycleEvents.java) commits them to the new world's data on first start.
3. Pick the preset key from the current starting dimension: `dungeon_train` / `dungeon_train_nether` / `dungeon_train_end`.
4. Pre-drain Sable train sub-levels on the server thread (see below).
5. Tear down the integrated server with the vanilla "Save and Quit to Title" sequence — `mc.level.disconnect()` to send the network disconnect packet that triggers `IntegratedServer.halt`, then `mc.disconnect(new GenericMessageScreen("menu.savingLevel"))` to synchronously wait for shutdown.
6. Call `mc.createWorldOpenFlows().createFreshLevel(...)` with `new TitleScreen()` as the fallback `lastScreen`. New world name is `Dungeon Train <System.currentTimeMillis()>` so consecutive launches never collide on save folder.

### Sable sub-level pre-drain (Sable issue #679)

[`ShipShutdownEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/ShipShutdownEvents.java) already exists to work around an upstream Sable bug where `MinecraftServer.stopServer`'s `while (chunkMap.hasWork())` wait loop spins forever when sub-level `PlotChunkHolder`s are still queued on shutdown. It runs a 20-tick `ServerSubLevelContainer.tick()` drain in `ServerStoppingEvent` — sufficient for normal Save and Quit, but **not** enough on the "freshly-created world → immediate disconnect" stress path that this feature exercises (player creates a world, dies before chunks stabilise, clicks Same World).

`launchWorld` runs the same train-deletion + sub-level drain at 60 ticks on the server thread **before** triggering disconnect, blocking the render thread up to 10 seconds. By the time `mc.disconnect(Screen)` runs, the chunk map has no work left and vanilla's wait loop exits cleanly. `ShipShutdownEvents.onServerStopping` still fires during the resulting shutdown but finds no trains to delete (`deletedHere == 0`) and skips its own drain.

Side effect: ~2-3 seconds between clicking New World / Same World and the "Saving level…" screen appearing, during which the in-world view keeps rendering and trains visibly dissolve.

### Disconnect-then-load

`Minecraft.createWorldOpenFlows().createFreshLevel(...)` called by itself from in-world hangs on a black screen — the new server can't start while the old one still holds state. The handler mirrors the [vanilla "Save and Quit to Title" sequence in `PauseScreen`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java#L185-L201):

1. `mc.level.disconnect()` sends the network disconnect packet that triggers the integrated server to halt.
2. `mc.disconnect(new GenericMessageScreen(Component.translatable("menu.savingLevel")))` synchronously waits for the `IntegratedServer.isShutdown()` flag (running ticks while it waits).
3. Once shutdown completes, `createFreshLevel` spins up a new server cleanly.

`mc.disconnect(Screen)` alone skips step 1 and stalls forever on step 2 — the wait loop has nothing to signal the server to halt.

## Known limitations

- **Same-seed reload does not pin player spawn position.** `PlayerJoinEvents.pickPlayerTarget` ([line 410](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java)) intentionally jitters the player's X offset, side-of-track, and perpendicular distance from `level.getRandom()`, which is **not** seeded from the world seed — it's a fresh `RandomSource` initialized when the level loads. Same seed → identical terrain, but a different spawn point each load. Deterministic Same-World spawning is a separate feature if wanted.
- **Per-world DT generation seed is re-rolled.** `WorldLifecycleEvents.onServerStarted` derives a new `generationSeed` from the new world's `overworld.random.nextLong()`. With the same world seed, terrain matches; carriage variants in `RANDOM` / `RANDOM_GROUPED` modes may differ.
- **Pre-drain blocks the render thread up to 10 seconds.** Usually completes in well under a second, but a sufficiently broken sub-level state could push it longer. The 10 s timeout is a hard ceiling — past that, the handler logs and proceeds anyway, accepting a small risk of the shutdown wait loop hanging.

## Files

| Path | Purpose |
|---|---|
| [`DeathScreenLayoutHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java) | `ScreenEvent.Init.Post` handler, button installation, world launch, pre-drain. |
| [`ChooseWorldScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/ChooseWorldScreen.java) | Dedicated sub-screen opened from "Okay". |
| [`PendingWorldChoices.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/PendingWorldChoices.java) | Existing client-side staging area for DT options, now also populated from the death-screen handler. |
| [`PendingStartingDimension.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/worldgen/PendingStartingDimension.java) | Existing starting-dimension staging, now set by the death-screen handler so Nether/End DT players stay in their dimension. |
| `assets/dungeontrain/lang/en_us.json` | 8 new `gui.dungeontrain.death.*` keys. |

## Tuning

| Constant | File | Effect |
|---|---|---|
| `GAP` | `DeathScreenLayoutHandler.java` | Pixel gap between buttons in the row reshuffle (default 4, matches the title-screen reshuffle). |
| `60` (pre-drain ticks) | `DeathScreenLayoutHandler.preDrainTrainSubLevels` | Sable sub-level drain budget on the server thread. Increase if the chunk-map wait loop still hangs on first invocation; decrease to shorten the "world dissolving" window. |
| `10` (timeout seconds) | `DeathScreenLayoutHandler.preDrainTrainSubLevels` | Hard ceiling on render-thread block before proceeding with disconnect anyway. |
