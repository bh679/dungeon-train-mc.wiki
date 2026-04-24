# Feature: In-World Command Menu

**Since:** v0.39.0

A toggleable worldspace menu that mirrors a curated slice of the `/dungeontrain` command tree. No need to type — walk up to a carriage plot, press **`X`**, and point-and-click through Save, Reset, New, Remove, DevMode, category switching, and train spawn/speed controls.

![Command menu in world](https://github.com/bh679/dungeon-train-mc/wiki/images/command-menu.png) <!-- TODO: capture once released -->

---

## Default hotkey

| Key | Action |
|---|---|
| **`X`** | Toggle the menu open / closed |
| **ESC** (while menu open) | Closes the menu (via Minecraft's screen layer) |

The keybinding uses `KeyConflictContext.IN_GAME`, so pressing `X` in chat or an inventory will not toggle. Rebind under *Options → Controls → Dungeon Train → Toggle Command Menu*.

---

## How it's rendered

The menu is a **flat, camera-billboarded quad drawn in world space**, not a 2D HUD. When you open it:

- Anchor is placed 2.5 blocks in front of your eye at the moment of opening, facing back toward you.
- The world continues to tick — train keeps moving, mobs keep walking, chat stays readable.
- Walk around the panel and it stays world-fixed (billboard rotation only; the anchor does not follow you).
- Auto-closes if you wander more than 20 blocks from the anchor.

Rendering uses a custom `RenderType` with `POSITION_COLOR` vertices, `TRANSLUCENT_TRANSPARENCY`, and no depth write. Text uses `Font.DisplayMode.SEE_THROUGH` so labels stay readable even against thin translucent blocks.

---

## Main menu

Shown when you open the menu **outside** any editor plot.

| Entry | Action |
|---|---|
| **Editor** | Runs `/dt editor` — drops you into the Carriages category editor, loading all carriage variant plots. |
| **Train ▸** | Opens the Train submenu (see below). |
| **Debug Scan** | Runs `/dt debug scan`. |

### Train submenu

| Entry | Action |
|---|---|
| **Spawn** | `/dt spawn` (uses the configured carriage count). |
| **Speed ▸** | Preset buttons: Stop (0), Slow (2), Medium (5), Fast (10), Max (20) — each runs `/dt speed <value>`. |
| **< Back** | Pops to the main menu. |

---

## Editor menu

Opens **automatically** when you press `X` while standing inside any editor plot. Detection comes from the server's `EditorStatusPacket` (the same signal that drives the "Editor: …" status HUD bar).

| Entry | Action |
|---|---|
| **DevMode [ON/OFF]** | Toggle switch with live state. Green fill when on, grey when off. Clicking runs `/dt editor devmode on` or `/dt editor devmode off` — the menu stays open so you see the state flip after the server ack. |
| **Enter ▸** | Category picker: Tracks, Carriages, Contents (see [Contents category](#contents-as-a-category) below). |
| **Save ‖ All** | 80 / 20 split. Left runs `/dt save` (current plot). Right runs `/dt save all` (every plot in the current category). |
| **Reset** | Runs `/dt reset` — re-stamps the current plot from the saved template (discards unsaved edits). |
| **New ‖ Remove** | 50 / 50 split. Only visible in the carriages and contents categories (the concept doesn't apply to tracks / pillars / tunnels / architecture). |
| **< Back** | Returns to the main menu (MainMenu stays beneath EditorMenu in the navigation stack, so Back always has somewhere to go). |

### New — duplicate the current model

1. Click **New**. The menu enters typing mode — letters, digits, and underscore are accepted (matches `CarriageVariant.NAME_PATTERN = [a-z0-9_]{1,32}`). ESC cancels, Enter submits.
2. On submit the menu runs:
   - `/dt editor new <typed_name> <current_model_id>` in the carriages category, or
   - `/dt editor contents new <typed_name> <current_model_id>` in the contents category.
3. The current model's contents are duplicated into a fresh plot registered under the typed id, and the menu closes. You can then teleport into the new plot to edit it.

### Remove — delete the current model

1. Click **Remove**. The menu drills into a confirmation screen: *"Remove '<id>'?"*.
2. Click **Yes, confirm** to run `/dt editor reset <id>` (carriages) or `/dt editor contents reset <id>` (contents) — the config-dir template file is deleted and the custom variant is unregistered.
3. Click **Cancel** (or `< Back`) to pop back to the editor menu without changes.

---

## Contents as a category

Before v0.39.0, `/dt editor contents enter <id>` could only teleport you to one contents plot at a time. The **Contents category** now behaves like Carriages / Tracks:

- `/dt editor contents` stamps every registered `CarriageContents` plot in world (at z = 80) and teleports you to the first.
- `/dt save`, `/dt save all`, and `/dt reset` dispatch on `ContentsModel` — standing in a contents plot and running `/dt save all` iterates every content variant and writes each one to the config dir.
- `EditorCategory.locate()` recognises contents plots, so the editor status HUD ("Editor: Contents / default") and the menu's editor screen both activate inside them.

---

## Mining protection

While the menu is open:

- All interaction keymaps (attack / use / pick-block) fire `InputEvent.InteractionKeyMappingTriggered`, which is cancelled at the top before the world interaction runs.
- `PlayerInteractEvent.LeftClickBlock`, `RightClickBlock`, and `RightClickItem` are also cancelled at `EventPriority.HIGHEST` as a belt-and-braces guard.
- Each render frame overwrites `Minecraft.hitResult` with a `BlockHitResult.miss(...)` so continuous mining (which reads `hitResult` each tick) finds no target.
- Each tick calls `mc.gameMode.stopDestroyBlock()` to cancel any accumulated destroy progress.

Blocks behind the panel are not targetable, not highlightable, and not mineable for the duration the menu is open.

---

## Known limitations

- **Keyboard layout**: typing mode maps GLFW key codes directly to `[a-z0-9_]`. A Dvorak or AZERTY user typing the physical `A` key will always see `a`, regardless of their layout. Variant / contents names are ASCII-only so this is acceptable but can feel unusual.
- **Valkyrien Skies ships**: the menu anchors at absolute world coordinates, so if you open it while standing on a moving VS ship the anchor stays behind as the ship moves. Intended — reopen the menu when you need the anchor repositioned.
- **Screen interruption**: if you press `E` (inventory) or `T` (chat) while the menu is open, the screen that opens takes priority and the menu auto-closes (the `mc.screen != null` guard runs every tick).
- **Non-op players on dedicated servers**: the `/dt` command tree is gated on `hasPermission(2)` and isn't sent to the client's command tree. The menu's connection / player null-checks mean pressing `X` silently does nothing for non-op players.

---

## Related pages

- [Carriage Editor](Feature-Carriage-Editor) — the underlying editor commands.
- [Features](Features) — back to the feature index.
