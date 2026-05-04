# Template OOP refactor

**[v0.108.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.108.0)** — [PR #148](https://github.com/bh679/dungeon-train-mc/pull/148) — **Phase 1**: introduces the sealed `template.Template` interface with 7 record permittees (CarriageModel, ContentsModel, PartModel, TrackModel, PillarModel, AdjunctModel, TunnelModel) and capability metadata (`kind()`, `type()`, `isBuiltin()`, `canPromote()`). Replaces the per-subsystem `EditorModel` shape that grew organically over the prior 18 months.

**v0.110.0** — [PR #150](https://github.com/bh679/dungeon-train-mc/pull/150) — **Phase 2**: adds the generic `TemplateRegistry<T>` and `TemplateStore<T>` interfaces, migrates the 5 per-kind registries and 6 per-kind stores onto them via `adapter()` factories, and collapses `SaveCommand`'s 7-arm + 12-arm `instanceof Template.X` dispatch onto `template.store().save / .promote` (498 → 339 lines). Also wires `EditorCategory.locate()` to recognise carriage-part plots so `/dt save` from a part plot stops crashing on "Unknown model type".

## Why this exists

Templates / variants / registries grew organically per-subsystem in Dungeon Train. Before Phase 1 there were **seven** "saveable, editable, in-game placeable thing" subsystems with seven slightly different shapes — each with its own identifier (sealed Builtin/Custom for carriages, `String` for tracks, `(kind, name)` tuples for pillars/parts/tunnels), its own type-discriminator enum living in different files, and its own per-kind dispatch arms in `SaveCommand`, `ResetCommand`, and the editor flow.

The unified `Template` hierarchy lets commands like `/dt save`, `/dt save default`, and `/dt save all` treat all kinds the same — the dispatch lives on the template's `store()` accessor, not on a switch statement that has to be updated every time a new kind is added.

## Phase 1 (v0.108.0 — additive)

- New `template/` package: `Template.java` (sealed interface), `TemplateKind.java` (enum), `TemplateType.java` (marker interface).
- The 6 type-discriminator enums (`CarriageType`, `ContentsType`, `CarriagePartKind`, `PillarSection`, `PillarAdjunct`, `TunnelVariant`) implement `TemplateType` so `Template.type()` returns a uniform handle regardless of which kind owns the type.
- Capability metadata (`isBuiltin()`, `canPromote()`) is informational only — `SaveCommand` still uses its existing `instanceof` dispatch.
- Existing `EditorModel` deleted; all 6 records move to `Template.*Model`.

## Phase 2 (v0.110.0 — load-bearing collapse)

Phase 2 makes the Phase 1 metadata load-bearing:

### New abstractions

- `template/TemplateRegistry<T extends Template>` — `all()` / `builtins()` / `customs()` / `find(id)` / `reload()` / `clear()`.
- `template/TemplateStore<T extends Template>` — `save(player, template)` / `canPromote(template)` / `promote(template)`.
- `template/SaveResult` — uniform record (mirrors the per-editor `SaveResult` records, all 6 of which had identical shape).
- `template/Stores` — static helper hiding the unchecked cast at the dispatch site (`Stores.save(player, t)` forwards to `t.store().save(player, t)`).

### `Template.store()` and `Template.registry()` accessors

Each of the 7 record permittees exposes typed `store()` and `registry()` accessors that resolve to per-discriminator singletons cached in `EnumMap`s on the corresponding backing class:

| Record | `store()` adapter | `registry()` adapter |
|---|---|---|
| `CarriageModel` | `CarriageTemplateStore.adapter()` | `CarriageVariantRegistry.adapter()` |
| `ContentsModel` | `CarriageContentsStore.adapter()` | `CarriageContentsRegistry.adapter()` |
| `PartModel` | `CarriagePartTemplateStore.adapter(partKind)` | `CarriagePartRegistry.adapter(partKind)` |
| `TrackModel` | `TrackTemplateStore.adapter()` | `TrackVariantRegistry.adapterForTrack()` |
| `PillarModel` | `PillarTemplateStore.adapter(section)` | `TrackVariantRegistry.adapterForPillar(section)` |
| `AdjunctModel` | `PillarTemplateStore.adapterForAdjunct(adjunct)` | `TrackVariantRegistry.adapterForAdjunct(adjunct)` |
| `TunnelModel` | `TunnelTemplateStore.adapter(variant)` | `TrackVariantRegistry.adapterForTunnel(variant)` |

13 store-adapter instances + 13 registry-adapter instances, all cached at class-load via `EnumMap`s. Existing static methods on the backing classes are unchanged — the adapters wrap them.

### `SaveCommand` collapse

`saveOne` (115 lines, 7 instanceof arms) becomes 25 lines. `promoteOne` + `promoteOneSilent` (137 lines combined, 12 instanceof arms) become 31 lines. Per-kind chat strings are preserved verbatim via small switch helpers (`savedMessage`, `bundledWriteMessage`, `bundledWriteFailMessage`, `promoteUnavailableMessage`) keyed on `model.kind()` — player-visible output is byte-identical to v0.108.0.

### Parts plot dispatch

`EditorCategory.locate()` gained a parts arm between the carriage and contents checks (parts grid sits inside the CARRIAGES Z range). Before v0.110.0, walking into a part plot and running `/dt save` threw "Unknown model type" because Phase 1's `PartModel` record had no dispatch site. Now it routes through `CarriagePartTemplateStore.adapter(kind)` to the existing `CarriagePartEditor.save(player, kind, name)`.

## Phase 3 (deferred)

Documented in the Phase 1 plan, not yet executed:

- Rename static placement utilities to `*Placer` (`train/CarriageTemplate.java` → `CarriagePlacer.java`, `tunnel/TunnelTemplate.java` → `TunnelPlacer.java`, etc.) to free the natural template names for the records.
- Introduce identifier records (`PillarTemplateId(PillarSection, String)`, `TunnelTemplateId(TunnelVariant, String)`, `CarriagePartTemplateId(CarriagePartKind, String)`, `StairsTemplateId(String)`) replacing the bare `(kind, name)` tuples passed everywhere.
- Rename `Template.*Model` records → `Template.Carriage`, `Template.Tunnel`, etc. (possible only after the static collisions are gone).
- Collapse `VariantOverlayRenderer.weightFor / modelNameFor` (12-arm dispatch) and `ResetCommand.resetToSaved / resetToDefault` (12-arm dispatch) onto the unified surface — same shape as the SaveCommand collapse but more files churned.

## Verification

- Save formats unchanged. NBT layouts unchanged. Command syntax unchanged.
- HUD strings, chat messages, and editor menu text are byte-identical to v0.108.0.
- Worlds saved on v0.108.0 load identically on v0.110.0.
