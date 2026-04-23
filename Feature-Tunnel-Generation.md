# Auto-generating stone-brick tunnels through thick terrain

**Since:** [v0.23.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.23.0) — [PR #29](https://github.com/bh679/dungeon-train-mc/pull/29) — stone-brick tunnel with stepped arched roof, stepped pyramid portals at each entrance/exit, 20-block open-trench approach cutting so portals frame against sky, and sea-lantern lamp stations every 10 blocks on the walls
**v0.26.0** — [PR #35](https://github.com/bh679/dungeon-train-mc/pull/35) — tunnel overwrites are silent: no container spill when the generator replaces mineshaft / village / stronghold block-entities

Wherever the train's +X corridor runs under **2+ blocks of natural underground material**, a proper stone-brick tunnel auto-generates: walls, arched ceiling, floor extension. Each entrance and exit gets a stepped pyramid portal on top and a 20-block open cutting on the non-tunnel side so the portal always reads against open sky instead of being buried in the hillside. Mirrors the [track-gen](Feature-Track-Generation) chunk-driven async pattern — per-train cache, deferred paint, 1 chunk/tick budget, phase-offset from `clearBlocksAhead` and the track drain.

## Detection — "is this column underground?"

For every X column the tunnel corridor crosses, the generator samples **6 blocks directly above the would-be tunnel ceiling** (`y = ceilingY + 1` and `y = ceilingY + 2`, at `z = trackZMin`, `trackCenterZ`, `trackZMax`). All 6 must be [natural underground material](#underground-material-qualification). If any is air / water / plant / wood, the column is disqualified and the tunnel falls back to the pre-tunnel rough carve.

This implements the "at least 2 blocks overhead deep (after digging)" rule — the check is against the *post-dig* ceiling, so a column qualifies only when the rock column is thick enough that cutting the tunnel leaves 2+ blocks of ceiling above.

## Layout (per qualified X column)

Anchored off the existing `TrackGeometry`; derived in `TunnelGeometry.from(g)`.

| Layer | World Y | World Z | Block |
|---|---|---|---|
| Floor extension | `bedY` (= `origin.y − 2`) | `[trackZMin − 3, trackZMax + 3]` (excluding existing 5-wide bed) | `minecraft:stone_bricks` |
| Air interior | `[railY, ceilingY − 1]` | `[airMinZ, airMaxZ]` — 11 wide | `minecraft:air` (rails at `z ∈ {trackZMin+1, trackZMax−1}` preserved) |
| Walls (×2) | `[floorY, ceilingY]` | `wallMinZ = trackZMin − 4`, `wallMaxZ = trackZMax + 4` | `minecraft:stone_bricks` |
| Arched roof | `[ceilingY + 1, ceilingY + 4]` | stepped inward 1 per tier + stair-smoothed outer edges + 5-wide stone-brick apex cap | `minecraft:stone_bricks` + `minecraft:stone_brick_stairs` |

`ceilingY = bedY + 9` — total tunnel depth is 10 blocks floor-to-wall-top, then the arch rises 4 more rows above that. Interior air column in the center is 11 wide × up to 11 tall (8 rectangular + 3 stepped arched).

## Stepped portal pyramid at entrance + exit

The first tunnel-qualified X whose predecessor is non-tunnel gets an **entrance portal**; the last qualified X whose successor is non-tunnel gets an **exit portal**. Both are the same 4-tier stone-brick pyramid sitting on top of the arched roof, overriding the arch's central air at just that column with a solid facade:

| Tier | Y | Half-width | Z span | Outer stairs (facing inward) |
|---|---|---|---|---|
| 0 | `ceilingY + 1` | 5 | `[centerZ − 5, centerZ + 5]` (11 wide) | `centerZ − 6`, `centerZ + 6` |
| 1 | `ceilingY + 2` | 4 | `[centerZ − 4, centerZ + 4]` (9 wide) | `centerZ − 5`, `centerZ + 5` |
| 2 | `ceilingY + 3` | 3 | `[centerZ − 3, centerZ + 3]` (7 wide) | `centerZ − 4`, `centerZ + 4` |
| 3 | `ceilingY + 4` | 2 | `[centerZ − 2, centerZ + 2]` (5 wide apex) | `centerZ − 3`, `centerZ + 3` |

Stairs face **inward** (toward `centerZ`) — same convention used for the arched roof. The pyramid placement runs *after* the arched-roof pass, so the pyramid's solid stonebrick overwrites the arch's middle air at just the portal column. Train passes through the solid portal wall and emerges into the vaulted arched interior.

## Approach cutting — 20-block open trench

For every non-tunnel X column within `APPROACH_MARGIN = 20` of a tunnel column (on either side), the generator paints an **open cutting**: floor extension + 13-wide × 15-tall air clear from `floorY + 1` up through `ceilingY + 4`. No walls, no roof — the trench is meant to read as "the train carved its way out of the hillside right up to the portal face". Pyramid portals always have open sky over them regardless of hill shape.

Qualification is precomputed once per chunk over `[chunkMinX − 20, chunkMaxX + 20]` (56 X columns, 6 block reads each) then consulted via array lookup per column — avoids redundant underground checks.

## Sea-lantern wall lamps

Every `LAMP_SPACING = 10` X columns (globally aligned via `Math.floorMod(worldX, 10) == 0`, same convention as track pillars), a pair of `minecraft:sea_lantern` blocks replace the stone-brick wall at `y = railY + 2` (walking eye height, ~2 blocks above the rails) — one per wall, on both `wallMinZ` and `wallMaxZ`. Light level 15 carries through the whole 11-wide interior. Adjacent tunnels share a unified global grid so lamp X positions don't shift between portals.

Portals and the approach cutting get no lamps — tunnel interior only.

## Underground-material qualification

`TunnelPalette.isUndergroundMaterial(BlockState)` accepts:

- **Stone family** — `BlockTags.BASE_STONE_OVERWORLD` (stone, granite, diorite, andesite, deepslate variants), `DEEPSLATE_ORE_REPLACEABLES`, `STONE_ORE_REPLACEABLES`
- **Dirt family** — `BlockTags.DIRT` (dirt, coarse dirt, rooted dirt, podzol, grass-block subsoil)
- **Common overworld fill** — `minecraft:tuff`, `minecraft:gravel`, `minecraft:clay`, `minecraft:sandstone`, `minecraft:red_sandstone`
- **Clay-based biomes** (via `isClayFamilyMaterial` helper) — `minecraft:terracotta` + all 16 colored variants (badlands layers), `minecraft:red_sand`, `minecraft:mud`, `minecraft:packed_mud` (mangrove swamps)
- **Ores** — coal / iron / copper / gold / redstone / lapis / diamond / emerald tags

Any air, fluid state, leaves, wood, plants, or un-recognised block disqualifies. Modded biomes with custom surface blocks aren't covered in v0.23.0 — a future `dungeontrain:underground_material` tag will let datapacks inject their own.

## Chunk scheduling

Same deferred pattern as [track-gen](Feature-Track-Generation#two-async-paths-feed-one-fifo-queue) with its own parallel queue on `TrainTransformProvider`:

- **`TunnelChunkEvents.onChunkLoad`** — enqueues chunks whose Z range intersects the 13-wide tunnel span onto `provider.getPendingTunnelChunks()`
- **`TrainTickEvents` tunnel drain** — every 10 ticks at phase offset 2 (track-fill uses 5, block-clear uses 0 — three heavy passes never collide on a single 10-tick cycle), drains up to `CHUNKS_PER_SCAN_BUDGET = 1` chunk via `TunnelGenerator.fillRenderDistance`
- **View-distance sweep fallback** — catches chunks loaded at spawn time that never re-fire `ChunkEvent.Load`; `Z_CHUNK_MARGIN = 2` covers the wider tunnel corridor (track corridor only needed 1)

Per-chunk cost worst case: 16 columns × (up to ~2000 tunnel writes OR ~3100 approach writes) = a few thousand `setBlock` calls at `UPDATE_CLIENTS` — comparable to a heavy track-gen chunk. `hasChunkAt` guards on every read/write mean neighbour-chunk work during approach clearing never force-loads an unloaded chunk.

## Config

Per-world server config: `<save>/serverconfig/dungeontrain-server.toml` → `generateTunnels = true|false` (default `true`). Sibling to the existing `generateTracks`. Turning off stops new tunnel generation; already-placed tunnels stay in the world.

## Files

- [`TunnelGenerator.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelGenerator.java) — qualification, per-column paint, arched roof, portal pyramid, approach cutting, tick-drained fill loop
- [`TunnelGeometry.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelGeometry.java) — derived layout record (`floorY`, `ceilingY`, `airMinZ/MaxZ`, `wallMinZ/MaxZ`, `centerZ`, `railY/ZMin/ZMax`)
- [`TunnelPalette.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/tunnel/TunnelPalette.java) — block-state constants + `isUndergroundMaterial` + `isClayFamilyMaterial`
- [`TunnelChunkEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TunnelChunkEvents.java) — `ChunkEvent.Load` enqueue
- [`TrainTickEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainTickEvents.java) — tunnel-fill drain at phase offset 2
- [`TrainTransformProvider.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) — `tunnelFilledChunks` + `pendingTunnelChunks` sets
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `generateTunnels` toggle

## Known concerns / follow-ups

- **`ConcurrentModificationException` on chunk save under heavy paint load.** Non-fatal — one chunk fails to save per occurrence and re-paints on next load. Stack trace lands inside `CompoundTag.write` / `IOWorker.runStore`, suggesting an NBT-serialization race between the server thread's paint writes and the IO-worker thread's snapshot iteration. Surfaces sporadically when the tunnel paint volume coincides with the autosave cadence. Tracked as a follow-up investigation.
- **"Can't keep up!" server-thread stalls** (2–4 s) during initial chunk burst on fresh train spawn over heavy-rock terrain. Mitigated by the 1 chunk / tick budget but still visible.
- **Procedural paint, not model-stamped.** Every tunnel looks the same — the portal pyramid, arched roof, and wall lamps are all hardcoded geometry. Follow-up session will refactor into two editable NBT `StructureTemplate` models (entrance/exit + 10-block tunnel section) managed by the existing `CarriageTemplateStore` pattern, so players can customise tunnel appearance in the in-world editor the same way they already customise carriages.
- **No clearing ahead of train past entrance.** If the train is spawned *inside* a mountain, the initial carve uses `clearBlocksAhead`'s narrow 5-wide AABB while the tunnel paint catches up. Tunnel fill rate is 1 chunk/tick; creative-flight can outpace it briefly.
- **Modded biomes unsupported.** Only vanilla surface blocks qualify. A modded "crystal caverns" biome with custom stone would need its blocks added to `TunnelPalette` or (future) a `dungeontrain:underground_material` block tag.
