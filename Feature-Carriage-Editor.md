# In-world carriage template editor

**Since:** [v0.13.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.13.0) — [PR #17](https://github.com/bh679/dungeon-train-mc/pull/17)
**[v0.25.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.25.0)** — [PR #33](https://github.com/bh679/dungeon-train-mc/pull/33) — three-tier loader (config → bundled jar resource → hardcoded), `/editor devmode` + `/editor promote` for shipping authored templates with the mod, four canonical carriage NBTs bundled by default

Build your own carriage variants directly in Minecraft and save them as structure NBT files. Each of the four [carriage types](Feature-Train#carriage-types) gets its own editor plot in the overworld; the mod stamps your saved template whenever that type spawns (initial spawn or rolling-window addition). The loader walks a three-tier fallback chain — the per-install config-dir override wins, then the NBT bundled inside the mod jar, then the hardcoded `legacyPlaceAt` geometry — so authored templates committed to the repo become every fresh install's defaults.

## Usage

```
/dungeontrain editor enter [variant]      # teleport to plot (default STANDARD)
/dungeontrain editor save                 # capture the current world's footprint as NBT
/dungeontrain editor exit                 # return to pre-enter position
/dungeontrain editor list                 # show config + bundled status, dev-mode, source-tree writability
/dungeontrain editor reset <variant>      # delete the per-install config copy (fall back to bundled or hardcoded)
/dungeontrain editor devmode <on|off>     # session flag — when on, /editor save also writes to the source tree
/dungeontrain editor promote <variant>    # explicit copy: config-dir → src/main/resources (single variant)
/dungeontrain editor promote all          # explicit copy for every variant with a saved config copy
```

- Requires permission level 2 (same as `spawn` / `speed`).
- `variant` ∈ `{standard, windowed, solid_roof, flatbed}` (tab-complete).
- `enter` saves the player's previous dimension + position in RAM; `exit` restores it. Session is lost on server restart.

## Editor plots

Four plots sit along the overworld +X axis at y=250:

| Variant | Plot origin |
|---|---|
| `STANDARD` | `(0, 250, 0)` |
| `WINDOWED` | `(20, 250, 0)` |
| `SOLID_ROOF` | `(40, 250, 0)` |
| `FLATBED` | `(60, 250, 0)` |

On `enter` the mod clears the footprint at the plot origin, pre-populates it with the variant's current content (saved template if present, otherwise hardcoded geometry), wraps it in a barrier-block cage (visible in creative, invisible in survival), and teleports the player into the middle. Anything you place or break inside the footprint becomes part of the saved template — the cage itself sits 1 block outside the footprint and is not captured.

## Storage — three-tier loader (v0.25.0)

Templates are resolved by walking three tiers in order; the first hit wins:

| Tier | Location | Who writes here |
|---|---|---|
| 1 — per-install override | `config/dungeontrain/templates/<type>.nbt` | `/dungeontrain editor save` (always) and `/editor reset` (deletes) |
| 2 — bundled mod default | `/data/dungeontrain/templates/<type>.nbt` (inside the jar) | `/editor save` while `devmode on`, OR `/editor promote <variant\|all>` |
| 3 — hardcoded fallback | `CarriageTemplate.legacyPlaceAt` | The mod itself, when both above tiers miss |

**Per-install override (Tier 1)** is the same as in v0.13.0: a single `StructureTemplate` NBT file per variant, global across every world on this Minecraft install. Block entities (chests, signs, banners) are preserved through save and load. Server admins can drop their own NBT here to override what the mod ships.

**Bundled mod default (Tier 2)** is shipped inside `dungeontrain-<version>.jar` at `/data/dungeontrain/templates/`. v0.25.0 ships authored NBT for all four variants — every fresh install now uses these instead of the hardcoded box. Add or replace these files via the editor commands described under [Authoring templates that ship with the mod](#authoring-templates-that-ship-with-the-mod-v0250) below; they only land on disk when the editor is run from a `./gradlew runClient` checkout.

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

- [`CarriageTemplateStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageTemplateStore.java) — three-tier loader, NBT I/O for config-dir + source-tree + classpath, `promote`, `bundled`, `sourceTreeAvailable`, in-memory cache
- [`CarriageEditor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageEditor.java) — plot coordinates, enter/save/exit session, barrier cage, `SaveResult` (config + optional source-write outcome)
- [`EditorDevMode.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorDevMode.java) — session-only flag toggled by `/editor devmode on|off` (resets on server restart)
- [`EditorCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/EditorCommand.java) — `/dungeontrain editor` Brigadier subtree (enter/save/exit/list/reset/devmode/promote)
- [`DebugCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/DebugCommand.java) — `/dungeontrain debug scan` subtree
- [`CarriageDebug.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/debug/CarriageDebug.java) — the scan utility
- [`src/main/resources/data/dungeontrain/templates/`](https://github.com/bh679/dungeon-train-mc/tree/main/src/main/resources/data/dungeontrain/templates) — the bundled defaults shipped with each release

## Known limitations

- **Footprint is per-world.** Templates must match the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) (default 9×7×7). The loader rejects mismatched bounds rather than stretching or cropping; a per-world dimension switch invalidates any template saved against the old dims.
- **Session state in RAM only.** `/dungeontrain editor exit` requires the same session the `enter` was issued in; a server restart orphans the barrier cage and the player must manually fly out. `/editor devmode` likewise resets to `off` on every restart.
- **Variants are the four enum values only** — no custom named templates.
- **Connected-block side effects.** Saving a block with neighbour-update behaviour (water, redstone, pistons) can cause `placeInWorld` to propagate changes beyond the carriage footprint when the template is stamped. Stick to inert blocks for reliable results.
- **Source-tree writes only succeed in a checkout.** `/editor devmode on` and `/editor promote` need `<project>/src/main/resources/` on disk and writable. On a packaged jar install both fail gracefully but cannot be used. Run from `./gradlew runClient`.
- **Two open sliver-adjacent issues** (tracked as future work): a "door frame" phantom occasionally appears at the front end of the train on initial assembly, and client-side ghost blocks (server collision, no client render) appear occasionally on rolling-window additions. The `Math.round` shipyard-origin fix in v0.13.0 eliminated the primary sliver but these secondary artifacts remain.
