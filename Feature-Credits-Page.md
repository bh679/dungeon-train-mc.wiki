# Credits page — Translators, Writers and Builders

**Since:** [v0.841.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.841.0) — [PR #1363](https://github.com/bh679/dungeon-train-mc/pull/1363) · relay [dp-relay #567](https://github.com/bh679/dp-relay/pull/567) (0.182.0)

The title-screen **Credits** page (book icon) has three community lists under the *Made by* card, in this order.

## Translations
Every translator credit from the build-time list ([Localization credits](Feature-Localization-Credits)) plus anyone the relay has approved since. Opens on the people above **1%** of a language; **See more** shows everyone. Your own names carry an **Edit** button (rename yourself).

## Writers
Players whose community books the train loved. A book counts as *praised* when it has at least one up-vote and its up-votes are **more than ten times** its down-votes; a writer is listed with **20 or more** praised books. Read from the relay's `books_praised` board (live pool) each time the page opens, cached to disk. The last page ends with *"Write 20 or more books with positive reviews to be on this list."*

## Builders
Whoever originally built each template that ships with the mod — carriages, carriage contents, dimensional carriages (portal rooms) and track pieces. Two sources, merged per person (uuid, else name; larger count wins):

- the jar's own `weights.json` files (`"builder": {"uuid", "name"}` beside the weight — see [Development › Crediting a template's builder](Development#crediting-a-templates-builder)), so the list is always right for the version being played, offline included;
- the relay's `GET /templates/builders` (live pool), so a credit set after this build was cut is thanked before the next update.

## Paging
Each list opens collapsed (Builders: top 5; Writers: top 5; Translations: above 1%). **See more** switches to the full list in pages of **ten** with `‹ Previous · Page n of m · Next ›`, and **See less** collapses it again. Scroll position survives a page flip.

## Leaderboards
Two Tallyman books ride along: **Most Templates Built** (`templates_built` — credits per builder uuid) and **Most Praised Writers** (`books_praised`). Both are resident boards on the relay, recomputed by its sweep; the explorer's leaderboard page shows them too.
