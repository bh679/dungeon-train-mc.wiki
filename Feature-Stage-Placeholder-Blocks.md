# Stage placeholder blocks

**Since:** [v0.864.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.864.0) ([PR #1390](https://github.com/bh679/dungeon-train-mc/pull/1390))

Editor blocks that stand in for **"whatever this [Stage](Editor-Stages) is built from"**. Place them
in a carriage part or contents build and, when that carriage spawns, each one becomes the matching
real block of the stage it lands in — so one build serves the stone, desert, deep-dark, wood and
Nether stretches alike, instead of one cloned part set per stage.

They live in the creative tab **Dungeon Train — Stage Blocks** (58 items).

## The blocks

| Group | Blocks | Resolves to |
|---|---|---|
| Solid slots | `Stage Block 1` … `Stage Block 10` | the stage's most-used full solid blocks, most-used first. A stage with fewer than 10 loops back to slot 1 (those *repeat* slots show dimmed in the inventory). |
| Fittings | `Stage Stairs 1/2`, `Stage Slab 1/2`, `Stage Button`, `Stage Pressure Plate` | the stairs / slab of solid slots 1 and 2; the stage's button and plate. |
| Wood set | log, stripped log, wood, stripped wood, planks, stairs, slab, fence, fence gate, button, pressure plate, door, trapdoor, leaves | the stage's **wood family** (oak, spruce, birch, jungle, acacia, dark oak, mangrove, cherry, bamboo, bamboo mosaic, crimson, warped). Stages with no wood use spruce. **Stage Leaves** becomes that tree's leaves; crimson and warped use their nether wart / warped wart block, and bamboo (which has no leaves) uses jungle leaves. |
| Stone set | cobbled, stone, bricks, polished, cracked, mossy, feature — each as block, stairs, slab and wall | the stage's **stone family** (stone, deepslate, blackstone, tuff, sandstone, red sandstone, nether brick, quartz, prismarine, end stone, mud, andesite, diorite, granite, purpur). A kind the family lacks falls back: cracked → cobbled, mossy → cracked, feature (chiseled) → polished, polished → stone; a missing stairs/slab/wall walks the same chain. |

Orientation carries over: a placeholder stair placed facing east resolves to the real stair facing
east; doors keep hinge/half, logs keep their axis. Hand-placed Stage Leaves are persistent, so the
leaves they become never decay.

**Test the Carriage** resolves placeholders for the stage the editor is previewing, in carriages,
contents, whole rooms and whole groups alike, so the test copy looks the way the train will
(since [PR #1633](https://github.com/bh679/dungeon-train-mc/pull/1633)).

## Per-stage palettes

What each slot becomes is **baked** into the stage record in `stages.json` as a `palette` object
(bundled for the shipped stages; your own stages get one in `config/dungeontrain/stages.json`).
It is derived from the stage's linked parts — the same usage tally the Stage Blocks panel shows —
and re-derived whenever a stage is saved (new / rename / gate edit / duplicate), at server start for
any stage that has none, or on demand:

```
/dungeontrain editor stage bake [<id>|all]
```

The file is hand-editable. Anything you set in the **Stage Palette panel** (below) is kept through
every re-bake.

## Stage Palette panel

Selecting a stage in the editor (`/dungeontrain editor stage select <id>`, or a Stages-panel row)
opens the Stage Blocks panel and, beside it, the **Stage Palette panel** — a table with families as
rows (Solid 1–10, Wood, Stone and its seven kinds) and block types as columns. Each cell is the
placeholder's icon, drawn as the block it currently resolves to with the placeholder's own tile
ghosted over it; the status row names the hovered cell's assignment.

- **Override a slot:** hold the block you want and click the cell. Click again empty-handed to go
  back to the baked value. Overridden cells are underlined gold.
- **Set a family:** hold any block of a wood or stone family and click the `Wood:` / `Stone:` row
  label — the family locks (`*`) and a re-bake keeps it. Empty hand unlocks it.
- **Re-bake** re-derives the palette from the parts, keeping overrides and locked families.

Overrides and locks are undo-recorded like other stage edits.

## In the editor

Placeholder items and placed placeholders both render **stage-aware** while you are in the editor:
the icon / block shows the selected stage's target with the placeholder tile blended over it
(30 % on icons, 50 % on placed blocks; repeat slots at half opacity). Outside the editor they are
the plain lettered tiles. Editor saves always capture the placeholder, never the resolved block.

## The wood stages share one part set

Since [v0.866.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.866.0)
([PR #1392](https://github.com/bh679/dungeon-train-mc/pull/1392)) the twelve wood stages no longer
carry their own copies of the `mudbricks_wood` / `mudopen_wood` / `mudwindows_wood` / `mud_wood`
parts: one set built from the wood placeholders is linked to every wood stage and resolves to
that stage's wood on spawn. The wood family on those stages is **locked** in `stages.json` — their
parts no longer contain real wood, so a re-bake would otherwise re-detect spruce. Adding a new
wood stage is now a stage with a `wood` family in its palette plus the manifest links; no part
cloning (`scripts/parts/clone-wood-stage.py` is retired; `share-wood-stage.py` did the fold and
documents the equivalence check).

## Checking a live train

```
/dungeontrain debug stage-placeholders
```

walks every live carriage and reports any placeholder that reached the world unresolved (expected:
`0 leaked`) plus the most common blocks it found.

## Under the hood

`block/stage/StagePlaceholderBlocks` (catalogue + registration), `StageWoodFamily` /
`StageStoneFamily` (family tables and fallbacks), `template/StagePalette` (baked record),
`editor/StagePaletteBaker` (derivation), `train/StagePlaceholderProcessor` +
`StagePlacementScope` (the swap at every template stamp and variant-sidecar write, scoped to the
carriage's stage), `client/render/StagePlaceholderItemRenderer` + `StagePlaceholderBakedModel`
(stage-aware rendering).

The scope is entered at every runtime placement entry point — `CarriagePlacer.placeAt` (spawn),
`applyContentsBlocksAt`, the portal-room stamps, and, since
[v0.890.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.890.0)
([PR #1423](https://github.com/bh679/dungeon-train-mc/pull/1423)), the two stamps
`TrainAssembler` runs outside `placeAt`: the **half-flatbed pads** at each end of a group (scoped to
the stage of the carriage they abut) and **shared-carriage relay leases** (`CarriageBlockSnapshot.place`,
scoped to the leasing slot's stage — Train Builder uploads carry placeholders verbatim on purpose, so
one build resolves differently in every stage it is leased into). Editor stamps stay unscoped. If a
placeholder ever shows up on a live train, the cause is a new stamp path that bypasses `placeAt`
without entering the scope.

**Dimensional carriages resolve through the carriage's *recorded* stage** — since
[v0.923.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.923.0)
([PR #1471](https://github.com/bh679/dungeon-train-mc/pull/1471)). A carriage picks its stage from
the group's real placed world-X (`GateContext.forCarriageAtWorldX`); the portal twin, the room tile
copies and the extra exit corridors used to re-derive one from the static `pIdx × stride` formula,
which drifts behind the real placement along the run — a warped-wood corridor in the Nether stretch
got an oak twin. `CarriagePlacer` now records the stage in scope beside the portal stamp record
(`PortalRegistry.stampedStages`, persisted in `dungeontrain_hallway_portals.dat`), and
`PortalCarriageBuilder.stageIdFor` — the one lookup for the base pair, `PortalRoomTiler` tiles and
`PortalExitCopyTiler` copies (which were previously stamped with no scope at all) — reads it back.
A pair with no record (a world saved under an older build) is given one from its entry carriage's
live X before its base stamp; the formula is the last fallback only.
