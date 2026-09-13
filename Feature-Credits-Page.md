# Credits page — Translators, Writers, Builders, Funders and Community

**Since:** [v0.841.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.841.0) — [PR #1363](https://github.com/bh679/dungeon-train-mc/pull/1363) · relay [dp-relay #567](https://github.com/bh679/dp-relay/pull/567) (0.182.0)

The title-screen **Credits** page (book icon) has five community lists under the *Made by* card, in this order. Funders and Community arrived in v0.872.0 ([PR #1398](https://github.com/bh679/dungeon-train-mc/pull/1398) · relay [dp-relay #574](https://github.com/bh679/dp-relay/pull/574), 0.186.0).

## Translations
Every translator credit from the build-time list ([Localization credits](Feature-Localization-Credits)) plus anyone the relay has approved since. Opens on the people above **1%** of a language; **See more** shows everyone. Your own names carry an **Edit** button — see [Editing your own line](#editing-your-own-line).

## Writers
Players whose community books the train loved. A book counts as *praised* when it has at least one up-vote and its up-votes are **more than ten times** its down-votes; a writer is listed with **20 or more** praised books. Read from the relay's `books_praised` board (live pool) each time the page opens, cached to disk. The last page ends with *"Write 20 or more books with positive reviews to be on this list."*

## Builders
Whoever originally built each template that ships with the mod — carriages, carriage contents, dimensional carriages (portal rooms) and track pieces. Two sources, merged per person (uuid, else name; larger count wins):

- the jar's own `weights.json` files (`"builder": {"uuid", "name"}` beside the weight — see [Development › Crediting a template's builder](Development#crediting-a-templates-builder)), so the list is always right for the version being played, offline included;
- the relay's `GET /templates/builders` (live pool), so a credit set after this build was cut is thanked before the next update.

## Funders (v0.872.0)
Everyone in the relay's donation ledger — Stripe, Revolut and Patreon — ranked by all-time contribution, each line `<Name> — A$N` (whole Australian dollars, the same figures the death screen's donation page shows). Relay-only (`GET /funders`), cached for offline launches, skipped when the ledger is empty. The relay links a donor to a Minecraft account by a book-credit grant bound in-game or by matching the payment name against the roster; that pass runs hourly, and once it has found you your line gets the Edit button below with one extra choice, **Hide my amount** — keep your name on the list without the figure beside it (independent of going anonymous, so "Anonymous — A$120" and a bare name are both possible).

## Community (v0.872.0)
The **Value Adder**s of the Dungeon Train Discord, ranked by their MEE6 level, each line `<Discord name> — Level N`. The relay polls MEE6's public leaderboard and Discord hourly; the display name is the member's server nickname, else their global name, else their username. Always drawn, because its footer is the only way onto it: **Are you on this list? Link your Discord** opens a screen that shows a six-character code — run `/dtlink <code>` in the Discord (there is a Copy command button and an Open Discord button), and the screen notices within a few seconds. Codes last fifteen minutes and are single-use; once linked, your line gets the Edit button like any other card. The relay never sends Discord ids to the game — names and levels only.

## Paging
Each list opens collapsed (Builders: top 5; Writers: top 5; Funders: top 5; Community: top 5; Translations: above 1%). **See more** switches to the full list in pages of **ten** with `‹ Previous · Page n of m · Next ›`, and **See less** collapses it again. Scroll position survives a page flip.

## Leaderboards
Two Tallyman books ride along: **Most Templates Built** (`templates_built` — credits per builder uuid) and **Most Praised Writers** (`books_praised`). Both are resident boards on the relay, recomputed by its sweep; the explorer's leaderboard page shows them too.

## Editing your own line (v0.849.0)

Any row that is **yours** — a translator name you submitted under, the writer / funder / community row the relay ranks your uuid at, a builder credit carrying your uuid — gets an **Edit** button on every card, when the internet connection is turned on in Dungeon Train Options. Whichever card you open it from, the edit is to your **one** identity and every card follows at once:

- **Save** a new name — it renames you on the Translations, Writers and Builders cards together (every name you ever translated under becomes the new one; your books keep the name they were signed with). Refused if another player already goes by it.
- **Remove my name** (behind a confirm) — your lines stay with their counts, listed as **Anonymous (you)**; nothing is deleted.
- **Restore my name** — offered instead of the name box while you are anonymous; puts the name back everywhere.
- **Hide my amount / Show my amount** (Funders card only, v0.872.0) — the figure beside your name, not the name; the one edit that stays on that card alone.

The change is on the relay's next fetch for everyone else and shows for you at once (`dungeontrain/credits/self.json` overlays it until the relay's boards catch up — they rebuild every five minutes). The jar's baked translator credits stop naming an opted-out translator at the next translation import — see [Development › Credited-name changes](Development#credited-name-changes-and-opt-outs). Relay side: `POST /<CAP>/credits/edit` (dp-relay ≥ 0.185.0).

