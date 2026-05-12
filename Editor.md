# Editor

A practical guide to building train pieces in-world — every hotkey, every
menu option, and the workflow for each kind of part. This is the page to
read first; the [Feature pages](Features) cover the implementation
detail.

Everything in the editor is reachable two ways:

- **Command menu** — press `X` to pop up a billboarded panel with point-and-click buttons.
- **Slash commands** — every menu action has a `/dt …` equivalent that tab-completes from chat.

The editor is op-gated (permission level 2). In single-player creative,
you already have it.

**Since v0.107.0:** entering any editor (`/dt editor`, `/dt editor enter <variant>`, or any category-wide enter) auto-switches the player to creative, and exiting restores their prior game mode. Survival players don't need to manually `/gamemode creative` before editing — the editor handles it. Re-entering across editor categories (carriage → tunnel, etc.) keeps the original "previous mode" anchor, so the eventual `/dt editor exit` always returns you to the game mode you were in when you first entered.

## Quick start

```text
/dt editor               # teleport to the Carriages plot grid
X                        # open the in-world command menu
Z + right-click          # mark a block as a random-pool variant (inside any editor plot)
Z (tap)                  # open the world-space block-variant menu against the targeted block
/dt save                 # save whatever plot you're standing in
/dt editor exit          # return to where you came from
```

---

## Hotkeys

| Key | Context | Action |
|---|---|---|
| **`X`** *(creative only, since v0.107.0)* | Anywhere in-game | Toggle the [command menu](Feature-Command-Menu). Plain `X` opens only when the player is in creative; `Shift+X` is the universal override for any mode. Closing always works. Inside an editor plot the gate is moot — entering the editor auto-grants creative. Rebindable: *Esc → Options → Controls → Dungeon Train → Toggle Command Menu*. |
| **`Z`** *(tap, ≤ 8 ticks)* | Inside any editor plot, looking at a block | Open the [world-space block-variant menu](Feature-Block-Variant-Menu) at the targeted face. |
| **`Z`** *(hold) + right-click* | Inside any editor plot | Append the held block as a variant of the right-clicked position. Empty hand → adds the air sentinel. |
| **`C`** *(tap)* | Inside any editor plot, looking at a chest / barrel / dispenser / hopper / shulker / any block with an inventory BlockEntity | Open the [world-space container contents menu](Feature-Container-Contents-Menu) at the targeted face. Authors the weighted item pool that rolls into the container at spawn. |
| `ESC` | Menu / typing screen open | Close. |
| `Enter` / `Numpad Enter` | Typing screen open | Submit (Rename, New, exact-Weight). |
| `Backspace` | Typing screen open | Delete one character. |
| Letters / digits / `_` | Typing screen open | Type into the field (matches `^[a-z0-9_]{1,32}$`). |
| Mouse left-click | Menu | Activate the button under the cursor. Sliding off before release cancels. |
| Mouse right-click | Anywhere | Vanilla place / interact. Inside an editor plot, combined with held `Z` it adds a variant. |
| **Sneak / Shift** | Anywhere | **Vanilla behaviour only.** Since [v0.50.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.50.0) sneak is no longer a variant modifier — `Z` is. |

`Z` is rebindable under *Esc → Options → Controls → Dungeon Train → Place Block Variant (hold + right-click)*. Both keymaps use `KeyConflictContext.IN_GAME` so they don't fire while a vanilla screen (chat, inventory) is open.

---

## What you see while in an editor plot

Four overlays appear automatically — none of them have a toggle from the menu, they're just visual feedback:

| Overlay | Meaning |
|---|---|
| **Top-centre status HUD** — `Editor: <Category> / <Model>` | The plot you're standing in. Yellow `[DEV]` badge when [DevMode](#devmode) is on. The version HUD in the top-left steps aside while this is active. |
| **Bedrock cage** | Outlines the plot footprint. 1 block outside the editable region; not captured on save; unbreakable in survival. |
| **END_ROD particle outline** | Marks every position with a [block-variant random pool](#block-variant-random-pools-the-z-key). ~3 Hz, visible up to 24 blocks away. Toggle per-player with `/dt editor variant overlay off`. |
| **Lock-id digit** *(on locked cells)* | A small backdrop + warm-yellow digit on each of the 6 faces, showing which [lock group](#lock-groups) the cell belongs to. Disappears when the cell unlocks or you exit the plot. |
| **[Editor help panel](Feature-Editor-Help-Panel)** *(since v0.146.0)* | Worldspace onboarding panel beside the first nav menu. Lists the X/C/Z keybinds and links to this wiki via `ConfirmLinkScreen`. Independent cylindrical billboard — stays put and rotates to face you. |

> **Screenshot:** `images/editor/status-hud.png` — top-centre `Editor: Carriages / standard` bar with `[DEV]` badge, plus a bedrock cage corner visible in the world.

---

## The command menu (`X`)

A flat, camera-billboarded quad rendered in world space, anchored 2.5 blocks in front of your eye. The world keeps ticking while it's open. Wander 20 blocks from the anchor and it auto-closes.

Two layouts depending on where you are when you press `X`.

### Outside any editor plot

Shown when you're walking around the train, world spawn, or anywhere not in a plot.

> **Screenshot:** `images/editor/main-menu.png` — the panel showing **Editor**, **Train ▸**, **Debug ▸**.

| Entry | Action |
|---|---|
| **Editor** | Runs `/dt editor` — drops you into Carriages and stamps every variant plot. |
| **Train ▸** | Submenu: `Spawn` (`/dt spawn`), `Speed ▸` (Stop / Slow / Medium / Fast / Max presets), `< Back`. |
| **Debug ▸** (v0.90.0) | Submenu: `Wireframes ▸` (per-overlay toggles + `All On / All Off`), `Manual Spawn (J)` toggle, `Debug Scan`, `< Back`. See [Command Menu § Debug submenu](Feature-Command-Menu#debug-submenu). |

> **Screenshot:** `images/editor/train-menu.png` — Spawn / Speed ▸ / < Back.
>
> **Screenshot:** `images/editor/speed-menu.png` — Stop / Slow / Medium / Fast / Max.

### Inside an editor plot

Same `X` hotkey; the menu detects the plot via the server's `EditorStatusPacket` and switches to the editor layout.

> **Screenshot:** `images/editor/editor-menu-carriages.png` — full editor menu shown while standing in a carriage plot (DevMode toggle, Enter ▸, Save ‖ All, Reset ‖ Clear, New ‖ Remove, Rename, Part Variant Menu, Weight, Exit).

| Entry | What it does | Equivalent slash command |
|---|---|---|
| **DevMode `[ON/OFF]`** | Toggle. Green when on. When on, every save also writes through to the source tree (dev env only). | `/dt editor devmode on\|off` |
| **Enter ▸** | Drills into a [category picker](#categories) — Tracks / Carriages / Contents / Architecture. The row matching your current category is **highlighted** (soft amber) and drills into a Templates list — pick any template to teleport directly to its plot. The active template in that list is also highlighted. Other rows keep the one-click category switch. _(v0.109.0 — see [Feature-Command-Menu § v0.109.0](Feature-Command-Menu#enter-template-list-v01090).)_ | `/dt editor <category>` (cross-category) / `/dt editor enter <variant>` (per-template) |
| **Save ‖ All** *(80/20 split)* | Left: save the plot you're in. Right: save every plot in the current category, skipping empty ones. | `/dt save` / `/dt save all` |
| **Reset ‖ Clear** *(50/50, carriages/contents/parts only)* | Reset re-stamps from the saved template (discards unsaved edits). Clear wipes interior blocks to air and wipes the plot's block-variant entries (parts/contents persist immediately; carriage variants clear in-memory until `/dt save`). Keeps the on-disk NBT template + cage. Both prompt for confirmation. | `/dt reset` / `/dt editor clear` |
| **New ‖ Remove** *(50/50)* | New drills into a [source picker](#new-source-picker) (Blank / Current / Standard) then a typing field. Remove deletes the on-disk template, unregisters the model, wipes the plot, and teleports you to a default. | `/dt editor new <name> [source]` / `/dt editor reset <name>` |
| **Rename** | Drops into a typing field pre-filled with the current model id. On submit runs the category's true-rename `save <new>`. Hidden for protected built-ins (`standard`, `flatbed`, `default`). | `/dt editor save <new_name>` |
| **Part Variant Menu `[ON/OFF]`** *(carriages only)* | Toggle for the auto-opening world-space [part-position menu](#part-position-menu) when you look at a part region. | `/dt editor partmenu on\|off` |
| **Weight `[-] (N) [+]`** *(triple, 10/80/10)* | Side cells nudge by 1 and stay open. Middle cell drops into typing for an exact 0–100 value. Available in carriages, tracks, contents. | `/dt editor weight <id> <0-100>` |
| **Exit** | Unwinds the editor session, clears every plot, teleports you back. | `/dt editor exit` |

#### New source picker

> **Screenshot:** `images/editor/new-source-picker.png` — Blank / Current / Standard / < Back.

| Source | Effect |
|---|---|
| **Blank** | Empty plot. No NBT stamped. You start from a slab of air (plus the bedrock cage). |
| **Current** | Copies the geometry of the model you're currently standing in. Hidden when you're not in any model. |
| **Standard** | Copies the canonical built-in baseline — for carriages this is `standard`, for parts it's the bundled default for that kind. |

After picking a source the menu drops into typing mode. On submit (Enter), the new model is registered, its plot allocated, and you're auto-teleported in — no `enter` step required.

#### Confirm screens

> **Screenshot:** `images/editor/confirm-remove.png` — *Remove '<id>'?* with `Yes, confirm` / `Cancel`.
>
> **Screenshot:** `images/editor/confirm-clear.png` — *Clear all blocks in '<id>'?*.

#### Typing screen

> **Screenshot:** `images/editor/typing-rename.png` — typing field inline at the clicked button row, pre-filled with the current id.

A transparent overlay (`MenuTypingScreen`) suppresses vanilla movement / hotbar keys while you type so accidental WASD / number presses don't escape into the world.

---

## Categories

Top-level grouping. Each category iterates an ordered list of models.

| Category | Iterates | Plot location |
|---|---|---|
| **Carriages** | Built-in carriages (`standard`, `windowed`, `flatbed`) then customs (alphabetical). Each carriage row has a [parts grid](#carriage-parts-floor--walls--roof--doors) below it (kind on Z, name on X). | `+X` axis at `y=250`, 20 blocks apart. |
| **Contents** | Every registered carriage interior. The carriage shell is stamped as non-editable visual context. | `z=80` row at `y=250`. |
| **Tracks** | Open-air track tile, then `pillar_bottom → middle → top`, then pillar adjuncts (stairs), then `tunnel_section → tunnel_portal`. | Track-side rows at `y=250`. |
| **Architecture** | Placeholder — walls / floor / roof at world-scale, coming soon. `/dt editor architecture` returns a "coming soon" message. | n/a |

`/dt editor` (no args) defaults to **Carriages**. Switching categories or running `/dt editor exit` clears every plot in every category back to air, so stale models don't pile up.

> **Screenshot:** `images/editor/category-picker.png` — the Enter ▸ submenu showing Tracks / Carriages / Contents / Architecture.

---

## Building a carriage shell

The base monolithic NBT — the outer geometry and any solid blocks not handled by [parts](#carriage-parts-floor--walls--roof--doors).

> **Screenshot:** `images/editor/plot-carriages.png` — the row of carriage plots viewed from above, each in a bedrock cage.

1. **Enter the category.** `/dt editor` or `X` → Editor.
2. **Pick a starting point.** Walk into the carriage row; tap `X` → New ‖ Remove → **New** → pick *Blank*, *Current*, or *Standard* → type a name (regex `^[a-z0-9_]{1,32}$`) → Enter. You're auto-teleported into the new plot.
3. **Build.** Place / break blocks freely. The bedrock cage marks the saveable footprint.
4. **Save.** `X` → Save (or `/dt save`). Save All (`/dt save all`) writes every carriage in the category in one pass, skipping plots with fewer than 5 non-air blocks.
5. **Rename** *(custom only)*. `X` → Rename. Reserved built-ins (`standard`, `flatbed`) cannot be renamed — saving them under a new name forks instead (built-in reverts to fallback, edited geometry becomes a new custom).
6. **Remove** *(custom only)*. `X` → Remove → confirm. Deletes the `.nbt`, unregisters, wipes the plot.

Slash equivalents:

```text
/dt editor                                    # enter Carriages
/dt editor new <name> [blank|standard|<src>]  # create, optionally seeded
/dt editor enter <variant>                    # teleport to existing
/dt save                                      # save current plot
/dt save default                              # save + promote to source tree (DevMode req.)
/dt editor save <new_name>                    # rename (custom) / fork (built-in)
/dt editor reset <name>                       # remove custom + delete config NBT
```

---

## Carriage parts (FLOOR / WALLS / ROOF / DOORS)

Reusable templates that overlay on top of the monolithic carriage NBT at spawn time. A single carriage variant can render a different floor / walls / roof / doors per car along the train via a `<id>.parts.json` sidecar.

### The four kinds

| Kind | Footprint *(L = length, H = height, W = width — see `CarriageDims`)* | Stamps | Mirror |
|---|---|---|---|
| **FLOOR** | `(L−2) × 1 × (W−2)` | 1× at `(1, 0, 1)` | none |
| **ROOF** | `(L−2) × 1 × (W−2)` | 1× at `(1, H−1, 1)` | none |
| **WALLS** | `(L−2) × H × 1` | 2×: `(1, 0, 0)` and `(1, 0, W−1)` | second stamp `LEFT_RIGHT` (flips Z + facings) |
| **DOORS** | `1 × H × W` | 2×: `(0, 0, 0)` and `(L−1, 0, 0)` | second stamp `FRONT_BACK` (flips X + facings) |

The four kinds together cover the outer shell with no overlaps. Interior voxels stay free for [contents](#building-carriage-contents).

The reserved name **`none`** means "stamp nothing for this kind" — useful for an open-sided variant.

> **Screenshot:** `images/editor/parts-grid.png` — the FLOOR / WALLS / ROOF / DOORS rows of plots beneath a carriage, each with their bedrock cage.

### Workflow

1. Switch to **Carriages** category.
2. Walk into the row beneath a carriage variant — kind on Z, name on X. The status HUD reads `Editor: Carriages / Parts | <kind>:<name>`.
3. Edit, then `X` → Save (or `/dt editor part save`). The Save / All / New / Remove buttons all dispatch to the part subtree.
4. Wire the part into a variant via either:
   - **Part-position menu** — see below — billboarded panel with weight cells and side-mode chips.
   - **Slash commands** — `/dt editor part set|add|remove <variant> <kind> <name>`.
   - **Hand-edit** the `<id>.parts.json` sidecar.

### Part-position menu

When the **Part Variant Menu** toggle is on (default: yes), looking at a FLOOR / WALLS / ROOF / DOORS region while inside a carriage variant plot pops up a billboarded panel anchored flat against the inward face of that part region. Click an entry's name to **preview that variant in-place**.

> **Screenshot:** `images/editor/part-position-menu.png` — list of candidate names with `[-] Weight (N) [+]` cells and `(2) | (1) | (1|2)` side-mode chip; `Add | Remove | Clear | X` toolbar at the bottom.

| Cell | Action |
|---|---|
| Name (clickable) | Preview that variant by stamping it at the placement under your crosshair (just one side for walls/doors). |
| `[-] (N) [+]` | Nudge weight ±1; click middle for typed exact value. |
| `(2)` / `(1)` / `(1\|2)` *(walls + doors)* | Side-mode chip. `(2)` = both sides mirror this variant. `(1)` = only one side renders this. `(1\|2)` = picker decides per-spawn. |
| **Add** | Search the registered name pool and append. |
| **Remove** | Toggle remove-mode — red `X` chip per entry. |
| **Clear** | Drop the slot from the sidecar. |
| **X** | Close the menu. |

---

## Block-variant random pools (the `Z` key)

Mark individual positions inside any editor plot with a list of candidate `BlockState`s. At spawn time the picker rolls one entry deterministically per `(world seed, carriage index, local pos)` so position `(3, 1, 2)` on `standard` might be stone in carriage 5, oak in carriage 6, but is always the same on reload.

Works in **all four plot types** — carriage shells, carriage contents, parts, and track-side (track / pillars / tunnels).

### Two flows on one key

| Action | Detection | Use it for |
|---|---|---|
| **Hold Z + right-click** | `Z` held during a `right-click` on a block | Append the held block as a variant. Empty hand → air sentinel. |
| **Tap Z** *(≤ 8 ticks, no right-click during the press)* | Press + release within 400ms with no use-interaction in between | Open the world-space block-variant menu against the targeted face. |

A press that started as a tap turns into a hold the moment a right-click fires — both flows coexist on one keybinding without conflicting.

### The block-variant menu

> **Screenshot:** `images/editor/block-variant-menu.png` — billboarded panel against a block face, header `Block Variants @ x,y,z`, rows of `<icon> <name> <weight>`, toolbar `Copy | Add | Lock | Remove | Clear | X`.

| Toolbar cell | Action |
|---|---|
| **Copy** | Encode the cell's variant list + lock-id into a `dungeontrain:variant_clipboard` ItemStack (visually mimics a vanilla command block). Place it elsewhere to paste. |
| **Add** | Append the held block. Empty hand → air sentinel (rendered as `nothing`, serialised as `command_block`). Block-entity NBT (chest contents, sign text, banner patterns) is captured. **Duplicates rejected** with `Variant already in this cell`. |
| **Lock** | See [Lock groups](#lock-groups). Cycles `0 → next free id → 0`. |
| **Remove** | Toggle remove-mode — red `X` chip per entry. Drops the cell when count `< 2`. |
| **Clear** | Drop the entire cell from the sidecar (the world block stays). |
| **X** | Close. |

Click an entry's name cell to **preview that variant in-place** at the cell.

### Empty / air sentinel

Add with an empty hand (or any of the three command-block kinds) to produce a sentinel that means "render as air at spawn". A pool of `[oak_planks, oak_planks, command_block]` picks plank 2⁄3 of the time and air 1⁄3 — useful for windows, gaps, "sometimes nothing" effects without authoring a second template.

The action-bar confirmation switches to aqua and adds an `(empty-space)` label so the special meaning is visible.

### Lock groups

Lock-ids are template-local positive integers; `0` means unlocked. A group is a set of cells that share the same non-zero id — every cell in the group draws the **same random pick** at spawn so e.g. all four corners of a window can stay visually consistent.

1. Open the menu on the first cell, click **Lock** — cycles to the smallest free id (e.g. `1`).
2. Click **Copy** — a `variant_clipboard` ItemStack appears in your hotbar, carrying the cell's state list **and** the lock-id.
3. Place the clipboard at another position. The new cell joins the group; subsequent edits propagate to every group member.
4. The lock-id digit shows on all 6 faces of every locked cell while you're in the plot.

> **Screenshot:** `images/editor/lock-id-badges.png` — two cells in the same plot both showing a `1` digit on every visible face.

The header line of the menu shows the cell's lock-id when `>0`: `Block Variants @ 5,1,2 · lock 1`.

### Determinism

```text
posHash = (((x * 31) + y) * 31 + z)
seed    = worldSeed
        ^ (carriageIndex * 0x9E3779B97F4A7C15)
        ^ (posHash       * 0xBF58476D1CE4E5B9)
pick    = new Random(seed).nextInt(states.size())
```

For locked cells, `lockId * 0xBF58…` replaces the position term — every cell in the group hashes identically. Same world + same carriage index → same block, always.

### Inspection commands

```text
/dt editor variant list             # dump every flagged position + candidates for current plot
/dt editor variant clear            # remove the entry at the block you're looking at
/dt editor variant overlay on|off   # toggle the END_ROD particle outline
```

Breaking a flagged block (creative dig or survival mine) auto-clears its sidecar entry — no orphan particles.

---

## Authoring container contents (the `C` key)

Mark individual chest / barrel / dispenser / hopper / shulker / any-`Container`-BlockEntity positions with a **weighted item pool** that rolls into the container at spawn. Mirrors the Z-key block-variant flow but operates on items instead of blocks; the two menus store data in separate sidecars.

> **Screenshot:** `images/editor/container-contents-menu.png` — billboarded panel against a barrel face, header `Container Contents @ x,y,z`, rows of `<item-name> xN wN ×`, toolbar `Add | min N | max M/27 | Clear | X`.

### Toolbar

5 cells, fixed left-to-right.

| Cell | Action |
|---|---|
| **Add** | Append the held item to the pool. Count comes from the held stack size; weight defaults to 1. Empty hand → action-bar warning. |
| **min** | Click `+1`, shift-click `-1`. Minimum slots filled at spawn. Auto-clamped so `min ≤ max`. |
| **max** | Click cycles `all → 0 → 1 → 2 → … → 64 → all`, shift-click reverses. Display shows `N/<containerSize>` so you can see how many slots the targeted block actually has. Lowering max drags min down with it. |
| **Clear** | Drop the entire pool. Container in the world is untouched (only the spawn-time roll changes). |
| **X** | Close the menu. Re-tapping C does the same. |

### Per-row cells

Right-to-left: **[× remove] [w weight] [x count] [item name]**.

| Cell | Action |
|---|---|
| **xN (count)** | Click `+1`, shift `-1`. Clamped `[1, 64]`. **Count is a max** — actual stack size rolls uniformly in `[1, count]` per slot. |
| **wN (weight)** | Click `+1`, shift `-1`. Clamped `≥1`. Proportional weight when picking which entry fills a slot. |
| **×** | Remove the entry. |

### Sparse fills

Add a `minecraft:air` entry with high weight to make the pool produce empty slots with high probability. Or lower `max` to bound the number of filled slots from above.

### Roll algorithm at spawn

Three independent deterministic rolls per container, all keyed on `(worldSeed, carriageIndex, localPos, …)`:

1. `K = uniform(min, effectiveMax)` where `effectiveMax = min(fillMax, containerSize)` (`all` → containerSize).
2. Seeded Fisher–Yates over `[0, containerSize)` picks the `K` filled slot indices.
3. Per slot: weight-rolled entry pick + count rolled `[1, entry.count]`.

Same world seed + same carriage index → identical contents. Different carriages at the same local pos → different rolls.

### Limitations (v0.74.0)

- **Track / tunnel placements are not hooked.** Chest variants in `track:*` plots spawn empty.
- **No item metadata.** Pool entries are `(itemId, count, weight)` only — no enchantments, damage, or custom NBT.
- **Per-entry stack count has fixed lower bound 1.** The roll is `[1, count]`, not an authored range.

See [Feature-Container-Contents-Menu](Feature-Container-Contents-Menu) for protocol details, sidecar schema, and the dev-mode bundled-resource path.

---

## Building tracks, pillars, and tunnels

The same editor framework, just a different category.

> **Screenshot:** `images/editor/tracks-category.png` — the `Tracks` row showing the open-air track tile next to a pillar column and a tunnel section.

1. `X` → Enter ▸ → **Tracks** (or `/dt editor tracks`).
2. Walk into the plot for the kind you want — track tile, pillar bottom/middle/top, pillar adjunct (stairs), tunnel section, tunnel portal.
3. Edit + Save. New / Remove on track-side categories register a variant under the kind:
   ```text
   /dt editor tracks new <kind> <name>      # creates kind/name variant, copies the current plot
   /dt editor tracks reset <kind>           # removes the active variant for that kind (default fallback can't be removed)
   ```
4. Block-variant pools work the same way — hold-Z + right-click to flag a tile / pillar block, tap-Z to open the menu.

See [Feature-Track-Variants](Feature-Track-Variants), [Feature-Track-Generation](Feature-Track-Generation), and [Feature-Tunnel-Generation](Feature-Tunnel-Generation) for the runtime spawn rules and what each kind covers in-world.

---

## Building carriage contents

Interiors stamped inside a carriage shell at spawn — chests, fixtures, decor entities.

> **Screenshot:** `images/editor/contents-plot.png` — the carriage shell stamped as non-editable visual context with a partially-built interior inside (chests, signs, mob spawners, etc.).

1. `X` → Enter ▸ → **Contents** (or `/dt editor contents`). Stamps every contents plot at `z=80, y=250` and teleports you to the first.
2. The chosen carriage shell is stamped as non-editable context — only the interior voxels save.
3. Edit + Save. Same New / Rename / Remove flow as carriages. Decorative entities (armor stands, paintings, item frames) save and load in the editor plot; ship-side render is blocked by a VS limitation — see [Compatibility](Compatibility).
4. Block-variant pools work in contents plots — hold-Z + right-click against an interior block, tap-Z opens the menu.

The `default` built-in places one `stone_pressure_plate` at floor centre — a minimal fallback for worlds with no `weights.json`.

Flatbed carriages have no walls so any interior would float — they're skipped by the contents picker.

---

## Weighting

Bias the seeded random pick (used in `RANDOM` + `RANDOM_GROUPED` modes) per variant.

- **In-menu:** `[-] Weight (N) [+]` row when standing in a carriage / track / contents plot. Side cells nudge ±1, middle cell types an exact value.
- **Slash:** `/dt editor weight <variant> <0-100>` (carriages), `/dt editor tracks weight <kind> <name> <0-100>`, `/dt editor contents weight <id> <0-100>`.

Default weight is `1`, so worlds with no `weights.json` produce the pre-feature uniform distribution. `0` means "never pick this variant".

The status HUD grows a second centred line `weight = N` for plots with a weight pool, orange when zero. See [Feature-Carriage-Weighting](Feature-Carriage-Weighting).

---

## DevMode

```text
X → DevMode [OFF]   →  click  →  [ON]
# or
/dt editor devmode on
```

When on, every save / variant edit / weight change additionally writes through to the source tree (`src/main/resources/data/dungeontrain/...`) — so authored templates committed to the repo become every fresh install's defaults.

For a content or part save, the write-through covers four files in lockstep:

| Source-tree file | Holds |
|---|---|
| `contents/<id>.nbt` (or `parts/<kind>/<name>.nbt`) | The block geometry of the plot. |
| `contents/<id>.variants.json` (or `parts/<kind>/<name>.variants.json`) | Per-cell block-variant entries + per-entry `lootPrefab` links. |
| `contents/<id>.group.json` *(if it has a sub-variant group)* | The sub-variant member list and self-weight. |
| `containers/contents_<id>.contents.json` (or `containers/part_<kind>_<name>.contents.json`) | Per-position container pools and `links` to [loot prefabs](Feature-Container-Contents-Menu#linking-a-container-to-a-loot-prefab). |

The container-links file is the easiest one to forget about — a chest linked to a saved loot prefab won't ship that link unless this sidecar is committed alongside the `.nbt`.

- Yellow `[DEV]` badge in the status HUD.
- Only works in a `./gradlew runClient` dev environment (the packaged jar has no source tree to write to).
- Tunnels have no bundled tier so `save default` in a tunnel errors cleanly.
- **Resets to off on every world load.** Loading a different world (or returning to the main menu and back into the same world) clears DevMode — you have to opt in again with `/dt editor devmode on`. Stops accidental source-tree writes from a session you forgot you'd left in dev mode.

```text
/dt save default       # save + promote current plot
/dt save all default   # save + promote every plot in the current category
```

---

## Recipes

| Goal | Steps |
|---|---|
| **A carriage that sometimes has windows, sometimes doesn't** | Inside the carriage plot, place a glass block. Hold Z + right-click with an empty hand → adds the air sentinel. Spawn → 50/50 glass vs air per car. |
| **Two cells that always render the same block** | Tap Z on cell A → Lock → Copy. Place the clipboard ItemStack at cell B. Both cells now share state and pick. |
| **A new carriage type mostly like `windowed` but with a glass roof** | Stand in `windowed`. `X` → New → **Current** → name → Enter (auto-teleport). Replace the roof blocks. `X` → Save. |
| **Rebalance which carriages spawn most** | In each carriage plot, `X` → `[-] Weight (N) [+]`. Or `/dt editor weight standard 5` / `windowed 0`. |
| **Ship your edits with the mod** | `X` → DevMode `[ON]`. Edit. `/dt save default` (or `/dt save all default`). Commit the new files in `src/main/resources/data/dungeontrain/`. |
| **A carriage with random floors per car** | Build the floor variants as parts under `parts/floor/<name>` plots. In the carriage plot, edit `<id>.parts.json` (or use `/dt editor part add <variant> floor <name>`) to add candidates to the `floor` slot. |
| **Open-sided / no-walls carriage** | In `<id>.parts.json` (or `/dt editor part set <variant> walls none`) set `walls: ["none"]`. |

---

## See also

- [Feature-Carriage-Editor](Feature-Carriage-Editor) — the canonical reference for plots, parts, variants v1/v2 schema, and version history.
- [Feature-Block-Variant-Menu](Feature-Block-Variant-Menu) — implementation detail for the `Z`-tap menu, lock groups, and the clipboard item.
- [Feature-Container-Contents-Menu](Feature-Container-Contents-Menu) — implementation detail for the `C`-tap menu, fill-range rolls, and the per-plot pool sidecar.
- [Feature-Command-Menu](Feature-Command-Menu) — full reference for the `X` menu, including the version-specific behaviour of every row.
- [Feature-Carriage-Contents](Feature-Carriage-Contents) — runtime spawn rules and the `(seed, carriage index)` contents pick.
- [Feature-Carriage-Weighting](Feature-Carriage-Weighting) — weight schema, distribution math, and worked examples.
- [Feature-Track-Variants](Feature-Track-Variants) — how track-side variants are picked at runtime.
- [Feature-Track-Generation](Feature-Track-Generation) — pillar columns, adjuncts, runtime placement.
- [Feature-Tunnel-Generation](Feature-Tunnel-Generation) — tunnel section / portal templates and trigger conditions.
- [Compatibility](Compatibility) — Valkyrien Skies interactions, including the contents-entity render limitation.
