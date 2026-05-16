# Narrative lectern + book progression

**Since:** [v0.177.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.177.0) ([PR #223](https://github.com/bh679/dungeon-train-mc/pull/223)) · latest: [v0.180.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.180.0) ([PR #225](https://github.com/bh679/dungeon-train-mc/pull/225))

The first **custom block** in the codebase. A vanilla-lectern look-alike that loads ~50 KB of long-form story content from the original [itch.io game](https://brennanhatton.itch.io/dungeontrain) into Minecraft as signed-book + lectern primitives, with per-player progression tracking that persists across world reloads. The narrative lectern is also the project's first **light-emitting block**, glowing at light level 12 as of v0.180.0 so it's visible from a distance in dark dungeon carriages and reads as "interactive" at a glance.

## How it works

- **Loader + registry.** Six stories parse from JSON under `data/dungeontrain/narratives/stories/` on `ServerStartingEvent`. Mirrors the existing `TrackVariantRegistry` pattern. Each story is a numbered list of letters; the canonical six are wired in as bundled resources.
- **Per-player progression.** `NarrativeProgressData` (an overworld `SavedData`) tracks read letter indices per `(playerUUID, storyBasename)` pair. Read events fire on lectern right-click and inventory book right-click; books carry their `(story, letter)` identity in `DataComponents.CUSTOM_DATA` so the system can mark the right letter as read.
- **Lazy book resolution on click.** The `narrative_lectern` block always renders with a book on top (`HAS_BOOK=true` forced at placement). On right-click, `BookFactory.buildOrRandomForPlayer` resolves the next-unread letter for that specific player, swaps it into the vanilla `LecternBlockEntity` in that position, marks the letter as read atomically, then delegates to vanilla's open-screen flow. When all stories are complete for the player, right-click no-ops with an action-bar "All narratives complete." message.
- **Block-entity reuse.** No custom `BlockEntityType` — the narrative lectern piggybacks on vanilla `LecternBlockEntity` via NeoForge's `BlockEntityTypeAddBlocksEvent`, registered in `NarrativeLecternHooks`. No custom renderer is needed; the rotating book is purely transient and is cleared on break so it doesn't drop as loot.
- **Light emission (v0.180.0).** `BlockBehaviour.Properties.ofFullCopy(Blocks.LECTERN).lightLevel(s -> 12)` — between glowstone (15) and a soul torch (10). Lights up surrounding blocks in dark carriages, makes the lectern visually stand out from vanilla furniture.

## Where to find one in-game

- **Carriages.** A `narrative` content cell ships in the `black`, `cracked`, `pen`, and `windowed` template pools (weight 3). Sub-variants `dungeonnarrative` and `seatingnarrative` decorate the surrounding interior to match.
- **Manual placement.** Creative tab → Functional Blocks → Narrative Lectern. Same hitbox and rotation as vanilla lectern.

## Commands (`/dungeontrain narrative …`)

| Command | What it does |
|---|---|
| `list` | Print the loaded stories to chat. |
| `book [story] [letter]` | Give the player a narrative book. Defaults to the next-unread letter for that player. |
| `lectern [story] [letter]` | Place a vanilla lectern with a mounted book. |
| `spawnlectern` | Place a `narrative_lectern` block at the player's targeted position. |
| `progress` | Chat-print the player's read counts and next pointer. |
| `reset` | Wipe the player's narrative progress. |
| `reload` | Re-scan the bundled narrative JSON. |

## Authoring new narratives

Stories live in `src/main/resources/data/dungeontrain/narratives/stories/<basename>.json` as ordered JSON arrays of letter strings. A Python conversion tool at `scripts/narrative/txt_to_json.py` re-converts from the original itch.io plaintext under `originals/` if narratives need to be edited at the source level.

## Compatibility notes

- **Sable.** The narrative lectern is a vanilla-lectern look-alike from Sable's perspective — same collision shape, same block-entity type. Glow follows the lectern when it rides on a Sable ship. The lighting engine updates ship-attached block lighting frame-by-frame; some pipeline-dependent visual artifacts may appear on adjacent ship blocks while the ship is moving, but that's inherent to Sable's render path, not a regression.
- **Multiplayer.** Light emission is server-side and replicated to clients via vanilla chunk packets; no special multiplayer handling needed. Per-player progression is keyed by player UUID and serialised in overworld `SavedData`, so each player advances independently on a shared server.
