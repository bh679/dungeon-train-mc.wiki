# Block variants

A block variant turns one block inside a template into a random pool. Instead
of saving "this position is always glass," you can say "this position rolls
glass, stained glass, or iron bars" — every carriage that spawns from the
template gets a different roll, but the same world always shows the same roll
at the same spot.

Use this for windows, decor, accents — anywhere you want the train to feel
hand-built across many cars without authoring more templates.

## The Z key

Block variants are authored with one key: **Z**.

- **Hold `Z` + right-click a block** — appends the block in your hand to that
  position's pool. Hold an empty hand to add an *empty space* entry (see below).
- **Tap `Z`** while looking at a marked block — opens the variant menu against
  the block's face.

Both work inside any editor plot.

## The variant menu

Tapping `Z` opens a panel anchored flat against the block's face. The header
shows the block's position. Below, each entry in the pool is listed with its
block icon, name, and weight.

Toolbar buttons:

| Button | What it does |
|---|---|
| **Add** | Append the block in your hand to the pool. Empty hand adds an empty-space entry. |
| **Copy** | Drop a *variant clipboard* item into your hotbar — see [Lock groups](#lock-groups). |
| **Lock** | Mark this block as part of a lock group. Click cycles through lock numbers. |
| **Remove** | Toggle remove-mode — each entry shows a red `×` you can click to delete it. |
| **Clear** | Drop the whole pool. The block in the world stays as-is. |
| **X** | Close the menu. |

Click an entry's name to **preview** that variant in place. Handy for picking
which option looks right against the rest of the template.

## Empty space (the "air" entry)

Add an entry with an empty hand and the pool gets an *empty space* entry — it
rolls as air at spawn. A pool of glass + glass + empty space picks glass two
times out of three and leaves a gap the third time, perfect for windows that
are sometimes open or roofs that occasionally show sky.

The action bar confirms with `(empty-space)` and the entry shows as `nothing`
in the list.

## Lock groups

Lock groups make several blocks share the same random pick — so every corner
of a window rolls the same colour of stained glass, every plank in a row
matches, etc.

1. Open the variant menu on the first block. Click **Lock** — the lock cycles
   to a new number (e.g. `1`).
2. Click **Copy** — a *variant clipboard* item appears in your hotbar. It
   looks a lot like a vanilla command block.
3. Place the clipboard at another position in the plot. That position joins
   the same lock group — same pool, same number.
4. At spawn, every block in the group rolls the same variant, every time.

Locked blocks show their lock number on every face while you're in the plot,
so you can tell at a glance which blocks belong together.

## The particle outline

Every block with a variant pool shows a soft white sparkle outline in the
world, visible up to 24 blocks away. Lets you see at a glance which positions
have variants and which don't.

Breaking a marked block in creative removes its variant pool automatically —
no orphan sparkles.

## Where block variants work

Block variants work in every editor plot — carriages, parts (floor / walls /
roof / doors), contents, tracks, pillars, tunnels. Same `Z` key, same menu,
same behaviour.

## Recipes

| Goal | Steps |
|---|---|
| **A window that's sometimes open** | Place glass. Hold `Z` + right-click with an empty hand → adds the empty-space entry. Spawn → 50/50 glass vs gap per carriage. |
| **A roof that rolls a few wood types** | Place oak planks. Hold `Z` + right-click with spruce planks in hand. Tap `Z`, then **Add** with birch planks held. Now each carriage rolls oak, spruce, or birch. |
| **All four corners of a window match** | Tap `Z` on corner A → **Lock** → **Copy**. Place the clipboard at corner B, then C, then D. All four corners now share one pick. |
| **A pattern of decorative blocks across many cars** | Build the pattern with block variants per position. Use lock groups for any blocks that need to match each other. |

## See also

- [Templates](Editor-Templates) — the saved geometry block variants live inside.
- [Container variants](Editor-Container-Variants) — the same idea, but for chests and item pools.
- [Commands](Editor-Commands) — every slash command, in one place.
