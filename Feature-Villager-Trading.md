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
- **Weapons, tools, armor, shields and elytras** skip the two rules above: DT prices them from
  their stats ([`GearValueFormula`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/GearValueFormula.java)).
  Max durability above the item's normal adds half of what it would by the formula's square root
  (`EXTRA_DURABILITY_SHARE`, [PR #3644](https://github.com/bh679/dungeon-train-mc/pull/3644)): a
  sword at 4× its normal max is worth 1.5× a plain one, not 2×. Elytras are set prices
- Payout ladder: villager's buy-item → **emeralds** → **emerald blocks** when one input item
  exceeds a stack of the payout; payout items the villager itself trades are valued at the
  **villager's own exchange rate**
- Payouts are 75% of value (merchant margin, `result_multiplier`)

**Exemptions & buy-back:** emeralds/emerald blocks and items the villager *buys* are refused
(they belong to the real trade rows). The villager's **own stock buys back at its value, capped
at 10% under its live (discount-adjusted) sell price** — so gossip/hero discounts can never be
looped into profit, but returns are always possible. Since Trade Everything 0.14.0 the villager
pays whichever of the two is lower; before that it always paid the 90% buy-back, which is how a
librarian (who sells a bookshelf for 9 emeralds) paid 8 emeralds for one.

**Emerald blocks as currency:** clicking an emerald-priced trade row breaks just enough
emerald blocks in your inventory to cover the cost; change stays as emeralds.

**Space-bar refill** (Trade Everything 0.4.0, DT [v0.593.0](https://github.com/bh679/dungeon-train-mc/pull/1016)): pressing **space** in the villager screen puts the last item traded through the Trade Anything slot back into it — as many as you are carrying, up to a full stack. It is the repeat-trade shortcut vanilla gives its own trades, which the synthetic slot cannot reuse: vanilla matches the offer's `ItemCost` against the inventory, and an empty synthetic slot advertises a deliberately unmatchable barrier placeholder, so vanilla finds nothing to move. The client instead replays the two clicks a player would make by hand (`PICKUP` source → `PICKUP` onto payment slot 0), so every mutation stays on the ordinary server-validated `ServerboundContainerClickPacket` path — no custom packet, no server-side counterpart. **Client-side only:** on a server it works for players who have the mod installed; vanilla clients keep filling the slot by hand. The handler claims space only when nothing is focused, so a Tab-focused trade button still treats space as "activate".

**Obsidian** (Trade Everything 0.5.0) is pinned at 4 sixteenths — 4 obsidian to one emerald's worth. It previously had no override and no crafting recipe, so it fell through to the `COMMON` default of 1 sixteenth, quoting 22 obsidian per emerald; the new value lines it up with shipped peers like `quartz` and `amethyst_shard`.

**Bookshelves** (Trade Everything 0.14.0, DT [PR #1758](https://github.com/bh679/dungeon-train-mc/pull/1758)) trade **four for 1 emerald**. DT values one at 5.5 sixteenths — set in 256ths (88) through `TradeEverythingApi.setItemOverride256ths`, because no whole sixteenth quotes a 4 → 1 row (5 gives 9 → 2, 6 gives 11 → 3; the pricer skips a batch that rounds away more than 10%). A villager that pays in goods pays the same value in those goods — a librarian gives 4 paper per shelf. This raised DT's Trade Everything floor to 0.14.0.

**Televisions** (DT [PR #3543](https://github.com/bh679/dungeon-train-mc/pull/3543)) trade **two for 1 emerald**. DT values one at 171/256 of an emerald (`TradeEverythingBridge.TELEVISION_VALUE_256THS`), half an emerald after the payout margin. Before this, Trade Everything priced a TV from its recipe, which includes a diamond.

**Hand-set villager stock** (DT [PR #1760](https://github.com/bh679/dungeon-train-mc/pull/1760)). With buy-back now a ceiling, things villagers sell pay their *value* — and most default to next to nothing (a 36-emerald bell sold back for about a twentieth of an emerald). `TradeEverythingBridge.VILLAGER_STOCK_VALUES_256THS` sets nine by hand; prices are emeralds each, after the 75% margin:

| Item | Price | Row at an emerald-paying villager |
|---|---|---|
| Bell | 2 | 1 → 2 |
| Name tag | 1 | 1 → 1 |
| Globe banner pattern | 1 | 1 → 1 |
| Iron chestplate | 5 | 1 → 5 |
| Leather tunic | 3 | 1 → 3 |
| Ender pearl | 2 | 1 → 2 |
| Item frame | 0.4 | 5 → 2 |
| Empty map | 0.5 | 2 → 1 |
| Blue ice | 0.3 | 7 → 2 |

Gear prices are for an undamaged item; worn gear scales down. Blue ice is valued at 0.30 but 7 → 2 is the first batch inside the pricer's 10% rounding tolerance. Other villager stock (the rest of the iron and leather armour, clocks, saddles, wandering-trader goods…) still pays its default value.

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

## Riding Trader prices: emeralds and emerald blocks (v0.2215.0, [#3112](https://github.com/bh679/dungeon-train-mc/pull/3112))

A Riding Trader listing can ask an emerald **price** beside its item ask rows, up to 4,608 emeralds
(8 slots x 64 emerald blocks).

- **Setting it:** putting emeralds or emerald blocks in an ask slot sets the price. Scrolling changes
  it, stopping at what fits in the free slots (scrolling up never lowers it).
- **Shown as real stacks:** up to 64 emeralds, then 64-block stacks, the remaining blocks, then the
  loose emeralds ([`EmeraldPrice`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/trader/consign/EmeraldPrice.java)).
  The buyer sees them as ghosts in the payment slots.
- **Paying:** any mix of emeralds and emerald blocks that adds up pays. Item rows must still match
  stack for stack ([`PaymentCheck`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/trader/consign/PaymentCheck.java)).
  More money or extra stacks is an overpay; less is an offer. Ghost fill uses the shown kind and
  falls back to the other kind at the same value.
- **The fee is separate:** only the seller pays the Riding Trader's listing fee, taken straight from
  the inventory by value (emerald blocks accepted, change given back). A refunded fee comes back as
  blocks past a stack.
- **Relay:** dp-relay stores `price` and checks payment by value (`paysPrice`); a price that does
  not fit beside the asked stacks is refused with `bad_price`. An older mod sees a priced listing as
  note-only and can still send offers. Packet change: `PROTOCOL_VERSION` 238.

## Notes

- Offers are pre-baked once per villager (`dungeontrain_trades_rerolled` tag) — no restock.
- Synthetic Trade Anything offers grant **no villager XP**, never persist to NBT, and never
  trigger restock.
- Trade Everything is currently **bundled** (jarJar) while its Modrinth/CurseForge listings
  await approval; it will later become an external required download like AIN/AIS/PMOB/ECP.
