[Home](Home) > [Features](Features) > Random Books

# Random Books

Standalone flavour books that spawn in carriage chests as vanilla written books — rolled from a JSON pool at carriage-spawn time, tracked per-player so re-reads don't repeat until everything's been seen.

## Overview

A parallel content track to the [Narrative Lectern](Feature-Narrative-Lectern). Where the lectern delivers long-form ordered narratives one Letter at a time with per-player progression, **Random Books** are short standalone musings that get scattered through carriage loot at varied weights.

Two layers of randomness:
- **Pool layer:** which book file wins the slot (weighted by each book's `weight` field).
- **Variant layer:** which musing within that book is shown (uniform within the book's `variants` array).

A single editor-only placeholder item `dungeontrain:random_book` is the only thing authors interact with. At chest-spawn time, `ContainerContentsRoller.rollItemStack` substitutes it with a stamped vanilla `WRITTEN_BOOK` from the pool. Players never see the placeholder — only the rolled written book sits in the chest.

## Per-player read tracking

Every spawned random book carries an identity tag `(bookBasename, variantIndex)` in `DataComponents.CUSTOM_DATA`. When a player equips the book (hand-held in main or off-hand), a `LivingEquipmentChangeEvent` handler:

1. On first equip of that tuple → mark it seen in `NarrativeProgressData`, do nothing else.
2. On equip of an already-seen tuple → ask `RandomBookFactory.pickUnseenForPlayer` for an alternative, mutate the stack's `WRITTEN_BOOK_CONTENT` and identity tag in place, mark the new tuple seen.

When every variant of every loaded book has been seen, the player's tracking resets silently and the cycle starts over.

Pre-mutation happens on equip (not on right-click to read) because `WrittenBookItem.use` opens the book screen client-side from the local stack before the server's response arrives — mutating later is too late.

## Author workflow

1. Drop a JSON file in `data/dungeontrain/narratives/random_books/<basename>.json`:

   ```json
   {
     "id": "musings_of_faulthurst",
     "title": "Musings of Faulthurst",
     "author": "Faulthurst",
     "generation": 0,
     "weight": 3,
     "variants": [
       "First musing body...",
       "Second musing body...",
       "..."
     ]
   }
   ```

   - `weight` = pool-level rarity vs other books
   - `generation` = vanilla 0–3 (Original / Copy / Copy of Copy / Tattered)
   - Each `variants` entry becomes one chosen-at-spawn book body, auto-paginated to vanilla limits

2. Place `dungeontrain:random_book` into any container variant via the [Container Contents Menu](Feature-Container-Contents-Menu) (C-key editor) or directly in a `<prefab>.json` loot template. Set its `count` and `weight` like any other item entry.

3. `/dungeontrain narrative reload` to pick up new pool files without restarting the server.

## Commands

| Command | Purpose |
|---|---|
| `/dungeontrain narrative randombook list` | Chat-print every loaded random book with variant count + weight + generation |
| `/dungeontrain narrative randombook give [basename]` | Give the calling player a rolled vanilla written book; no basename → pool-weighted random pick |
| `/dungeontrain narrative randombook progress` | Show the player's seen-variant count per book |
| `/dungeontrain narrative randombook reset` | Clear the player's random-book read tracking |
| `/dungeontrain narrative reload` | Re-scan both random books and stories |

All gated on permission level 2 (OP).

## Where it ships

`v0.182.0` ([PR #228](https://github.com/bh679/dungeon-train-mc/pull/228)) seeds `dungeontrain:random_book` into 16 prefab loot tables at varied weights — `pot` is the most book-heavy at weight 9, narrative/themed prefabs (`mining`, `villager`, `horse`, `loot_irongold`) at 2, the rest at 1. The bundled pool ships one book — `musings_of_faulthurst` (16 short musings on the train and its passengers).

## Creative tab

A new **Dungeon Train — Narrative** creative tab (icon: vanilla written book) groups the two narrative-system items:
- `Random Book` (orange Knowledge Book parent — visually distinct so authors don't confuse it with real written books in the editor)
- `Narrative Lectern` (also still in vanilla Functional Blocks)

## Persistence

Per-player tracking lives in the existing `NarrativeProgressData` saved-data (overworld-keyed). A second map alongside the story-progress map records `Map<UUID, Map<bookBasename, Set<variantIndex>>>` serialised under `TAG_PLAYER_RANDOM_BOOKS` in `<world>/data/dungeontrain_narratives.dat`. Old saves load with an empty random-book map — no migration needed.

## Multiplayer caveat

The mutate-on-equip approach swaps the shared server-side stack. Two players each holding their own copy of the same physical book at the same time can race; the mod is primarily single-player so this is accepted. Single-player and the "find and read at your own pace" loop work correctly.

## Out of scope

- Lectern-mounted random books (lecterns remain narrative-story-only)
- Per-player chest view (the second opener of a chest sees what the first opener resolved)
- Custom 16×16 texture for the placeholder (Knowledge Book parent works for MVP; can upgrade)
- Tag-based per-biome pool filtering (`tags` is parsed but unused — reserved for a future placement system)

## Related

- [Feature: Narrative Lectern](Feature-Narrative-Lectern) — the lectern-based ordered-story track
- [Feature: Narrative Loader](Feature-Narrative-Loader) — the per-Letter content loader the random-books loader sits next to
- [Feature: Container Contents Menu](Feature-Container-Contents-Menu) — the C-key editor that authors random_book into chest pools
- [Feature: Prefab Library](Feature-Prefab-Library) — the prefab loot tables `random_book` is seeded into
