# Difficulty scaling — mob gear & villager trades by carriage tier

**Since:** [v0.227.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.227.0) ([PR #279](https://github.com/bh679/dungeon-train-mc/pull/279)) · latest: [v0.290.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.290.0) ([PR #358](https://github.com/bh679/dungeon-train-mc/pull/358))

**[v0.227.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.227.0)** — [PR #279](https://github.com/bh679/dungeon-train-mc/pull/279) — carriage-index-based mob progression: hostile mobs spawned inside train carriages receive tiered armor / weapons / effects based on how far the run has travelled. Original 5-rung data-driven `tiers.json` ladder.
**[v0.230.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.230.0)** — [PR #283](https://github.com/bh679/dungeon-train-mc/pull/283), [PR #284](https://github.com/bh679/dungeon-train-mc/pull/284), [PR #285](https://github.com/bh679/dungeon-train-mc/pull/285) — rolled equipment gets [Adventure Item Names](Feature-Item-Naming) display names + Adventure Item Stats modifiers; the fixed 5-rung ladder is replaced by the **procedural tier curve** (`ProceduralTiers` — smooth material bands from level 1→50 with infinite post-cap effect scaling); progression **pauses when no player is boarded**; buffs are **restricted to hostile (`Enemy`) mobs** — passive carriage animals keep their vanilla/variant gear.
**[v0.255.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.255.0)** — [PR #317](https://github.com/bh679/dungeon-train-mc/pull/317) — mob difficulty **resets on player death** (the tier is computed from `max(travelledCarriageIndex)` across online players, and each player's counter zeroes on death).
**[v0.271.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.271.0)** — [PR #336](https://github.com/bh679/dungeon-train-mc/pull/336) — PlayerMobs scale on the same tier (difficulty-scaled equipment, no potion effects).
**[v0.290.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.290.0)** — [PR #358](https://github.com/bh679/dungeon-train-mc/pull/358) — **villager trade level capped to the mob weapon stage** (see [Villager trade cap](#villager-trade-cap-v02900)).

The train gets harder the further you ride. Every hostile mob that spawns in a carriage rolls armor, a weapon, enchantments and potion effects scaled to a **difficulty tier** derived from how far the furthest-progressed boarded player has travelled this life. As of v0.290.0 the same tier also caps the trade level of carriage **villagers**, so merchant strength tracks the mobs you're fighting. Both default-on and tunable from one config.

## Difficulty tier

The tier is a pure function of the **leader's progress** this life:

```java
// DifficultyProgression
tier = abs( max( travelledCarriageIndex over all online players ) ) / max(1, carriagesPerTier)
```

- [`travelledCarriageIndex`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) is the signed net carriages a player has traversed while boarded (forward `+`, backward `−`), stored per-player in `PlayerRunState` and **reset to 0 on death**. The tier uses the `max` across online players, so a wipe drops difficulty back to the next live leader (or tier 0 when solo). Walking the train backward lowers the tier.
- `carriagesPerTier` (default **20**) sets how many carriages a tier is worth — tier `T` ≈ `20·T` carriages travelled by default. The same value drives the boarding-progress HUD tier and is centralised in [`DifficultyProgression.tierForTravelled`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/DifficultyProgression.java) (one formula shared by the mob applier, the HUD packet, and the villager cap).
- **Tier 0 = vanilla baseline** — [`ProceduralTiers.tierFor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java) returns `null` for tier ≤ 0, so freshly-boarded mobs get no gear, effects, or enchants.

## Mob gear scaling

Eligible mobs ([`Enemy`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/MobDifficultyEvents.java) hostiles, carrying the carriage-contents tag, not loaded from disk) roll their tier once at spawn via [`DifficultyApplier.apply`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/DifficultyApplier.java) and are stamped with a sticky `dungeontrain_difficulty_applied` tag so chunk reloads don't re-roll. Pre-existing NBT equipment is respected — only empty slots are filled. Rolled gear is [AIN](Feature-Item-Naming)-named and AIS-statted, and drops at ~5%.

[`ProceduralTiers`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java) builds the tier from overlapping trapezoidal **material curves** so transitions are gradual rather than stepped. The dominant material by tier:

| Tier | Armor (most likely) | Weapon (most likely) | Armor slot chance | Weapon chance | Enchant chance (max lvl) | New effects |
|---|---|---|---|---|---|---|
| 0 | — none (vanilla) | — | 0 | 0 | 0 | — |
| 1–7 | Leather | Wood | up to ~56% | up to ~70% | up to ~19% | — |
| 8–17 | Leather → Chainmail | Stone | ~64–100% | 100% | ~21–45% | Speed @15 |
| 18–31 | Chainmail → Iron | Iron | 100% | 100% | ~48–83% | + Strength @25 |
| 32–49 | Iron → Diamond | Diamond | 100% | 100% | ~85–100% | + Resistance @35, Fire Res @40 |
| 50+ | Diamond / Netherite | Diamond / Netherite | 100% | 100% | 100% (lvl ≤50) | + Regen @50, Jump @60, Haste @70, Absorption @80, Slow Fall @90 |

- **Per-slot chances** ramp linearly: armor slot `min(1, tier/12.5)`, weapon `min(1, tier/10)`, enchant `min(1, tier/37.5)` with table-level `min(50, tier)`. Golden gear sprinkles in at a constant low weight at every tier as a flavour "rare drop".
- **Effects** layer in at the tiers above and gain `+1` amplifier every 25 tiers, so progression stays meaningful well past netherite gear.
- Armor is skipped for blob/boss shapes (slimes, magma cubes, ghasts, phantoms, dragon, wither) — effects still apply.

## Villager trade cap (v0.290.0)

Carriage villagers with a profession have their trade offers re-rolled at spawn by [`VillagerTrainSpawnEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/VillagerTrainSpawnEvents.java) on a weighted `[1, 5]` curve (Novice common, Master rare). As of v0.290.0 that roll is **capped to the dominant mob weapon material** at the current tier — so a Master villager (the strongest enchanted-gear / mending trades) can't appear until the mobs around them have advanced to diamond:

| Mob weapon stage | Villager max level | Difficulty tier | Carriages (default cpt=20) |
|---|---|---|---|
| none (vanilla) | 1 (Novice) | 0 | 0–19 |
| Wood | 2 (Apprentice) | 1–7 | 20–159 |
| Stone | 3 (Journeyman) | 8–17 | 160–359 |
| Iron | 4 (Expert) | 18–31 | 360–639 |
| Diamond (+ Netherite) | 5 (Master) | 32+ | 640+ |

```java
// VillagerTrainSpawnEvents
newLevel = min( pickLevel(),                                  // same weighted [1,5] roll
                min(5, ProceduralTiers.dominantWeaponStage(tier) + 1) );
```

- The roll itself is unchanged — the cap is a **ceiling**, not a re-scale, so at low tiers most villagers pile up at the cap (e.g. tier 8–17 → mostly Journeyman).
- The cap is **derived from the same weapon curve the mobs use** ([`ProceduralTiers.dominantWeaponStage`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java)), so it stays paired automatically if the curve is retuned.
- Capping a villager to level *N* also trims their offers to the first *N* trade tiers — low-tier merchants sell weaker goods, not just fewer.
- Honours `difficultyEnabled`: with difficulty off, villagers fall back to the full random `[1, 5]` range.
- Sticky like the mob path — a villager tagged `dungeontrain_trades_rerolled` keeps its level across reloads; the cap only applies to **newly-spawned** villagers.

## Configuration

Both knobs live in the `[difficulty]` table of the **server** config (`config/dungeontrain-server.toml`, also editable from *Esc → Mods → Dungeon Train → Config* while in a world — title-screen edits no-op because the server config isn't loaded there):

| Key | Default | Range | Effect |
|---|---|---|---|
| `difficultyEnabled` | `true` | bool | Master switch for mob gear/effects **and** the villager trade cap. |
| `carriagesPerTier` | `20` | `[1, 1000]` | Carriages per tier step. Set to `1` for fast-paced / testing progression (tier == carriages travelled). |

## PlayerMobs

[`PlayerMobGroupSpawner`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/PlayerMobGroupSpawner.java) routes PlayerMobs through the same tier with `applyEffects=false`, so they get difficulty-scaled (and AIN-named / AIS-statted) equipment but no potion buffs.

## Files

- [`DifficultyProgression.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/DifficultyProgression.java) — leader-progress → tier math (`maxTravelledCarriageIndex`, `tierForTravelled`, `currentTier`)
- [`ProceduralTiers.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java) — procedural material/effect curves; `tierFor`, `dominantWeaponStage`
- [`DifficultyTier.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/DifficultyTier.java) — immutable per-tier armor/weapon/effect/enchant spec
- [`DifficultyApplier.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/DifficultyApplier.java) — rolls + applies a tier to a mob (`dungeontrain_difficulty_applied` sticky tag)
- [`MobDifficultyEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/MobDifficultyEvents.java) — hostile-only spawn hook
- [`VillagerTrainSpawnEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/VillagerTrainSpawnEvents.java) — trade re-roll + weapon-stage level cap
- [`PlayerRunState.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) — `travelledCarriageIndex` per-life counter
- [`DungeonTrainConfig.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/config/DungeonTrainConfig.java) — `difficultyEnabled`, `carriagesPerTier`

## Known limitations

- **Hostile-only effects.** Only `Enemy` mobs get the full gear+effects pass; passive carriage animals are untouched (villagers are handled solely by the trade cap).
- **Leader-anchored tier.** Difficulty follows the single furthest-progressed boarded player, not a per-mob or per-region value — in multiplayer everyone fights the leader's tier.
- **Sticky rolls.** Tier is locked at spawn; a mob/villager that spawned at tier 2 stays tier-2 even if the run later climbs. Only newly-spawned entities reflect a higher tier.
- **Villager floor of 1.** The cap never drops a villager below Novice, so profession villagers always trade something even at tier 0.
