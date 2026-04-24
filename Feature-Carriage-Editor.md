# In-world carriage template editor

**Since:** [v0.13.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.13.0) — [PR #17](https://github.com/bh679/dungeon-train-mc/pull/17)
**[v0.25.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.25.0)** — [PR #33](https://github.com/bh679/dungeon-train-mc/pull/33) — three-tier loader (config → bundled jar resource → hardcoded), `/editor devmode` + `/editor promote` for shipping authored templates with the mod, four canonical carriage NBTs bundled by default
**[v0.26.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.26.0)** — [PR #34](https://github.com/bh679/dungeon-train-mc/pull/34) — custom named variants via `/editor new <name> [source]`, rename-on-save via `/editor save [new_name]` (`standard`/`flatbed` protected), dynamic plot allocation, `variantForIndex` rolling cycle spans built-ins + customs
**[v0.31.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.31.0)** — [PR #41](https://github.com/bh679/dungeon-train-mc/pull/41) — [variant blocks](#variant-blocks-v0310): mark a position in a plot with N candidate block states and every generated carriage rolls one of them in, seeded deterministically on *(world seed, carriage index, local pos)*. Shift-right-click authoring, particle outlines on flagged blocks, client-side icon HUD on hover.
**[v0.32.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.32.0)** — [PR #42](https://github.com/bh679/dungeon-train-mc/pull/42) — diagnostic logging for empty carriages (INFO per placement with variant + source + block count, WARN with reason tag per empty result) and the pillar-directory fix that stops `pillar_*.nbt` from being misregistered as custom carriages — see [Feature-Track-Generation § Editable pillar section templates](Feature-Track-Generation#editable-pillar-section-templates-v0300) for the directory move + migration.
**[v0.35.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.35.0)** — [PR #45](https://github.com/bh679/dungeon-train-mc/pull/45) — [empty-space placeholder](#empty-space-placeholder-v0350): a command block added as a variant acts as a sentinel meaning "render as air at spawn time," enabling windows/gaps and "sometimes nothing" effects without authoring a second variant.
**[v0.36.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.36.0)** — [PR #46](https://github.com/bh679/dungeon-train-mc/pull/46) — [editor categories + /dt alias + status HUD + unified /save /reset](#editor-categories--dt-alias--status-hud-v0360): group the carriage / pillar / tunnel / track editors into **Carriages** / **Tracks** / **Architecture** (coming soon), shorten every `/dungeontrain` command to `/dt`, show a top-centre `Editor: <Category> / <Model>` bar (with a yellow `[DEV]` badge while devmode is on), and add context-aware `/dt save [default]` / `/dt save all [default]` / `/dt reset [default]` that dispatch to whichever plot the player is standing in.
**[v0.40.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.40.0)** — [PR #54](https://github.com/bh679/dungeon-train-mc/pull/54) — bounds cage now rendered in **bedrock** instead of invisible barrier blocks. Authors can see the plot edges at a glance in any game mode; survival players still can't break out of it. Applies to every editor (carriage / carriage contents / track / pillar / tunnel).

Build your own carriage variants directly in Minecraft and save them as structure NBT files. Each variant gets its own editor plot in the overworld; the mod stamps your saved template whenever that variant spawns (initial spawn or rolling-window addition). The loader walks a three-tier fallback chain — the per-install config-dir override wins, then the NBT bundled inside the mod jar, then the hardcoded `legacyPlaceAt` geometry — so authored templates committed to the repo become every fresh install's defaults.

Beyond the four built-in [carriage types](Feature-Train#carriage-types), you can create unlimited custom variants with user-chosen names (`cargo`, `glass_car`, `freight_v2`, …). Customs live as plain `.nbt` files in `config/dungeontrain/templates/`; their presence on disk is what registers them. Only carriage-sized templates belong in this directory — pillar and tunnel templates live in their own `config/dungeontrain/pillars/` and `config/dungeontrain/tunnels/` directories so the scan can't misread their footprints as carriage variants (v0.32.0 fix, see [PR #42](https://github.com/bh679/dungeon-train-mc/pull/42)). Long trains cycle through every built-in followed by every custom in alphabetical order, so a train of length ≥ (4 + N customs) shows one of each.

## Usage

```
/dungeontrain editor enter [variant]           # teleport to plot (default STANDARD)
/dungeontrain editor save [new_name]           # capture plot footprint as NBT; with new_name, also rename (v0.26.0)
/dungeontrain editor exit                      # return to pre-enter position
/dungeontrain editor list                      # show variant kind + config/bundled status, dev-mode, source-tree writability
/dungeontrain editor reset <variant>           # delete the config copy; for customs also unregister the variant
/dungeontrain editor new <name> [source]       # create a new custom variant seeded from source (default: standard) (v0.26.0)
/dungeontrain editor devmode <on|off>          # session flag — when on, /editor save also writes to the source tree
/dungeontrain editor promote <variant>         # explicit copy: config-dir → src/main/resources (built-ins only)
/dungeontrain editor promote all               # explicit copy for every built-in with a saved config copy
/dungeontrain editor variant clear             # remove the variant entry at the block you're looking at (v0.31.0)
/dungeontrain editor variant list              # dump every variant entry for the current plot (v0.31.0)
/dungeontrain editor variant overlay <on|off>  # toggle the END_ROD particle outline on flagged blocks (v0.31.0)
```

- Requires permission level 2 (same as `spawn` / `speed`).
- `variant` tab-completes against every registered id — the four built-ins (`standard`, `windowed`, `solid_roof`, `flatbed`) plus any custom variants currently on disk, **plus** `tunnel_section` and `tunnel_portal` (tunnel variants share the same `enter` / `save` / `exit` / `list` / `reset` subcommands — see [Feature-Tunnel-Generation § NBT templates + in-world editor](Feature-Tunnel-Generation#nbt-templates--in-world-editor); `new` / `devmode` / `promote` are carriage-only).
- `name` for `new` / `save <new_name>` must match `^[a-z0-9_]{1,32}$` and cannot collide with a reserved built-in name.
- `enter` saves the player's previous dimension + position in RAM; `exit` restores it. Session is lost on server restart.

## Editor categories + /dt alias + status HUD (v0.36.0)

The editor commands are unified under a **category** abstraction so a player thinks about Carriages, Tracks, or Architecture rather than about "which NBT subdirectory do I need?" Every `/dungeontrain` subcommand is also reachable under the shorter `/dt` alias, and a top-centre HUD bar tracks which model the player is currently standing in.

### Categories

| Category | Models it iterates |
|---|---|
| **Carriages** | Every registered carriage variant (built-ins + customs), in registry order (`standard`, `windowed`, `solid_roof`, `flatbed`, then customs alphabetical). |
| **Tracks** | Open-air track tile first, then pillar_bottom → pillar_middle → pillar_top (ground-up), then tunnel_section → tunnel_portal. |
| **Architecture** | Empty placeholder — walls, floor, roof templates are planned. `/dt editor architecture` returns a "coming soon" message. |

`/dt editor` (no args) defaults to Carriages. `/dt editor <category>` stamps every plot in that category in one pass so the full list is visible at once, then teleports the player to the first model. Switching categories (and `/dt editor exit`) clears every plot in every category back to air so stale models don't pile up at `y=250`.

### /dt alias

Every command under `/dungeontrain` is also reachable under `/dt` via a Brigadier redirect on the root node. One registration, no duplicated subcommand wiring. Existing scripts and videos using `/dungeontrain` still work — nothing was removed.

```
/dt editor carriages                     # = /dungeontrain editor carriages
/dt save                                 # = /dungeontrain save
/dt spawn 10                             # = /dungeontrain spawn 10
```

### Status HUD

A centred bar at the top of the screen reads `Editor: <Category> / <Model>` whenever the player is inside any editor plot. When [`EditorDevMode`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) is enabled, a yellow **`[DEV]`** badge is drawn to the right of the bar so saves that will write through to the source tree are visually obvious.

The server detects which plot the player is in via `EditorCategory.locate(player, dims)` once per tick and sends an `EditorStatusPacket` only when the `(category, model, devmode)` triple changes — stationary play is zero network traffic. On editor exit or player disconnect the packet clears.

The existing [version/carriage-index overlay](Feature-Version-Overlay) in the top-left steps aside while the editor HUD is active so the top-of-screen area stays uncluttered.

### Unified `/save` and `/reset`

Two new top-level subcommands replace the per-editor `save` plumbing and add a gap that didn't exist before (pillar `save` was buried under `/dungeontrain editor pillar save` — now `/dt save` dispatches to it automatically):

```
/dt save                       # save whichever plot you're standing in
/dt save default               # save + promote to source tree (dev env only; tunnels error)
/dt save all                   # save every model in the current category; skip empty plots
/dt save all default           # save + promote every model in the category
/dt reset                      # re-stamp the current plot from disk (revert un-saved edits)
/dt reset default              # re-stamp from the bundled tier only (ignore config-dir override)
/dt editor devmode             # toggle devmode (on/off literals still work explicitly)
```

Notes:

- `/dt save` inspects the player's position via [`EditorCategory.locate`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorCategory.java) and dispatches to `CarriageEditor.save` / `PillarEditor.save` / `TunnelEditor.save` / `TrackEditor.save` based on which plot the player is standing in.
- `/dt save all` iterates every model in the current category and skips plots with fewer than 5 non-air blocks, so untouched plots never overwrite their templates with empty geometry. Reports `"Saved N, skipped M empty"`.
- `/dt save default` calls the store's `promote(...)` after saving. Only works in a `./gradlew runClient` dev environment (the packaged jar has no source tree to write to). Tunnels have no bundled tier so `save default` in a tunnel errors cleanly instead of silently no-op'ing.
- `/dt reset` reloads the template via the normal tier chain (config → bundled → fallback) and re-stamps — effectively "revert to last save." `/dt reset default` forces the bundled tier only, ignoring any config-dir override (for snapping back to the shipped default after experimenting). Both use the new `*Editor.stampPlot` helpers extracted from `enter`.
- The existing `/dungeontrain editor save [new_name]` rename-on-save path still works through `EditorCommand` — use it when you need the rename; use `/dt save` for the common case.

### Files (v0.36.0)

- [`EditorCategory.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorCategory.java) — `CARRIAGES` / `TRACKS` / `ARCHITECTURE` enum, `models()`, `locate()`, `clearAllPlots()`
- [`EditorModel.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorModel.java) — sealed interface with `CarriageModel | PillarModel | TunnelModel | TrackModel` records for exhaustive dispatch
- [`SaveCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/SaveCommand.java) — `/dt save [default]` + `/dt save all [default]`
- [`ResetCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/ResetCommand.java) — `/dt reset [default]`
- [`EditorStatusPacket.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/EditorStatusPacket.java) — S2C `(category, model, devmode)`
- [`EditorStatusHudOverlay.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/EditorStatusHudOverlay.java) — client-side top-centre bar + `[DEV]` badge
- `stampPlot(...)` / `clearPlot(...)` helpers added to [`CarriageEditor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageEditor.java), [`PillarEditor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/PillarEditor.java), [`TunnelEditor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/TunnelEditor.java), [`TrackEditor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/TrackEditor.java) — shared between the existing `enter` paths and the new category-wide stamps
- `getBundled(...)` added to `CarriageTemplateStore`, `PillarTemplateStore`, `TrackTemplateStore` for `/dt reset default`
- [`DungeonTrainNet.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DungeonTrainNet.java) — `PROTOCOL_VERSION` bumped to `"3"` (new `EditorStatusPacket`); clients on older jars cannot connect to a v0.36.0 server and vice versa.

## Editor plots

Plots sit along the overworld +X axis at y=250, spaced 20 blocks apart. Built-ins come first in enum declaration order; custom variants follow in alphabetical order:

| Variant | Plot origin |
|---|---|
| `standard` | `(0, 250, 0)` |
| `windowed` | `(20, 250, 0)` |
| `solid_roof` | `(40, 250, 0)` |
| `flatbed` | `(60, 250, 0)` |
| *first custom (alphabetically)* | `(80, 250, 0)` |
| *second custom* | `(100, 250, 0)` |
| *…* | *…* |

Plots are allocated dynamically from [`CarriageVariantRegistry.allVariants()`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageVariantRegistry.java) on every lookup — registering a new custom (via `/editor new`) or removing one (via `/editor reset`) immediately shifts positions for any customs that sorted after it.

On `enter` the mod clears the footprint at the plot origin, pre-populates it with the variant's current content (saved template if present, otherwise hardcoded geometry for built-ins, or nothing for customs with no file), wraps it in a bedrock cage (v0.40.0 — always visible; unbreakable in survival), and teleports the player into the middle. Anything you place or break inside the footprint becomes part of the saved template — the cage itself sits 1 block outside the footprint and is not captured.

## Custom named variants (v0.26.0)

`/dungeontrain editor new <name> [source]` creates a new custom variant populated with a copy of `source`'s geometry. If `source` is omitted, it defaults to `standard`.

```
/dungeontrain editor new cargo                  # new 'cargo' seeded from standard
/dungeontrain editor new freight cargo          # new 'freight' seeded from cargo
/dungeontrain editor new glass_car windowed     # new 'glass_car' seeded from windowed
```

The mod:
1. Validates the name (regex `^[a-z0-9_]{1,32}$`, not a reserved built-in, not already taken).
2. Registers the variant in `CarriageVariantRegistry` — allocating it the next plot along +X.
3. Stamps `source`'s geometry at the new plot (falling through the 3-tier loader so built-in sources work even with no saved NBT).
4. Captures the stamped geometry as a `StructureTemplate` and saves it to `config/dungeontrain/templates/<name>.nbt`.
5. Wraps the plot in a bedrock cage — no `enter` needed, you can fly straight in and start editing.

`variantForIndex` cycles through built-ins → customs alphabetically, so a train of length ≥ `(4 + N customs)` shows one of each. Trains already rolling when a new custom is registered continue unchanged for past carriages; future rolling-window additions pick up the new cycle.

### Rename-on-save

`/dungeontrain editor save [new_name]` — the plain `save` behaves as always (writes the current variant's `.nbt`); adding `new_name` also renames:

| Current variant | Behaviour |
|---|---|
| Custom (e.g. `cargo`) | Renames: old `.nbt` deleted, new `.nbt` written. Registry entry moves. |
| Built-in `windowed` or `solid_roof` | Built-in reverts to hardcoded fallback (config NBT deleted); edited geometry saved as a **new custom** `new_name`. |
| **Built-in `standard` or `flatbed`** | **Rejected.** Both are protected because `standard` is the default target of `/editor enter` / `/editor new [source]` and `flatbed` is the only variant with no walls — losing them breaks command defaults and the rolling variant mix. |

```
/dungeontrain editor enter cargo
... build ...
/dungeontrain editor save freight          # cargo → freight rename

/dungeontrain editor enter windowed
... build ...
/dungeontrain editor save glass_car        # windowed reverts to fallback, glass_car becomes a new custom

/dungeontrain editor enter standard
/dungeontrain editor save anything         # FAILS: 'standard' is a protected built-in
```

### Removing a custom

`/dungeontrain editor reset <custom_name>` deletes the `.nbt` file AND unregisters the variant. The plot goes away on the next lookup. There is no "reset a custom to fallback" — customs have no fallback tier.

## Variant blocks (v0.31.0)

Mark individual positions inside a plot with a list of candidate block states. Every generated carriage rolls one of those states deterministically at spawn time, so position `(3, 1, 2)` on `standard` might be stone in carriage 5, oak planks in carriage 6, and spruce planks in carriage 7 — but walking back shows the identical blocks, because the pick is seeded on *(world seed, carriage index, local pos)* and is re-computed, not stored.

Authoring lives **in-world**: no typing coordinates or block ids on the command line. Point at the block you want to vary, sneak-right-click with a different block in your main hand, and that block is appended to the variants list at that position. The first time you append, the list is seeded with `[base_block, added_block]` — the block currently placed in the plot becomes the default candidate — so you never lose what you already built.

### Authoring with shift-right-click

Inside any editor plot:

1. **Place** the base block you want at the position (normal creative placement).
2. **Switch hotbar** to a candidate block.
3. **Sneak + right-click** the base block.

The action bar shows `+ minecraft:<block> → N variants @ x,y,z`, an END_ROD particle cage starts outlining the flagged block (visible up to 24 blocks away, ~3 Hz), and the client HUD above the hotbar updates with a row of item icons showing every candidate. Shift-right-click again with a third block to append it. Duplicates are allowed and **double that state's weight** in the random pick — `[stone, stone, oak_planks]` picks stone 2⁄3 of the time.

No command is needed for the happy path — only `/editor save` to persist the entries beside the NBT template.

### Empty-space placeholder (v0.35.0)

A **command block** added as a variant is a sentinel meaning "leave this position air at spawn time." When the seeded pick lands on the sentinel, [`CarriageTemplate.applyVariantBlocks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageTemplate.java) writes `Blocks.AIR` in place of the command block — enabling random windows, gaps, and "sometimes nothing" effects without authoring a second template variant.

Authoring is the same shift-right-click flow as any other variant: hold a command block, aim at a base block inside the plot, sneak-right-click. The action bar confirmation switches to aqua and adds an `(empty-space)` label so the special meaning is visible:

```
+ minecraft:command_block (empty-space)  →  3 variants @ 3,1,2
```

All three command-block kinds count — `minecraft:command_block`, `minecraft:chain_command_block`, `minecraft:repeating_command_block` — so whichever is in your hotbar works. Mix with normal blocks freely; e.g. `[oak_planks, oak_planks, command_block]` picks a plank 2⁄3 of the time and air 1⁄3 of the time. Duplicates still double weight.

The sidecar JSON stores the state verbatim (e.g. `"minecraft:command_block[conditional=false,facing=north]"`); the translation to air happens only on apply, so existing tooling and the particle overlay stay unaware of the sentinel meaning.

**Determinism** — picks are still seeded on *(world seed, carriage index, local pos)*, so a position that rolls empty for a given carriage rolls empty on every reload. Adjacent carriages along the train can differ independently because the carriage index feeds the seed.

**Overlay** — the overlay renderer draws sentinels as command-block item icons in the HUD row, which reads as a visual cue that a slot is "possibly empty" during authoring. No special UI required.

**Re-entry note** — if the sentinel was picked at a live carriage, the position is air; the standard "target is air" guard rejects shift-right-click on air. Author variants from the empty editor plot, not on rolling carriages.

### Inspection + reset

| Command | Effect |
|---|---|
| `/dungeontrain editor variant list` | Chat dump of every flagged position and its candidate list for the current plot. |
| `/dungeontrain editor variant clear` | Remove the variant entry at the block the player is looking at (within 8-block reach, inside plot footprint). |
| `/dungeontrain editor variant overlay on\|off` | Toggle the particle cage for this player. Default: on whenever in an editor plot. |

To reset *all* entries for a variant, delete the sidecar JSON (below) and re-enter the plot — the cache is invalidated on `enter`.

### Icon HUD on hover

When the player's crosshair lands on a flagged block inside an editor plot, the client draws a centered row of `ItemStack` icons just above the hotbar, one per candidate state, with a translucent dark backdrop. Hover state is server-authoritative and flows over a small S2C packet on the `dungeontrain:main` channel — only transmitted when the crosshair transitions between blocks, so a stationary gaze is zero network traffic. A shift-right-click push-refreshes the HUD in the same tick as the mutation so the new candidate shows up immediately.

### Storage — sidecar JSON

Variant metadata lives in a sidecar JSON file next to the `.nbt` template: `config/dungeontrain/templates/<id>.variants.json`. It follows the same three-tier lookup as the NBT template (config-dir override → bundled resource → empty). Devmode writes to the source tree just like NBT saves. Missing sidecar = no variants — full backward compat.

Schema v1:

```json
{
  "schemaVersion": 1,
  "variants": {
    "3,1,2": ["minecraft:stone", "minecraft:oak_planks"],
    "4,1,2": ["minecraft:stone", "minecraft:oak_planks", "minecraft:spruce_planks[axis=y]"]
  }
}
```

- **Keys** are carriage-local `"x,y,z"` coords (same basis as `StructureTemplate` block infos).
- **Values** are serialized `BlockState` strings parsed via `BlockStateParser`, so block properties round-trip.
- Each entry requires ≥ 2 states. Out-of-bounds keys are dropped with a warn log on load.
- Entries surviving load that reference block entities are rejected — silent placement can't preserve their NBT, so v1 forbids them. **Exception:** command blocks are allowed as [empty-space sentinels](#empty-space-placeholder-v0350) — they never place as command blocks at spawn, so no BE NBT is ever lost (v0.35.0).

### How the random pick is seeded

Per-position, inside `CarriageVariantBlocks.pickIndex`:

```java
long posHash = (((long) localPos.getX() * 31L + localPos.getY()) * 31L + localPos.getZ());
long seed = worldSeed
    ^ ((long) carriageIndex * 0x9E3779B97F4A7C15L)  // carriage id in train — golden-ratio mix
    ^ (posHash * 0xBF58476D1CE4E5B9L);              // block position inside the carriage
int pick = new Random(seed).nextInt(states.size());
```

Same world, same carriage index, same local position → same block, always. Walk back 300 blocks and the carriage you saw before has the same blocks. Different carriages at different indices along the track pick independently so the visible variety grows with train length. The seed comes from `DungeonTrainWorldData` (fixed per-world at creation); the index is the train-relative carriage number from `TrainAssembler` / `TrainWindowManager`.

### Only applies to NBT-backed variants

Built-ins using the hardcoded `legacyPlaceAt` fallback (never edited → no config-dir NBT, no bundled NBT) log a warn and skip their sidecar — the procedural geometry has no stable local-position basis for authors to target. To use variants on a built-in, edit it once (move a block, `/editor save`) so a tier-1 NBT exists, then author variants against that.

## Storage — three-tier loader (v0.25.0)

Templates are resolved by walking three tiers in order; the first hit wins:

| Tier | Location | Applies to | Who writes here |
|---|---|---|---|
| 1 — per-install override | `config/dungeontrain/templates/<id>.nbt` | Built-ins + customs | `/dungeontrain editor save` (always), `/editor new` (seeds), `/editor reset` (deletes) |
| 2 — bundled mod default | `/data/dungeontrain/templates/<id>.nbt` (inside the jar) | Built-ins only | `/editor save` while `devmode on`, OR `/editor promote <variant\|all>` |
| 3 — hardcoded fallback | `CarriageTemplate.legacyPlaceAt` | Built-ins only | The mod itself, when both above tiers miss |

**Per-install override (Tier 1)** is a single `StructureTemplate` NBT file per variant, global across every world on this Minecraft install. Block entities (chests, signs, banners) are preserved through save and load. Server admins can drop their own NBT here to override what the mod ships. **Custom variants only ever exist at this tier** — deleting the file removes the variant entirely on the next server start / `CarriageVariantRegistry.reload()`.

**Bundled mod default (Tier 2)** is shipped inside `dungeontrain-<version>.jar` at `/data/dungeontrain/templates/`. v0.25.0 ships authored NBT for all four built-in variants — every fresh install now uses these instead of the hardcoded box. Add or replace these files via the editor commands described under [Authoring templates that ship with the mod](#authoring-templates-that-ship-with-the-mod-v0250) below; they only land on disk when the editor is run from a `./gradlew runClient` checkout. Custom variants can't be bundled through `/editor promote` — they stay in the per-install config directory.

**Loader caching.** Once a tier-1/tier-2 hit is resolved for a variant, the result is cached on `CarriageTemplateStore`. The cache is invalidated on `ServerStoppedEvent` so a switch between two single-player worlds with different [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) does not return a stale template.

## Authoring templates that ship with the mod (v0.25.0)

Two ways to push an in-game build into `src/main/resources/data/dungeontrain/templates/` so it lands in the next mod jar:

**Live dev mode** — auto-write on every save:

```
/dungeontrain editor devmode on
/dungeontrain editor enter standard
... build ...
/dungeontrain editor save        # writes BOTH config-dir AND source tree
```

Each save logs a green `Editor: also wrote bundled copy to source tree (will ship with next build).` line. Toggle off when you're done iterating with `/editor devmode off`. The flag resets to `off` on every server restart — by design, since it only makes sense in a checkout.

**Explicit promote** — copy a previously-saved template from config-dir to source tree:

```
/dungeontrain editor save         # config-dir only
/dungeontrain editor promote standard           # one variant
/dungeontrain editor promote all                # every variant that has a saved config copy
```

**Both paths only succeed in a `./gradlew runClient` checkout.** They resolve `<project>/src/main/resources/data/dungeontrain/templates/` by walking up from `FMLPaths.GAMEDIR` (= `<project>/run` in dev). On a packaged jar install the source tree is not on disk; both ops fail gracefully with a message pointing back to the dev workflow. `/editor list` reports `Source tree writable: yes/no` so you can verify before trying.

After the writes land, commit the new NBTs:

```bash
git add src/main/resources/data/dungeontrain/templates/*.nbt
git commit -m "feat(carriages): authored standard + windowed templates"
```

## How spawning uses templates

On every `CarriageTemplate.placeAt` call — both the initial spawn and every rolling-window addition — the mod looks up the variant's `StructureTemplate` via `CarriageTemplateStore.get(level, type, dims)`. If present and its bounds match the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java), the template is stamped via `StructureTemplate.placeInWorld`. Otherwise the loader falls through to the next tier; if all tiers miss, the legacy `stateAt()` hardcoded generator paints the carriage.

Templates with non-matching bounds are rejected with a warning per tier — the loader refuses to silently rescale, but the next tier gets a turn. So a config-dir 9×7×7 NBT in a world running 5×5×5 dims will be ignored, and the bundled default (also 9×7×7) will likewise be ignored, falling through to the hardcoded generator that always honours the active dims.

## `/dungeontrain debug scan`

Diagnostic command that walks every active carriage of every loaded Dungeon Train and enumerates any non-air block inside a padded scan region but outside the canonical footprint. Prints a count to chat (green if clean, yellow if strays found) and logs each stray's offset to the server console. Introduced alongside the editor to catch sliver bugs — see [Compatibility § Round-to-nearest, not floor, when computing shipyard origin](Compatibility).

## Files

- [`CarriageVariant.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageVariant.java) — sealed `Builtin | Custom` identifier with id validation (v0.26.0)
- [`CarriageVariantRegistry.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageVariantRegistry.java) — ordered list of built-ins + customs, scans `config/dungeontrain/templates/` on `ServerStartingEvent` (v0.26.0)
- [`CarriageTemplateStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageTemplateStore.java) — three-tier loader, NBT I/O for config-dir + source-tree + classpath, `promote`, `bundled`, `sourceTreeAvailable`, `rename`, in-memory cache
- [`CarriageEditor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageEditor.java) — dynamic plot allocation, enter/save/exit session, `duplicate` + `saveAs`, bedrock cage (v0.40.0, previously barrier), `SaveResult` (config + optional source-write outcome)
- [`EditorDevMode.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) — session-only flag toggled by `/editor devmode on|off` (resets on server restart)
- [`EditorCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/EditorCommand.java) — `/dungeontrain editor` Brigadier subtree (enter/save/exit/list/reset/new/devmode/promote/variant — v0.31.0)
- [`CarriageVariantBlocks.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageVariantBlocks.java) — sidecar JSON load/save, 3-tier lookup, seeded `pickIndex` + `resolve` for random picks (v0.31.0)
- [`VariantBlockInteractions.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/VariantBlockInteractions.java) — shift-right-click `PlayerInteractEvent.RightClickBlock` handler that appends candidate blocks to the sidecar (v0.31.0)
- [`VariantOverlayRenderer.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/VariantOverlayRenderer.java) — per-tick particle outline + hover-packet driver; per-player overlay toggle (v0.31.0)
- [`VariantHoverPacket.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/VariantHoverPacket.java) — S2C packet carrying candidate block ids for the hovered position (v0.31.0)
- [`VariantHoverHudOverlay.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VariantHoverHudOverlay.java) — client-side `IGuiOverlay` rendering the item-icon row above the hotbar (v0.31.0)
- [`DungeonTrainNet.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/DungeonTrainNet.java) — `dungeontrain:main` `SimpleChannel` registration (v0.31.0)
- [`DebugCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/DebugCommand.java) — `/dungeontrain debug scan` subtree
- [`CarriageDebug.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/debug/CarriageDebug.java) — the scan utility
- [`src/main/resources/data/dungeontrain/templates/`](https://github.com/bh679/dungeon-train-mc/tree/main/src/main/resources/data/dungeontrain/templates) — the bundled defaults shipped with each release

## Known limitations

- **Footprint is per-world.** Templates must match the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) (default 9×7×7). The loader rejects mismatched bounds rather than stretching or cropping; a per-world dimension switch invalidates any template saved against the old dims.
- **Session state in RAM only.** `/dungeontrain editor exit` requires the same session the `enter` was issued in; a server restart orphans the bedrock cage and the player must manually fly out. `/editor devmode` likewise resets to `off` on every restart.
- **Custom variants live in `config/` only.** They cannot be promoted into the bundled jar resource tier — `/editor promote` only accepts built-ins. To ship a custom with the mod, either rename it onto a built-in slot or commit its `.nbt` to the repo manually under `src/main/resources/data/dungeontrain/templates/` (the registry only scans the config dir, so a bundled-only custom will not be picked up — this is a followup).
- **Hot-add of a custom mid-train.** Registering a new custom while a train is mid-flight changes the `variantForIndex` cycle length — future rolling-window additions use the new cycle, but existing placed carriages stay as-is (they're already part of the VS ship).
- **Connected-block side effects.** Saving a block with neighbour-update behaviour (water, redstone, pistons) can cause `placeInWorld` to propagate changes beyond the carriage footprint when the template is stamped. Stick to inert blocks for reliable results.
- **Source-tree writes only succeed in a checkout.** `/editor devmode on` and `/editor promote` need `<project>/src/main/resources/` on disk and writable. On a packaged jar install both fail gracefully but cannot be used. Run from `./gradlew runClient`.
- **Two open sliver-adjacent issues** (tracked as future work): a "door frame" phantom occasionally appears at the front end of the train on initial assembly, and client-side ghost blocks (server collision, no client render) appear occasionally on rolling-window additions. The `Math.round` shipyard-origin fix in v0.13.0 eliminated the primary sliver but these secondary artifacts remain.
