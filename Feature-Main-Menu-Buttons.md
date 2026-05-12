# Main menu buttons — Discord + Train Editor

**Since:** [v0.144.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.144.0) — [PR #185](https://github.com/bh679/dungeon-train-mc/pull/185)

Adds two new buttons to the vanilla Minecraft title screen, reshuffling the existing layout to make room:

| Slot | Before (vanilla / NeoForge) | After |
|---|---|---|
| Mods row (full width) | `Mods` (NeoForge) | **Train Editor** \| **Discord** (50 / 50) |
| Bottom row | `Options` \| `Quit Game` (50 / 50) | `Mods` \| `Options` \| `Quit Game` (33 / 33 / 33) |

The `Singleplayer` / `Multiplayer` / `Realms` column and the language / accessibility icons stay where vanilla puts them. The [main menu Dungeon Train wordmark](Feature-Main-Menu-Logo) and the [Dev TitleScreen New-World shortcut](Development#dev-titlescreen-shortcut) (Shift swap) both continue to work unchanged.

## What the player sees

A new "Discord" button on the title screen — click it, confirm the vanilla "Open Link in Browser?" prompt, and the system browser opens to the project Discord invite. A new "Train Editor" button next to it — click it and the game loads a fresh creative-mode world on the Dungeon Train default preset and automatically drops the player into the editor.

## Discord button

Clicking opens vanilla [`ConfirmLinkScreen`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/TitleScreenLayoutHandler.java) with the URL `https://discord.gg/jdKAwb6rbW`. Yes → `Util.getPlatform().openUri(URI)` opens the system browser, then returns the player to the title screen. No / Cancel → returns to title without launching anything. Standard Mojang-blessed pattern, same UX as the vanilla "Realms website" link.

The URL is a constant in [`TitleScreenLayoutHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/TitleScreenLayoutHandler.java#L29). If the invite ever rotates, change the constant and ship a patch — no config knob.

## Train Editor button

A one-click "fresh creative world, dropped into the editor" shortcut for content authoring. Combines two things the project already had:

1. **Fresh creative world** — same code path as the [Dev TitleScreen New-World shortcut](Development#dev-titlescreen-shortcut). Calls `Minecraft.createWorldOpenFlows().createFreshLevel(...)` with `GameType.CREATIVE`, `Difficulty.NORMAL`, `allowCommands=true`, a random seed, and the `dungeontrain:dungeon_train` preset.
2. **Auto-enter editor** — once the player has fully spawned in (server started + `mc.player`/`mc.level`/`mc.getConnection`/`mc.gameMode` all non-null + a 40-tick settle delay), the handler runs `/dungeontrain editor` via the same dispatch path the X-menu's Editor entry uses. Two chat lines confirm the dispatch (`§7[Train Editor] auto-running /dungeontrain editor` + `§e[Train Editor] please wait a few seconds…`).

[`EditorDevMode.queueOnForNextStart()`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) is armed before the world starts, so the post-load `ServerStartedEvent` re-asserts `EditorDevMode.set(CarriageTemplateStore.sourceTreeAvailable())`. In a dev checkout (`./gradlew runClient`) the source tree is writable → dev mode lands ON; in a packaged jar install with no writable source tree the override is a no-op → dev mode stays OFF, so the status display and dev-only overlay codepaths remain honest for end users who happen to click the button.

## How it works

[`TitleScreenLayoutHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/TitleScreenLayoutHandler.java) hooks `ScreenEvent.Init.Post` on `TitleScreen` and:

1. Finds the three vanilla / NeoForge buttons by their translation keys (`fml.menu.mods`, `menu.options`, `menu.quit`).
2. Captures the Mods button's bounds — that's where Discord + Train Editor will live.
3. Resizes Mods / Options / Quit Game to thirds across the row Options + Quit Game used to share.
4. Builds two new buttons sized to halves of the captured Mods slot and adds them via `event.addListener`.

If any of the three vanilla buttons can't be located (third-party mod has already rewritten the menu), the handler logs a warning and skips both the layout reshuffle and the new buttons — leaves the menu untouched rather than half-modifying it.

[`EditorAutoOpenHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/EditorAutoOpenHandler.java) is a one-shot client tick handler armed by the Train Editor button. On every `ClientTickEvent.Post` while armed, it waits for `mc.player`, `mc.level`, `mc.getConnection`, and `mc.gameMode` to all be non-null, then counts down 40 ticks before dispatching `/dungeontrain editor` via `mc.player.connection.sendCommand` (the same path the chat screen uses for typed commands, so any server-side feedback lands in chat too). The settle delay matters: dispatching during the configuration→play phase transition was firing too early on some loads.

## Files

| Path | Purpose |
|---|---|
| [`TitleScreenLayoutHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/TitleScreenLayoutHandler.java) | Layout reshuffle + button installation |
| [`EditorAutoOpenHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/EditorAutoOpenHandler.java) | One-shot post-load editor dispatcher |
| [`EditorDevMode.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) | `queueOnForNextStart()` + `ServerStartedEvent` re-derive (gated on `sourceTreeAvailable()`) |
| [`DevQuickWorldHandler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DevQuickWorldHandler.java) | `launchFreshWorld(Screen)` (visibility relaxed to package-private to share with the Train Editor button) |
| `assets/dungeontrain/lang/en_us.json` | `gui.dungeontrain.discord_button`, `gui.dungeontrain.editor_button` |

## Compatibility notes

- **No interaction with Sable / Valkyrien Skies.** TitleScreen-only; no block/collision/entity touch points. Dedicated server is unaffected (`@EventBusSubscriber(value = Dist.CLIENT)`).
- **Robust to other mods modifying the menu.** If any of the three vanilla buttons isn't found at `Init.Post` time, the handler logs a `WARN` and bails — neither the reshuffle nor the new buttons are installed. The player keeps the menu the other mod produced; they just don't get Train Editor / Discord.
- **The `[Train Editor]` chat lines are visible only after the world has loaded** — the auto-open dispatch posts them to the in-world chat overlay, not the title screen.

## Tuning

| Constant | File | Effect |
|---|---|---|
| `DISCORD_URL` | `TitleScreenLayoutHandler.java` | Discord invite URL. |
| `GAP` | `TitleScreenLayoutHandler.java` | Pixel gap between buttons in the row reshuffle (default 4). |
| `DISPATCH_DELAY_TICKS` | `EditorAutoOpenHandler.java` | Settle delay between "player ready" and command dispatch (default 40 ticks = 2s). Bump if commands fire before chunks finish loading. |
