# World disintegration — repeating Void & End bands

**Since:** v0.347.0 — [PR #533](https://github.com/bh679/dungeon-train-mc/pull/533) — initial repeating Overworld → Void → End-islands → Void cycle: real End terrain + chorus plants, End sky / fog / clouds, enderman-only spawns

**Updated:** v0.352.0 — [PR #541](https://github.com/bh679/dungeon-train-mc/pull/541) — the void + End sections now stay **day-lit** (a constant "End daylight" lightmap retint) instead of darkening at night

As the train travels, the world periodically breaks apart into a repeating cycle — **Overworld → Void → End islands → Void → (repeat forever)** — anchored to a fixed block distance from spawn. The train rides level through the whole thing; only its bed and rails survive the void.

## The cycle

The phases tile forever along +X from `disintegrationStartBlocks`, and every cycle starts in the overworld (so the player spawns in normal terrain):

| Phase | What you see |
|---|---|
| **Overworld** | normal terrain |
| fade | the world erodes — terrain and the track's support pillars break apart, lower blocks first |
| **Void** | empty space; the floating track suspended in it, the sky / fog turned to the End |
| fade | floating End-stone islands fade in |
| **End islands** | real End world-gen — islands + chorus plants |
| fade → **Void** → fade | the islands dissolve back to void, then the overworld reforms and the cycle repeats |

Phase lengths are config-driven (default 500 blocks each).

## Real End terrain

The islands aren't an approximation — they are generated from the **actual End noise router** (`final_density`: the 2D `end_islands` function + the 3D `BASE_3D_NOISE_END` + the End vertical slide), **trilinearly interpolated per block exactly like the End's `NoiseChunk`** (sampled at the End's `8 × 4` noise-cell grid), then translated onto track level so they keep their real shapes and gaps. Chorus plants are grown by vanilla's `Feature.CHORUS_PLANT`, and only where the End biome at the sampled column is `end_highlands` — vanilla's own chorus distribution, so they cluster in patches instead of blanketing every island.

### Biome labels across a vanilla End piece and its void (v0.1649.0)

[PR #2469](https://github.com/bh679/dungeon-train-mc/pull/2469). A **vanilla** piece of a layout (the `end:vanilla:1200` opener of lap 1's joined band) is no longer one `the_end` label end to end: it runs [`VanillaEndSequence`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaEndSequence.java) — **Small End Islands over the first third** (the island stamp is thinned to about a third of its fill, no chorus, no End cities), then **End Highlands** (full islands, chorus and cities as vanilla gates them), with a seed-stable coherent-noise seam about a twelfth of the piece wide. `WorldGenCycle#endPieceProgress(x, pass)` is the 0..1 position inside the piece's core (clamped in the fades); the label (`EndCoreBiomes#biomeAt`), the stamp fill (`DisintegrationFeature`), the chorus gate and `BandEndCityStructure` all read the same stage, so what the F3 label says and what grows agree.

The **void reads an End biome at every height**. The forced End label used to stop at sea level and at the island core, so falling off an island below Y 63, or crossing the void holds either side of the islands, flipped the label to the overworld pick. `WorldGenCycle#isEndVoid` (the overworld fully eroded: both void holds, the island fades and the core) is now decided ahead of the sea-level gate in `BandBiomeDecision`; there is no ground in those columns, so there was no cave biome to keep. Off the islands this reads like vanilla's gaps between outer islands: Small End Islands, End Barrens or End Midlands by position. Only chunks generated after the change are affected; already-generated End chunks keep their baked labels.

**The stamp and the track bed no longer depend on an overworld label being in the chunk** ([PR #2476](https://github.com/bh679/dungeon-train-mc/pull/2476), v0.1653.0). Both features ride on `#minecraft:is_overworld` (`track_bed_overworld.json`), and vanilla's `applyBiomeDecoration` keeps only the biomes its biome source lists, so once the void labelled every height End, a chunk deep inside a vanilla piece had no biome left to place features from and generated as bare void with no track (v0.1649.0 / v0.1650.0; the BoP piece is copied in by `EndBandInlineTerrain`, not stamped, and was fine). Attaching the features to End biomes in the datapack does nothing, because a feature of a biome outside `possibleBiomes()` is never indexed for the dimension. Instead [`EndBandFeatureFallback`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/EndBandFeatureFallback.java) runs from the tail of `ChunkGeneratorDecorationMixin`: the mixin notes whether the loop *placed* the island stamp and the track bed (reached is not enough: a chunk beside an overworld-labelled neighbour is reached off that biome and then fails vanilla's biome check at its own End-labelled origin), and on an overworld chunk touching End-void columns places whichever it did not, seeded as the loop would at the top-layer step. On the same seed the result is block-identical to the pre-#2469 stamp.

The **BoP piece** (`end:bop:2000`) labels and samples Biomes O' Plenty's End — End Wilds, End Reef, End Corruption among the vanilla End biomes — through DT's own [`BopEndBiomeSource`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/BopEndBiomeSource.java), which reproduces TerraBlender's End rule itself (main-island radius, erosion zones, one `LayeredNoiseUtil.biomeArea` per zone from TerraBlender's registered End biomes and configured sizes). Before #2469 it delegated to a fresh `TheEndBiomeSource`, and WorldWeaver's `TheEndBiomeSourceMixin` answers BetterEnd biomes from every instance before TerraBlender's mixin runs, so the whole second half showed one BetterEnd biome. `BopEnd` logs a one-line outer-field census at boot (`BoP End layout ready; outer-field sample: {…}`), and `/dungeontrain debug overworld-laps` prints a per-piece label census (`End pass N (STYLE): x=a..b labels={…}`).

## Atmosphere & mobs

- **Sky, fog and clouds** crossfade to the End over the void + End stretches and back (client-side, repeating with the cycle).
- **Lighting** crossfades to constant **End daylight** alongside the sky, so the End sections no longer darken at night — surfaces stay lit and shaded faces / undersides glow flatly like the real End. Cosmetic and per-player (a lightmap retint), so it doesn't change actual light levels or spawning.
- Only **endermen** spawn inside the broken bands; ambient non-enderman spawns are cancelled (the train's own scripted spawns are untouched).
- The bed + rails are preserved so the [train](Feature-Train) stays rideable; the [support pillars](Feature-Track-Generation) erode and break apart into the void below.

## Configuration

`config/dungeontrain-common.toml` → `[worldgen]`:

| Key | Default | Meaning |
|---|---|---|
| `disintegrationEnabled` | `true` | master toggle |
| `disintegrationStartBlocks` | `0` | blocks from spawn (world X=0) where the pattern is anchored |
| `disintegrationFadeBlocks` | `120` | length of each transition fade |
| `disintegrationVoidHoldBlocks` | `500` | length of each pure-void phase |
| `disintegrationEndHoldBlocks` | `500` | length of the End-island phase |
| `disintegrationOverworldHoldBlocks` | `500` | length of the overworld phase between repeats |

One cycle = `overworldHold + 4 × fade + 2 × voidHold + endHold`. The anchor is measured in **blocks from spawn**, independent of carriage size or train position. Changing any value only affects chunks generated afterwards.

## Implementation

- **`Disintegration`** — pure, unit-tested band math: the periodic `middleRamp` (erosion + End sky/fog intensity) and `endRamp` (End-island fill), the deterministic erosion noise, and the island density thresholds.
- **`DisintegrationFeature`** — worldgen feature (`top_layer_modification`): stamps the interpolated real-End islands and grows chorus.
- **`WorldDisintegrationEvents`** — `ChunkEvent.Load` erosion that runs **after all decoration** (so trees that spill in from neighbouring chunks are cleaned up too), preserving End stone / chorus / bed / rails and removing orphaned block entities.
- **`DisintegrationBand`** — resolves the band anchor + per-X ramps from config; **`BandMobSpawnEvents`** — the enderman-only rule; **`BedrockFloorEvents`** — drops the bedrock floor per column in void phases.
- Client: **`ClientVoidBand`** + **`VoidSkyRenderer`** / **`VoidSkyEvents`** + a `LevelRenderer` mixin (End-sky overlay, fog darkening, cloud suppression) + **`LightTextureEndBandMixin`** (the constant-daylight lightmap retint — pins `getSkyDarken` toward noon and lifts each lightmap cell toward the End tint, both scaled by the band intensity).

## Sable compatibility

The train's carriages are [Sable](Compatibility) sub-levels and are untouched by the erosion — only the surrounding overworld terrain and the level bed/rails are affected — so the train rides through the void and End stretches normally. Erosion writes go through raw chunk-section stamps (the same Sable-safe path as the [bedrock floor](Feature-Track-Generation)), not `Level.setBlock`.

## Known limitations

- **Lighting is a client-side approximation.** The End sections are pinned to constant "End daylight" by retinting the rendered lightmap per-player (so they no longer darken at night), but it's cosmetic — the stored block/sky light is unchanged, so it doesn't affect mob spawning, and dedicated shader packs that replace the vanilla lightmap bypass it. True dimension-level End lighting (real skylight-free flat ambient) would still mean routing the train through an End-lit dimension segment — a separate, larger change.
- **No End cities or gateways.** Only End terrain + chorus plants are generated; multi-chunk structures aren't grafted in.
- **Generated chunks are fixed.** Changing the config only affects newly-generated chunks; already-generated terrain keeps whatever state it had.
