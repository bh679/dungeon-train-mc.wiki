# In-world carriage template editor

**Since:** [v0.13.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.13.0) — [PR #17](https://github.com/bh679/dungeon-train-mc/pull/17)
**[v0.25.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.25.0)** — [PR #33](https://github.com/bh679/dungeon-train-mc/pull/33) — three-tier loader (config → bundled jar resource → hardcoded), `/editor devmode` + `/editor promote` for shipping authored templates with the mod, four canonical carriage NBTs bundled by default
**[v0.26.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.26.0)** — [PR #34](https://github.com/bh679/dungeon-train-mc/pull/34) — custom named variants via `/editor new <name> [source]`, rename-on-save via `/editor save [new_name]` (`standard`/`flatbed` protected), dynamic plot allocation, `variantForIndex` rolling cycle spans built-ins + customs

Build your own carriage variants directly in Minecraft and save them as structure NBT files. Each variant gets its own editor plot in the overworld; the mod stamps your saved template whenever that variant spawns (initial spawn or rolling-window addition). The loader walks a three-tier fallback chain — the per-install config-dir override wins, then the NBT bundled inside the mod jar, then the hardcoded `legacyPlaceAt` geometry — so authored templates committed to the repo become every fresh install's defaults.

Beyond the four built-in [carriage types](Feature-Train#carriage-types), you can create unlimited custom variants with user-chosen names (`cargo`, `glass_car`, `freight_v2`, …). Customs live as plain `.nbt` files in `config/dungeontrain/templates/`; their presence on disk is what registers them. Long trains cycle through every built-in followed by every custom in alphabetical order, so a train of length ≥ (4 + N customs) shows one of each.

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
```

- Requires permission level 2 (same as `spawn` / `speed`).
- `variant` tab-completes against every registered id — the four built-ins (`standard`, `windowed`, `solid_roof`, `flatbed`) plus any custom variants currently on disk, **plus** `tunnel_section` and `tunnel_portal` (tunnel variants share the same `enter` / `save` / `exit` / `list` / `reset` subcommands — see [Feature-Tunnel-Generation § NBT templates + in-world editor](Feature-Tunnel-Generation#nbt-templates--in-world-editor); `new` / `devmode` / `promote` are carriage-only).
- `name` for `new` / `save <new_name>` must match `^[a-z0-9_]{1,32}$` and cannot collide with a reserved built-in name.
- `enter` saves the player's previous dimension + position in RAM; `exit` restores it. Session is lost on server restart.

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

On `enter` the mod clears the footprint at the plot origin, pre-populates it with the variant's current content (saved template if present, otherwise hardcoded geometry for built-ins, or nothing for customs with no file), wraps it in a barrier-block cage (visible in creative, invisible in survival), and teleports the player into the middle. Anything you place or break inside the footprint becomes part of the saved template — the cage itself sits 1 block outside the footprint and is not captured.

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
5. Wraps the plot in a barrier cage — no `enter` needed, you can fly straight in and start editing.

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
- [`CarriageEditor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageEditor.java) — dynamic plot allocation, enter/save/exit session, `duplicate` + `saveAs`, barrier cage, `SaveResult` (config + optional source-write outcome)
- [`EditorDevMode.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) — session-only flag toggled by `/editor devmode on|off` (resets on server restart)
- [`EditorCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/EditorCommand.java) — `/dungeontrain editor` Brigadier subtree (enter/save/exit/list/reset/new/devmode/promote)
- [`DebugCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/DebugCommand.java) — `/dungeontrain debug scan` subtree
- [`CarriageDebug.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/debug/CarriageDebug.java) — the scan utility
- [`src/main/resources/data/dungeontrain/templates/`](https://github.com/bh679/dungeon-train-mc/tree/main/src/main/resources/data/dungeontrain/templates) — the bundled defaults shipped with each release

## Known limitations

- **Footprint is per-world.** Templates must match the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) (default 9×7×7). The loader rejects mismatched bounds rather than stretching or cropping; a per-world dimension switch invalidates any template saved against the old dims.
- **Session state in RAM only.** `/dungeontrain editor exit` requires the same session the `enter` was issued in; a server restart orphans the barrier cage and the player must manually fly out. `/editor devmode` likewise resets to `off` on every restart.
- **Custom variants live in `config/` only.** They cannot be promoted into the bundled jar resource tier — `/editor promote` only accepts built-ins. To ship a custom with the mod, either rename it onto a built-in slot or commit its `.nbt` to the repo manually under `src/main/resources/data/dungeontrain/templates/` (the registry only scans the config dir, so a bundled-only custom will not be picked up — this is a followup).
- **Hot-add of a custom mid-train.** Registering a new custom while a train is mid-flight changes the `variantForIndex` cycle length — future rolling-window additions use the new cycle, but existing placed carriages stay as-is (they're already part of the VS ship).
- **Connected-block side effects.** Saving a block with neighbour-update behaviour (water, redstone, pistons) can cause `placeInWorld` to propagate changes beyond the carriage footprint when the template is stamped. Stick to inert blocks for reliable results.
- **Source-tree writes only succeed in a checkout.** `/editor devmode on` and `/editor promote` need `<project>/src/main/resources/` on disk and writable. On a packaged jar install both fail gracefully but cannot be used. Run from `./gradlew runClient`.
- **Two open sliver-adjacent issues** (tracked as future work): a "door frame" phantom occasionally appears at the front end of the train on initial assembly, and client-side ghost blocks (server collision, no client render) appear occasionally on rolling-window additions. The `Math.round` shipyard-origin fix in v0.13.0 eliminated the primary sliver but these secondary artifacts remain.
