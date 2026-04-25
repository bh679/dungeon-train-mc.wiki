# Feature: In-World Command Menu

**Since:** [v0.39.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.39.0) · latest: [v0.42.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.42.0)

**[v0.41.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.41.0)** — [PR #52](https://github.com/bh679/dungeon-train-mc/pull/52) — adds a [`Parts` editor branch](#parts-editor-branch-v0410) (synthetic status `Parts | <kind>:<name>` opens the same Save/All + New/Remove splits as carriages) and a transparent [`MenuTypingScreen`](#menutypingscreen-v0410) that suppresses vanilla keybindings while the user types a name into the menu.
**[v0.42.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.42.0)** — [PR #55](https://github.com/bh679/dungeon-train-mc/pull/55) — adds a [`Clear` button](#clear--wipe-interior-blocks-v0420) to the editor menu (carriages / contents / parts) that wipes every interior block of the current plot to air, gated behind a `ConfirmScreen`. Distinct from `Reset` (which deletes the on-disk template); Clear only mutates the world. The barrier cage survives, and contents-plot Clear preserves the carriage shell stamped as visual context.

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
| **Clear** (v0.42.0) | Drills into a confirmation, then runs `/dt editor clear` — wipes every interior block of the current plot to air without touching the on-disk template. Only visible in carriages / contents / parts. See [Clear — wipe interior blocks](#clear--wipe-interior-blocks-v0420). |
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

## Parts editor branch (v0.41.0)

When the player stands inside a [carriage part plot](Feature-Carriage-Editor#carriage-parts-overlay-composition-v0410), the editor status HUD synthesises `Editor: Carriages / Parts | <kind>:<name>` and the menu opens to the same editor screen as carriages — but the Save/Reset/New/Remove actions dispatch to the part subtree:

| Entry | Action |
|---|---|
| **Save ‖ All** | Left runs `/dt editor part save` (position-aware). Right runs `/dt editor part save all` (iterates every registered `(kind, name)` plot). |
| **New ‖ Remove** | Left enters typing mode for a fresh part name, then runs `/dt editor part enter <kind> <typed>` against the current plot's kind. The new part is registered immediately so the HUD synthesises status before the first save (the editor mode survives the New action). Right deletes the `.nbt`, the variants sidecar, and unregisters the name. |
| **Reset** | Re-stamps the current part plot from the saved template — same semantics as carriage Reset. |

The TypeArg used for the parts `New` button uses the 3-arg constructor with no command suffix, so the typed name lands as the second positional of `/dt editor part enter <kind> <typed>` rather than being appended after a default. This is what differentiates parts from carriages, where `New` runs `/dt editor new <typed> <source>` with the source as a default suffix.

## MenuTypingScreen (v0.41.0)

When the menu enters typing mode (after pressing `New` in either the carriages, contents, or parts editor branch), it now opens a transparent [`MenuTypingScreen`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/menu/MenuTypingScreen.java) — a `Screen` with no widgets and no rendering of its own.

Why: before v0.41.0, typing the letters `w`, `a`, `s`, or `d` while in typing mode also moved the player; pressing `e` opened the inventory; pressing a number key swapped the hotbar selection. The keybindings fired because no `Screen` was up to suspend them. Pressing letters intended for the input buffer triggered the underlying keybindings as side effects.

Vanilla suspends `KeyMapping.consumeClick()` whenever any `Screen` is open, so opening **any** transparent screen for the duration of typing mode pauses every keybinding without the menu having to enumerate them. `MenuTypingScreen.removed()` calls `cancelTyping` if the screen closes through any path other than Submit / Cancel (e.g. ESC, clicking out, `mc.setScreen(null)` from elsewhere) so typing state can never desync from the menu state.

`CommandMenuToggleHandler` exempts `MenuTypingScreen` from its auto-close-on-any-screen-opens guard, so opening it doesn't dismiss the worldspace panel — the panel stays visible behind the (transparent) screen for the duration of typing.

`CommandMenuInputHandler.onKey` early-returns when any `Screen` is up so keystrokes don't double-process: with the screen captured, vanilla's `keyPressed` / `charTyped` go to `MenuTypingScreen` only, and the Forge `InputEvent.Key` handler stops trying to drive the buffer in parallel.

## Clear — wipe interior blocks (v0.42.0)

A `Clear` button in the editor menu wipes every interior block of the plot the player is standing in to air, without touching the on-disk template. Useful when an author wants to start a model over from scratch — manually breaking every block of a 9×7×7 carriage is tedious, and `Reset` can't be used because it deletes the template file rather than just the world geometry.

The button drills into a `ConfirmScreen` titled `Clear all blocks in '<model>'?` (`Yes, confirm` / `Cancel`) — same gating as `Remove` so a misclick does nothing. On confirm the menu closes and the server runs `/dt editor clear`, which dispatches based on which plot the player is in:

| Plot | What's erased | What's preserved |
|---|---|---|
| Carriage | Whole footprint (`length × height × width`) | Bedrock cage |
| Contents | Interior volume only (`length-2 × height-2 × width-2`) | Bedrock cage + carriage shell context |
| Part | Part footprint per kind (FLOOR / WALLS / ROOF / DOORS) | Bedrock cage |

The contents-plot behaviour is the important one: contents plots stamp a carriage shell as visual context around the editable interior, so Clear has to be interior-only — the floor, walls, ceiling stay so the author keeps building inside the same shell. This is delegated to [`CarriageContentsTemplate.eraseAt`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContentsTemplate.java), which iterates `interiorOrigin` / `interiorSize`, not the full plot.

The button is omitted in tracks / pillars / tunnels / architecture — those categories have no per-model id from the menu's perspective. See the [editor wiki page](Feature-Carriage-Editor#clear-all-blocks-v0420) for the full reset-vs-clear comparison and the underlying command.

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
- **Screen interruption**: if you press `E` (inventory) or `T` (chat) while the menu is open, the screen that opens takes priority and the menu auto-closes (the `mc.screen != null` guard runs every tick). The v0.41.0 [`MenuTypingScreen`](#menutypingscreen-v0410) is exempt from this guard — it's our own screen and dismissing the menu when the user just hit `New` would cancel typing the moment it started.
- **Non-op players on dedicated servers**: the `/dt` command tree is gated on `hasPermission(2)` and isn't sent to the client's command tree. The menu's connection / player null-checks mean pressing `X` silently does nothing for non-op players.

---

## Related pages

- [Carriage Editor](Feature-Carriage-Editor) — the underlying editor commands.
- [Features](Features) — back to the feature index.
