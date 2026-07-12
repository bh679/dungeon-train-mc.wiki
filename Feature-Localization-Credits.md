[Home](Home) > [Features](Features) > Localization credits

# Localization credits

Lets a localization resource pack credit its translator(s) — name plus an optional link — right on the title screen, for whichever language the player currently has selected.

## How It Works

A resource pack that overrides `assets/dungeontrain/lang/<locale>.json` can ship one or more small JSON files alongside it under `assets/dungeontrain/localization_credits/`:

```json
{
  "locale": "es_es",
  "name": "Your Name",
  "url": "https://example.com"
}
```

- `locale` and `name` are required; `url` is optional.
- `locale` is a Minecraft locale code — the same code as the pack's own `lang/<locale>.json` filename.
- One file per contributor; the filename doesn't need to match anything inside the file.
- Multiple contributors can credit the same locale — all of their names show, comma-separated.

These files are loaded through the **client** resource-pack pipeline (not the server datapack pipeline the game's narrative content uses) — the main menu has no world loaded yet, so only resource packs are active there. The loader (`LocalizationCreditRegistry`) reloads on every resource-pack change, including at game launch.

On the title screen, `TitleScreenLayoutHandler` locates the vanilla language button and looks up any credits for the client's *currently selected* locale. If there are none, nothing is shown. If there are, a "Localized by \<name\>" line appears immediately to its left — right-aligned to the same edge as the button, and wrapping onto a second line (growing upward, bottom-aligned) if it wouldn't otherwise fit before the screen's left edge. A credited name is clickable (opening the vanilla link-confirmation screen) only when the entry included a `url`.

Because the lookup is keyed to the *selected* language, the credit is never a general "translators" list — it only ever shows the credit relevant to the language currently in front of the player.

## Technical Notes

- `games.brennan.dungeontrain.client.localization` package: `LocalizationCredit` (record), `LocalizationCreditRegistry` (in-memory store + Gson parsing, log-and-skip on a malformed file), `LocalizationCreditsClientLoaders` (registers the reload listener on `RegisterClientReloadListenersEvent`), `LocalizationCreditLabel` (the wrap-aware text-link widget).
- Schema + authoring guide for pack authors: `assets/dungeontrain/localization_credits/CLAUDE.md` in the repo.
- If two active resource packs ship a credit file with the same filename, the higher-priority pack's entry wins for that filename — identical semantics to any other resource-pack override.

## Related

- [Localization](Localization) — the full guide to translating the UI, narrative content, and getting credited
- [Talk with the dev from the main menu](Feature-Menu-Chat)
