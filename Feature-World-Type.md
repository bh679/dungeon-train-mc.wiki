# "Dungeon Train" world type (raised y=32 floor)

**Since:** [v0.16.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.16.0) — [PR #20](https://github.com/bh679/dungeon-train-mc/pull/20) — custom preset with raised y=32 floor
**[v0.18.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.18.0)** — [PR #24](https://github.com/bh679/dungeon-train-mc/pull/24) — 11-option **Floor Y dropdown** on the World tab (−64, −48, −32, −16, 0, 16, 32, 48, 64, 80, 96); y=32 remains the default
**[v0.19.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.19.0)** — [PR #25](https://github.com/bh679/dungeon-train-mc/pull/25) — preset is now default-selected when the Create World screen opens (via a client mixin into `CreateWorldScreen.<init>`)

Adds a custom world preset, **Dungeon Train**, selectable from the **Create New World → More → World Type** dropdown. It maps the overworld to a custom dimension whose floor sits at **y=32** instead of vanilla's y=-64. Build height stays at y=320, so only the unused basement is removed — about 6 of 24 sub-chunk sections per chunk are eliminated.

## Why

For a train-on-rails game where players spend their time on the surface or aboard a moving Valkyrien Skies ship, the deep underground is wasted simulation. Removing it gives:

- **CPU:** ~24% fewer noise samples per chunk-gen — the preset ships its own `noise_settings` with `noise.min_y=32`, so the noise pipeline stops sampling discarded layers (not just the chunk dropping empty sections after the fact).
- **Disk + RAM:** ~15-20% smaller region files; fewer non-empty sections in memory.

## Usage

1. Singleplayer → **Create New World** → **More** tab → **World Type** dropdown
2. Cycle through to **Dungeon Train** and create the world
3. Bedrock floor sits at y=32; everything above behaves like a vanilla overworld

For dedicated servers, set `level-type=dungeontrain:dungeon_train` in `server.properties` before first launch.

## What you keep, what you lose

| Kept | Lost |
|---|---|
| Surface terrain (mountains, rivers, oceans) | Deepslate ore zone (y=-64..0) — including diamonds and ancient-debris-equivalent ores |
| Iron, coal, copper, redstone (surface ore zones) | Lush + dripstone caves below y=32 |
| All vanilla biomes (multi_noise) | Strongholds and mineshafts anchored below y=32 |
| Vanilla nether and end (unchanged) | A small amount of cave detail near the new floor — hidden by the bedrock layer |

## Per-world Floor Y dropdown (v0.18.0)

[PR #24](https://github.com/bh679/dungeon-train-mc/pull/24) adds an 11-option Floor Y picker to the **Create New World → World** tab, visible **only when the Dungeon Train preset is selected**. The selection maps the world to one of eleven internal Y-variants at the moment the user clicks Create New World; the committed save then lives at the chosen floor height for its lifetime.

**Dropdown options (multiples of 16):**

| Y | World range | Use case |
|---|---|---|
| −64 | y=−64..320 | Vanilla height — keeps all deepslate/diamond, no perf gain |
| −48 | y=−48..320 | Clip the bottom 16 blocks of the deepslate zone |
| −32 | y=−32..320 | Keep most deepslate ores, mild perf gain |
| −16 | y=−16..320 | Keep top half of deepslate |
| 0 | y=0..320 | Keep surface ores only; sea-level floor |
| 16 | y=16..320 | Slightly above sea level |
| **32 (default)** | y=32..320 | **Shipped v0.16.0 default** — ~24% chunk-gen savings |
| 48 | y=48..320 | Raised floor, preserves surface biome detail |
| 64 | y=64..320 | Sea-level-equivalent floor |
| 80 | y=80..320 | High floor, best perf |
| 96 | y=96..320 | Extreme — most aggressive perf gain, smallest world |

World top stays at **y=320** for every option. Lower Y preserves more of the vanilla deepslate/diamond zone at the cost of chunk-gen savings; higher Y is cheaper but sacrifices ore layers.

**Usage:**

1. Singleplayer → **Create New World** → **World** tab
2. With **World Type: Dungeon Train** selected, the **Floor Y** row appears as a centered 150×20 CycleButton below **Bonus Chest**
3. Click through to the desired Y
4. Click **Create New World**

Dedicated servers: set `level-type=dungeontrain:dungeon_train_y{N}` (e.g. `dungeontrain:dungeon_train_y0`, `dungeontrain:dungeon_train_y96`) in `server.properties` before first launch. For the default y=32 use `dungeontrain:dungeon_train` (unchanged from v0.16.0).

The dropdown selection persists across Create-World screen entries within a single game launch, so re-opening the screen after a preset cycle restores the last chosen Y.

## Files (datapack + client mixins)

| File | Purpose |
|---|---|
| `data/dungeontrain/dimension_type/overworld.json` | Default DimensionType with `min_y=32`, `height=288` (y=32 preset) |
| `data/dungeontrain/dimension_type/overworld_y{N}.json` (10 files) | Y-variant DimensionTypes; `min_y=N`, `height=320-N` |
| `data/dungeontrain/worldgen/noise_settings/overworld.json` | Vanilla overworld noise_settings with `noise.min_y=32`, `noise.height=288` |
| `data/dungeontrain/worldgen/noise_settings/overworld_y{N}.json` (10 files) | Y-variant noise_settings (only `noise.min_y` + `noise.height` differ) |
| `data/dungeontrain/worldgen/world_preset/dungeon_train.json` | Default preset (y=32); nether/end reference vanilla |
| `data/dungeontrain/worldgen/world_preset/dungeon_train_y{N}.json` (10 files) | Y-variant presets referencing the matching DimensionType + noise |
| `data/minecraft/tags/worldgen/world_preset/normal.json` | Lists only `dungeontrain:dungeon_train` — Y-variants are intentionally **out** of the tag so the UI preset selector shows one "Dungeon Train" entry, while the registry still resolves Y-variants by key |
| `assets/dungeontrain/lang/en_us.json` | `generator.dungeontrain.dungeon_train*` keys all resolve to "Dungeon Train" so the preset button label stays consistent; `dungeontrain.floor_y.*` keys for the widget label/value/tooltip |
| `src/.../mixin/CreateWorldScreenWorldTabMixin.java` | `@Inject` at `<init>` TAIL of `CreateWorldScreen$WorldTab`; appends the Floor-Y row at hardcoded row index 5 |
| `src/.../mixin/CreateWorldScreenMixin.java` | `init` TAIL resolves the 11 preset holders into `FloorYState`; `tick` HEAD toggles widget visibility + re-applies the chosen Y on transitions back onto the plain DT preset |
| `src/.../mixin/CreateWorldScreenAccessor.java` | `@Accessor` exposing the package-private `uiState` field |
| `src/.../client/worldgen/FloorYState.java` | Client-side static holder for selected Y + per-screen widget + preset-holder map |

## Known limitations / follow-ups

- **Disk footprint:** ships 10 near-identical copies of the 2,541-line `noise_settings/overworld.json` (one per non-default Y), ~900 KB uncompressed. A refactor to dynamic runtime registration (approach b from the Gate 1 plan) is tracked as a follow-up if size becomes an issue.
- **Preset cycling quirk:** cycling the World Type button *forward* while a Y-variant is active falls back to the plain `dungeon_train` preset (vanilla's `values.indexOf(current)` returns −1 when the Y-variant isn't in the selector list, so it resets to index 0). From there, one more forward-cycle reaches Default. The `tick` handler explicitly does not re-apply Y when the user has just cycled from one DT variant to another — only on transitions from a non-DT preset back onto DT.
- **Vanilla density functions** still reference absolute Y, so the new floor may produce small swiss-cheese caves just above bedrock — visually hidden, no gameplay impact.
- **Existing worlds are unaffected.** Only new worlds created with the Dungeon Train preset get the raised floor. Vanilla saves continue to work normally. Worlds created with a non-default Y on v0.18.0+ require the mod at v0.18.0 or later to continue loading (normal mod-version behavior; no migration).
