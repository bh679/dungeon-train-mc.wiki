# Villager Trading — Trade Anything + beyond-Master progression

**Since:** [v0.504.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.504.0) ([PR #828](https://github.com/bh679/dungeon-train-mc/pull/828))

Two systems shipped together in v0.504.0: the **Trade Anything slot** (powered by the new
companion mod **Trade Everything**, bundled inside DT via jarJar) and **carriage-scaled trade
progression** (DT-side, `difficulty/TradeGearScaler`).

> ⚠️ **Balancing status:** exchange rates and scaling curves are first-pass and under active
> review — values below describe the mechanism, not final tuning.

## The Trade Anything slot (Trade Everything mod)

Every villager (and wandering trader, config-toggleable) gains one extra trade at the **top**
of its list, shown as a chest named *Trade Anything*. Put **any item** in and the offer
rewrites itself live: `N × your item → M × something the villager buys`.

**Pricing** is integer fixed-point in *sixteenths of an emerald*:
- Base value from vanilla rarity (COMMON=1 → 16 items/emerald) with a shipped override table
  (ores, gear materials, uncraftable gear like tridents/saddles/anvil states…)
- **Recipe derivation**: craftable items are worth their cheapest crafting *or smithing*
  recipe, solved recursively at recipe-load time (netherite gear derives from diamond gear +
  ingot + template)
- **Durability** scales value 10%→100% (full at ≥90% durability); **enchantments** add
  `2^(level−1)` per enchant (Sharpness V = 16× Sharpness I); DT values narrative books flat
  via the TE API
- Payout ladder: villager's buy-item → **emeralds** → **emerald blocks** when one input item
  exceeds a stack of the payout; payout items the villager itself trades are valued at the
  **villager's own exchange rate**
- Payouts are 75% of value (merchant margin, `result_multiplier`)

**Exemptions & buy-back:** emeralds/emerald blocks and items the villager *buys* are refused
(they belong to the real trade rows). The villager's **own stock buys back at 10% under its
live (discount-adjusted) sell price** — so gossip/hero discounts can never be looped into
profit, but returns are always possible.

**Emerald blocks as currency:** clicking an emerald-priced trade row breaks just enough
emerald blocks in your inventory to cover the cost; change stays as emeralds.

Config: `config/tradeeverything.json` (rarity values, per-item overrides, multiplier, caps,
recipe derivation, wandering trader). Java API:
`games.brennan.tradeeverything.api.TradeEverythingApi` (value providers, runtime overrides,
payout selectors) — DT's `compat/TradeEverythingBridge` uses it for book pricing.

## Carriage-scaled trade progression (beyond Master)

Train villagers key entirely off **their own carriage** (`positionTier` of the pIdx baked into
their contents tag) — not player progress:

- **Level**: cap = dominant mob weapon stage + 1 (Novice → Master at ~carriage 520 with
  default 20 carriages/tier); spawns at the cap or one below, 50/50
- **Enchants** (from carriage 30): sold gear is stripped and re-enchanted at power
  `15/25/35/45…` (+1 step per 5 tiers, cap 60 — past vanilla's 30-level table by ~carriage 220)
- **Stats**: AIS stats roll for `tier + rand(0..max(1, tier/5))` — shop gear sits slightly
  ahead of the local difficulty curve
- **Costs**: emerald prices grow by the enchant premium (`2^(level−1)` emeralds per enchant —
  the same curve TE values enchants at, so buy and sell prices agree); totals past 64 emeralds
  charge **emerald blocks**
- Sold gear is AIN-named, matching mob gear and chest loot

Config (`dungeontrain-server.toml` → `difficulty`): `villagerTradeScalingEnabled`,
`villagerTradeScalingMinCarriage` (30), `villagerTradeScalingTiersPerStep` (5).

## Notes

- Offers are pre-baked once per villager (`dungeontrain_trades_rerolled` tag) — no restock.
- Synthetic Trade Anything offers grant **no villager XP**, never persist to NBT, and never
  trigger restock.
- Trade Everything is currently **bundled** (jarJar) while its Modrinth/CurseForge listings
  await approval; it will later become an external required download like AIN/AIS/PMOB/ECP.
