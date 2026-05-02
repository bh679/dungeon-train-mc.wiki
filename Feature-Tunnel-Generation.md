# Auto-generating stone-brick tunnels through thick terrain

**Since:** [v0.23.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.23.0) — [PR #29](https://github.com/bh679/dungeon-train-mc/pull/29) — stone-brick tunnel with stepped arched roof, stepped pyramid portals at each entrance/exit, 20-block open-trench approach cutting so portals frame against sky, and sea-lantern lamp stations every 10 blocks on the walls
**v0.26.0** — [PR #35](https://github.com/bh679/dungeon-train-mc/pull/35) — tunnel overwrites are silent: no container spill when the generator replaces mineshaft / village / stronghold block-entities
**v0.29.0** — [PR #38](https://github.com/bh679/dungeon-train-mc/pull/38) — **tunnel geometry is now NBT-backed and editable in-world.** Two `StructureTemplate` models (`tunnel_section`, `tunnel_portal`) replace the per-column hardcoded paint; players edit them via `/dungeontrain editor enter tunnel_section|tunnel_portal` and save them to `config/dungeontrain/tunnels/`. Procedural paint is preserved as the fallback when no template is saved, and used for partial (< 10 col) tunnel runs. Qualification samples raised from `ceilingY + 1/+2` to `ceilingY + 5/+6` so the train's forward-clearing AABB can't false-disqualify columns for taller carriages
**[v0.46.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.46.0)** — [PR #60](https://github.com/bh679/dungeon-train-mc/pull/60) — tunnel section + portal both support **multiple named variants** (weighted random pick per tunnel) and per-block randomization sidecars. Authoring uses the unified track-side editor grid — see [Feature-Track-Variants](Feature-Track-Variants). Legacy `tunnels/section.nbt` / `tunnels/portal.nbt` auto-migrate to `tunnels/<variant>/default.nbt` on first server start.

Wherever the train's +X corridor runs under **enough natural underground material**, a proper stone-brick tunnel auto-generates: walls, arched ceiling, floor extension. Each entrance and exit gets a stepped pyramid portal on top and a 20-block open cutting on the non-tunnel side so the portal always reads against open sky instead of being buried in the hillside. Mirrors the [track-gen](Feature-Track-Generation) chunk-driven async pattern — per-train cache, deferred paint, 1 chunk/tick budget, phase-offset from `clearBlocksAhead` and the track drain.

Since v0.29.0 the actual block placement is a [`StructureTemplate`](#nbt-templates--in-world-editor) stamp, so the tunnel's shape is no longer hardcoded — see the editor section below.

## Detection — "is this column underground?"

For every X column the tunnel corridor crosses, the generator samples **6 blocks well above the tunnel's arched apex** (`y = ceilingY + 5` and `y = ceilingY + 6`, at `z = trackZMin`, `trackCenterZ`, `trackZMax`). All 6 must be [natural underground material](#underground-material-qualification). If any is air / water / plant / wood, the column is disqualified and the tunnel falls back to the pre-tunnel rough carve.

The samples sit two rows above the arch apex (`ceilingY + 4`) for two reasons:

1. **Train-clearing clearance.** The train's `clearBlocksAhead` forward-slab clear in `TrainTickEvents` sweeps up to `aabb.maxY`. For a default 7-tall carriage that's `ceilingY`; taller carriages reach `ceilingY + (HEIGHT - 7)`. Sampling above the clearing envelope keeps qualification correct for carriages up to `HEIGHT ≈ 12` — the original `+1/+2` samples were falsely cleared to air for anything taller.
2. **Arch roof containment.** A 3-block-thick mountain roof used to qualify but the tunnel's arched silhouette (apex at `ceilingY + 4`) would poke out the top. Requiring rock at `+5/+6` guarantees the entire arch is buried.

## Layout (per 10-block tunnel run)

Anchored off the existing `TrackGeometry`; derived in `TunnelGeometry.from(g)`.

Templates are 10×14×13 (X×Y×Z) — aligned with `LAMP_SPACING = 10` so a single section contains exactly one lamp station on its left edge. Stamped end-to-end along a qualified run, with portals replacing the first + last sections:

| Layer | World Y | World Z | Block |
|---|---|---|---|
| Floor + track bed | `bedY` (= `origin.y − 2`) | `[wallMinZ + 1, wallMaxZ − 1]` — 11 wide | `minecraft:stone_bricks` |
| Rails | `railY` (= `bedY + 1`) | `railZMin`, `railZMax` (2 blocks apart) | `minecraft:rail` facing east-west |
| Air interior | `[railY, ceilingY]` | `[airMinZ, airMaxZ]` — 11 wide | `minecraft:air` (rails preserved) |
| Walls (×2) | `[floorY, ceilingY]` | `wallMinZ = trackZMin − 4`, `wallMaxZ = trackZMax + 4` | `minecraft:stone_bricks` |
| Arched roof | `[ceilingY + 1, ceilingY + 3]` | stepped inward 1 per tier + stair-smoothed outer edges | `minecraft:stone_bricks` + `minecraft:stone_brick_stairs` |
| Apex cap | `ceilingY + 4` | 5-wide stone-brick | `minecraft:stone_bricks` |
| Corner wedges above arch | `[ceilingY + 2, ceilingY + 4]` outside the arch profile | | `minecraft:structure_void` in the editor → stripped from NBT on save |

`ceilingY = bedY + 9` — total tunnel depth is 10 blocks floor-to-wall-top, then the arch rises 4 more rows above that. Interior air column in the center is 11 wide × up to 11 tall (8 rectangular + 3 stepped arched). The **corner wedges** above the walls but outside the arch silhouette are marked `STRUCTURE_VOID` in the editor plot so they're stripped from the saved NBT and the stamp leaves whatever's at those positions (mountain rock) untouched — without that guard the 10×14×13 bounding-box stamp would carve rectangular gashes through the rock above the arch.

## Run detection + portal stamping

A *run* is a contiguous block of qualified X columns. Per chunk, the generator scans its 16-column chunk plus a 20-column approach margin on each side (56 columns total), detects runs in that window, and classifies each:

| Condition | Action |
|---|---|
| `runLength < 10` | Fall back to the pre-v0.29 per-column procedural paint (procedural pyramid at run edges) |
| `runLength >= 10`, run's left end visible (`!extendsLeft`) | Stamp `tunnel_portal` unmirrored at `runStart` (pyramid facade on the `−X` side) |
| `runLength >= 11`, run's right end visible (`!extendsRight`) | Stamp `tunnel_portal` mirrored via `Mirror.FRONT_BACK` at `runEnd − 9` (pyramid facade on the `+X` side) |
| Middle region `[runStart + 10, runEnd − 10]` | Stamp `tunnel_section` at every `runStart + 10 + 10·k` that fits, packed tight against the entrance |

**Alignment is relative to `runStart`**, not world-absolute `worldX % 10 == 0`. For a 30-col run starting at `worldX = 53` this gives entrance `[53..62]`, section `[63..72]`, exit `[73..82]` with zero procedural gap; world-absolute alignment would have produced zero sections (`firstSx = 70`, `sx + 9 = 79 > middleEnd = 72`). Runs 11–19 cols long have entrance and exit overlap — exit wins the overlap since it stamps second — so both ends get a pyramid facade. Runs exactly 10 cols long get entrance only (pyramid at left, plain wall at right).

## NBT templates + in-world editor

Each tunnel section + portal is a `StructureTemplate` saved to `config/dungeontrain/tunnels/{section,portal}.nbt` — a **separate directory** from `config/dungeontrain/templates/` (carriages) so `CarriageVariantRegistry`'s `*.nbt` scan doesn't register tunnels as custom carriages.

Two editor plots at `(x=80, y=250)` and `(x=100, y=250)` — past the carriage plots at `x=0/20/40/60` so all variants are visible from one vantage point:

```
/dungeontrain editor enter tunnel_section    # teleport to (85, 251, 6), 10×14×13 plot in bedrock cage
<edit blocks freely>
/dungeontrain editor save                    # writes tunnel_section.nbt (with STRUCTURE_VOID ignore filter)
/dungeontrain editor exit                    # return to pre-enter position

/dungeontrain editor enter tunnel_portal     # separate plot at (105, 251, 6)
<edit — same model used for entrance AND exit; pyramid lives at x=0>
/dungeontrain editor save

/dungeontrain editor list                    # shows all carriage + tunnel variants with config/bundled status
/dungeontrain editor reset tunnel_section    # deletes the saved NBT, reverts to procedural fallback
```

The editor plot is painted procedurally on `enter` including the track bed and rails, so what you see in-world is exactly what stamps at a real tunnel.

### Why STRUCTURE_VOID for corners

`fillFromWorld(..., Blocks.STRUCTURE_VOID)` strips void positions from the captured template. The editor's `fillCornersWithVoid` pass marks the triangular wedges above the walls (outside the arch silhouette) with void only at positions currently air — user edits in a corner override the void and are captured normally. Result: the saved NBT only covers the arch profile itself, and stamping leaves mountain rock in the corners alone. Interior air inside the arch *is* captured, so the stamp still carves the walkable volume when placed underground.

### Why a ship filter

`StructureTemplate.placeInWorld` calls `level.setBlock` directly, which VS mixins route to the ship's voxel storage when the position lands inside an active ship. If `TunnelGenerator.fillRenderDistance` processes the chunk the train is currently in, the stamp's air cells would wipe carriage wall/floor voxels — manifesting as missing carriages after the train rolls on. `VSShipFilterProcessor` is a `StructureProcessor` registered on the `StructurePlaceSettings` that drops any template block whose target world position is currently ship-managed, matching the `VSGameUtilsKt.getShipObjectManagingPos` guard the procedural paint already has.

### Fallback chain

Both `TunnelTemplate.placeSectionAt` and `TunnelTemplate.placePortalAt` try `TunnelTemplateStore.get` first; on miss they call into `LegacyTunnelPaint.paintSection` / `paintPortal`, which run the v0.23.0 procedural code path column-by-column. Missing or malformed NBT never leaves a hole — you get the default stone-brick tunnel unchanged.

## Approach cutting — 20-block open trench

For every non-tunnel X column within `APPROACH_MARGIN = 20` of a tunnel column (on either side), the generator paints an **open cutting**: floor extension + 13-wide × 15-tall air clear from `floorY + 1` up through `ceilingY + 4`. No walls, no roof — the trench is meant to read as "the train carved its way out of the hillside right up to the portal face". Pyramid portals always have open sky over them regardless of hill shape.

Approach paint remains procedural — never templated, never stamped. Qualification is precomputed once per chunk over `[chunkMinX − 20, chunkMaxX + 20]` (56 X columns, 6 block reads each) then consulted via array lookup per column.

## Sea-lantern wall lamps

Baked into the default `tunnel_section` model — every 10-block section has a lantern pair at `y = railY + 2` (walking eye height) on both `wallMinZ` and `wallMaxZ` at its leftmost column. Stamping sections end-to-end gives the original "lantern every 10 world blocks" cadence automatically. Players who save a custom section template without lanterns lose them; players who add extra lights at other Y/Z positions get those too. Portal and approach cutting get no lamps — tunnel section only.

## Underground-material qualification

`TunnelPalette.isUndergroundMaterial(BlockState)` accepts:

- **Stone family** — `BlockTags.BASE_STONE_OVERWORLD` (stone, granite, diorite, andesite, deepslate variants), `DEEPSLATE_ORE_REPLACEABLES`, `STONE_ORE_REPLACEABLES`
- **Dirt family** — `BlockTags.DIRT` (dirt, coarse dirt, rooted dirt, podzol, grass-block subsoil)
- **Common overworld fill** — `minecraft:tuff`, `minecraft:gravel`, `minecraft:clay`, `minecraft:sandstone`, `minecraft:red_sandstone`
- **Clay-based biomes** (via `isClayFamilyMaterial` helper) — `minecraft:terracotta` + all 16 colored variants (badlands layers), `minecraft:red_sand`, `minecraft:mud`, `minecraft:packed_mud` (mangrove swamps)
- **Ores** — coal / iron / copper / gold / redstone / lapis / diamond / emerald tags

Any air, fluid state, leaves, wood, plants, or un-recognised block disqualifies. Modded biomes with custom surface blocks aren't covered — a future `dungeontrain:underground_material` tag will let datapacks inject their own.

## Chunk scheduling

Same deferred pattern as [track-gen](Feature-Track-Generation#two-async-paths-feed-one-fifo-queue) with its own parallel queue on `TrainTransformProvider`:

- **`TunnelChunkEvents.onChunkLoad`** — enqueues chunks whose Z range intersects the 13-wide tunnel span onto `provider.getPendingTunnelChunks()`
- **`TrainTickEvents` tunnel drain** — every 10 ticks at phase offset 2 (track-fill uses 5, block-clear uses 0 — three heavy passes never collide on a single 10-tick cycle), drains up to `CHUNKS_PER_SCAN_BUDGET = 1` chunk via `TunnelGenerator.fillRenderDistance`
- **View-distance sweep fallback** — catches chunks loaded at spawn time that never re-fire `ChunkEvent.Load`; `Z_CHUNK_MARGIN = 2` covers the wider tunnel corridor (track corridor only needed 1)

Per-chunk cost worst case after v0.29.0: a handful of `StructureTemplate.placeInWorld` stamps (each ~1800 `setBlock` calls for a 10×14×13 template) plus procedural approach paint. Comparable to the pre-v0.29 per-column path. `hasChunkAt` guards and the `sectionChunksLoaded` 2×2 loaded-chunks check prevent force-loading neighbours.

## Config

Per-world server config: `<save>/serverconfig/dungeontrain-server.toml` → `generateTunnels = true|false` (default `true`). Sibling to the existing `generateTracks`. Turning off stops new tunnel generation; already-placed tunnels stay in the world.

## Files

- [`TunnelGenerator.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelGenerator.java) — qualification, run detection, template stamp dispatch, tick-drained fill loop
- [`TunnelTemplate.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelTemplate.java) — `placeSectionAt` / `placePortalAt` with mirror handling + procedural fallback
- [`TunnelTemplateStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/TunnelTemplateStore.java) — NBT read/write cache under `config/dungeontrain/tunnels/`
- [`TunnelEditor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/TunnelEditor.java) — editor plots, `enter` / `save` / `exit` / `plotContaining`
- [`VSShipFilterProcessor.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/VSShipFilterProcessor.java) — `StructureProcessor` that drops ship-managed positions during stamping
- [`LegacyTunnelPaint.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/LegacyTunnelPaint.java) — the v0.23.0 per-column paint, now the fallback path + editor preview painter
- [`TunnelGeometry.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelGeometry.java) — derived layout record (`floorY`, `ceilingY`, `airMinZ/MaxZ`, `wallMinZ/MaxZ`, `centerZ`, `railY/ZMin/ZMax`)
- [`TunnelPalette.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelPalette.java) — block-state constants + `isUndergroundMaterial` + `isClayFamilyMaterial`
- [`TunnelChunkEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TunnelChunkEvents.java) — `ChunkEvent.Load` enqueue
- [`TrainTickEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainTickEvents.java) — tunnel-fill drain at phase offset 2
- [`TrainTransformProvider.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) — `tunnelFilledChunks` + `pendingTunnelChunks` sets
- [`EditorCommand.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/EditorCommand.java) — `/dungeontrain editor` subtree; routes `tunnel_` prefix to `TunnelEditor`
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `generateTunnels` toggle

## Probe-and-confirm worldgen path (v0.83.0)

**Since:** [v0.83.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.83.0) — [PR #119](https://github.com/bh679/dungeon-train-mc/pull/119)

The runtime FIFO drain that paints tunnels per-tick was joined in PR #119 by a **probe-and-confirm** path that runs at chunk-gen time. Two-stage:

1. **Probe** — at chunk-gen time, sample a single column at `(worldX, ceilingY+5/+6, centerZ)` to decide whether the chunk's corridor span is underground. Cheap (one block read; non-blocking via `level.hasChunkAt(pos)` early-return).
2. **Confirm** — if the probe says yes, the chunk's corridor columns are painted as tunnel using the existing `LegacyTunnelPaint.paintTunnelColumnWorldgen` path.

The probe-and-confirm split means most chunks pay only one block read at gen time; only chunks the train actually flies into a mountain through pay the full paint. This eliminated the 2.5 s TPS spikes the old all-runtime path produced when the train hit heavy rock.

The probe uses a non-blocking chunk read — if the chunk holding the probe samples isn't yet at FULL status, `isColumnUnderground` returns `false` (treat as above-ground) rather than blocking on chunk generation. The chunk re-enqueues itself on load via `TunnelChunkEvents` and gets a second probe pass then.

Per-phase timing diagnostic: `fillRenderDistance` now logs separate timing for "drain pending" vs "scan", so it's easy to tell from a `[DungeonTrain] fillRenderDistance ship=… drained=N (pending=A scan=B)` line whether time is going into already-queued work or into newly-discovered chunks.

## Save-busy infinite-loop fix (v0.83.0)

**Since:** [v0.83.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.83.0) — [PR #119](https://github.com/bh679/dungeon-train-mc/pull/119) (commit `83ca6fd`)

The save-busy defer (introduced in v0.68.1, see Known Concerns) had a latent bug: a chunk that was perpetually save-busy (e.g. autosave overlapping with our paint window indefinitely) would re-enqueue itself on every drain pass, causing the pending-drain loop to spin without making progress. PR #119's fix bounds the per-tick drain at `MAX_DRAIN_PER_TICK` regardless of how many save-busy chunks defer — the loop processes its budget and yields, instead of busy-looping looking for non-busy chunks.

If you see `[DungeonTrain] fillTunnelRenderDistance` debug lines repeating with the same `pending.size` count over many ticks, that's the symptom this fix addressed.

## Known concerns / follow-ups

- **~~`ConcurrentModificationException` on chunk save under heavy paint load~~ — mitigated in v0.68.1, hardened in v0.83.0.** `TunnelChunkEvents` subscribes to NeoForge's `ChunkDataEvent.Save` and records the `nanoTime` of each save in a `ConcurrentHashMap`. `TunnelGenerator.fillRenderDistance` checks `isSaveBusy(chunkKey)` before painting; chunks whose most recent save fired within 2.5 s defer (re-enqueued on the pending path, skipped on the corridor sweep) and resume on the next fill tick. The underlying race is upstream — likely the vanilla heightmap update path mutating chunk-root NBT while IOWorker iterates it — and we cannot patch it from this mod, but stopping our paint during the IOWorker race window has held across multiple dev-client soak runs with zero CME. v0.83.0 ([PR #119](https://github.com/bh679/dungeon-train-mc/pull/119)) added the bounded-drain fix above so the save-busy defer no longer creates an infinite loop. See [PR #92](https://github.com/bh679/dungeon-train-mc/pull/92) for the original mitigation rationale.
- **"Can't keep up!" server-thread stalls** (2–4 s) during initial chunk burst on fresh train spawn over heavy-rock terrain. Mitigated by the 1 chunk / tick budget but still visible.
- **Cross-chunk section misalignment for runs > 56 cols.** Runs wider than the qualified window straddle multiple chunks; chunks that don't see `runStart` derive section alignment from the window edge, so section boundaries can misalign at chunk crossings for very long tunnels. Visible but rare.
- **No clearing ahead of train past entrance.** If the train is spawned *inside* a mountain, the initial carve uses `clearBlocksAhead`'s narrow 5-wide AABB while the tunnel paint catches up. Tunnel fill rate is 1 chunk/tick; creative-flight can outpace it briefly.
- **Modded biomes unsupported.** Only vanilla surface blocks qualify. A modded "crystal caverns" biome with custom stone would need its blocks added to `TunnelPalette` or (future) a `dungeontrain:underground_material` block tag.
