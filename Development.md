# Development

Building, running, and hacking on the mod.

## Requirements

- JDK 17 (the wrapper uses `org.gradle.jvmargs=-Xmx3G`)
- Git (optional — only needed so the build can stamp the current branch into
  the jar; see [Version HUD overlay](#version-hud-overlay) below)

On macOS with Homebrew:

```bash
export JAVA_HOME=/opt/homebrew/opt/openjdk@17
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"
```

## Build & run

```bash
./gradlew build           # compile and package the mod jar
./gradlew runClient       # launch dev Minecraft client with the mod loaded
./gradlew runServer       # launch dev dedicated server
./gradlew test            # run JUnit tests (none yet)
./gradlew --stop          # stop the gradle daemon if the dev client hangs
```

`./gradlew build` produces `build/libs/dungeontrain-<mod_version>.jar`.

## Version HUD overlay

**Since:** [v0.7.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.7.0) — [PR #11](https://github.com/bh679/dungeon-train-mc/pull/11)

The client always draws a small watermark in the top-left of the screen:

```
Dungeon Train v<mod_version> (<git_branch>)
```

Purpose: when the dev client is launched repeatedly across different feature
branches, the overlay removes any doubt about which build is actually
loaded in-game.

- Rendered by
  [`VersionHudOverlay`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/VersionHudOverlay.java)
  via Forge's `RegisterGuiOverlaysEvent` → `registerAboveAll(...)`.
- Client-only — class-gated via
  `@Mod.EventBusSubscriber(value = Dist.CLIENT)`, so it is not loaded on
  dedicated servers.
- Respects F1 (hide HUD). F3 debug draws over the top, as intended.
- Values come from a resource file `dungeontrain_version.properties` inside
  the jar, populated at build time — see next section.

### Build-time branch capture

`build.gradle`'s `processResources` task expands two properties into
`src/main/resources/dungeontrain_version.properties`:

| Key | Source | Example |
|---|---|---|
| `version` | `mod_version` from `gradle.properties` | `0.7.0` |
| `branch` | `git rev-parse --abbrev-ref HEAD` at build time | `dev/my-feature` |

Fallbacks on the branch resolver:

- **Detached HEAD** (tag builds, CI checkouts by SHA) → short SHA from
  `git rev-parse --short HEAD`
- **Git unavailable** → literal `unknown`

The resolver runs at gradle configuration time, so `./gradlew build` on a
fresh branch stamps the correct branch into the jar without any extra
steps.

## Versioning

SemVer lives in `gradle.properties` → `mod_version`. Per the project
convention:

- Every commit during development → **PATCH** bump
- Feature branch squash-merged to `main` (Gate 3) → **MINOR** bump
  (reset patch), tagged `vX.Y.0`
- Breaking save format / API change → **MAJOR** bump

The MINOR bump is a separate commit on `main` after the squash-merge (see
[`10ece02`](https://github.com/bh679/dungeon-train-mc/commit/10ece02) for
an example).
