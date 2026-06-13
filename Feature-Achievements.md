# Achievements & advancements

**Since:** [v0.236.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.236.0) ([PR #292](https://github.com/bh679/dungeon-train-mc/pull/292)) · latest: v0.288.0 ([PR #356](https://github.com/bh679/dungeon-train-mc/pull/356))

Two custom advancement tabs ship with the mod: **Dungeon Train** for player-facing milestones (riding, exploring, reading, chest-hunting) and **Editor** for content-authoring milestones. Both tabs persist across worlds via a sidecar JSON store at `<minecraft>/global/dungeontrain_achievements/<uuid>.json` — earning an advancement in one world unlocks it on every subsequent world for the same player UUID. Open the vanilla advancement screen (`L`) in any Dungeon Train world to view both tabs.

## Dungeon Train tab

Player-facing achievements awarded by gameplay signals. All "in a single life" counters reset on death.

| Advancement | Condition | Notes |
|---|---|---|
| **Dungeon Train** *(root)* | First time the player is detected on board the train. | Tab unlocks here. |
| **Inter-Dimensional Passenger** | Board the train while in the **Nether**. | Dimension-gated boarding — the existing boarding trigger with a vanilla `location.dimension` predicate. New in v0.268.0. |
| **Void Passenger** | Board the train while in the **End**. | New in v0.268.0. |
| **Come Along With Me** | Join a multiplayer world, or have someone join yours. | Login-time grant when the session is multiplayer; awards every online player. New in v0.271.0 — see below. |
| **So Many Potential Friends!** | Encounter 1,000 distinct players (PlayerMobs) across all your runs. | Cross-world cumulative via `GlobalPlayerStats.playersEncountered`; each PlayerMob within ~16 blocks counts once per run. Sits on the social branch under *That's What Friends Are For*. New in v0.288.0 — see below. |
| **Respect The Rules** | Open 100 distinct chests in a single life. Opening the same chest twice resets the streak. | |
| **Dungeon Train Explorer** | Traverse 100 carriages in a single life. | Counter is **absolute** — both forward and backward leader-anchor movement count (see [v0.245.0](#the-long-way-back-v02450-pr-306) below). |
| **Long-Haul Passenger** | Traverse 1,000 carriages in a single life. | Same absolute counter as Explorer. |
| **Nearing Infinity** | Traverse 10,000 carriages in a single life. | Same absolute counter. |
| **The Long Way Back** | Traverse 100 carriages forward **and** 100 carriages back in a single life. | New in v0.245.0 — see below. |
| **Settling In** | Spend 30 minutes on board the train. Time accumulates across every world. | Cross-world cumulative via `GlobalPlayerStats`. |
| **Enjoying the Ride** | Spend 2 hours on board. | Cross-world cumulative. |
| **I Live Here Now** | Spend 24 hours on board. | The platform is gone. The horizon is just track. |
| **Collecting Stories** | Read a single [narrative-lectern story](Feature-Narrative-Lectern) from start to finish for the first time. | |
| **A Library In Motion** | Read every letter of every narrative story carried by the train. | |
| **Taking Notes** | Read every variant of every Faulthurst [random book](Feature-Random-Books). | |
| **Nether Return Again** | Read every **Nether** starting book — every variant. | Folder-driven set (`nether_starting_books`). New in v0.268.0. |
| **End of the Line** | Read every **End** starting book — every variant. | Folder-driven set (`end_starting_books`). New in v0.268.0. |
| **Inter-Reality Passenger** | Read every starting book — every variant, every context. | **Grand slam** as of v0.268.0 — now spans every context, **Nether & End included**, and caps the dimension chain. Lifecycle (non-dimension) books are credited **on read** as of v0.269.0. See [Starting Books](Feature-Starting-Books) for the variant catalogue. |

## Editor tab

Authoring milestones — encourages users to explore the content pipeline.

| Advancement | Condition |
|---|---|
| **Editor** *(root)* | Open the editor for the first time. |
| **Architect** | Create a new carriage from scratch in the editor. |
| **Modular Thinking** | Save a new carriage part template. |
| **Loot Master** | Define a new contents pool. |
| **More Variety** | Add a new entry to a contents pool. |
| **Curator** | Save a contents template to disk. |
| **Roll With It** | Edit a container's contents pool. |
| **Block Variants** | Apply a block-variant entry to a cell via the [block-variant menu](Feature-Block-Variant-Menu). |
| **Locked In** | Use a block-variant lock id to keep cells in sync. |
| **Trackmaker** | Save a new [track tile](Feature-Track-Variants) variant. |
| **Tunnel Vision** | Save a new [tunnel](Feature-Tunnel-Generation) variant. |
| **Pillar of the Community** | Save a new pillar section variant. |
| **Step By Step** | Save a new stair (pillar adjunct) variant. |
| **Packaged** | Save your authored content as a package. |
| **Ship It** | Export a package zip ready to share. |

## The Long Way Back (v0.245.0, [PR #306](https://github.com/bh679/dungeon-train-mc/pull/306))

New side-branch advancement off **Dungeon Train Explorer**. Awarded when the player has traversed ≥100 carriages forward AND ≥100 carriages backward in a single life — proves you actually paced the train rather than just being carried by it. Frame: `goal`, icon: `minecraft:recovery_compass`.

Shipped alongside a semantic change to the underlying counter:

- **Before v0.245.0:** the per-life carriage counter recorded **net forward** movement only — walking backward was silently dropped. A player who walked 5 forward then 5 back was credited 0.
- **From v0.245.0:** the counter records **total absolute** carriages traversed — both directions count. A player who walks 5 forward then 5 back is credited 10. Explorer (100), Long-Haul (1,000), and Nearing Infinity (10,000) all fire on absolute traversal.

Existing achievement holders are unaffected (they already met the threshold). Mid-run players in older saves load cleanly: their stored "forward" value becomes the new "absolute" value with backward subtotal 0 — consistent with how they actually moved.

## Dimension advancements + folder-driven sets (v0.268.0, [PR #331](https://github.com/bh679/dungeon-train-mc/pull/331))

Four new Dungeon Train–tab advancements tied to the Nether and the End, plus an engine change that makes future book-set advancements **zero-code**.

**The chain.** The five link into one lineage (display-only — the parent link organises the tree, it does **not** gate earning):

`Dungeon Train (root) → Inter-Dimensional Passenger → Void Passenger → Nether Return Again → End of the Line → Inter-Reality Passenger`

- **Inter-Dimensional Passenger / Void Passenger** reuse the existing `editor_action` `boarded` trigger with a vanilla `player` → `location.dimension` predicate (`minecraft:the_nether` / `minecraft:the_end`) — no Java. Earnable once the train is boarded in a run that started in that dimension (see [World Type](Feature-World-Type), [Login spawn](Feature-Login-Spawn)).
- **Nether Return Again / End of the Line** complete the per-dimension [starting-book](Feature-Starting-Books) sets (`nether_starting_books` / `end_starting_books`). Completion is *delivery*-tracked — credited once every welcome-book variant for that dimension has been handed to you across that many dimension-start runs (per-installation cycling). These two dimension sets are the delivery-tracked half of Inter-Reality Passenger; its lifecycle half is **read**-tracked (see below).

**Folder = set (zero engine code).** Set membership derives entirely from the starting-book folders. `StartingBookContext.achievementSetId()` is the single place a folder is declared an achievement set (`nether` → `nether_starting_books`, `end` → `end_starting_books`); `AchievementEvents.notifyStoryProgress` loops the folders and fires whatever it declares. Adding books, variants, or a whole new dimension folder auto-extends the relevant sets with **no achievement-code change**.

**Inter-Reality Passenger → grand slam.** `allStartingBooksSeen` was reworked to a per-context check (dimension folders → per-install delivery store; lifecycle folders → world snapshot), so it now requires the Nether/End books too and auto-includes any future folder. Players who already earned it keep it (vanilla never revokes).

**v0.269.0 — lifecycle half made earnable ([PR #332](https://github.com/bh679/dungeon-train-mc/pull/332)).** The world-snapshot store for the lifecycle folders (DEFAULT / `new_world` / `joined_world`) was never written on a normal install — only the (empty) RESPAWN cycling path could write it — so the non-dimension half could never complete. It is now marked **on read**: every delivered starting book carries a `(basename, variant)` identity on its `StartingBookTag`, and reading it (the [close-and-burn flow](Feature-Starting-Books)) records the variant via `NarrativeProgressData.markStartingBookVariantSeen`, matching the *"Read every starting book"* wording. **Single-player caveat:** `joined_world` is only delivered in multiplayer, so the grand slam is completable in multiplayer (or via creative / the `give` command), not in pure single-player.

## Multiplayer advancement (v0.271.0, [PR #335](https://github.com/bh679/dungeon-train-mc/pull/335))

**Come Along With Me** — the first advancement that recognises playing with others. Granted on `PlayerLoggedInEvent` when the joined session is multiplayer:

- **Dedicated server** (or any host the player doesn't own) → multiplayer on its own (`MinecraftServer.isSingleplayerOwner` is always `false` on a dedicated server).
- **Integrated LAN host** → multiplayer once a second player connects.

When detected, **every currently-online player** is awarded — so the LAN host earns *"someone joined yours"* at the same moment the guest earns *"joined a multiplayer world"*. Opening a single-player world to LAN does not re-login the host, so awarding all online players when the guest connects is what retroactively grants the host. Idempotent: vanilla advancement dedupe makes the repeated firing a no-op once earned.

Backed by a new marker trigger `dungeontrain:multiplayer_join` ([`MultiplayerJoinTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/MultiplayerJoinTrigger.java)) — carries only the optional `player` predicate, no extra conditions. Persists cross-world via the existing sidecar like every other `dungeontrain:*` advancement. The title is an Adventure Time *"Dungeon Train"* (S5E36) reference.

## So Many Potential Friends! (v0.288.0, [PR #356](https://github.com/bh679/dungeon-train-mc/pull/356))

Encounter **1,000 distinct players** (PlayerMobs) across your whole Dungeon Train career. An "encounter" is recorded the first time a given PlayerMob comes within ~16 blocks during a run — a 10-tick proximity scan in [`RunStatsEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) feeds both the death-screen **MET** cell (per-run) and an all-time cumulative counter. Frame: `challenge`, icon: `minecraft:player_head`. The title is an Adventure Time reference, on theme with its parent *Come On, Grab Your Friends*.

It reuses the same all-time pattern as the train-time milestones: a new tier trigger [`EncounteredPlayersTrigger`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/EncounteredPlayersTrigger.java) (`dungeontrain:encountered_players`, matches cumulative count ≥ `threshold`) backed by a fourth cumulative field `playersEncountered` on [`GlobalPlayerStats`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalPlayerStats.java). Each new per-run encounter bumps the counter once and fires the trigger via `AchievementEvents.notifyEncounter`.

**Tree placement.** It extends the social branch as a child of *That's What Friends Are For*:

`Simon's Desperation → Come On, Grab Your Friends → That's What Friends Are For → So Many Potential Friends!`

The same PR also re-parents **Murderous Intent** under **Reboarder** (helped a passenger off the train → killed one). The per-run encounter / kill / befriend / damage figures it shares are shown on the [death-screen combat strip](Feature-Death-Screen-Buttons).

## Cross-world persistence

`GlobalAchievementStore` mirrors every earned `dungeontrain:*` advancement to a per-UUID JSON sidecar at `<minecraft>/global/dungeontrain_achievements/<uuid>.json`. On `PlayerLoggedInEvent`, the sidecar is replayed onto the world's `PlayerAdvancements` — silent (vanilla "first packet" reset suppresses toast spam, and the gamerule `announceAdvancements` is temporarily disabled during replay). On `PlayerLoggedOutEvent` the sidecar reconciles against the world's vanilla state, so `/advancement revoke` sticks across worlds.

Time-on-train (`Settling In` / `Enjoying the Ride` / `I Live Here Now`) and the player-encounter total (`So Many Potential Friends!`) are similarly cross-world via [`GlobalPlayerStats`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalPlayerStats.java), flushed on logout + server stop.

## How the carts counter works

[`BoardingProgressEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/BoardingProgressEvents.java) scans every 10 ticks for boarded players, finds the leader's current carriage AABB, and computes `delta = current - data.lastLeaderCarriage()` — naturally signed. The delta is passed to [`AchievementEvents.notifyCartAdvance`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/AchievementEvents.java), which calls `PlayerRunState.recordCartMovement(signedDelta)`:

- `cartsSinceDeath += |signedDelta|` (absolute total)
- if `signedDelta < 0`: `cartsBackwardSinceDeath += |signedDelta|`

The forward subtotal is derived as `cartsSinceDeath − cartsBackwardSinceDeath`. Two custom triggers fire per advance: `dungeontrain:carts_in_run` (matches absolute total ≥ threshold) and `dungeontrain:carts_both_directions` (matches when both forward and backward subtotals ≥ threshold).

## Implementation entry points

- [`advancement/CartsInRunTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/CartsInRunTrigger.java) — single-threshold tier trigger (Explorer / Long-Haul / Nearing Infinity).
- [`advancement/CartsBothDirectionsTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/CartsBothDirectionsTrigger.java) — dual-direction trigger (The Long Way Back).
- [`advancement/ModAdvancementTriggers.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/ModAdvancementTriggers.java) — registry for all trigger types: `unique_chests_opened`, `carts_in_run`, `carts_both_directions`, `story_set_completed`, `editor_action`, `train_time`, `random_books_read`, `starting_books_read`, `multiplayer_join`, `encountered_players`.
- [`advancement/MultiplayerJoinTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/MultiplayerJoinTrigger.java) — marker trigger for **Come Along With Me**; fired from `AchievementEvents.onPlayerLoggedIn` for every online player when the session is multiplayer.
- [`advancement/GlobalAchievementStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalAchievementStore.java) — cross-world per-UUID sidecar reader/writer.
- [`advancement/GlobalPlayerStats.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalPlayerStats.java) — cross-world cumulative train-time store.
- [`player/PlayerRunState.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) — per-life counters (chest streak + carts forward/backward).
- [`event/AchievementEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/AchievementEvents.java) — wires gameplay signals to triggers and reset-on-respawn; the folder-loop that fires the per-dimension book sets + the grand-slam `allStartingBooksSeen` live here.
- [`narrative/StartingBookContext.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/StartingBookContext.java) — `achievementSetId()` is the single declaration of which starting-book folders are achievement sets (the folder-driven engine).
- Advancement JSONs: `src/main/resources/data/dungeontrain/advancement/dungeon_train/` and `…/editor/`.

## Related

- [Death screen recap](Feature-Death-Screen-Buttons) — its combat strip shows the per-run encounter / kill / befriend / damage stats; **So Many Potential Friends!** counts the same encounters all-time.
- [Narrative lectern](Feature-Narrative-Lectern) — drives `Collecting Stories` and `A Library In Motion`.
- [Random books](Feature-Random-Books) — drives `Taking Notes`.
- [Starting books](Feature-Starting-Books) — drives `Inter-Reality Passenger`, `Nether Return Again`, and `End of the Line`.
- [Carriage editor](Feature-Carriage-Editor) — most Editor-tab achievements trigger here.
