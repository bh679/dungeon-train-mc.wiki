# Carriage contents variants — editable interiors

**Since:** [v0.36.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.36.0) — [PR #47](https://github.com/bh679/dungeon-train-mc/pull/47)
**[v0.44.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.44.0)** — [PR #57](https://github.com/bh679/dungeon-train-mc/pull/57) — [contents-editor variants](#per-cell-variants-v0440): shift-right-click inside a contents plot now appends to a per-contents `<id>.variants.json` sidecar, identical authoring flow to the shell + parts editors. Runtime overlays the picks on top of the base contents stamp using the same `(seed, carriageIndex, localPos)` deterministic mixer. v2 schema means BE NBT (sign text, banner patterns, lectern books) and directional placement (stairs, doors, pistons) round-trip. Also bundles 13 author-content templates (`2ndlevel`, `barrel`, `books`, `chest`, `craft`, `enchant`, `ender`, `kitchen`, `maze`, `sand`, `smelt`, `upgrade`, `vase`) with the `contents/customs.json` manifest that registers them at server start (closing the followup item that prevented the existing `books.nbt` from loading).
**[v0.50.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.50.0)** — [PR #64](https://github.com/bh679/dungeon-train-mc/pull/64) — variant-place hotkey moved from sneak to a rebindable Forge `KeyMapping` (default **Z**). The contents-plot variant authoring flow described below now uses **Hold Z + right-click** instead of sneak + right-click; sneak no longer triggers variant placement so authors can move-while-clicking inside the editor.
**[v0.51.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.51.0)** — [PR #65](https://github.com/bh679/dungeon-train-mc/pull/65) — [weighted contents pick](#weighted-contents-pick-v0510) replaces the old uniform-modulo selection. New `CarriageContentsWeights` storage at `config/dungeontrain/contents/weights.json` (mirror of [carriage weights](Feature-Carriage-Weighting)); `weight 0` excludes a contents from the spawn pool. The editor command menu now shows a [`[-] Weight (N) [+]` Triple row](Feature-Command-Menu#weight-nudge-row-v0450) over contents plots, and a new CLI verb `/dungeontrain editor contents weight <id> <inc|dec|0..100>` parallels the existing carriage `editor weight` subcommand. **Behaviour change:** existing worlds will see different concrete contents at the same `(seed, carriageIndex)` than before this version even with all weights at the default `1`, because the seeded RNG draw shape changed.
**[v0.63.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.63.0)** — [PR #79](https://github.com/bh679/dungeon-train-mc/pull/79) — refreshed author-content NBTs: `contents/2ndlevel`, `contents/books`, `contents/enchant`, `contents/vase`. Same ids and registry behaviour — only the bundled geometry changed, so existing worlds keep the same `(seed, carriageIndex) → id` mapping and just render the updated layouts.
**[v0.66.3](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.66.3)** — [PR #88](https://github.com/bh679/dungeon-train-mc/pull/88) — recovers `vase`, `books`, `enchant`, `2ndlevel`, and `barrel` variant sidecars that were authored alongside the v0.44.0/v0.63.0 NBT updates but never made it into main. Root cause: `CarriageContentsEditor.save()` (and `saveAs()`) promoted the NBT template to source in dev mode but **not** the `.variants.json` sidecar — so vase floor cells stamped as bare `command_block` placeholders (the empty-air sentinel) instead of randomised decorated_pots. PR #88 wires `sidecar.saveToSource(contents)` into both editor save paths and into all 4 `BlockVariantPlot.save()` impls so shift-right-click edits in any plot type now write through to source. Same defect-class as [PR #75](https://github.com/bh679/dungeon-train-mc/pull/75) for part-assignments and [PR #73](https://github.com/bh679/dungeon-train-mc/pull/73) for weights — both already auto-promoted.
**[v0.92.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.92.0)** — [PR #129](https://github.com/bh679/dungeon-train-mc/pull/129) — [per-carriage Contents allow-list](#per-carriage-allow-list-v0920). New **Contents** drilldown in the X-menu (carriage templates only) lists every registered content with a per-row red/green Toggle — `OFF` excludes that content from this carriage's spawn pool. Stored as a `<variant-id>.contents-allow.json` sidecar next to the carriage NBT (mirrors the `<id>.parts.json` pattern). Spawn-time pick filters the pool through the allow-list; safety-net falls back to `DEFAULT` if the author excludes everything. Contents added to the registry later are automatically allowed for every existing carriage (sidecar stores only excluded ids — empty/absent file = all allowed). Protocol bumped 13 → 14.
**[v0.95.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.95.0)** — [PR #132](https://github.com/bh679/dungeon-train-mc/pull/132) — three new bundled author-contents — `cows`, `pigs`, `sheep` — and the first bundled allow-list sidecars to go with them: the new [`pen` carriage](Feature-Train#carriage-types) only spawns farm interiors (excludes the 12 loot-style contents); `standard` and `windowed` exclude `cows`/`pigs`/`sheep` so the farm interiors don't bleed into the workshop carriages. The shipped `<id>.contents-allow.json` files are the bundled-tier override of the [allow-list loader](#per-carriage-allow-list-v0920) — players authoring their own carriages get them via the in-game X-menu Contents drilldown, players using the built-ins get the curated mix without authoring.
**[v0.97.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.97.0)** — [PR #136](https://github.com/bh679/dungeon-train-mc/pull/136) — three more bundled author-contents — `library`, `seating`, `shop` — and **dev-mode write-through for the [allow-list](#per-carriage-allow-list-v0920) sidecar**. The X-menu Contents toggle previously only wrote to `config/dungeontrain/templates/<id>.contents-allow.json`; the source-tree mirror that already wrapped `<id>.parts.json` saves was missing for allow-list saves, so authored bundled-tier exclusions never made it into the repo without a manual copy. PR #136 adds the same `trySaveToSource` pattern to [`CarriageVariantContentsAllowStore`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageVariantContentsAllowStore.java) so toggles in `./gradlew runClient` now ship in the next build alongside parts and weights edits. Also tunes the `standard` carriage's bundled allow-list — excludes `chest`, `ender`, `library` (theme-fit with the workshop look). Wall-part side: a new `window2` wall joins the `windowed` carriage's pool (weight 1, `sideMode either`, alongside `slotwindow` and `smallwindows`).

Every carriage shell spawned before v0.36.0 was hollow — the interior `(length-2) × (height-2) × (width-2)` volume was pure air. **Contents variants** add a second catalogue *inside* that volume: a global list of interior layouts authored through a shell-style editor plot, saved as structure NBT, and picked deterministically per spawned carriage from the same `(world seed, carriage index)` pair that drives shell selection. The default contents is a single `stone_pressure_plate` at the floor centre — every existing world immediately gets that minimal default without any authoring work.

Contents are **independent of shells** — any shell variant can pair with any contents variant. Picks happen independently, so a rolling train of 10 carriages might show `standard/bedroom`, `windowed/maze`, `open/workspace`, … each combination rolled from world seed + carriage index.

## Usage

```
/dungeontrain editor contents enter <name> [shell_variant]     # teleport to plot (default shell: standard)
/dungeontrain editor contents save [new_name]                  # capture interior as NBT; with new_name, also rename
/dungeontrain editor contents list                             # show contents kind + config/bundled status
/dungeontrain editor contents reset <name>                     # delete the config copy; for customs also unregister
/dungeontrain editor contents new <name> [source]              # new custom contents seeded from source (default: default)
/dungeontrain editor exit                                      # return to pre-enter position (shared session map)
```

The `/dt` alias works for all of the above (`/dt editor contents enter <name>`, etc.) per the [v0.36.0 editor categories refactor](Feature-Carriage-Editor#editor-categories--dt-alias--status-hud-v0360).

- Requires permission level 2 (same as other editor subcommands).
- `name` tab-completes against every registered contents id — `default` plus any customs currently on disk.
- `shell_variant` (optional 2nd arg to `enter`) tab-completes against every registered *carriage* variant. Defaults to `standard`.
- `name` for `new` / `save <new_name>` must match `^[a-z0-9_]{1,32}$` and cannot collide with the reserved `default` name.

## Contents editor plots

Plots sit at y=250 along +X, **z=80** so they're offset from the shell editor row (z=0, tunnels at x≥80) and the pillar row (z=40). The `default` built-in comes first; customs follow in alphabetical order:

| Contents | Plot origin |
|---|---|
| `default` | `(0, 250, 80)` |
| *first custom (alphabetically)* | `(20, 250, 80)` |
| *second custom* | `(40, 250, 80)` |
| *…* | *…* |

On `enter`, the mod:

1. Clears the full carriage footprint at the plot origin.
2. Stamps the chosen **shell** (parameter or default `standard`) as non-editable context — floor, walls, ceiling so the author can see how the contents fit inside.
3. Stamps the current contents template on top of the interior air.
4. Wraps the whole plot in a bedrock cage (always visible; unbreakable in survival). _(v0.40.0 — previously invisible barrier blocks.)_
5. Teleports the player inside.

Shell blocks are **not protected** from edits — if the author breaks a wall mid-session it doesn't affect the saved template. Save captures only the interior volume `(dx 1..length-2, dy 1..height-2, dz 1..width-2)`, so shell blocks are naturally excluded.

Re-entering re-stamps the shell from scratch, so any accidental wall damage is repaired. The contents editor also discards any non-player entities in the interior volume before re-stamping so armor stands / item frames don't accumulate across edit sessions.

## Deterministic per-carriage pick

Contents selection at spawn time uses the same mixing scheme as [variant blocks](Feature-Carriage-Editor#variant-blocks-v0310), but at the contents-variant granularity rather than per-block. Since [v0.51.0](#weighted-contents-pick-v0510) the pick is **weighted** rather than uniform:

```java
// CarriageContentsRegistry.pick (v0.51.0+)
int total = 0;
int[] cumulative = new int[allContents().size()];
for (int i = 0; i < allContents().size(); i++) {
    total += CarriageContentsWeights.current().weightFor(allContents().get(i).id());
    cumulative[i] = total;
}
long seed = worldSeed ^ ((long) carriageIndex * 0x9E3779B97F4A7C15L);
int r = new Random(seed).nextInt(total);
// linear scan: return allContents().get(i) where r < cumulative[i]
```

Same world + same carriage index + same weights → same contents on reload. Different indices along the train vary independently. Walking back over a previously-visited stretch shows the same mix because the pick is pure-function of `(seed, index, weights)` — nothing is stored.

The carriage index is the train-relative number from `TrainAssembler` / `TrainWindowManager`, so the contents mix shifts consistently as the rolling window extends forward or backward.

### Weighted contents pick (v0.51.0)

Before v0.51.0 the pick was a uniform `Math.floorMod(rng.nextInt(), n)` over `allContents()`. v0.51.0 reshapes it to a cumulative-weight pick (mirroring [`CarriageTemplate.weightedSeededPick`](Feature-Carriage-Weighting#how-the-weighted-pick-is-computed)), with one once-per-server warning and a uniform fallback if every contents has weight 0.

**Behaviour change**: even with every weight at the default `1`, the seeded RNG draw shape differs (`nextInt(n)` vs `nextInt(total)` followed by a cumulative scan), so existing worlds upgrading past v0.51.0 will see different concrete contents at the same `(seed, carriageIndex)` than they did on v0.50.x. The mix is just as deterministic going forward — same `(seed, index, weights)` always yields the same id — but the absolute mapping shifts.

#### Edit weights in-game

```
/dungeontrain editor contents weight <id> <n>     # 0..100; 0 excludes the contents, 1 is the default
/dungeontrain editor contents weight <id> inc     # +1 (clamped to 100)
/dungeontrain editor contents weight <id> dec     # -1 (clamped to 0)
```

Tab-completes against every registered contents id. Writes the full weights map to `config/dungeontrain/contents/weights.json` (sorted, pretty-printed) and reloads the in-memory map immediately. Existing carriages in the rolling window keep their contents until they scroll out.

The [editor command menu](Feature-Command-Menu#weight-nudge-row-v0450) renders the same `[-] Weight (N) [+]` Triple row over contents plots that it does over carriage plots — side cells run `inc` / `dec` and stay open, middle cell drops into typing mode for an exact value.

#### Edit the JSON directly

```jsonc
// config/dungeontrain/contents/weights.json
{
  "default":  3,
  "books":    1,
  "barrel":   0,
  "kitchen":  5
}
```

Same schema as carriage weights — non-negative integers clamped to `[0, 100]`, missing entries default to `1`, malformed entries fall back to `1` with a warn log. After a hand-edit, restart the server so `ServerStartingEvent` reloads the overlay.

#### All-zero fallback

If every contents has weight `0`, `CarriageContentsRegistry.pick` falls back to a uniform pick over the full registry and emits one warn log per server session. Prevents an empty interior from a misconfigured weights file.

## Per-carriage allow-list (v0.92.0)

Author-side flag for "this shell should never spawn `lava_pool` interiors, only loot rooms." Each carriage variant carries a per-template list of **excluded** content ids; at spawn time `CarriageContentsRegistry.pick` filters those out before the weighted draw, so `(world seed, carriage index, variant)` resolves to a content that the variant actually permits.

### Authoring

Stand inside any carriage editor plot (e.g. `/dt editor carriages standard`), press **X**, click **Contents**. The drilldown lists every registered content (built-ins + customs) as a red/green Toggle row:

```
default         [ON]    ← green, currently allowed
loot_room       [ON]
lava_pool       [OFF]   ← red, excluded from this carriage
< Back
```

Click a row to flip its state. The menu stays open so you can flip several in a row. Server saves the result to `config/dungeontrain/templates/<variant-id>.contents-allow.json` immediately and pushes a fresh [`EditorStatusPacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/EditorStatusPacket.java) so the toggle's render flips on the next rebuild — same round-trip the existing "Part Variant Menu" toggle uses. **Since [v0.97.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.97.0)** ([PR #136](https://github.com/bh679/dungeon-train-mc/pull/136)) the save also write-throughs to `src/main/resources/data/dungeontrain/templates/<id>.contents-allow.json` when running from a `./gradlew runClient` checkout, mirroring the parts-store dev-mode promote — so authored allow-list edits ship in the next build instead of staying in the player's `config/`.

The `Contents` row only appears under the carriages branch of the [X-menu Editor screen](Feature-Command-Menu#editor-menu) — it's hidden in parts plots, contents plots, and tracks plots.

### Sidecar JSON

Lives next to the carriage NBT and `<id>.parts.json`:

```jsonc
// config/dungeontrain/templates/standard.contents-allow.json
{
  "schemaVersion": 1,
  "excluded": ["lava_pool"]
}
```

The wire model stores **only excluded** ids. Empty list (or no file) = every registered content is allowed. A content added to the registry later (via `/dt editor contents new <name>`) is automatically allowed for every existing carriage — no sidecar rewrite needed. The `.contents-allow.json` suffix keeps `CarriageVariantRegistry`'s `*.nbt`-only scan from picking these up as custom carriages.

### Spawn-time filter

```java
// CarriageContentsRegistry.pick (v0.92.0+)
CarriageContentsAllowList allow = (variant == null)
    ? CarriageContentsAllowList.EMPTY
    : CarriageVariantContentsAllowStore.get(variant).orElse(CarriageContentsAllowList.EMPTY);
List<CarriageContents> pool = allContents().stream()
    .filter(c -> allow.isAllowed(c.id()))
    .toList();
if (pool.isEmpty()) return CarriageContents.of(ContentsType.DEFAULT); // safety net
// ... same weighted cumulative scan as v0.51.0+, but over `pool` instead of `allContents()`
```

Three call paths into `pick`:

| Overload | Used by |
|---|---|
| `pick(seed, idx)` | Legacy callers / tests — delegates with `EMPTY` allow-list |
| `pick(seed, idx, CarriageVariant)` | `CarriageTemplate.applyContents` at spawn time — loads the sidecar |
| `pick(seed, idx, CarriageContentsAllowList)` | Pure overload for unit tests — no filesystem access |

**Determinism is preserved** under filtering: same `(seed, idx, allow)` always picks the same content. **All-excluded fallback**: if the author excludes every registered content (rare but possible), the pick returns the `DEFAULT` builtin so spawning still produces a coherent interior instead of an empty volume.

The variant is threaded through `applyContents` from `CarriageTemplate.placeAt` at line 248 — already in scope, no new plumbing.

### State sync to the X-menu

The Toggle rows can't read the sidecar directly client-side (that file lives in the server's config dir). Instead, [`EditorStatusPacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/EditorStatusPacket.java) gained an `excludedContents` field (joined the `category / model / weight / partMenuEnabled` tuple). The server pushes the latest set with every editor-status tick when the player is on a carriage variant; the client overlay caches it; `CarriageContentsAllowScreen.entries()` reads it for per-row state. Protocol version bumped 13 → 14.

### Files

- [`CarriageContentsAllowList.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContentsAllowList.java) — immutable record; `withAllowed`, `withExcluded`, `toggle`, JSON codec
- [`CarriageVariantContentsAllowStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageVariantContentsAllowStore.java) — three-tier sidecar load/save (config → bundled → empty), per-id cache (mirrors `CarriageVariantPartsStore`)
- [`CarriageContentsAllowScreen.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/menu/CarriageContentsAllowScreen.java) — X-menu DrillIn screen; one Toggle row per content + Back row

## Flatbed exclusion

The **`flatbed` built-in shell skips the contents pick entirely** — flatbeds are floor-only, so any interior content would render as floating blocks visible from every side. `CarriageTemplate.applyContents` checks for `CarriageVariant.Builtin(FLATBED)` at the top and returns before calling `CarriageContentsRegistry.pick`. Flatbeds stay empty as train separators between enclosed carriages.

This check is built into the spawn path, not the registry, so the flatbed constraint applies regardless of which contents are registered.

## Partial entity support

`CarriageContentsTemplate.captureTemplate` passes `includeEntities=true` to `StructureTemplate.fillFromWorld`, and `stampTemplate` uses `StructurePlaceSettings.setIgnoreEntities(false)` on `placeInWorld`. So **decorative entities** placed during authoring (armor stands, paintings, item frames, glow item frames) are saved in the NBT and re-spawn when the contents stamps at an editor plot.

The mod also ships four `data/minecraft/vs_entities/*.json` handler files pairing those entity types with VS's `valkyrienskies:shipyard` handler, so they're registered to ride ships when VS's rendering pipeline supports them.

**However: those entities do NOT render correctly on moving VS ships as of VS 2.4.11.** They spawn at the correct shipyard coordinates server-side and sync to clients, but the client-side render pipeline doesn't apply the ship's transform matrix to them — they appear stuck in world space even though VS mirrors their positions through the shipyard. Manually placing an armor stand in a moving carriage hits the same limitation, so this is a VS constraint, not a mod bug. See [Compatibility § Non-registered entity types don't render with ship transforms](Compatibility#non-registered-entity-types-dont-render-with-ship-transforms-vs-2411) for the full writeup.

Contents that consist only of blocks (pressure plates, chests, carpets, beds, furnaces, etc.) work perfectly on moving ships.

## Storage — three-tier loader

Contents NBTs are resolved via the same three-tier fallback as shell templates, but in a separate directory:

| Tier | Location | Applies to | Who writes here |
|---|---|---|---|
| 1 — per-install override | `config/dungeontrain/contents/<id>.nbt` | `default` + customs | `/editor contents save` (always), `/editor contents new` (seeds), `/editor contents reset` (deletes) |
| 2 — bundled mod default | `/data/dungeontrain/contents/<id>.nbt` (inside the jar) | `default` + manifest-listed customs | `/editor contents save` while `devmode on`, OR `CarriageContentsStore.promote(...)` |
| 3 — hardcoded fallback | `CarriageContentsTemplate.legacyPlaceDefault` | `default` only | The mod itself — writes one stone pressure plate at floor centre when both above miss |

The cache invalidates on `ServerStoppedEvent` so a world switch with different [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java) doesn't return stale templates.

## Spawn-time apply

`CarriageTemplate.applyContents` runs at the end of every 6-arg `placeAt` call — both initial train assembly and every rolling-window addition. It:

1. Checks the variant isn't flatbed → early return if so.
2. Calls `CarriageContentsRegistry.pick(config.seed(), carriageIndex, variant)` → a deterministic `CarriageContents`, filtered through the variant's [allow-list](#per-carriage-allow-list-v0920) (since v0.92.0).
3. Calls `CarriageContentsTemplate.discardEntitiesAt` to clean up leftover entities from the previous carriage at this shipyard position (so decorative entities don't pile up each rolling-window cycle).
4. Calls `CarriageContentsTemplate.placeAt` → stamps the interior NBT (or the hardcoded fallback for `default`).

The whole `applyContents` call is wrapped in `try/catch` so a contents-load failure can't abort the spawn — worst case the interior is empty with a log warning.

Contents blocks are picked up by `collectFootprint` after placement, so they're part of the `Set<BlockPos>` passed to `ShipAssembler.assembleToShip` — they ride the VS ship like the shell blocks do.

## Per-cell variants (v0.44.0)

Inside any contents plot, **hold the variant-place key (default Z) and right-click** a placed block with a different block in your main hand. The clicked block becomes a multi-candidate variant cell — at spawn time the runtime rolls one of the candidates deterministically per `(world seed, carriage index, local pos)`, identical to the [shell variant blocks](Feature-Carriage-Editor#variant-blocks-v0310) and the part-template authoring flow. The first hold-Z + right-click seeds the list with `[base, added]` so you don't lose the block you already placed.

A common authoring pattern: place a chest, hold Z + right-click a barrel onto it, hold Z + right-click a hopper onto it — every contents plot now picks one of `chest | barrel | hopper` per spawned carriage.

Because v2 carries block-entity NBT, you can hold Z + right-click a held sign with text — the text comes along — or a banner with patterns, or a lectern with a book inside. Capture also reads the held `BlockItem`'s placement context, so directional blocks (stairs, doors, pistons, mushroom blocks) face the way you were looking.

> **v0.50.0** — the variant-place hotkey moved from sneak to a rebindable Forge `KeyMapping` (default **Z**). Sneak-right-click no longer triggers variant placement; rebind via Esc → Options → Controls → Dungeon Train.

The sidecar lives next to the contents NBT:

| Tier | Path |
|---|---|
| Per-install override | `config/dungeontrain/contents/<id>.variants.json` |
| Bundled with the mod | `data/dungeontrain/contents/<id>.variants.json` (in jar / source tree) |

`/dt editor variant list` and `/dt editor variant clear` work inside contents plots; entries with BE NBT print a `+nbt` annotation. Runtime call site is `CarriageContentsTemplate.placeAt(level, origin, contents, dims, seed, carriageIndex)` — the 6-arg overload added in v0.44.0; `CarriageTemplate.applyContents` threads through the seed and index already in scope.

## Files

- [`CarriageContents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContents.java) — sealed `Builtin(DEFAULT) | Custom(name)` identifier
- [`CarriageContentsRegistry.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContentsRegistry.java) — built-ins + customs, scans `config/dungeontrain/contents/` on server start, deterministic `pick(seed, index)`
- [`CarriageContentsTemplate.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContentsTemplate.java) — `placeAt` / `captureTemplate` / `eraseAt` / `discardEntitiesAt` / hardcoded `legacyPlaceDefault`
- [`CarriageContentsStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageContentsStore.java) — three-tier loader, NBT I/O, per-id cache
- [`CarriageContentsEditor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriageContentsEditor.java) — enter / save / exit / duplicate / saveAs, plot layout at z=80, shell-as-context stamp
- [`EditorCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/EditorCommand.java) — `/dungeontrain editor contents` Brigadier sub-tree, root `save` dispatch that routes contents-plot sessions here
- [`CarriageTemplate.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageTemplate.java) — `applyContents` in the 6-arg `placeAt`, with the flatbed guard
- [`src/main/resources/data/minecraft/vs_entities/`](https://github.com/bh679/dungeon-train-mc/tree/main/src/main/resources/data/minecraft/vs_entities) — four `{"handler": "valkyrienskies:shipyard"}` files for `armor_stand`, `painting`, `item_frame`, `glow_item_frame`

## Known limitations

- **Decorative entities don't visually ride VS ships.** Save/load through the editor plot works; placement at shipyard coords works; render transform doesn't. See [Compatibility § Non-registered entity types don't render with ship transforms](Compatibility#non-registered-entity-types-dont-render-with-ship-transforms-vs-2411). Block-only contents work fine.
- **Customs live in `config/` only.** They cannot be promoted into the bundled jar resource tier via a command — to ship a custom with the mod, save it once in `devmode on` so it writes to the source tree, then commit the resulting `.nbt`. **Since [v0.59.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.59.0) ([PR #74](https://github.com/bh679/dungeon-train-mc/pull/74))** the bundled set is auto-discovered by `BundledNbtScanner` walking `/data/dungeontrain/contents/*.nbt` on the classpath — no `customs.json` manifest update required. The legacy `customs.json` is still read as a transitional drift cross-check (a WARN fires if it disagrees with the scan); it will be deleted once a few releases confirm clean drift logs. Pre-v0.59.0, the bundled set was registered via `/data/dungeontrain/contents/customs.json` and any bundled `.nbt` not listed in that manifest was inert (the v0.44.0 ship-fix added 13 IDs to the manifest; v0.59.0 makes the manifest itself optional).
- **Footprint is per-world.** Contents templates must match the interior of the world's [`CarriageDims`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageDims.java). A contents template authored against a 9×7×7 carriage (interior 7×5×5) won't stamp in a world running 5×5×5 dims — the loader rejects size mismatches and falls through to the next tier.
- **Block-entity NBT.** Chests preserve inventory contents through save/load. Signs preserve text. Command blocks: untested — avoid if possible. Pistons with in-flight state: untested.
- **Connected-block side effects.** Same caveat as shell templates — water, redstone, and pistons can propagate beyond the captured region when `placeInWorld` stamps them at spawn. Stick to inert decorative blocks for reliable results.
