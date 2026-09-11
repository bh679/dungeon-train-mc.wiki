# Community Videos page — every Dungeon Train video, from the main menu

**Since:** [v0.842.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.842.0) — [PR #1362](https://github.com/bh679/dungeon-train-mc/pull/1362) (relay: [dp-relay #566](https://github.com/bh679/dp-relay/pull/566))

A **play-button icon** in the title screen's icon column (between Credits and Discord) opens
**Dungeon Train Community Videos** — the relay's curated list of every video the community has made
about the game on YouTube, Bilibili, Twitch and Instagram.

## The page

| Element | Behaviour |
|---|---|
| Platform toggles | One icon tile per platform present (play / TV / speech-bubble / camera marks). Lit = shown, dimmed = hidden; all lit to start. Tooltip says which. |
| ★ toggle | Only the developer's picks. |
| Uploader box | Type to narrow (case-insensitive substring). A suggestion panel drops under it: every uploader when empty, narrowing as you type, prefix matches first. Click a name to pick it. |
| Sort | Cycles **Views** → **Recent** → **Dev picks** (starred first, then by views). |
| Rows | YouTube thumbnail (fetched on demand from `img.youtube.com`, misses cached) or a platform tile · title · `uploader · views · date` · ★ on dev picks · ⚑ to flag. Click a row → vanilla link-confirm → browser. |
| Bottom row | **Creator Tools** (the Video Tools filming guide, which links back here) · **Submit a video** · **Done** · and Brennan's **YouTube · Bilibili · Instagram · Discord** icons bottom-right. |

Loading / failed (with Retry) / "nothing matches" states stand in for the list. The catalogue is
fetched once per session, the first time the page opens.

## Submit a video

Paste a link → it goes to the operator's **review queue** (the explorer's Videos page), never straight
onto the list. The page reports *queued*, *already listed*, *already waiting for review*, *not a
video link*, or *too many for now* (6 per 10 min per connection). Anonymous — the URL and nothing else.

## Flag a video

The ⚑ on a row offers **Not about Dungeon Train**, **Not safe for kids**, or **Something else…**
(free text). The flag carries the reason, the client's content mode (adult / kid), and the player's
uuid **only under network consent** (otherwise the relay counts by connection). One voice per person
per video per reason. Rules, applied on every flag:

| Reason | Removed from | When |
|---|---|---|
| Not about Dungeon Train | every list | a flag from a **dev build** (dev cap) · ≥ 10 flags from ≥ 5 people in 30 days · ≥ 20 flags ever |
| Not safe for kids | the **kid-mode** list only | one flag from an **adult** (or dev) · ≥ 5 kids in 30 days · ≥ 20 flags ever |
| Something else | nothing | recorded for the operator |

A removed row disappears from the page at once. Nothing is deleted: the operator sees `⚑ N` per
video on the explorer, the individual flags, and can restore either list with one click. Kid-mode
clients fetch the kid list (`?mode=kid`).

## Chinese-language clients

The title screen no longer shows a separate Bilibili icon; the Videos icon wears the **Bilibili
mark** for them instead, and the channel link lives on the page's bottom row.

## Relay routes (anonymous, live cap)

`GET /videos[?mode=kid]` (cached 5 min) · `POST /videos/submit {url}` · `POST /videos/<id>/flag
{reason, text?, uuid?, mode?}` · YouTube/Instagram links via `GET /links`. Operator side: `channel`
(uploader, backfilled by the daily stats refresh), `devFav` ★, `hidden`/`kidsHidden` overrides,
`GET /videos/<id>/flags`.

## Follow-ups

- A weighted dev pick replacing the ★ boolean (only the sort comparator and the relay column change).
- A Discord dev-channel ping when the community auto-hides a video.
