[Home](Home) > [Features](Features) > Client Options Screen

# Client Options Screen

**Since:** v0.684.0 ([PR #1137](https://github.com/bh679/dungeon-train-mc/pull/1137))

The "Dungeon Train…" button on vanilla's Options screen — reachable from both the main-menu Options and the Esc/pause Options — opens a tabbed settings screen built on Minecraft's own `OptionsSubScreen`.

## Layout

Before this change the screen was a single hand-laid-out column starting partway down the window. Eleven-plus rows did not fit: at a small window size or a high GUI Scale, the bottom rows — and the Done button with them — ran off-screen with no way to reach them.

The screen is now three tabs, each holding its own scrolling list with Done pinned in the footer:

| Tab | Rows |
|---|---|
| **General** | Content, Political Filter *(Chinese-language clients only)*, Book Author Chat, Cinematic Hotkey, Help Translate… *(when a translation target resolves)* |
| **Train** | Train Engine Volume, Custom Train Content, Snapshot Max Resolution, Snapshot Chat Log, Catch-up Spawning *(hidden on a multiplayer client)* |
| **Editor** | All Displays / Worldspace / HUD display-scale sliders, plus where each of the four editor menus (X/V/C/Z) draws — see [worldspace vs. screenspace](Feature-Command-Menu) |

The selected tab persists across closing and reopening the screen. Settings pair two-to-a-row where their caption fits a 150px column; a caption too long for that (e.g. "Snapshot Max Resolution: 2160p") takes a full-width row instead of scrolling its own text. Because that measurement uses the translated caption, the same row can be narrow in English and full-width in a language with longer words.

### Catch-up Spawning

Chooses how fast an end of the train re-extends once it has fallen behind the carriages you need around you — **Off** (one group at a time), **Burst 2**, or **Fill all** (the default). It applies immediately to the train you are already riding; the spawner re-reads it at the moment it decides each spawn, so there is nothing to reload.

It is a **single global setting**, stored in `config/dungeontrain-common.toml` rather than per-save, so it can be changed with no world open and one value covers every world. It is therefore the one Train row present on the title screen as well as in a world; it is hidden only on a multiplayer client, where the value that applies is the server's own.

Until v0.778.0 it lived in the per-save server config, which meant the row appeared *only* while a singleplayer world was open — at the title screen it was silently absent. A per-world value set before v0.778.0 is not migrated and reverts to Fill all.

The Editor tab's display-scale sliders and the four menu-space rows used to live behind a separate "Editor Settings…" sub-screen; that screen is gone and its content is inlined directly onto the Editor tab, so the same settings are one click away instead of two. The scales are now `OptionInstance` sliders rather than `[-] / [+]` steppers, on the same step granularity as the in-world X-menu's own steppers so the two surfaces can't disagree.

## Known limitation

The **Internet Connection** row (master switch for [network consent](Compatibility)) is temporarily removed. It could be switched off but not back on in-game — this screen was the only place in Dungeon Train's source that opens the network-consent card, and the underlying card shows itself only once, at first launch. A player who has already answered has no in-game way to change that answer in either direction until the row returns. The lang keys are retained so restoring it is a code-only change.

## Files

- [`DungeonTrainClientOptionsScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DungeonTrainClientOptionsScreen.java) — the screen: tab bar, per-tab scrolling lists, width-aware row packing
- [`ClientOptionsTab.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/ClientOptionsTab.java) — the tab/row model, Minecraft-free and unit-tested
- [`DisplayScaleOption.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/display/DisplayScaleOption.java) — the three display-scale channels as `OptionInstance` sliders

→ [Editor floating panels](Feature-Editor-Floating-Panels) for the worldspace scale this screen also controls · [Command Menu](Feature-Command-Menu) for the X-menu's own Options submenu (a separate worldspace panel, unaffected by this change)
