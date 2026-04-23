# Version + branch overlay

**[v0.7.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.7.0)** — [PR #11](https://github.com/bh679/dungeon-train-mc/pull/11) — in-game HUD overlay (top-left)
**[v0.8.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.8.0)** — [PR #12](https://github.com/bh679/dungeon-train-mc/pull/12) — mirrored onto the main menu (`TitleScreen`)

Displays `Dungeon Train v<version> (<branch>)` in the top-left corner both in-game and on the Minecraft title screen — useful for spot-checking which build is installed before loading a world.

- **Values are baked at build time.** `build.gradle`'s `processResources` task expands `mod_version` and the current git branch (short SHA on detached HEAD) into `src/main/resources/dungeontrain_version.properties`. The overlay loads that once on class init and caches the formatted string.
- **In-game HUD** (`VersionHudOverlay`) registers via Forge's `RegisterGuiOverlaysEvent` on the MOD bus. Respects F1 (`hideGui`); F3 draws over it, which is intentional.
- **Main menu** (`VersionMenuOverlay`) subscribes to `ScreenEvent.Render.Post` on the FORGE bus and renders only when the current screen is `TitleScreen`.
- Both overlays share a single `VersionInfo.DISPLAY` constant so the text, coordinates `(4, 4)`, colour `0xFFFFFFFF`, and shadowed rendering are identical everywhere.

## Files

- [`VersionInfo.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionInfo.java) — shared properties loader + `DISPLAY` constant
- [`VersionHudOverlay.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionHudOverlay.java) — in-game HUD (MOD bus)
- [`VersionMenuOverlay.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionMenuOverlay.java) — title screen (FORGE bus)
