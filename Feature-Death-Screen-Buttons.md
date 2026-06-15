# Death screen — run recap, loadout & New World / Title Screen

**Since:** [v0.177.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.177.0) — [PR #222](https://github.com/bh679/dungeon-train-mc/pull/222)
**Current layout:** [v0.288.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.288.0) — [PR #356](https://github.com/bh679/dungeon-train-mc/pull/356) (combat row + top-anchored stack); two-panel layout [v0.264.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.264.1) — [PR #327](https://github.com/bh679/dungeon-train-mc/pull/327)

Rewrites the vanilla Minecraft `DeathScreen` on singleplayer Dungeon Train worlds into a compact **death recap**: a run-stats strip, a combat strip, a separate weapon + armor loadout strip, and two actions — **New World** and **Title Screen**. In Dungeon Train, death ends the run; there is no in-world respawn from the death screen.

> A third button, **Give Feedback**, also appears on this screen (added by [Discord Presence](Compatibility#discord-presence)) whenever the player has unanswered survey questions — see [Feedback survey](Feature-Feedback-Survey).

## What the player sees

```
                       You Died!
                      Killed by <mob>

   [ DIST   TIME   CARTS   LOOT   BOOKS ]            ← run-stats strip
   [ MET  KILLED  FRIENDS  MOBS  DEALT  TAKEN ]      ← combat strip
   [ Weapon [▣]                 Armor [▣][▣][▣][▣] ]   ← loadout strip

        [   New World   ][   Title Screen   ]
```

- **Run-stats strip** — five cells, each a small uppercase label above its value: **DIST** (metres travelled), **TIME** (run duration), **CARTS** (carriages traversed), **LOOT** (loot containers opened), **BOOKS** (books read). Translucent dark panel with a thin red top-edge accent.
- **Combat strip** — six cells covering the run's encounters with the train's passengers (PlayerMobs): **MET** (distinct players encountered), **KILLED** (players killed), **FRIENDS** (players befriended), **MOBS** (total mobs killed — PlayerMobs included), **DEALT** (damage dealt), **TAKEN** (damage taken). Same styling as the run-stats strip; `MOBS` moved here from the run-stats strip in v0.288.0.
- **Loadout strip** — **Weapon** (label + the run's most-used weapon icon) left-anchored, **Armor** (label + the four worn armour pieces) right-anchored. Hovering any icon shows the item tooltip. Empty slots render as faint placeholders so the layout never shifts.
- **New World** (bottom-left) — launches a fresh save with a random seed, inheriting the dying world's settings (see [What's carried over](#whats-carried-over)).
- **Title Screen** (bottom-right) — exits straight to the title screen (no vanilla "Are you sure you want to give up?" confirm), tearing the integrated server down cleanly via the [Sable pre-drain](#sable-sub-level-pre-drain-sable-issue-679).

The vanilla "You Died!" title is left in place; its subtitle (the cause-of-death line) is relocated just below the title so it no longer collides with the stats strip. The three panels stack above the buttons, which are pushed **down** as far as needed so the top panel always clears the title (≥95 px). Only when that would push the buttons off the bottom of the screen (a tiny window / very high GUI scale) is the recap skipped, falling back to title + buttons only.

### Changed in v0.264.0 (PR #327)

| Before | After |
|---|---|
| Opaque black stats panel, no padding, "You Died!" overlapping it | Two translucent panels with padding + red accent; subtitle moved clear of the panel |
| Four buttons: New World / Respawn / Same World / Title Screen | Two buttons: **New World** / **Title Screen** |
| 2-column × 3-row stats grid | Single-row scoreboard strip (label above value) |
| Weapon + armour share one row, both labelled "loadout"-style | **Weapon** and **Armor** are distinct labelled groups |

The **Respawn** and **Same World** buttons were removed — death ends the run, and same-seed re-runs remain available from the title-screen world picker. The earlier "buggy respawn" `ConfirmScreen` and the `ChooseWorldScreen` sub-screen are no longer part of the flow.

### Changed in v0.288.0 (PR #356)

A second **combat strip** joins the recap — **MET / KILLED / FRIENDS / MOBS / DEALT / TAKEN** — and `MOBS` moves out of the run-stats strip (now five cells) into it.

| Added | Detail |
|---|---|
| Combat strip | Distinct players encountered / killed / befriended, total mobs killed, damage dealt / taken. |
| Top-anchored stack | The stack now pushes the buttons **down** to fit instead of growing up into the title. Adding the third panel had otherwise lifted the top past the `MIN_STATS_TOP_Y` guard and suppressed the *entire* recap. |
| Damage sanitising | Damage dealt/taken ignore instakill / command sources (`/kill`, void — anything tagged `bypasses_invulnerability`) and any single event above a sane cap, so a `/kill` can't post `Float.MAX_VALUE` (~3.4e38). Large totals abbreviate (`12.3k` / `1.2M`) so the cell never overflows. |
| Encounter feed | A 10-tick proximity scan tallies each distinct PlayerMob within ~16 blocks; the same signal also drives the [So Many Potential Friends!](Feature-Advancements) advancement (encounter 1,000 players, all-time). |

## Run-stats tracking

The six stats and the loadout are gathered server-side per life and pushed to the client on death.

- [`RunStatsEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) accumulates counters on [`PlayerRunState`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) (a per-player attachment that resets on respawn): mob kills, **player (PlayerMob) kills**, carriages traversed, distance, run ticks, containers opened, books read, **damage dealt / taken** (from `LivingDamageEvent.Post`, with instakill/command sources filtered out), the distinct PlayerMobs **encountered** (16-block, 10-tick proximity scan) and **befriended** (mutual gift exchange) this run, and a per-item **weapon-kill tally**.
- On `LivingDeathEvent` (LOW priority, so other kill-credit handlers finish first), the dying player's stats — plus a snapshot of worn armour and the resolved most-used weapon — are sent to the client in a `DeathStatsPacket`.
- [`DeathStatsCache`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathStatsCache.java) holds the packet client-side; `DeathScreenLayoutHandler` reads it when rendering. If no packet has arrived for the current death, the panels render nothing.

### Most-used weapon attribution

The weapon slot shows the item credited with the most kills this run. Attribution is captured **at the moment of each kill**, with correct handling for projectiles (fixed in v0.264.0):

- **Arrow kills** (bow / crossbow) credit the firing weapon via `AbstractArrow#getWeaponItem()`.
- **Thrown-trident kills** credit the trident via `ThrownTrident#getWeaponItem()`.
- **Everything else** (melee, or projectiles with no firing weapon such as snowballs) credits the killer's current main-hand item.
- **Bare-hand kills** are tallied as `minecraft:air` and filtered out of the final pick.

Before v0.264.0 the slot snapshotted the killer's main-hand at the instant of `LivingDeathEvent`. For ranged kills the arrow lands several ticks after firing, so a player who swapped to a pickaxe mid-flight would see the **pickaxe** credited for a bow kill. Reading the weapon off the projectile fixes this.

## Discord mirror

When a server enables `deathReportToDiscord`, the same recap is posted to Discord as a **"💀 &lt;player&gt; — Run Ended"** embed through the bundled [Discord Presence](Compatibility#discord-presence) mod: the death cause as the description, the run-stats and combat strips as embed fields, and the most-used weapon + worn armour composed into the embed image. It is **off by default** and posts via the same relay/webhook the Discord Presence integration uses.

[`RunStatsEvents.postRunSummary`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) builds the field list straight from the same `DeathStatsPacket` the death screen renders, so the embed stays in lockstep with the on-screen recap.

| Since | Change |
|---|---|
| v0.287.0 ([PR #355](https://github.com/bh679/dungeon-train-mc/pull/355)) | Death posts the run-stats strip (Distance, Time, Carts, Loot, Books + Mobs killed) and the loadout image to Discord. |
| v0.292.0 ([PR #361](https://github.com/bh679/dungeon-train-mc/pull/361)) | The embed gains the **combat strip** — Players encountered / killed / befriended, Damage dealt / taken — so the report matches the death screen's two rows (**11 fields**). `Mobs killed` joins the combat group, mirroring the screen. |

Damage values reuse the death screen's rounded-HP / `k`·`M` abbreviation (`12.3k` / `1.2M`) via the shared, unit-tested [`DeathReportFormat`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/discord/DeathReportFormat.java) formatters.

## What's carried over

**New World** reuses the dying world's settings on a fresh random seed:

| Setting | Source | Carried? |
|---|---|---|
| World seed | `WorldOptions.randomSeed()` | New random seed |
| Game mode, difficulty, hardcore, allowCommands | `WorldData.getLevelSettings()` | Same |
| Data pack configuration | `WorldData.getDataConfiguration()` | Same |
| `generateStructures`, `generateBonusChest` | `WorldData.worldGenOptions()` | Same |
| Train Y, starts-with-train, carriage dims | `DungeonTrainWorldData` on the live overworld | Same (via `PendingWorldChoices`) |
| Generation mode, group size | `DungeonTrainConfig` (per-save TOML) | Same (via `PendingWorldChoices`) |
| Starting dimension | rolled fresh — 94% Overworld / 5% Nether / 1% End | New roll (via `PendingStartingDimension`) |

## Hardcore and multiplayer

- **Hardcore worlds:** vanilla `DeathScreen` has no Respawn button (the world is sealed). The handler can't find the Respawn anchor it reshuffles around, logs, and bails — the death screen renders untouched.
- **LAN / multiplayer:** `Minecraft.getInstance().getSingleplayerServer()` returns `null`; the handler bails. We can't tear down and re-create someone else's server.

## How it works

[`DeathScreenLayoutHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java) hooks `ScreenEvent.Init.Post` and `ScreenEvent.Render.Post` on `DeathScreen`:

1. **Init:** bail on `getSingleplayerServer() == null` (LAN / multiplayer). Find the vanilla Respawn + Title Screen buttons by translation key (`deathScreen.respawn`, `deathScreen.titleScreen`); missing either → log and bail (hardcore, or another mod rewrote the screen).
2. Capture the Respawn slot geometry, compute the two-up button row (`halfW = (width - GAP)/2`), and the two panel rectangles above it (loadout strip directly above the buttons, stats strip above that). If there isn't ≥95 px of headroom, mark the panels inactive.
3. Remove the vanilla Respawn + Title buttons and add **New World** (left half) + a direct-exit **Title Screen** (right half).
4. **Render:** if the panels are active and a `DeathStatsPacket` is cached, draw the translucent stats strip (6 centred cells) and loadout strip (weapon left, armour right, per-icon hover tooltips).

The vanilla subtitle relocation is a one-line constant tweak in [`DeathScreenMoveTextMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/DeathScreenMoveTextMixin.java) (`@ModifyConstant` moves the subtitle y from 85 → 82 and hides the always-zero "Score" line off-screen).

### World launch

`DeathScreenLayoutHandler.launchWorld(Screen lastScreen, boolean sameSeed)` reads the live `IntegratedServer` for vanilla settings:

1. Capture `LevelSettings` / `WorldOptions` / `WorldDataConfiguration` from the running server.
2. Read `DungeonTrainWorldData` from the overworld; populate `PendingWorldChoices` (trainY, startsWithTrain, dims, generation mode, group size) and `PendingStartingDimension` so [`WorldLifecycleEvents.onServerStarted`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldLifecycleEvents.java) commits them to the new world on first start.
3. Roll the starting dimension (94 / 5 / 1) and pick the preset key: `dungeon_train` / `dungeon_train_nether` / `dungeon_train_end`.
4. Pre-drain Sable train sub-levels on the server thread (see below).
5. Tear down the integrated server with the vanilla "Save and Quit to Title" sequence — `mc.level.disconnect()` to send the disconnect packet that triggers `IntegratedServer.halt`, then `mc.disconnect(new GenericMessageScreen("menu.savingLevel"))` to synchronously wait for shutdown.
6. Call `mc.createWorldOpenFlows().createFreshLevel(...)`. The new world name is `Dungeon Train <System.currentTimeMillis()>` so consecutive launches never collide on a save folder.

`Title Screen` runs the same pre-drain + disconnect dance, then `mc.setScreen(new TitleScreen())`.

### Sable sub-level pre-drain (Sable issue #679)

[`ShipShutdownEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/ShipShutdownEvents.java) works around an upstream Sable bug where `MinecraftServer.stopServer`'s `while (chunkMap.hasWork())` wait loop spins forever when sub-level `PlotChunkHolder`s are still queued on shutdown. Its `ServerStoppingEvent` drain (a short tick budget) is enough for normal Save and Quit, but **not** for the "freshly-created world → immediate disconnect" stress path this feature exercises.

`launchWorld` / `goToTitleScreen` therefore delete train sub-levels and pump `ServerSubLevelContainer.tick()` for up to ~1 s per level on the server thread **before** triggering disconnect (bounded by a 10 s hard ceiling). By the time `mc.disconnect(Screen)` runs, the chunk map has no work left and vanilla's wait loop exits cleanly. See the project's "save-and-quit hang" notes for the upstream context.

### Disconnect-then-load

`createFreshLevel` called by itself from in-world hangs on a black screen — the new server can't start while the old one still holds state. The handler mirrors the vanilla `PauseScreen` "Save and Quit to Title" order: `mc.level.disconnect()` (send the disconnect packet) → `mc.disconnect(Screen)` (synchronously wait for `IntegratedServer` shutdown) → `createFreshLevel`. Calling `mc.disconnect(Screen)` alone skips the halt signal and stalls forever.

## Files

| Path | Purpose |
|---|---|
| [`DeathScreenLayoutHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java) | Init/render hooks, two-panel layout, two-button row, world launch, pre-drain. |
| [`DeathScreenMoveTextMixin.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/DeathScreenMoveTextMixin.java) | Relocates the vanilla subtitle / hides the score line so they clear the panels. |
| [`RunStatsEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) | Per-run stat tracking; weapon attribution; sends `DeathStatsPacket` on death. |
| [`PlayerRunState.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) | Per-life counters + weapon-kill tally; resolves the most-used weapon. |
| [`DeathStatsPacket.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DeathStatsPacket.java) / [`DeathStatsCache.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathStatsCache.java) | Carry the stats + loadout to the client and cache them for render. |
| `assets/dungeontrain/lang/en_us.json` | `gui.dungeontrain.death.*` keys, including the short stat labels (DIST/TIME/CARTS/LOOT/BOOKS + MET/KILLED/FRIENDS/MOBS/DEALT/TAKEN). |

## Tuning

| Constant | File | Effect |
|---|---|---|
| `GAP`, `PANEL_GAP` | `DeathScreenLayoutHandler.java` | Pixel gaps between buttons and between the two panels (default 4). |
| `PANEL_BG`, `PANEL_BORDER` | `DeathScreenLayoutHandler.java` | Panel translucency (`0xB8101010`) and the red top-accent colour. |
| `MIN_STATS_TOP_Y` | `DeathScreenLayoutHandler.java` | Minimum headroom (95 px) the top panel must clear below the title; the buttons drop to honour it, and the recap is skipped only if that would push them off-screen. |
| pre-drain ~1 s / level, 10 s ceiling | `DeathScreenLayoutHandler.preDrainTrainSubLevels` | Sable sub-level drain budget on the server thread before disconnect. |
