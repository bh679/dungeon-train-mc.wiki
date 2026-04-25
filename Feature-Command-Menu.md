# Feature: In-World Command Menu

**Since:** [v0.39.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.39.0) · latest: [v0.43.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.43.0)

**[v0.41.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.41.0)** — [PR #52](https://github.com/bh679/dungeon-train-mc/pull/52) — adds a [`Parts` editor branch](#parts-editor-branch-v0410) (synthetic status `Parts | <kind>:<name>` opens the same Save/All + New/Remove splits as carriages) and a transparent [`MenuTypingScreen`](#menutypingscreen-v0410) that suppresses vanilla keybindings while the user types a name into the menu.
**[v0.42.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.42.0)** — [PR #55](https://github.com/bh679/dungeon-train-mc/pull/55) — adds a [`Clear` button](#clear--wipe-interior-blocks-v0420) to the editor menu (carriages / contents / parts) that wipes every interior block of the current plot to air, gated behind a `ConfirmScreen`. Distinct from `Reset` (which deletes the on-disk template); Clear only mutates the world. The barrier cage survives, and contents-plot Clear preserves the carriage shell stamped as visual context.
**[v0.43.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.43.0)** — [PR #56](https://github.com/bh679/dungeon-train-mc/pull/56) — `New` now drills into a [source picker](#new-source-picker-v0430) (Blank / Current / Standard) before naming, so authors can start an empty plot, copy what they're standing in, or copy the canonical baseline. After naming, the player is teleported into the new plot. Menu activation now [fires on mouse release, not press](#click-on-release-v0430) — a click that started off-target can be cancelled by sliding off before release.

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

### New — pick a seed, then name (v0.43.0)

1. Click **New**. The menu drills into the [source picker](#new-source-picker-v0430): **Blank** / **Current** / **Standard** / `< Back`. Entries are conditionally hidden when not applicable (e.g. *Current* hides when the player isn't standing in a model).
2. Click a source. The menu enters typing mode — letters, digits, and underscore are accepted (matches `CarriageVariant.NAME_PATTERN = [a-z0-9_]{1,32}`). ESC cancels, Enter submits.
3. On submit the server registers the new model, allocates a plot, stamps it according to the chosen seed, saves the template, and **teleports the player into the new plot** ready to edit. No need to manually `enter` after creation.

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
| **New ‖ Remove** | Left drills into the [v0.43.0 source picker](#new-source-picker-v0430) (Blank / Current / Standard) before naming, then runs `/dt editor part new <kind> <source> <typed>`. The new part is registered immediately and the player is teleported into its plot, ready to edit. Right deletes the `.nbt`, the variants sidecar, and unregisters the name. |
| **Reset** | Re-stamps the current part plot from the saved template — same semantics as carriage Reset. |

The picker drills into a `NewSourcePickerScreen` parameterised with the parts category and the current plot's kind, so the same UI handles all three categories with kind-aware availability gating.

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

## New source picker (v0.43.0)

Before v0.43.0 the **New** button jumped straight into typing mode and silently duplicated whichever model the player was standing in. Authors who wanted an empty plot, or a copy of the canonical baseline, had no UI to ask for it — they had to either edit the duplicate down to nothing or use the underlying command tree directly.

The button now drills into a [`NewSourcePickerScreen`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/menu/NewSourcePickerScreen.java) with three options:

| Option | Seed | Notes |
|---|---|---|
| **Blank** | Empty plot — no NBT stamped (parts get the existing stone-brick starter so the floor is visible) | Always available |
| **Current** | Copy of whatever model the player is currently standing in | Hidden when the player is not in a model. For parts, also hidden if the current plot's kind doesn't match (e.g. opening *New floor* while standing in a `walls` plot) |
| **Standard** | Copy of the canonical baseline — for carriages / contents the literal `standard` / `default`; for parts the part literally named `standard`, falling back to the first registered name for the kind | Hidden for kinds with no registered fallback (e.g. roof on a fresh install with no bundled NBT) |

After picking a source the menu enters typing mode for the new id. On submit the server runs one of:

```
/dt editor new <name> <source>
/dt editor contents new <name> <source>
/dt editor part new <kind> <source> <name>
```

where `<source>` is the literal token `blank` / `current` / `standard` (parts) or `blank` plus an existing variant id (carriages / contents — the picker passes the chosen variant for *Current* / *Standard*).

The player is then teleported into the new plot. For carriages / contents this is a fresh call to `CarriageEditor.enter` / `CarriageContentsEditor.enter` after the duplicate completes; for parts it's wrapped into the same `CarriagePartEditor.createFrom` call that does the registration and stamping.

## Click on release (v0.43.0)

Menu activation now fires on **mouse release**, not press. Before v0.43.0 the `InputEvent.InteractionKeyMappingTriggered` handler activated the hovered entry the moment a click was consumed — so a press that started off the menu (e.g. a quick jab at empty world) would activate whichever entry was under the crosshair on the next frame. There was no way to cancel a click once started.

The new flow:

1. **Press** while menu open → `onInteraction` cancels the vanilla swing/use animation and sets `pressArmed = true`. Nothing else happens.
2. **Release** while menu open → `onMouseButton(MouseButton.Pre)` activates the hovered entry only if `pressArmed` was true. The flag is cleared either way.

Releases without a prior in-menu press (menu opened mid-click, drag started outside the menu) are ignored. The handler also clears `pressArmed` when the menu closes, so a press-then-close-then-release sequence can't accidentally activate the next time the menu opens.

Practical effect: the user can mouse-down on an entry, slide off the menu while still holding the button, and release to cancel — the same affordance every desktop button has had since the 80s but missing from the in-world menu until now.

---

## Mining protection

While the menu is open:

- All interaction keymaps (attack / use / pick-block) fire `InputEvent.InteractionKeyMappingTriggered`, which is cancelled at the top before the world interaction runs. Since v0.43.0 this handler **only** cancels and arms the press flag — activation is deferred to mouse release (see [Click on release](#click-on-release-v0430)).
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
