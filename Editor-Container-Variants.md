# Container variants

A container variant fills a chest, barrel, hopper, dispenser, or shulker with
rolled loot when the carriage spawns. You set up the pool of possible items
with weights; the spawner rolls actual contents at spawn.

Use this for treasure rooms, supply caches, decorative shelves with surprise
items — anywhere you want a chest to feel hand-stocked but different on every
car.

## The C key

Tap **C** while looking at any container block: chest, trapped chest, barrel,
dispenser, dropper, hopper, shulker box — any block with an inventory.

Same plot rule as everything else: works inside any editor plot.

## The variant menu

The panel anchors flat against the block's face. The header shows the
container's position. Below, each entry in the pool is listed: item icon,
name, count, and weight.

Toolbar buttons:

| Button | What it does |
|---|---|
| **Add** | Append the item in your hand. Count comes from the held stack; weight starts at 1. |
| **min** | Click `+1`, shift-click `-1`. The minimum number of slots filled at spawn. |
| **max** | Click cycles forward through `0, 1, 2 … 64, all`. Shift-click reverses. The maximum number of slots filled. Shown as `N / containerSize`. |
| **Clear** | Drop the entire pool. The container in the world stays as it is. |
| **X** | Close the menu. |

Per-entry cells (right to left on each row): **× remove**, **w weight**, **x
count**, item name.

| Cell | What it does |
|---|---|
| **x N (count)** | Click `+1`, shift-click `-1`. The largest stack size this entry can roll — the actual size lands between 1 and this number. |
| **w N (weight)** | Click `+1`, shift-click `-1`. Proportional weight when picking which entry fills a slot. |
| **×** | Remove this entry. |

## How fills roll at spawn

When a container spawns, three picks happen, all tied to the world seed:

1. **How many slots fill** — a random number between `min` and `max` (capped
   at the container's real slot count).
2. **Which slots fill** — random positions inside the container.
3. **What goes in each slot** — pick an entry from the pool weighted by `w`,
   then roll a stack size between 1 and the entry's `x`.

Same world + same carriage position = the same chest contents, every time.

## Empty slots and sparse fills

Two ways to get empty slots:

- **Lower max** — set max to a small number so most slots stay empty.
- **Add air as an entry** — `Add` with an empty hand, then crank that entry's
  weight high. A pool of `diamond × 1 + air × 5` rolls air five times more
  often than diamond, so a few slots glint among lots of empty.

## Where container variants work

Container variants work inside any editor plot — carriages, parts, contents,
tracks, pillars, tunnels. Same `C` key, same menu, same rolls.

## Limitations

- **No enchantments, custom names, or special item data.** Pool entries are
  item + count + weight only — roll a plain Diamond Sword and stop there.
- **The count is a maximum, not a range.** You can't say "between 16 and 64"
  for one entry — only "up to 64."

## Recipes

| Goal | Steps |
|---|---|
| **A treasure chest with 1–3 valuable items** | Place a chest. Tap `C`. **Add** with each treasure held. Set **min = 1**, **max = 3**. |
| **A cluttered cargo barrel that's mostly empty** | Tap `C`. **Add** crates, bottles, etc. **Add** with an empty hand and crank that entry's weight to 10. Set **max = all**. |
| **A barrel always full of wheat** | Place a barrel. Tap `C`. **Add** wheat. Set **min = all** and **max = all**. |
| **A dispenser that fires random arrows or fire charges** | Place a dispenser. Tap `C`. **Add** arrows. **Add** fire charges. **min = 1**, **max = all**. |

## See also

- [Templates](Editor-Templates) — the saved geometry container variants live inside.
- [Block variants](Editor-Block-Variants) — the same idea, but for blocks instead of items.
- [Commands](Editor-Commands) — every slash command, in one place.
