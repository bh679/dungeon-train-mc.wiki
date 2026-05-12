# Editor help panel

**Since:** [v0.146.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.146.0) — [PR #187](https://github.com/bh679/dungeon-train-mc/pull/187)

A worldspace help panel that floats beside the first [template navigation menu](Feature-Template-Navigation-Menu) every time the editor is active. Onboards new players to the three editor keybinds and links to this wiki — no chat command or menu drill-down required.

## What the player sees

While inside any editor category (Carriages, Contents, Tracks, Parts), a small billboarded panel appears one row away from the first nav menu. The panel reads:

```
Dungeon Train Editor
Welcome to the Dungeon Train Editor.
Here you can add your own designs to
the train, and send them to the developer.
X - Editor Menu
C - Container Menu
Z - Block Variant Menu
[ Read the Wiki to learn more ]
```

The bottom row is a clickable button that opens this wiki's [Editor](Editor) page through Minecraft's standard `ConfirmLinkScreen` (same UX as the [Discord title-screen button](Feature-Main-Menu-Buttons)).

## Anchor + billboard

The panel has its **own** cylindrical-billboard anchor (offset 5 blocks perpendicular to the row direction from the first nav menu) so it stays at a stable world position and rotates independently to face the camera as the player walks around it. The two panels read as siblings facing the player, not as one rigidly-attached compound panel.

Direction by row axis:

| Active category | Row axis | Help offset |
|---|---|---|
| Carriages / Contents / Parts | `+X` row | `+Z` of nav menu |
| Tracks | `+Z` row | `-X` of nav menu |

## Click → ConfirmLinkScreen

Hovering the wiki button highlights it (warm yellow tint). Clicking opens the vanilla `ConfirmLinkScreen` pointing at `https://github.com/bh679/dungeon-train-mc/wiki/Editor` — same `Util.getPlatform().openUri(URI)` path the title screen's [Discord button](Feature-Main-Menu-Buttons) uses. Yes opens the system browser; No / Cancel closes the screen.

The input handler defers when the [keyboard X menu](Feature-Command-Menu) is open or the [part-position menu](Feature-Carriage-Editor#part-position-menu) is active, so the help panel never grabs clicks meant for those menus.

## Implementation

All client-side, no new packets. Three files under `client/menu/plot/`:

- `EditorHelpPanelRenderer` — subscribes to `RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS`, finds the first nav menu in `EditorTypeMenuRenderer.menus()`, anchors the panel at a fixed world offset and draws 8 rows (header / 3-line welcome / 3 keybind hints / wiki button) using the same render type composite as the per-plot panel.
- `EditorHelpPanelRaycast` — ray-plane hit test for the wiki button row only.
- `EditorHelpPanelInputHandler` — press-arm in `InteractionKeyMappingTriggered`, release dispatch in `MouseButton.Pre`; routes the click through `ConfirmLinkScreen`.

Lang keys in `assets/dungeontrain/lang/en_us.json` start with `gui.dungeontrain.editor_help.*` so all panel text is translatable.

## See also

- [Editor](Editor) — the page the wiki button links to.
- [Feature-Template-Navigation-Menu](Feature-Template-Navigation-Menu) — the nav menu the help panel anchors next to.
- [Feature-Main-Menu-Buttons](Feature-Main-Menu-Buttons) — the title-screen Discord button using the same `ConfirmLinkScreen` URL pattern.
