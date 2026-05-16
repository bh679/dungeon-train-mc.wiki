# Narrative loader — lectern + book per Letter, with per-player progression

**Since:** [v0.178.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.178.0) — [PR #223](https://github.com/bh679/dungeon-train-mc/pull/223)

Loads ~50 KB of long-form narrative content from the original itch.io game into Minecraft as signed-book + lectern primitives. Each story is split into Letters and shipped as JSON; every Letter renders as a vanilla written book. A new `narrative_lectern` block resolves its book lazily per-player on right-click, picking the player's next-unread Letter (or a random uncompleted story if they haven't started one). Per-player progression persists with the world, so each player advances through stories independently across sessions.

## What ships

Six long-form narratives (~120 Letters total) authored by Brennan for the original 2020 game:

| Story | Letters | Variants | Notes |
|---|---|---|---|
| Aelis the Ronin Shield Maiden, Part One Outline | 15 | 15 | — |
| Augustus Park | 15 | 25 | 1 editor note |
| Jay Kuruvilla, The Time Traveler | 12 | 12 | — |
| Maxwell Valiant | 13 | 13 | — |
| The Letters of Madame Ulster, The Answerless Prophet | 12 | 12 | 1 editor note |
| The Querys And Life Of Fourteen | 14 | 14 | 1 editor note |

`Faulthurst.txt` ships in `unused/` as a placeholder for future delivery surfaces.

## Source format → JSON

Original `.txt` files use the Unity-era format: `Character:` / `Story:` headers, `Letter One-` / `Letter 3-` chapter markers, `Alt` / `Alt-` / `Alt 2-` for variant blocks, and `[bracketed text]` for inline editor notes. A one-shot Python converter at `scripts/narrative/txt_to_json.py` walks every `.txt`, parses the structure, strips bracketed notes (capturing `(variant, offset, text)` tuples per Letter), and emits structured JSON per story.

```json
{
  "id": "augustus_park",
  "character": "Augustus Park",
  "story": "Untitled",
  "letters": [
    { "index": 1, "label": "Letter One",
      "variants": ["First variant body...", "Alt variant..."],
      "notes": [{ "variant": 0, "offset": 245, "text": "editor note" }] }
  ]
}
```

The originals live at `src/main/resources/data/dungeontrain/narratives/originals/` so the converter can be re-run if narratives are edited at the source level. The shipped JSON lives at `src/main/resources/data/dungeontrain/narratives/stories/`.

## Commands

All commands are OP-only (permission level 2), inherited from the `dungeontrain` root.

| Command | What it does |
|---|---|
| `/dungeontrain narrative list` | Print every loaded story with letter + variant counts. |
| `/dungeontrain narrative book` | Give the player a signed book of their next-unread Letter (next-uncompleted-story flow). |
| `/dungeontrain narrative book <story>` | Same, but prefer the named story (cycles to next uncompleted if complete). |
| `/dungeontrain narrative book <story> <letter>` | Give a specific Letter as a book. **Does not** advance progression — testing override. |
| `/dungeontrain narrative lectern [story] [letter]` | Place a vanilla lectern at the player's look-target with a mounted book (same progression rules as `book`). |
| `/dungeontrain narrative spawnlectern` | Place a `narrative_lectern` block at the player's look-target. Book content resolves lazily per-player on right-click. |
| `/dungeontrain narrative progress` | Chat-print the player's per-story `read/total` counts and the next pointer. |
| `/dungeontrain narrative reset` | Wipe the player's narrative progress. |
| `/dungeontrain narrative reload` | Re-scan bundled narratives without restarting the server. |

## `narrative_lectern` block

A vanilla-lectern look-alike with lazy per-player book resolution. Reuses the vanilla [`LecternBlockEntity`](https://minecraft.wiki/w/Lectern) via NeoForge's `BlockEntityTypeAddBlocksEvent` — no custom block-entity, no custom renderer.

**Behaviour:**
- Always renders with a book on top (`HAS_BOOK=true` set at placement).
- On right-click (server-side): resolves the player's next Letter via `BookFactory.buildOrRandomForPlayer`, swaps it into the BE, then opens the vanilla lectern menu.
- **Atomic resolve + read-mark:** the same right-click that resolves the book also marks that Letter as read, so a player who opens once and walks away still advances.
- Drops only the lectern item on break — the transient book is never preserved.
- First registered block in the codebase. Available in the **Functional Blocks** creative tab.

**Resolution algorithm:**
1. Has the player started any story but not finished it? → next-unread Letter of that story.
2. No in-progress story? → random pick from uncompleted stories, seeded by `playerUuid ^ lecternPos.asLong()` so the same lectern shows the same first-read story to the same player on re-clicks.
3. All stories complete? → action-bar message "All narratives complete." and a no-op right-click.

## Per-player progression

[`NarrativeProgressData`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/NarrativeProgressData.java) extends `SavedData`, attached to the overworld at `<world>/data/dungeontrain_narratives.dat`. Stores `playerUuid → storyBasename → Set<int>` of read Letter indices. Set semantics intentional — a player who reads out of order doesn't lose intermediate Letters.

**Read detection** ([`NarrativeBookEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/NarrativeBookEvents.java)) fires on two surfaces:
- **`PlayerInteractEvent.RightClickBlock`** — vanilla lectern with a narrative book mounted (placed via `/narrative lectern`).
- **`PlayerInteractEvent.RightClickItem`** — narrative book held in hand and right-clicked.

Both decode the book's identity NBT (`dt_narrative_story` + `dt_narrative_letter` in `DataComponents.CUSTOM_DATA`, set by [`NarrativeBookTag`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/NarrativeBookTag.java)) and call `markRead(uuid, story, letter)` — idempotent, safe to fire from multiple paths.

The `narrative_lectern` block bypasses the event subscriber for its own marking — it calls `markRead` inline at the moment of resolution so the read happens atomically with the book swap, fixing the "one-and-done viewer never advances" lag.

## Content-cell integration

A new `narrative` content cell ships alongside the loader, so train carriages can spawn narrative-themed interiors:

- **`narrative` group** dispatches to two new cells (`dungeonnarrative`, `seatingnarrative`), each with their own NBT + variants.
- Whitelisted in `black`, `cracked`, `pen`, `windowed` carriage templates via the existing `<id>.contents-allow.json` sidecar pattern.
- Weight 3 in `weights.json`. Variants reference vanilla blocks only — no dependency on the `narrative_lectern` block (yet).

## How to use it (player flow)

1. Open a Dungeon Train world.
2. `/dungeontrain narrative spawnlectern` while looking at a flat block — the new lectern appears with a book on top.
3. Right-click → opens to Letter 1 of a random story (or your in-progress story's next Letter).
4. Read it. The Letter is now marked read for you.
5. Right-click again → next Letter. Walk to a different lectern → also gives your next Letter (same player progression follows you).
6. Finish a story → next right-click rolls into a fresh story.
7. `/dungeontrain narrative progress` to see your overall read state.
8. `/dungeontrain narrative reset` to start over.

## Architecture notes

- **Loader pattern:** mirrors [`TrackVariantRegistry`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/variant/TrackVariantRegistry.java) — `@EventBusSubscriber`, `ServerStartingEvent` triggers `reload()`, walks bundled `data/` resources via [`BundledNbtScanner`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/util/BundledNbtScanner.java) (extended to accept a `.json` extension parameter), caches in memory.
- **Pagination:** `BookFactory` paginates Letter bodies into ≤ 256 chars/page (vanilla visible cap). Tries paragraph → sentence → word boundaries; only hard-breaks on words longer than a page. Vanilla cap of 100 pages enforced with a warn log for any Letter that overflows.
- **Variants per spawn:** `Letter.pickVariant(seed)` picks deterministically from `seed % variants.size()`. Spawn seed mixes game time + player UUID so successive spawns of the same Letter typically show different variants.
- **`narrative_lectern` BE wiring:** [`NarrativeLecternHooks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/block/NarrativeLecternHooks.java) listens to `BlockEntityTypeAddBlocksEvent` on the mod bus and calls `event.modify(BlockEntityType.LECTERN, ModBlocks.NARRATIVE_LECTERN.get())` — the NeoForge-blessed way to extend a vanilla BE type's valid-block set.

## Known limitations

- **Sable on-train interaction not yet verified** — lecterns are vanilla blocks so should work, but dedicated on-ship testing is a follow-up.
- **`narrative_lectern` two-player race** — if Players A and B click the same lectern on the same tick, the second click overwrites the BE state before the first menu opens. Fine for single-player; revisit when multiplayer becomes a focus.
- **In-progress story picker is alphabetical-first** — multi-story players see only one of their started stories until they finish it. A timestamp-driven "most recently read" picker is a small follow-up.
- **`NPCS/`, `Welcome Messages/`, `Scans/` content** — sits in `unused/` and is not loaded by the runtime. Each needs its own delivery surface (NPC dialogue, paper notes, procedural pools); planned as future iterations.
- **Carriage placement of the `narrative_lectern` block** — the new block isn't yet referenced in any `*.variants.json`. The current `narrative` content cell uses bookshelves and themed decor only; lectern placement inside carriages is a future iteration.
