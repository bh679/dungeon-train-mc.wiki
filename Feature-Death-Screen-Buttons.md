# Death screen — the narrative recap

**Since:** [v0.315.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.315.0) — [PR #427](https://github.com/bh679/dungeon-train-mc/pull/427) (paginated narrative rewrite)
**Current layout:** [v0.323.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.323.0)

When you die on a singleplayer Dungeon Train world, the vanilla `DeathScreen` is replaced
wholesale by **`NarrativeDeathScreen`** — a slow, single-button retrospective the train tells
*about you*. It walks through six kinds of page, one at a time, over a cinematic cross-fade,
and ends on a platform offering a fresh world or the title screen. In Dungeon Train, death
ends the run — there is no respawn-in-place, so even hardcore worlds get this screen.

> This page documents the **current** narrative screen. The pre-[#427](https://github.com/bh679/dungeon-train-mc/pull/427)
> layout — a static "two-panel run recap" with a `New World` / `Title Screen` button row
> (v0.177.0 – v0.288.0) — has been **superseded**; the run-stats it showed now live across the
> *fall*, *deeds* and *cargo* pages below.

> The **renderings on this page are schematic mock-ups**, not in-game screenshots — they are
> generated from the screen's actual layout code (palette, geometry, on-screen text) by
> [`tools/render-death-screens.py`](#regenerating-the-renderings), drawn over the flat-overlay
> background (the no-photo fallback). In game, a [ride photo](#backgrounds--transitions) usually
> sits behind the text.

## Page flow

![Death screen page flow](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/flow-overview.png)

A single centred **Continue** advances; a bare back-arrow returns. The number of *creator's
ledger* pages depends on how many feedback-survey questions you have left unanswered (often
one or two; none once you've answered them all). **reboard** and **leave the line** sit in the
top corner throughout.

| # | Page (`Kind`) | Kicker | What it shows |
|:-:|---|---|---|
| 1 | `FALL` | *the fall* / death cause | This-life headline: carriage, distance, time aboard |
| 2 | `DEEDS` | *the deeds* | This-life combat grid + a portrait of the passenger the run was about |
| 3 | `GEAR` | *the cargo* | Most-used weapon + worn armour, loot containers, books read |
| 4 | `LIVES` | *all your lives* | Cross-world lifetime totals |
| 5 | `SURVEY` | *the creator's ledger* | One unanswered [feedback-survey](Feature-Feedback-Survey) question per page |
| 6 | `PLATFORM` | *the platform* | Epitaph + **Board anew** / **Leave the line** |

---

## The pages

### 1 · the fall

![The fall page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/page-1-fall.png)

The opening headline. Since [v0.318.0](https://github.com/bh679/dungeon-train-mc/pull/444) the
title is the **second-person cause of death** ("You fell from a high place"), captured from the
damage source; if the server sent none it falls back to the static *the fall* kicker. A rolled
narrative question + line sit under the train, above three cells: **carriage** (carriages
traversed), **distance** (metres ridden), **time aboard** (run duration).

### 2 · the deeds

![The deeds page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/page-2-deeds.png)

Who you became out there — a 3×2 grid of this-life combat: **mobs felled**, **passengers met**
(distinct PlayerMobs encountered), **slain**, **befriended**, **damage dealt**, **damage taken**.
Since [v0.319.0](https://github.com/bh679/dungeon-train-mc/pull/454) an **animated full-body
portrait** of the passenger the run was *about* sits beside the grid — the one you **befriended**
(drawn left) or, failing that, **killed** (drawn right), with their name beneath. The grid
shrinks to make room; if neither applies it stays full-width.

### 3 · the cargo

![The cargo page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/page-3-cargo.png)

What you carried into the dark — a loadout strip of the run's **most-used weapon** + your four
worn **armour** pieces (hover any slot for its item tooltip; empty slots render as faint
placeholders). Below it, two cells: **loot containers** opened and **books read** this run.

### 4 · all your lives

![All your lives page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/page-4-lives.png)

The line remembers every ride. Six **cross-world lifetime** totals (from `GlobalPlayerStats`,
persisted by player UUID): **total aboard**, **carriages**, **distance**, **deaths**, **friends
made**, **books read**. An optional sub-line under the question carries a rolled flavour beat.

### 5 · the creator's ledger

![The creator's ledger page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/page-5-ledger.png)

One page **per unanswered [feedback-survey](Feature-Feedback-Survey) question** — a **0–N rating
row** plus an optional comment, or a free-text answer box for open-ended questions. The survey
system lives in the bundled [Discord Presence](Compatibility#discord-presence) mod; answers post
to the community Discord through its public API, and an answered question is never re-asked. If
you have no unanswered questions, this page set is empty and the flow skips straight to the
platform.

### 6 · the platform

![The platform page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/page-6-platform.png)

The end of the line. A closing question, narration and an **epitaph**, then the two actions —
**Board anew** (the prominent primary) launches a fresh world; **Leave the line** exits to the
title screen. There is no Continue button here; the train motif has filled the whole rail,
"a train that completes itself exactly as the narrative ends."

---

## Chrome & controls

- **Top bar** — the `dungeon train` brand on the left; **reboard** and **leave the line** chips
  on the right, present on every page. They mirror the platform's two actions, so you can bail
  to a fresh world or the title at any point.
- **Footer** — a centred **Continue** on every page except the platform, and a bare back-arrow
  (`←`) to its left (hidden on the first page).
- **Advancing** — only a **click on Continue** advances. Since
  [v0.323.0](https://github.com/bh679/dungeon-train-mc/pull/461) **Space and Enter no longer
  advance** the screen (they were dismissing it instantly on respawn); a click during a running
  fade skips that fade rather than acting on the controls beneath it.

### Backgrounds & transitions

- **Ride-photo backgrounds** — since [v0.317.0](https://github.com/bh679/dungeon-train-mc/pull/440)
  the game quietly takes third-person photos of your journey and uses them as page backdrops.
  Each page is assigned one photo up-front, **preferring unused shots** so pages don't repeat
  ([v0.319.0](https://github.com/bh679/dungeon-train-mc/pull/448)), chosen from thematic chains
  (scenic / combat / gear / social). With ride snapshots **off** or none captured, the screen
  falls back to the flat dark overlay shown in the renderings above.
- **Cinematic page turns** — since [v0.321.0](https://github.com/bh679/dungeon-train-mc/pull/452)
  moving between pages plays a slow fade: the UI fades out over the held photo (fully revealing
  it), the bare photo holds for a beat, then the next page's UI fades in while the photo dips to
  black and the next one rises from black beneath it over a long ~10 s reveal.
- **Train engine** — the engine sound is full on the first page (as if still aboard) and fades
  evenly to silence by the last, rising again if you step back. The screen **does not pause** the
  world (it keeps ticking behind the fade), and `Esc` does nothing.

---

## How it works

### The swap

[`DeathScreenLayoutHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java)
listens for `ScreenEvent.Opening`. When the screen being opened is a vanilla `DeathScreen` **and**
an integrated (singleplayer) server is present, it swaps in a fresh `NarrativeDeathScreen`. The
replacement isn't a `DeathScreen`, so the re-fired `Opening` event for it is a no-op — no
recursion. **LAN / dedicated-server** deaths are left on the vanilla screen: the singleplayer
guard (`getSingleplayerServer() == null`) bails, because the mod can't tear down and recreate a
world it doesn't own.

### Data flow

Everything the screen renders is gathered **server-side per life** and pushed to the dying client
in one packet:

- [`RunStatsEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java)
  accumulates counters on [`PlayerRunState`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java)
  (a per-player attachment that resets on respawn). On `LivingDeathEvent` (LOW priority, so other
  kill-credit handlers finish first) it builds a
  [`DeathStatsPacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DeathStatsPacket.java)
  carrying: the per-run figures, worn armour + resolved most-used weapon, the **cross-world
  lifetime totals** (from `GlobalPlayerStats`), the second-person **death cause**, the DEEDS
  **portrait subject**, and a [`DeathNarrative`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DeathNarrative.java).
- `DeathNarrative` is the server-rolled story (question / narration / sub-line / epitaph per
  page), drawn from the `death_lore` data pool by `DeathLoreStore`. The client lacks the death
  context and the pool, so it renders exactly what the server picked. The *creator's ledger*
  pages are **not** in here — they come from the Discord Presence survey system.
- [`DeathStatsCache`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathStatsCache.java)
  holds the packet client-side; the screen reads it live each frame, so a one-tick-late packet
  simply fills in. Any change to the packet layout must bump `DungeonTrainNet.PROTOCOL_VERSION`.

### World launch — Board anew / reboard

`DeathScreenLayoutHandler.launchWorld(...)` reads the live integrated server for the dying
world's settings and creates a fresh save:

1. Capture `LevelSettings` / `WorldOptions` / data-pack config from the running server.
2. Read `DungeonTrainWorldData` from the overworld and stash it in `PendingWorldChoices` (train
   Y, starts-with-train, carriage dims) along with the generation mode + group size; roll a fresh
   starting dimension into `PendingStartingDimension`. `WorldLifecycleEvents` commits these to the
   new world on first start.
3. If `keepInventory` is on, snapshot the player's inventory + XP (re-applied on the next world's
   first login by `KeepInventoryCarryEvents`) and mirror the gamerule onto the new world.
4. [Pre-drain Sable train sub-levels](#sable-sub-level-pre-drain-sable-issue-679) on the server
   thread, then tear down the integrated server with the vanilla "Save and Quit to Title"
   sequence (`mc.level.disconnect()` → `mc.disconnect(Screen)`) before `createFreshLevel(...)`.

**Leave the line** runs the same pre-drain + disconnect dance, then `mc.setScreen(new TitleScreen())`
— skipping vanilla's "Are you sure you want to give up?" confirm.

#### What's carried over

**Board anew** reuses the dying world's settings on a fresh random seed:

| Setting | Source | Carried? |
|---|---|---|
| World seed | `WorldOptions.randomSeed()` | New random seed |
| Game mode, difficulty, hardcore, allowCommands | `WorldData.getLevelSettings()` | Same |
| Data pack configuration | `WorldData.getDataConfiguration()` | Same |
| `generateStructures`, `generateBonusChest` | `WorldData.worldGenOptions()` | Same |
| Train Y, starts-with-train, carriage dims | `DungeonTrainWorldData` on the live overworld | Same (via `PendingWorldChoices`) |
| Generation mode, group size | `DungeonTrainConfig` (per-save TOML) | Same (via `PendingWorldChoices`) |
| Starting dimension | rolled fresh — 94 % Overworld / 5 % Nether / 1 % End | New roll (via `PendingStartingDimension`) |

#### Sable sub-level pre-drain (Sable issue #679)

Train carriages are Sable sub-levels. `launchWorld` / `goToTitleScreen` delete them and pump
`ServerSubLevelContainer.tick()` for up to ~1 s per level (10 s hard ceiling) **before** triggering
disconnect, so `MinecraftServer.stopServer`'s `while (chunkMap.hasWork())` loop doesn't spin
forever on the "freshly-created world → immediate disconnect" path. See the project's
["save-and-quit hang" notes](Compatibility#save-and-quit-hang) for upstream context.

## Discord mirror

When a server enables `deathReportToDiscord`, the same recap is posted to Discord as a
**"💀 &lt;player&gt; — Run Ended"** embed through the bundled
[Discord Presence](Compatibility#discord-presence) mod: the death cause as the description, the
run-stats + combat figures as embed fields, and the most-used weapon + worn armour composed into
the embed image.
[`RunStatsEvents.postRunSummary`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java)
builds the field list from the **same `DeathStatsPacket`** the screen renders, so the embed stays
in lockstep with the on-screen pages. It is **off by default** and posts via the same relay /
webhook the Discord Presence integration uses. Damage values reuse the rounded-HP / `k`·`M`
abbreviation via the shared, unit-tested
[`DeathReportFormat`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/discord/DeathReportFormat.java)
formatters. The death message in `#minor-updates` is in third person (the screen's is second
person — see [`SecondPersonDeathMessage`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/util/SecondPersonDeathMessage.java)).

## Hardcore & multiplayer

- **Singleplayer (incl. hardcore):** the narrative screen replaces the vanilla death screen.
  Death ends the run regardless of hardcore — Board anew / Leave the line are the only ways off.
- **LAN / multiplayer:** `getSingleplayerServer()` is `null`, so the swap is skipped and the
  **vanilla death screen** is shown — we can't recreate someone else's world.

---

## Where the advancements section will fit (proposed)

> **Status: proposed — not yet built.** This section scopes the planned "advancements on the
> death screen" feature so the layout is agreed before any code (Gate 1). The mock-up below is
> illustrative.

![Proposed accolades page](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/death-screen/proposed-accolades.png)

The goal: a section showing **advancements earned this life**, plus a button to **view all
advancements**. The paginated structure makes this a clean fit as a **new page** — *"the
accolades"* — slotted **after *all your lives* and before *the creator's ledger*** (so the
personal recap finishes, then the survey/platform outro follows). It would carry:

- A **tier-framed list** of the advancements earned **this run** (⬛ task / 🟡 goal / 🟣
  challenge — the same framing as the [advancement screen](Feature-Advancements)), with an
  empty-state line for a run that earned none.
- A **"View all advancements"** button that opens the vanilla advancements screen
  (`AdvancementsScreen`) — the mod already has read accessors on it
  (`AdvancementsScreenAccessor`), so it can open straight to the Dungeon Train tab.

**Plumbing note (for Gate 1):** per-life advancement data does **not** reach the client today —
the existing `AdvancementsHintPacket` is only a keybind-hint nudge, and `DeathStatsPacket`
carries no advancement list. The feature needs **new server→client data**: track which
advancements were awarded since the run started (a list on `PlayerRunState`, populated from the
advancement-earn hook in `AchievementEvents`) and add it to `DeathStatsPacket` (bumping the
protocol version) or a sibling packet — mirroring how the run stats already flow.

**Open questions for the plan:**

- New dedicated page vs. a section appended to an existing page (*the deeds* / *all your lives*)?
- Does "this life" mean the current run only, or "since you last saw the death screen"?
- Should the *all your lives* page host the "View all" button instead, since it's the
  cross-world page?
- How to show a run with **many** earned advancements (scroll, "+N more", or cap with a count)?

See [Advancements](Feature-Advancements) for the full tab + cross-world-persistence model.

---

## Files

| Path | Purpose |
|---|---|
| [`NarrativeDeathScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/NarrativeDeathScreen.java) | The paginated screen — page renderers, chrome, transitions, click handling. |
| [`DeathScreenLayoutHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java) | Swaps in the screen on `Opening`; world launch + Sable pre-drain. |
| [`DeathScreenMoveTextMixin.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/DeathScreenMoveTextMixin.java) | Vanilla-death-screen text tweak (the fallback / multiplayer path). |
| [`DeathStatsPacket.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DeathStatsPacket.java) / [`DeathNarrative.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DeathNarrative.java) | Carry the run + lifetime stats, narrative, death cause, portrait to the client. |
| [`DeathStatsCache.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathStatsCache.java) | Client-side cache the screen reads each frame. |
| [`RunStatsEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) / [`PlayerRunState.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) | Per-run stat tracking; builds the packet; the Discord mirror. |
| `client/snapshot/` (`DeathBackgroundAssigner`, `DeathBackgroundPainter`, `RideSnapshotGallery`) | Ride-photo capture, per-page assignment, and painting. |
| [`DeathPortraitRenderer.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathPortraitRenderer.java) | The DEEDS-page animated PlayerMob portrait. |
| `assets/dungeontrain/lang/en_us.json` | `gui.dungeontrain.death.*` keys (kickers, cell labels, button text). |
| `wiki/tools/render-death-screens.py` | Generates the schematic renderings on this page. |

## Regenerating the renderings

The mock-ups are generated from the layout code, so re-run the tool after a layout change:

```bash
cd wiki
python3 tools/render-death-screens.py     # writes images/death-screen/*.png
```

It mirrors `NarrativeDeathScreen`'s palette + geometry with [Pillow](https://python-pillow.org/)
(no game launch required). Edit the example stat values / narration at the top of each `page_*`
function. If the on-screen layout changes materially, update the matching draw helper so the
renderings stay faithful.
