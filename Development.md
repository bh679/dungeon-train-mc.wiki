# Development

Building, running, and hacking on the mod.

## Requirements

- **JDK 21** (NeoForge 1.21.1 requires it; configured in `build.gradle` as `JavaLanguageVersion.of(21)`. The wrapper uses `org.gradle.jvmargs=-Xmx3G`.)
- Git (optional — only needed so the build can stamp the current branch into
  the jar; see [Version HUD overlay](#version-hud-overlay) below)

On macOS with Homebrew:

```bash
export JAVA_HOME=/opt/homebrew/opt/openjdk@21
export PATH="/opt/homebrew/opt/openjdk@21/bin:$PATH"
```

> **Pre-v0.83.0 builds:** Forge 1.20.1 builds shipped on JDK 17. Anything you check out from a tag earlier than `v0.83.0` will need the JDK 17 toolchain.

## Build & run

```bash
./gradlew build           # compile and package the mod jar
./gradlew runClient       # launch dev Minecraft client with the mod loaded
./gradlew runServer       # launch dev dedicated server
./gradlew test            # run JUnit 5 unit tests
./gradlew --stop          # stop the gradle daemon if the dev client hangs
```

`./gradlew build` produces two jars:

- `build/libs/dungeontrain-<mod_version>.jar`: the main jar, for GitHub Releases and Modrinth.
- `build/libs/dungeontrain-<mod_version>-curseforge.jar`: the CurseForge jar. It is the main jar without the
  jarJar'd Stream Detect and DPI Bypass Detect (`gradle/curseforge-jar.gradle`, since
  [PR #2129](https://github.com/bh679/dungeon-train-mc/pull/2129)). CurseForge's scanner flagged DT and whitelists
  flagged classes by hash, and on CurseForge both add-ons are required siblings that the app installs anyway.
  `checkCurseforgeJar` (part of `check`) fails the build unless it drops exactly those two. `release.yml` uploads it
  to CurseForge only (`curseforge-files`) and attaches it to the GitHub Release so `reupload-curseforge.yml` can
  recover a rejected file with it. Deptest Cases S/T boot it with and without the two add-ons.

## Running CI locally before you push (v0.1646.0)

`scripts/ci/run-local.sh` runs the four jobs of `.github/workflows/build.yml` on your machine: the
Gradle build (in the background, with the daemon) and the stdlib-only Python guards of
`modpack-checks`, `net-checks` (diffed against `origin/main`) and `localization-checks`. One
PASS/FAIL line per step, logs under `build/local-ci/`, failures summarised at the end; exit 0 only
when everything passed. `--skip-build` runs just the Python jobs (about a minute), `--only <job>`
runs one job, `--no-fetch` skips refreshing `origin/main`.

The step list is hand-copied from the workflow; a drift guard fails the run when the two name
different scripts, so add a new workflow step to the script as well. A green local run is strong
evidence, not proof (CI runs cold on Linux with `--no-daemon`), and the GitHub run on the PR is
still required for a Gate 3 merge. See `scripts/ci/README.md`
([PR #2467](https://github.com/bh679/dungeon-train-mc/pull/2467)).

## Translation counts are generated, never committed from a branch ([PR #3477](https://github.com/bh679/dungeon-train-mc/pull/3477))

The count fields in `localization_credits/<locale>.json`, `translation_contributors.json` and the
`localization_provenance/` manifests are derived from the provenance sidecars. Every PR that added a
lang key used to rewrite the same numbers in ~21 files, so parallel PRs conflicted and re-ran CI (8 of
11 re-runs on 40 PRs). Now the build writes the jar's copies (`generateTranslationCounts` runs
`stamp-provenance.py --refresh` into `build/generated/`), `version-bump.yml` refreshes main's committed
copy after each merge (the relay reads that copy), and `check-generated-untouched.py` in `net-checks`
fails a PR that edits them. After adding keys run `stamp-provenance.py --sync` as before; nothing else to
commit. If the guard trips: `git checkout origin/main -- <the files it names>`.

## Dedicated servers: server pack, boot check, Server Test ([PR #3722](https://github.com/bh679/dungeon-train-mc/pull/3722))

- **Owner's guide:** [`docs/guides/server.md`](https://github.com/bh679/dungeon-train-mc/blob/main/docs/guides/server.md).
- **Server pack:** every release attaches `dungeontrain-server-pack.zip` to its GitHub Release. It holds an installer (`java Install.java`) and the list of the modpack's server-side files, no jars. Built by `scripts/modpack/build-serverpack.py` in `release-modpack-modrinth.yml`.
- **Boot check:** `scripts/serverpack/boot-check.sh` installs the pack and boots a real NeoForge server on the built jar. CI runs it on every PR as the `server-boot` job. It allows 600 s to reach "Done", which a heavily loaded machine can miss.
- **Server Test:** while `cheat/ServerTest.ACTIVE` is true, a dedicated server marks every world it loads, for good. Gates ask `cheat/OffRecordWorld`, never `PerksGate.isTestWorld()` directly (a unit test scans for strays). The boot check requires the `[DungeonTrain] Server Test world` log line. Ending testing is one release: set `ACTIVE` false, drop that boot check line, update the guide.
- **Joining a pack-built server from a dev client:** the client needs the pack's both-sides mods in `run/mods` (Potion Level Fix among them), or it is kicked with a packet error.

## Releases and store pages (v0.1708.0)

Step-by-step guides live in the repo, not the wiki:

- [docs/guides/release.md](https://github.com/bh679/dungeon-train-mc/blob/main/docs/guides/release.md): shipping a release. A localhost preview of the updates page (`scripts/release-notes/preview-update-page.py`) is required before the release is confirmed.
- [docs/guides/newmod.md](https://github.com/bh679/dungeon-train-mc/blob/main/docs/guides/newmod.md): making and publishing a mod of ours, with the page rules (no long dashes, the dungeon.training issues link, Dungeon Train named and linked in the first section, screenshots).
- [docs/guides/editmod.md](https://github.com/bh679/dungeon-train-mc/blob/main/docs/guides/editmod.md): editing a live store page.

`scripts/listing/listing.py` checks those rules and creates and edits Modrinth pages; anything public needs `--confirmed`. CurseForge has no API for pages, so they are edited in the browser. Tokens are read from `~/.config/dungeontrain/publish-tokens.env`, outside every checkout ([PR #2540](https://github.com/bh679/dungeon-train-mc/pull/2540)).

### Release build skips tests CI already passed ([PR #3475](https://github.com/bh679/dungeon-train-mc/pull/3475))
`release.yml` runs `scripts/release/find-green-ci.sh` before building. It steps back from the release commit over `[skip ci]`
commits that only change the version or the last release's bookkeeping (`mod_version=`, `docs/version-history/`,
`.github/release-notes/`, `update.json`, `.github/auto-release/state.json`) and looks for a green `build.yml` push run there.
Found: `./gradlew build -x test` (every other check still runs). Anything else (no run, cancelled, a gh error, a sibling bump):
the full build. The run summary says which. Same PR: `RelayOutboxTest`'s flood tests batch their enqueues (447 s to 6 s), so
CI's build job went from ~14.7 to ~5.5 min.

### Modrinth dependency pins ([PR #2977](https://github.com/bh679/dungeon-train-mc/pull/2977))

**The problem:**
- mc-publish declares DT's Modrinth dependencies by project only.
- So a player who added the Dungeon Train *mod* (not the pack) in the Modrinth app got the newest
  version of every dependency.
- In Nov 2026 that was Sable 2.0.6, which DT's exact pin refuses, and Vista 5.6.12, which crashes DT.

**What runs now:** after every upload, `release.yml` runs `scripts/modpack/pin-modrinth-deps.py`.
- It gives each required third-party dependency the `modrinth_version` from `modpack/modpack.config.json`,
  the same versions the Modrinth pack ships.
- Our own siblings (`"modrinth_pin": false`) stay on newest.
- The Modrinth app installs exactly the pinned version. DT's own pins win over pins its dependencies
  carry, because the app plans DT's dependencies first.

**Keeping it working:**
- A pin step that warned is repaired with `gh workflow run pin-modrinth-deps.yml -f version_id=<id>`.
  Add `-f dry_run=true` to preview, or `-f unpin=true` to roll back.
- `check-relations.py` fails CI on a required Modrinth dependency with no pin.

**Optional stays optional ([PR #2988](https://github.com/bh679/dungeon-train-mc/pull/2988)):**
- The app also installs the required dependencies *of* each required dependency.
- Ragdoll Patch requires Ragdoll Corpse on Modrinth. So while DT listed Patch as required (#2780 to
  #2988), mod-page installs got Corpse: a corpse for every mob and two bodies per player death.
- Patch is now optional on Modrinth. The pack still ships it.
- The pin step also turns any required dependency the config marks `dependency_type: optional`
  into an optional one, which is how live v0.2114.0 was corrected.

**Not covered:**
- "Update all" in the app still takes the newest versions.
- An instance that already has a newer copy keeps it.
- CurseForge can't pin dependency versions.

## Perk code lives in Dungeon Perks (v0.2562.0, [#3464](https://github.com/bh679/dungeon-train-mc/pull/3464), [#3483](https://github.com/bh679/dungeon-train-mc/pull/3483))

Perks (the menu, the sky constellation, the Engine Star, cosmic apples and every perk effect) are the
[Dungeon Perks](https://github.com/bh679/dungeonperks-mc) mod, jarJar'd into every Dungeon Train jar
(`dungeonperks_version` in `gradle.properties`, required in `neoforge.mods.toml`).

- Dungeon Train hosts the mod through four interfaces: `PerksHost`, `CarriageHost`, `PerksClientHost`, `SkyHost`.
  The train's answers live in `trainperks/host` and `client/trainperks/host`, found through `META-INF/services`.
  The log says `[DungeonPerks] PerksHost answered by ...TrainPerksHost` when it works.
- **When the two don't match** (Dungeon Perks 0.5.0, [#3507](https://github.com/bh679/dungeon-train-mc/pull/3507)), usually a newer
  Dungeon Perks jar in `mods/`, the game runs with perks off until it restarts. The log names what is missing
  (`gave no PerksHost.someMethod`), the title screen shows a card, and servers tell players in chat. It still refuses
  to load with Dungeon Train older than 0.2562.0 or with no usable `PerksHost`.
- `TrainHostsTest` fails the build if Dungeon Train stops answering something the mod asks.
- Ids keep the `dungeontrain:` namespace, so saves need no migration.
- Perk packets use the mod's own network channel.
- **Changing a perk:** open a PR in `dungeonperks-mc`, release the mod, then bump `dungeonperks_version` here.
- Dungeon Train keeps `tree.json` (the website syncs with it), lang, textures and tags. `PerksBundledTest`
  fails if Dungeon Train's tree or Engine Star layouts drift from the mod's copy.

## Past lives on the perks death screen ([#3542](https://github.com/bh679/dungeon-train-mc/pull/3542), Dungeon Perks 0.14.0)

A player who already had advancements before perks gets one extra line on their first perks death screen, "8 advancements, past lives.", between this life's count and the unlock points.

- **The count** is every advancement credited on any difficulty, each once, minus the ones earned this life (`AdvancementCredit.before`). It travels in `DeathStatsPacket` (network version 264).
- **The points line adds both up.** Some advancements pay more than 1 point, so 8 advancements can pay 13.
- **Shown once:** only when the death story has never played to its end and no perk is unlocked.
- **Other hosts:** `PerksClientHost#pastEarnings` is `null` by default, which hides the line.

## Perks launch code removed ([#3711](https://github.com/bh679/dungeon-train-mc/pull/3711))

Perks are always on (`PerksLaunch.LAUNCHED`), so the launch-day code is gone:

- **Early perks with Shift + New World** (`EarlyPerks`, `PerkTesterStatus`, `PerksStartBackupScreen`, `PerksStartBackup`). Shift + New World is a plain New World.
- **The relay "are perks live?" check** (`PerksLiveFetcher`, `PerksLiveAnswer`) and the `-PperksLive` option. Gradle ignores the option if passed.
- **Live copy and "Rehearse launch"** (`LiveCopyScreen`, `PendingLiveCopy`, `LaunchRehearsal`).
- **Still there:** the launch card, existing perks test worlds, and the upload of any "Before perks" backup still waiting in `dungeontrain/perks-start-backup-spool/`. The relay keeps every "Before perks" backup; an admin restores one from the player page.
- **`-Ppermissions=save_list`** acts as if the relay allows this player the save list button on the title screen (hold Shift). Without it the button is hidden, dev builds included, unless the player is ticked under Permissions on their dashboard page ([#3565](https://github.com/bh679/dungeon-train-mc/pull/3565)).

## No `?:` in our core shaders (v0.2590.0, [#3516](https://github.com/bh679/dungeon-train-mc/pull/3516))

Veil (bundled in Sable) reprints every core shader as it loads, and drops the brackets round a conditional:
`(a > 0.0 ? a : b) * c` reaches the driver as `a > 0.0 ? a : b * c`. It compiles, so nothing is logged and only
the picture is wrong. Use an `if` instead. To see what the driver was really given, read it back with
`glGetShaderSource`.

`block_tear` exists in both Dungeon Train and Dungeon Perks, and Dungeon Train's copy wins, so change both.

## The website and the relay addresses

The website is `https://dungeon.training`; `www` redirects to it, and `brennan.games/dungeontrain/*` redirects page for page. It is the same static folder on the same Lightsail box as before (`htdocs/dungeontrain`, from dp-relay `public/dungeontrain/`).

| Address | Serves | Used by |
|---|---|---|
| `dungeon.training/*` | Website pages | Browsers, new jars' links |
| `dungeon.training/api/dp-relay/*` | The relay, same origin | Website pages and logins |
| `brennan.games/api/dp-relay/*` | The relay | Every mod jar. Never redirected |
| `brennan.games/dungeontrain/tools/ffmpeg/*` | ffmpeg mirror | `FfmpegMirror`. Never redirected |

`RELAY_PUBLIC_BASE` in the relay's `.env` decides where logins land. The Apache config is versioned in dp-relay `scripts/apache/`. Discord and Twitch each hold redirect addresses for both hosts, and the R2 bucket `dt-live` lists both as allowed origins.

## Sibling mod dependencies (AIN/AIS/PMOB/DiscordPresence/ECP)

DT bundles five sibling mods by the same author (AdventureItemNames, AdventureItemStats,
PlayerMob, DiscordPresence, EnderChestPersistence) via `implementation "bh679:<mod>:${x_version}"`
+ `jarJar(...)` in `build.gradle`, fetched from each repo's GitHub Releases through a custom
Ivy `patternLayout` repo (no Maven/Modrinth/CurseForge required at build time). Versions are
pinned per-mod in `gradle.properties` (`<mod>_version=x.y.z`), with a changelog-style comment
above each pin summarizing notable upstream releases.

**PlayerMob is a special case since v0.48.0:** upstream started shipping builds for multiple
Minecraft versions per release, so its NeoForge asset name gained a `+<mcversion>` suffix
(`playermob-neoforge-<v>+1.21.1.jar`) instead of the flat `playermob-neoforge-<v>.jar` the
shared `GitHubReleases` Ivy repo's pattern expects. `build.gradle` declares a second Ivy repo
(`GitHubReleasesPlayerMob`), scoped to just the `playermob` module via `content { includeModule(...) }`,
with a pattern that appends `${minecraft_version}`; the shared repo excludes that module so
resolution stays unambiguous. If another sibling mod adopts multi-version releases, the same
pattern applies.

**Sable Fence & Trapdoor Fix (DT v0.891.0, [PR #1421](https://github.com/bh679/dungeon-train-mc/pull/1421))** publishes a single jar named after its mod id from a repo whose name doesn't match the module (`sable-fence-trapdoor-fix-mc` → `sable_fence_trapdoor_fix-<v>.jar`), so it has its own Ivy repo `GitHubReleasesSableFenceTrapdoorFix` with the pattern `[organization]/sable-fence-trapdoor-fix-mc/releases/download/v[revision]/[module]-[revision].[ext]`. It and Dungeon Backup are the **hybrid siblings** — `implementation` + `jarJar` in `build.gradle` (nested for Modrinth/manual installs) *and* required external mods on CurseForge; `_min_version` floors + `modpack.config.json` entries with `curseforge_only: true`. See [Compatibility → Hybrid siblings](Compatibility#hybrid-siblings-dungeon-backup--sable-fence--trapdoor-fix--keep-trim). The deptest harness (`scripts/deptest/run-all.sh`) gained keys `db`/`sff` and Case G (nested-only layout) for them. Since DT v0.1280.0 ([PR #1994](https://github.com/bh679/dungeon-train-mc/pull/1994)) Discord Presence and Dungeon Train Mod Verification are hybrid too (CurseForge Includes, still nested for Modrinth); DP's mods.toml range now uses `discordpresence_min_version`. See [Compatibility](Compatibility#discord-presence--mod-verification-hybrid-since-dt-v012800).

**Fast Paintings + Moonlight (DT v0.892.0, [PR #1425](https://github.com/bh679/dungeon-train-mc/pull/1425))** are the first
*third-party* required deps. They come from the Modrinth maven (`maven.modrinth:fast-paintings` / `maven.modrinth:moonlight`)
keyed by **Modrinth version id** (`fastpaintings_version` / `moonlight_version` in `gradle.properties`), with separate
`_min_version` floors rendered into `neoforge.mods.toml`. `./gradlew runClient` / `runServer` load them from the Gradle
cache — no `run/mods/` drop needed. The deptest harness gained keys `fp`/`moon` on every case and Case H (missing FP +
Moonlight). See [Compatibility → Fast Paintings](Compatibility#fast-paintings--moonlight-required-dt-v08920).

**AIN followed suit at its 0.46.0** (DT 0.581.0, [PR #1002](https://github.com/bh679/dungeon-train-mc/pull/1002)):
adding Minecraft 1.20.1 builds gave it the same `+<mcversion>` asset suffix, so `build.gradle` now
declares a third Ivy repo, `GitHubReleasesAdventureItemNames`, scoped to the `adventureitemnames`
module exactly as PlayerMob's is.

⚠️ **This failure mode is silent, and it cost two months.** When AIN's asset name changed, nothing
broke loudly — DT simply kept building against the last resolvable version. Each auto-release
cascade tick that bumped `adventureitemnames_version` ran its verification build, failed to resolve
the new coordinate, reverted itself with `SKIP_AIN=1`, and fell through to the next candidate. No
diff, no failed run, no notification. AIN sat frozen at 0.45.0 from 2026-06-23 to 2026-08-20 while
the cascade appeared to be working normally. **If a sibling mod stops advancing across cascade
ticks, check its release asset naming first** — compare a recent GitHub release's asset name against
the Ivy pattern in `build.gradle` before looking anywhere else.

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
  via NeoForge's `RegisterGuiLayersEvent` → `registerBelowAll(...)`. (Renamed from `RegisterGuiOverlaysEvent` in the 1.21.1 migration.)
- Client-only — class-gated via
  `@EventBusSubscriber(value = Dist.CLIENT)`, so it is not loaded on
  dedicated servers.
- Respects F1 (hide HUD). F3 debug draws over the top, as intended.
- Can be switched off on its own: **Options → Dungeon Train → General → Dev HUD** (config
  `dungeontrain-client.toml` → `[dev] devHud`, default on). The row is listed on dev builds only
  (v0.1245.0, [PR #1949](https://github.com/bh679/dungeon-train-mc/pull/1949)).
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

## Workbench placements in dev checkouts (v0.1291.0)

`BuilderMode.WORKBENCH` is listed only when `DungeonTrain.isDevBuild()` (the jar was built from a branch other than `main`): first tile in the title-screen Train Editor picker and the X menu's Nav tab, first row of the editor menu's Nav tab and of the Train Editor category list (`BuilderMode.navOrder()`). `NAV_ORDER` stays the six public modes, so a release has no path that lists it. Since v0.1430.0 ([PR #2210](https://github.com/bh679/dungeon-train-mc/pull/2210)) every other Workbench surface follows the same `isDevBuild()` signal: the editor GUI's Workbench tab (`EditorTabBar.layout(..., showDevOnly)`, `EditorScreenPage.devOnly()`), the category strip's cell (`EditorCategoryFilter.cells(dev)`), the "To Workbench" button beside Load in creator mode, the `/dungeontrain editor workbench` node (`requires`), the roster's Workbench group, and the stage/autoload packet handlers, which a release server ignores with a log warning. Tests pass the flag explicitly rather than reading the build (PR CI is a dev build, main is not).

## Dev TitleScreen shortcut

**Since:** [v0.98.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.98.0) — [PR #137](https://github.com/bh679/dungeon-train-mc/pull/137)
**Updated:** [v0.111.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.111.0) — [PR #151](https://github.com/bh679/dungeon-train-mc/pull/151) — flipped the default: **New World** is now the resting button on dev branches, and holding **Shift** restores the vanilla Singleplayer/world-select button. Pre-v0.111.0 the modifier ran the other way (default = Singleplayer, Shift = New World).
**Updated:** [v0.144.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.144.0) — [PR #185](https://github.com/bh679/dungeon-train-mc/pull/185) — added a dedicated **Train Editor** button that combines New-World + auto-`/dungeontrain editor` for one-click "drop me into the editor" iteration. See [Main menu buttons — Discord + Train Editor](Feature-Main-Menu-Buttons) for the full UX and how the auto-open dispatch works.
**Updated:** v0.788.0 — [PR #1281](https://github.com/bh679/dungeon-train-mc/pull/1281) — the **Train Editor** world is no longer a Dungeon Train world. It is created on its own `dungeontrain:dungeon_train_editor` preset (see below) with `startsWithTrain=false`, so no train, corridor, bands, terrain, nether or end are generated; tile click → standing on a plot dropped from ~40 s to ~4 s.

### What a Train Builder world keeps on disk

**Since v0.799.0** ([PR #1304](https://github.com/bh679/dungeon-train-mc/pull/1304)) a builder world
holds the two authoring documents for its build inside its own save folder:

```
<world>/dungeontrain/builder/build.variants.json    the Z menu's block-variant pools
<world>/dungeontrain/builder/build.contents.json    the C menu's container contents
```

Per-world rather than in the config dir, because a builder draft has no template to be named after:
`BuilderCarriagePlot.key()` is the constant `builder:carriage` in *every* builder world, so a
config-dir file named after the key was one document that each builder world overwrote in turn.
Same layout idiom as `CarriagePersistenceStore` — world root, `dungeontrain/…`, a
`namespace__path` dimension segment. `BuilderStorePaths` is the only place that spells it out.

The documents are **working copies**, not the template's own: `BuilderWorldSetup` seeds them from the
template an Open resolved, and `BuilderSave` writes them onto whichever template the build is saved
as (`BuilderSidecarCarry`, which also holds the per-kind coordinate offset — a carriage room's
template starts one block inside the shell, a part's at its first placement). Deleting the world
deletes them, which is the intent: they describe a build, not a template.

### The editor world (`dungeontrain:editor`)

The Train Editor button's world uses the Train Builder's recipe — a `minecraft:flat` generator with **zero layers** (pure void), `minecraft:overworld` as the only dimension, its own dimension type — at Dungeon Train's full vertical shape. The constants live in [`EditorWorldLayout`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorWorldLayout.java):

| Y | What |
|---|---|
| 320 | build ceiling — `EditorLayout.PLOT_Y` (230) + an 80-tall portal room (`PortalRoomLayout.MAX_HEIGHT`) fits under it |
| 230 | the plots |
| 0 | the terrain floor. A flat generator's `getMinY()` is **hard-coded to 0** in vanilla (`FlatLevelSource`), whatever the dimension's `min_y` is |
| −80 | world bottom — 80 blocks of basement under the floor, the same depth every DT noise preset keeps (dimension `min_y −48`, noise `min_y 32`) and what `/dt portal test` stamps its twin rooms into |

Hence `dimension_type/editor.json` is `min_y: -80, height: 400`. The builder's own type (`min_y 0, height 96`) cannot host the plots and has no basement. Everything that made the builder's void survivable is gated on the editor type too: `TrainBootstrapEvents` anchors spawn at (0, 231, 0), `BuilderSpawn.startFlying` keeps the player hovering until the editor command lifts them onto a plot, and `BedrockFloorEvents` skips its floor stamp. `EditorQuietRuleEvents` now keys on the dimension type as well as the `train editor ` name prefix (old saves keep the old preset).

`DimensionTypeBasementTest` holds `editor.json` to the same three basement invariants as the noise presets (a "flat-floor" dimension whose floor is 0), and pins the preset to a zero-layer flat generator in the overworld slot.

**First-open plot wipe.** `EditorCategory.clearAllPlots` erases every plot of every category — several hundred chunk columns at y=230 — and used to do so on a brand-new world where nothing had ever been stamped (a 21 s server stall). `DungeonTrainWorldData.editorPlotsStamped` records whether any plot has ever been stamped; the sweep is skipped until it is set, and `clearAllPlots` itself sets it (every stamp path calls it first). An absent tag loads as `true`, so saves from before the flag keep the full clear.

**Category entry stamps across ticks (v0.856.0, [PR #1380](https://github.com/bh679/dungeon-train-mc/pull/1380)).** `/dungeontrain editor <category>` used to stamp every plot in the category inside the command — one synchronous chunk load + template placement per plot, and the Portals rooms twice (category loop + `enter → stampAllPlots`) — which held the server thread for as long as the whole category took: 9.5 min for Portals on an Intel UHD 610 laptop, with every extra X-menu "Editor" press queuing another full pass. Now `EditorCommand.runEnterCategory` stamps only the landing plot, teleports, sets `EditorStampedCategoryState`, and queues the rest on [`EditorStampQueue`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorStampQueue.java): a static job list drained on the overworld `LevelTickEvent.Post` under a 20 ms/tick budget, always at least one job per tick (a plot can't be split). Action bar shows `Setting up plots… n/N` then `Plots ready.`; the log gets `Editor plots ready: N stamped in T s`. Rules that keep it coherent:
- `EditorCategory.clearAllPlotJobs(overworld, dims, keep)` does the state resets now (labels, strays, undo, cancels the queue) and returns the erases as jobs; the entering category's own erases are skipped because every stamp erases its own footprint first. `clearAllPlots` is "run those jobs now" for the sync callers (`runExit`, deletes).
- Each editor's `enter(…, stamp)` overload skips the restamp when the category entry has already stamped that plot.
- Every whole-kind restamp (`stampAllPlots`, `stampAllSectionPlots`, tunnel/track kind stamps, the stage restamps) calls `EditorStampQueue.flush()` first so it never races a fill; `flush` is a no-op from inside a job.
- Labels/roster appear before the fill completes on purpose (they are registry-driven) — a click on an unstamped tile issues a single-plot enter, which stamps it.

**"Already standing in it" is one test (v0.919.0, [PR #1464](https://github.com/bh679/dungeon-train-mc/pull/1464)).** The X menu's *Go here* (`walkTo`) and the panel's *Enter* (`enterInside`) restamp only when the player is not already inside the target plot — a walk to the menu must not throw away unsaved edits. That decision is `EditorPlotScope.standingIn(ServerPlayer, Template)` for every editor: it runs the same `EditorCategory.locate` cascade the HUD, save and reset use and compares on the same four-segment `EditorPlotScope.keyFor` key (`<category>:<kind>:<id>:<name>`; `EditorCategory.of(Template)` supplies the category for a not-yet-located model). The per-editor private copies it replaced had drifted (`equalsIgnoreCase` in portals, `equals`/`==` elsewhere, and `TrackEditor.resolveName` lacked the `+ 2` roof headroom every other `plotContaining` and the client `TrackSidePlots.containsWithMargin` have — so *Go here* from the track tile roof wiped edits while the HUD said "inside"). Names compare exactly; `/dt editor portals enter <name>` and the group-landing path pass the registry's canonical spelling. The command-path `enter(…, onTop)` always stamps (that is the reload a relay Load needs — PR #1457). `EditorPlotScopeKeyTest` pins the key contract.

**Per-kind facts live on `Template` (v0.1587.0, [PR #2398](https://github.com/bh679/dungeon-train-mc/pull/2398)).** Each `Template` record answers its own `plotKey()`, `dirtyKey()`, `snapshotKey()`, `plotCategory()`, `sidecars()`, `invalidateSidecarCaches()`, `weightStore()` (`TemplateWeightStore`, empty where a kind has no weights), `address()` and `saveAs()`. `TemplateSidecars`, `TemplateCopy`, `EditorDirtyCheck`, `EditorTemplateAddress` (a parser table keyed by type token, pinned by a round-trip test over every permitted record) and `EditorSaveAsKinds` read those rather than switching per kind. A relay `(BuilderPhotoPaths.Kind, subKind, id)` becomes a `Template` in one place, `RelayTemplates.resolve`. `/dt save model` and `/dt editor view` resolve ids through `TemplateDirtyKeys.parseExisting`, which checks each kind's registry, so typos are refused and `save model chunk_frames chunk_frame.<name>` saves a frame. On the client, `PlotCategory.command(Verb, id, name)` is the one command table (weight, phase, level, enter, remove, label, builder, new, clear) every menu reads; tracks/portals weight needs a variant name, and portal rooms are removed by name (`portals reset <kind> <name>`). `PlotCategoryCommandsTest` pins every string. Adding a template kind means adding a record and its facts; the compiler finds the rest.

**One resident type, one origin (v0.888.0, [PR #1420](https://github.com/bh679/dungeon-train-mc/pull/1420)).** Every category now lays its plots out from the same `(0, PLOT_Y, 0)` origin — the disjoint per-category Z lanes (`CONTENTS_FIRST_Z = 150`, `TRACKS_FIRST_Z = 475`, sized by an 8-sub-variant guess) are gone, because a contents group grows along +Z without bound and the `enemies` group had already run into the Dimensions lane (the HUD called its far members "Dimensions / moria"). Only one category is ever standing — the **resident** one, `EditorStampedCategoryState`, now mirrored into `DungeonTrainWorldData.editorStampedCategory` and restored on `ServerStartedEvent` — and every "which plot is here" question is answered only for it:
- `EditorStampedCategoryState.isActive(category)` gates every editor's `plotContaining` (`CarriageEditor`, `CarriagePartEditor`, `CarriageContentsEditor`, `TrackEditor`, `PillarEditor`, `TunnelEditor`, `PortalRoomEditor`, `TrackSidePlots.locate` per kind). Strict: no resident category ⇒ no plot anywhere. `EditorCategory.locateAt` walks one category's arms instead of eight.
- A category switch erases only the previous category (`clearAllPlotJobs`; all four when the world predates the record, or after `editor exit`). Each erase job carries a `BoundingBox footprint`; `runEnterCategory` runs the ones under the landing plot **synchronously before** stamping it (`EditorStampQueue.partitionOverlapping`), queues the rest, then queues [`EditorLayerSweep`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorLayerSweep.java) ahead of the fill: every non-air section of the plot layer (loaded chunks, up to a 600-block legacy Z floor) minus the landing box goes to air. That sweep — generalised from the old portal column sweep — is the safety net for anything the layout no longer predicts (old-lane plots, a renamed variant, the named track tile whose cage `TrackEditor.clearPlot` misses). It also means blocks an author left **outside** every plot (the red-ghost strays) are erased on a type switch.
- Single-model enters (`editor enter <carriage>`, `contents enter`, `portals enter`, `tracks`/pillar/tunnel/part enters) call `EditorCommand.ensureCategory` first, so entering one template of another type does the full category switch rather than stamping into the resident type's plots.
- `Template.Contents.plotSize` is the plot's own box (the corridor for the portal contents) and `Template.Track.editorPlotOrigin` the named tile's slot — the strays sweep, the erase footprints and the layer counts all read these.
- Dev checks: `/dungeontrain debug editor-locate` prints the `(category, model)` the status HUD resolves for the running player plus `resident=`; `editor-layer` counts blocks inside vs outside the resident category's plots over loaded chunks (expect `blocksOutsidePlots=0` once a switch has settled). Both work over RCON with `execute as <player> run …`, which is how the rule is proven headlessly (server + `runClient -PquickJoin` + RCON, ~70 s a pass).

**Where a plot entry lands you (v0.907.0 [PR #1449](https://github.com/bh679/dungeon-train-mc/pull/1449); one seam since v0.917.0 [PR #1462](https://github.com/bh679/dungeon-train-mc/pull/1462)).** Every editor's `enter(…)` ends in a single call to [`EditorPlotArrival.land(player, level, origin, footprint, onTop, inside, doorBase)`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorPlotArrival.java): `onTop` → the roof, three blocks −X of the plot's menu anchor (`EditorPlotLabels.anchorAbove`), facing +X; else `Inside.FRONT_DOOR` with a door → the −X doorway's lower cell facing in; else the footprint centre with the player's own heading. `doorBase` is `null` for kinds with no doorway (parts, pillars, track tiles, tunnels) and for a portal room whose `doorBases` came back empty — both land at the centre, so there is no per-editor special case. Every inside landing then runs `freeCell` (preferred → its +X row → nearest interior cell by expanding shells) so a walled-up doorway or filled centre still lands in air. Change landings in `EditorPlotArrival`, not in the editors; `EditorPlotArrivalTest` pins the roof formula, the free-cell search and the `landing` dispatch without a server.

**The rest of a plot's plumbing is shared the same way (v0.1574.0 [PR #2385](https://github.com/bh679/dungeon-train-mc/pull/2385)).** Four helpers in `editor/` hold what every per-kind editor used to carry a copy of; change these, not the editors:

- [`EditorPlotCage`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorPlotCage.java): the bedrock cage along the twelve edges one block outside the footprint. `setOutline(level, origin, size, state[, flags])`; the building-sized plots pass `EditorPlotCage.QUIET` (no neighbour updates, no drops), portal rooms use `setOutlineGuarded` so an observer on the template's outer face never sees the boundary writes.
- [`EditorPlotBox`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorPlotBox.java): `contains(pos, origin, size)` is the one plot-contains test (one block of margin on every side, two blocks of headroom above the cage for the roof landing); `erase` / `eraseWithHeadroom` / `fill` are the one erase, dropping block entities before the air write.
- [`EditorSessions`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorSessions.java): one per-player return point for every editor. `rememberReturn` is first-entry-wins, so a player who walks from a carriage plot into a tunnel plot still goes back to where they left the world, and `/dungeontrain editor exit` is one press. Before this, three editors kept their own maps and stacked entries needed one exit each.
- [`EditorSave`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/EditorSave.java): `toSource(what, primary, sidecars...)` is the dev-mode tail of every save. Skipped when `EditorDevMode` is off; the template's own source write decides the `template/SaveResult`, and a sidecar (variant pools, container links) that fails to reach the source tree is logged, not fatal.

Every editor's `save` returns the shared `template/SaveResult` now; the per-editor copies and the store adapters that converted between them are gone.

**Stamp, enter, view and reset are `Template` methods (v0.1578.0 [PR #2390](https://github.com/bh679/dungeon-train-mc/pull/2390)).** The sealed [`Template`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/template/Template.java) interface is the one dispatch for "do this to a plot"; the per-kind `instanceof Template.X` chains that re-encoded it in `EditorCommand` and `WholeCarriageEditor` are gone (55 → 19 sites repo-wide, the rest being layout predicates in `EditorCategory` and the client's `CategoryTemplatesScreen`). A new record kind fails to compile until it answers each of these, where the old chains silently skipped `WholeHalf` (so `/dt editor whole` never stamped the half row) and `ChunkFrame`:

- `restampPlot(level, dims)` — the category fill and every row restamp. Track-side kinds stamp **their own named plot**, never the row (`Track` and `Adjunct` joined `Pillar` and `Tunnel` here): `EditorCategory.trackModels()` lists every `(kind, name)`, so a row stamp per model was N stamps of the same row, and `/dt reset` on a named tile or adjunct now leaves the others' unsaved edits alone.
- `resetEditorPlot(level, dims)` — `/dt reset`; defaults to `restampPlot`. Only `PortalRoom` overrides (`PortalRoomEditor.resetToSaved`: also reverts the size and forgets the resize memory), so a plain category fill never does that.
- `enter(player, onTop, stamp, inside)` — abstract; each record delegates to its editor's `enter`. `walkTo(player, onTop)` and `enterInside(player, inside)` are defaults that restamp only when `EditorPlotScope.standingIn` is false; `Building`, `ChunkFrame`, `LostCity` and `Staged` override them to never restamp on a walk. `EditorCommand.runEnterCategory` lands on the first model with `enter(player, true, false, FRONT_DOOR)` after stamping it itself; `EditorPlotActionPacket`'s `ENTER_INSIDE` / `GO_HERE` are `model.enterInside` / `model.walkTo` for every category, so a named pillar/adjunct/tunnel plot you are standing in now keeps its edits on Enter (the old arms checked the default name).
- `editorPlotOrigin(level, dims)` + `plotSize(dims)` — `editor view <category> <id>` reads these for every kind; there is no "view not supported" kind any more.

`WholeCarriageEditor.kindOf(Template)` is the one place the three Whole records are told apart; everything else there switches on the `WholeKind` it returns. `EditorTemplateAddress.resolve` has its `STAGED` arm, and `EditorSaveAsKinds`' track-side restore calls `restampPlot` instead of a `default -> {}` switch.

**One plot lifecycle: `PlotEditor<T>` (v0.1589.0 [PR #2400](https://github.com/bh679/dungeon-train-mc/pull/2400)).** [`editor/PlotEditor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/PlotEditor.java) owns enter (reload / walk / panel Enter, ending in `EditorPlotArrival.land`), stamp, clear, `plotContaining → Optional<T>` and save (through `EditorSave.toSource`) as `final` methods. A kind's editor answers only `category`, `snapshotKey`, `origin`, `size`, `resident`, `place`, `capture`, `persist` and `describe`, plus optional hooks: `door`, `captureVoid`, `erase`, `beforeStamp`, `sidecars`, `stampOnEnter`, `advancement`, `afterEnter`, `afterSave`.

- **Track-side:** one `TrackSidePlotEditor` configured by a `Spec` per `TrackKind`; `TrackSideEditors` holds the eight instances (tile, three pillar sections, two stairs adjuncts, two tunnels) and their fallback geometry.
- **Whole:** `WholePlotEditor.room()` / `half()` / `group()`. **Carriages:** `CarriagePlotEditor.get()`; row layout, create, duplicate, resize and save-as stay on `CarriageEditor`.
- `PlotEditors.editorFor(Template)` gives the editor for a template you only hold as `Template`.
- `TrackEditor`, `TunnelEditor`, `PillarEditor`, `WholeCarriageEditor` and `CarriageEditor` keep their public statics as thin delegates for now; new code should call the instance.
- Still static: PortalRoom, Contents, Part, Workbench, LostCityReference, Building, ChunkFrame.
- Entering a **named** track-side variant now lands on that variant's own plot, not the row's default.


On dev branches (anything not `main`), the title screen replaces the vanilla **Singleplayer** button with **New World** — clicking it skips `CreateWorldScreen` entirely and drops straight into a fresh creative-mode world on the Dungeon Train default preset, cheats enabled. Each invocation generates a new `Dev World <ts>` save so rapid iteration never collides on existing folder names. Hold **Shift** at any time to swap back to the vanilla Singleplayer button (existing world list).

- Implemented by [`DevQuickWorldHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DevQuickWorldHandler.java) using NeoForge's `ScreenEvent.Init.Post` (button install — *New World* is wired in `visible=true` and the vanilla *Singleplayer* button is set to `visible=false` at install time) + `ScreenEvent.Render.Pre` (per-frame visibility flip from `Screen.hasShiftDown()`).
- Branch-gated identically to the [Version HUD overlay](#version-hud-overlay) — release jars (built with `branch=main` stamped into `dungeontrain_version.properties`) skip the handler entirely, so the title screen looks vanilla.
- Calls `Minecraft.createWorldOpenFlows().createFreshLevel(...)` with `GameType.CREATIVE`, `Difficulty.NORMAL`, `allowCommands=true`, a random seed, and a `Function<RegistryAccess, WorldDimensions>` that resolves the `dungeontrain:dungeon_train` preset (falls back to `WorldPresets.NORMAL` if it ever fails to resolve).
- Compatible with the existing CreateWorldScreen flow — the regular Singleplayer (Shift held) → Create New World path is unchanged. The shortcut is purely additive.

Use case: when a code change needs in-game verification across many quick test cycles (collision tweaks, render tuning, content edits), the shortcut cuts the test loop from ~10 clicks + typing a world name down to a single click — and since v0.111.0, no Shift modifier needed.

## Dev first-launch defaults (no accessibility onboarding, muted)

**Since:** [v0.641.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.641.0) — [PR #1075](https://github.com/bh679/dungeon-train-mc/pull/1075)

A fresh checkout or worktree has no `run/options.txt`, so vanilla treats the launch as a brand-new
player's: `Options.onboardAccessibility` defaults to `true` and `Minecraft.addInitialScreens` puts the
narration **accessibility onboarding screen** in front of the title screen, at 100% master volume.
On a dev build both are pure friction — it is by definition not somebody's first launch.

On dev branches (anything not `main`), the client now clears both itself:

- Master volume is set to **0%**.
- The onboarding flag is cleared via vanilla's own `Options.onboardingAccessibilityFinished()`, so the
  screen is never constructed and the client goes straight to the title screen.
- One INFO line is logged (`DevFirstLaunchDefaults`) so the silence never reads as a bug.

Details:

- Implemented by [`DevFirstLaunchDefaults`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DevFirstLaunchDefaults.java)
  on `FMLClientSetupEvent`. Mod loading finishes inside the initial `LoadingOverlay` reload, and
  `onGameLoadFinished` → `buildInitialScreens` → `addInitialScreens` all run *after* it — so clearing the
  flag there means the screen is never built, rather than cancelled after the fact.
- Branch-gated on `DungeonTrain.isDevBuild()` — the same `!"main".equals(VersionInfo.BRANCH)` signal the
  [Dev TitleScreen shortcut](#dev-titlescreen-shortcut) and [Version HUD overlay](#version-hud-overlay)
  use. Release jars skip it entirely, so players keep the vanilla onboarding.
- **Applies once, on a fresh profile.** The second gate is `onboardAccessibility` still being set —
  exactly the condition under which the screen would have appeared. Turn the volume back up and it
  sticks across relaunches; `rm run/options.txt` to get the fresh-profile behaviour back.

### Muted CLI / headless launches (every launch)

**Since:** [PR #2086](https://github.com/bh679/dungeon-train-mc/pull/2086)

A client launched from the command line by an agent, or through a headless seam, starts at **0% master
volume on every launch**, even with an established `run/options.txt`. `build.gradle` passes
`-Ddungeontrain.muteSound=true` when:

- Gradle was started from an agent shell (`CLAUDECODE` or `AI_AGENT` set in the environment), or
- any headless seam is used: `-PquickWorld`, `-PquickJoin`, `-PperfTest`, `-PtradeValueIcons`,
  `-PshaderSweep`, `-PtvPoseShots`.

```bash
./gradlew runClient -PmuteSound         # force muted
./gradlew runClient -PmuteSound=false   # keep the saved volume, even from an agent shell
```

The mute is applied in memory only and is never saved at mod setup. Until
[PR #3146](https://github.com/bh679/dungeon-train-mc/pull/3146) it saved `options.txt` there, before mod key mappings had
read their saved keys, so every muted launch wrote **every mod's keybinds** (JEI, TrashSlot, Weapon Master,
Ragdolls…) back to their defaults. If a dev client's mod keys keep reverting, look for an `options.save()` during
`FMLClientSetupEvent`. Release builds never ran this code.

### Run folders with a saved internet "yes"

**Since:** [PR #3381](https://github.com/bh679/dungeon-train-mc/pull/3381)

A saved answer to the internet question only counts if the run folder carries this player's or this computer's
owner mark (`config/dungeontrain-owner.json`). A test run folder prepared by writing a "yes" into
`config/discordpresence-client.toml` has no mark, so its first launch clears the answer and shows the question.
Launch it with `./gradlew runClient -Pbot=grant` instead. Dedicated servers don't run this check.

### File-driven in-game screenshots for headless Gate 2 (dev builds only)

**Since:** [PR #2469](https://github.com/bh679/dungeon-train-mc/pull/2469)

A dev-build client ([`client/DevShotRequest`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DevShotRequest.java), gated on `DungeonTrain.isDevBuild()`, never active in a shipped jar) polls `<gameDir>/dev-shots/` every 10 client ticks. Touching `run/dev-shots/<name>.request` makes it dismiss any open screen (an unfocused window sits on the pause menu), hide the HUD, let five frames draw, grab its own framebuffer to `run/screenshots/<name>.png` with vanilla's `Screenshot.grab`, restore the HUD and delete the request file. It needs no screen-capture permission and no keystrokes, so a headless harness that already drives the dedicated server over RCON (`tp`, `time set`, `gamemode`) and a `runClient -PquickJoin` client can take real in-game shots:

```bash
mkdir -p run/dev-shots && touch run/dev-shots/01-small-islands.request   # then wait for run/screenshots/01-small-islands.png
```

### `-PsodiumExtra` loads Sodium from `run/mods` ([#3416](https://github.com/bh679/dungeon-train-mc/pull/3416))

`./gradlew runClient -PsodiumExtra` runs the dev client with Sodium and Sodium Extra, to test DT's hook on Sodium Extra's coordinates overlay. Sodium Extra comes from the Gradle classpath, but Sodium cannot: its published jar is a library wrapped around the real mod jar, and both claim the mod id `sodium`. On the classpath the loader keeps the wrapper, drops the mod as a duplicate, and stops with "sodium is not installed". From the mods folder, Sodium's own locator loads the inner mod.

So the `syncSodiumDevJar` task copies it to `run/mods/dev-sodium-extra-flag.jar` before the launch. The next `runClient` without the flag deletes that one file. Nothing else in `run/mods` is touched.

### `-PquickWorld` refuses a save that does not exist

**Since:** [PR #2199](https://github.com/bh679/dungeon-train-mc/pull/2199)

`./gradlew runClient -PquickWorld="<name>"` fails at Gradle configuration time, before any JVM
starts, when `run/saves/<name>/level.dat` is missing; the error lists the saves that do exist.
Without the guard vanilla's quick-play path created the empty folder, the BetterX library's
Guardian prompt appeared over it, and the load failed back to the title screen (a deleted
auto-generated "Dev World <timestamp>" is the usual cause). `BclibFixPromptMixin` also skips that
prompt for any save folder with no `level.dat` / `level.dat_old`, since there is nothing to fix.
The same check runs on the `server` run's copy of the flag, honouring `-PserverDir`.

The decision is made in the build script rather than the game, because the forked run inherits the Gradle
daemon's environment, not the invoking shell's. The mute is saved to `options.txt`, so a later manual
launch from the same `run/` also starts muted until you raise the volume once.

## Custom-content prompt: "I'm a dev — ignore" (dev builds)

**Since:** v0.896.0 — [PR #1433](https://github.com/bh679/dungeon-train-mc/pull/1433)

The **Custom train content** prompt (New World / reboard, or at join as the fallback) normally offers
two answers: *Default Train* (suppress the content, run counts) or *Custom Train* (keep it, run is
Free Play). A dev checkout's user tier is nearly always populated — the editor auto-writes it — so on
a dev build every new world cost either the in-progress content or the stats.

On dev builds (`DungeonTrain.isDevBuild()`) a third, plainer button sits under the two cards:
**I'm a dev — ignore**. It keeps the custom content loading *and* the run Live.

- Recorded per-world as `CustomContentChoice.DEV_IGNORE` (`dev_ignore` on `DungeonTrainWorldData`),
  and rememberable like the other two (`CustomContentPreference.DEV_IGNORE`; shows as **Dev: ignore**
  under Options → Dungeon Train → Custom Train Content, dev builds only).
- The waiver lives in one place — `EditorContentIntegrity.isSessionFreePlay()` — and applies only
  while `isDevBuild()` is true. A release build reads a carried-over `DEV_IGNORE` as `ALLOW` (Free
  Play); the join-time handler records `ALLOW` outright, and the options screen shows it as *Always
  continue*.
- Logging in to a dev-ignored world skips the Free Play badge and the prompt
  (`… dev-ignored for this world; <name> joined Live`). `/customcontent` reports
  *ON … and the run still counts (dev build)*.
- `CustomContentChoicePacket` now carries the choice id (string) rather than a boolean.

## `/dtp` and run restores keep the carriage numbering ([#2931](https://github.com/bh679/dungeon-train-mc/pull/2931))

`/dtp <x>` and the admin run restore spawn a fresh train at the destination, numbered on from the depth instead of from 0 (the `pIdxBase` seam nap wakes use). A restore numbers from the run's own travelled count. `/dtp` numbers from `x / 34.27`, makes that the player's travelled count, raises the world carriage counter, clears the global difficulty offset (it would now count the depth twice) and marks the run Free Play. So after a `/dtp` the HUD carriage number, Diff-Level, echoes, loot and carriage ids all read the destination's depth, and `/dungeontrain difficulty` shows no offset. The landing log line (`/dtp landing confirmed … carriage pIdx=… travelled=… positionTier=…`) gives the depth the player landed at.

## `/new-world` — re-roll a fresh world from inside the current world

**Since:** [v0.181.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.181.0) — [PR #227](https://github.com/bh679/dungeon-train-mc/pull/227)

The `/new-world` client command short-circuits the **death-screen → New World** flow so you can re-roll a world without dying or returning to the title screen first. Useful when iterating on world-gen, spawn placement, or any feature that depends on a fresh seed.

```
/new-world          fresh seed, current preset (default)
/new-world fresh    same as the no-arg form (explicit)
/new-world same     re-roll the SAME seed — useful for reproducing a specific bug
```

Implementation: [`NewWorldCommand`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/NewWorldCommand.java) (client-only, registered via `RegisterClientCommandsEvent`) calls into the same `DeathScreenLayoutHandler.launchWorld(Screen, boolean)` entry point the death-screen buttons use. That means the **Sable pre-drain runs identically** to the death-screen path — see [Compatibility § Save hangs on `Saving worlds` after rapid world-switch](Compatibility) for the chunk-map race this avoids.

Refuses to run on multiplayer servers (`mc.getSingleplayerServer() == null` → "/new-world only works in singleplayer.").

This command is **always available**, not branch-gated — it's a thin shortcut over an existing UI path, not a separate code path that would diverge from release behavior. The branch-gated dev-iteration shortcut on the title screen is [Dev TitleScreen shortcut](#dev-titlescreen-shortcut) above.

## Worldgen perf debugging (`[gen.timing]` + band early-outs)

Two runtime toggles for profiling DT's chunk-generation cost (both op-only, live, no restart):

```
/dungeontrain debug gen-timing on|off|status       # [gen.timing] per-chunk cost attribution in latest.log
/dungeontrain debug band-earlyout on|off|status    # A/B kill-switch for the off-band worldgen skips
/dungeontrain debug biome-memo on|off|status       # A/B kill-switch for the biome hook's per-column memo
/dungeontrain debug substep-tuner on|off|status    # A/B kill-switch for the Sable substepsPerTick tuner (2→1 on a real train)
```

`substep-tuner` (default **on**, since v0.922.0 engaging at ≥ 12 resident sub-levels — every real train, single-player included) is the physics-side twin of `band-earlyout`: `off` restores Sable's baseline substeps at the next reconcile, so flipping it mid-ride gives a matched A/B on the `[mspt]` line, which since the same release ends with `physMs=<mean native Rapier step per tick over the window> substeps=<live value> blockChanges=<carriage block edits in the window>`. `physMs` is the number to read when a ride "feels laggy": it was invisible before (70 % of the server thread, found only by jstack) and is what the tuner halves. See [Compatibility](Compatibility#one-rapier-scene-per-level--adaptive-substepspertick-on-long-trains) for why one substep costs nothing on DT's kinematic-only scene.

`gen-timing` (default **on** in dev builds, off in prod) drains per-window worker-thread cost into a DEBUG log line: `[gen.timing] … perChunk df=… biome=… track=…` — the per-chunk figures are the load-bearing numbers while riding forward. Off-thread samplers report window totals: `sphSample`/`sphApply` (foreign spheres) and `endSample`/`endApply` (End-band samples). Divide by the sample count for per-sample cost; windows with sampler work but no chunks fulled are still logged. `OfflineChunkSampler` answers surface-rule and carver biome lookups from the sample chunk's own filled biomes (vanilla's `WorldGenRegion` pattern). Going to the biome source per lookup was ~70% of an End-band sample (#1585).

`netherStrip` (v0.1014.0, [#1646](https://github.com/bh679/dungeon-train-mc/pull/1646)) is the Nether-band foliage strip's **scan**, now on the worker at the `SPAWN` step ([`NetherFoliageStrip.compute`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/NetherFoliageStrip.java), hooked from the same `ChunkStatusSpawnMixin` inject as the upside-down `mirror` precompute). Only the few block writes still run on the server thread at `ChunkEvent.Load`. Before this it scanned every block of every band chunk on the server thread (the 5 s `DT-StallWatchdog` stall in the 0.983.0 lag reports); a section is now skipped unless its palette holds a strippable block (`LevelChunkSection.maybeHas`) and the six tag checks are cached per `Block` (`StrippableFoliage`, reset on `TagsUpdatedEvent`). Expect ~0.3 ms/chunk in the band. Common-config `netherFoliageStripPrecompute` (default `true`) turns the precompute off and scans inline at Load — same output, only where the work runs changes.

`band-earlyout` (default **on**) gates the off-band early-outs added in [#819](https://github.com/bh679/dungeon-train-mc/pull/819): O(1) window predicates ([`WorldGenCycle.netherInfluence`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/WorldGenCycle.java)) let the density raise ([`NetherBandTerrainDensityFunction`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/NetherBandTerrainDensityFunction.java)), biome forcing ([`BandBiomeDecision`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/BandBiomeDecision.java)) and track-bed feature skip chunks provably outside their bands. `off` restores the exact pre-#819 code paths — output is **byte-identical either way** (pinned by the seam-safety test suites), only timing differs, so flipping it mid-ride gives a clean matched A/B (~2.5–3× DT gen cost difference in overworld gaps). Same pattern as `debug physicsfreeze`.

`biome-memo` (default **on**) gates the per-thread column memo in the biome-source hook ([`ColumnBiomePlan`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/ColumnBiomePlan.java), [#1663](https://github.com/bh679/dungeon-train-mc/pull/1663)): the legacy override, band verdict, sampled Nether/End core biome and stretch look are computed once per column instead of once per quart (96× per column). `off` restores the exact per-quart path — output is **byte-identical either way**. The `[gen.timing]` line carries a `pick=` sub-bucket of `biome=`: the climate sample + table lookup vanilla itself would do, so `biome − pick` is DT's own cost. Headless slab A/B (7 band positions): DT's own share fell from ≈6.9 to ≈0.86 ms per FULL chunk; the BoP End core alone from 47 to 2.9 ms. Memo validity keys: the published contexts, the config cycle, the legacy-biome token and the live reverse slide.

## End-band sample trims and the memo verify switch (v0.1410.0)

The BetterEnd / BoP End bands copy a real End chunk per display chunk ([`EndBandSampler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/EndBandSampler.java) over [`OfflineChunkSampler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/OfflineChunkSampler.java)). [#2189](https://github.com/bh679/dungeon-train-mc/pull/2189) removed the throwaway-chunk overhead around the real work with the sampled blocks unchanged: the 17x17 ring of blank neighbour `ProtoChunk`s is built on first access (was 67% of a sample's allocation), the biome source is read once per column through [`EndBandBiomeFill`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/EndBandBiomeFill.java) (a 48-column x 5-height flatness probe gates it per source, with a WARN and plain lookups if a source ever varies with height), the carver pass is skipped when no possible biome has an AIR carver, and the WG heightmaps are not re-primed after the fill. Per 16x16 slab the sample's share of worldgen CPU went 38.6% to 26.7% and its allocation 3.45 GB to 0.98 GB; what remains (noise 29%, surface 39%, decoration 28%) is the real End chunk, because BetterEnd's terrain lives inside `NoiseChunk` (`NoiseChunkMixin.be_fillSlice`), not the density router, so the Deeper Dark in-place core design does not transfer.

Two things to know when profiling it:

- `DT_END_BAND_MEMO_VERIFY=1` in the server's environment checks every memoised biome answer against the live source, logs the first 20 mismatches and a running `End-band memo verify: N checked, M mismatches` line. Seed 4242: 1.3M checked, 0 mismatches.
- The End band is **not run-to-run deterministic** under the default `endBandTerrain = WORLDGEN` (samples on every worldgen worker): two runs of the same build differ in 22-78 of 256 chunks (moss/mycelium swaps, stalactites, jadestone). Compare End-band worlds against a same-build twin, never against an assumed 0-diff (board #16 has the item).

## Headless void-on-first-sight rides and JFR on the dev server (v0.1077.0)

Used for the End-band void-square fix (#1725). Boot `./gradlew runServer -PserverDir=<dir>` with RCON on, join a `./gradlew runClient -PquickJoin=127.0.0.1:<port>` client, then over RCON step a spectator along X (`tp` once a second by the tested speed) and probe the chunk column N chunks ahead on first sight and again ~8 s later while it is still in view:

```
execute if loaded <x> 100 <z>                                  # never probe an unloaded chunk — execute if blocks would generate it synchronously on the server thread
execute if blocks <x> 20 <z> <x+15> 131 <z+15> <x> 200 <z> all  # "Test passed" = all air = void
```

A chunk that is void on first sight and holds terrain on the revisit is a visible void square; one that stays void is a real gap between islands. `/dtp` arrivals use the same probe over the 21×21 view at +3 s, +11 s and +31 s. Count chunks still owed terrain afterwards by scanning the region files for the `dungeontrain:end_band_pending` attachment id (it is serialized only while set).

Profile the sampler with JFR: `jcmd <pid> JFR.start name=x settings=profile` on the `net.neoforged.devlaunch.Main @…/serverRunProgramArgs.txt` JVM (not the Gradle wrapper), forceload a strip, `JFR.dump`, then `jfr print --events jdk.ExecutionSample --stack-depth 80` and bucket samples by the innermost `OfflineChunkSampler` phase frame. `[gen.timing]` in `debug.log` gives `endSample`/`endApply` per window; divide by the chunks that reached `FEATURES` (each gets a sample), which for a forceload is the FULL area plus a one-chunk ring.

## World-load cost of the band context (v0.1065.0)

`NetherBandContextEvents.publish` runs on every server-side dimension load and again at `ServerStarted` (about 4× per boot). Its log lines carry the cost: `Nether-band terrain context (re)published on level load: … (N ms, overworld stretches N ms)` at DEBUG per load, and `… published: … (N ms, overworld stretches N ms)` at INFO for the final one. Since [#1706](https://github.com/bh679/dungeon-train-mc/pull/1706), [`OverworldStretchBiomes.resolve`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/OverworldStretchBiomes.java) reuses its build while the biome registry and TerraBlender's `Region` objects are the same, so only the first publish shows a non-zero `overworld stretches` figure (≈3 s headless; it was 16–23 s per boot rebuilt four times). A non-zero figure on a later publish means the memo missed. [`VanillaWorldgenLookup.get()`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaWorldgenLookup.java) builds the code-made vanilla registries once per JVM; each build logs `Vanilla worldgen lookup built on <thread> (N ms)` at DEBUG, so there should be one per game session.

## Vanilla biome twin lookup is lock-free and memoised (v0.1114.0)

[`VanillaBiomeTwins.twinFor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaBiomeTwins.java) is called for every tinted block from every chunk-mesh thread (`BiomeMixin`, `BiomeColorsTwinMixin`) and for every snow/ice check on worldgen workers. Since [#1772](https://github.com/bh679/dungeon-train-mc/pull/1772) it takes no lock: the twin/spawn maps live in a [`TwinTable`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/TwinTable.java) (copy-on-write, unmodifiable snapshots published under a write lock by `build`/`clear`), and the "is this X outside the WWOO stretch" answer comes from [`WwooStretchMemo`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/WwooStretchMemo.java), a 64-slot per-thread memo keyed on block X, the cycle instance (identity) and the live reverse slide — every input `SecondLapOverworld.lookAt` reads, so a hit is identical by construction. If you add a new input to `lookAt`'s answer, add it to the memo key; `WwooStretchMemoTest` compares memoised vs direct across real stretch edges and will catch a stale key only if the test's cycle exercises it. Measured: ~30 ns → 8 ns per call single-threaded, ~250 ns → 9 ns on 4 mesh threads (the old cost grew with thread count because of the lock).

## Carriage plot block reads are a keyed lookup (v0.1416.0)

Carriage blocks live in Sable's `LevelPlot`, not the host level, so DT reads them through [`CarriageDeck.blockInPlot` / `chunkInPlot`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/CarriageDeck.java) ([PR #2194](https://github.com/bh679/dungeon-train-mc/pull/2194)). Until then `chunkInPlot` walked `plot.getLoadedChunks()` comparing every chunk's position, once per block read, because nobody had confirmed which coordinate space `LevelPlot.getChunk` bounds-checks (a wrong guess returns `null`, which reads as air and silently switches the caller off). Read from Sable 2.0.5's bytecode: `getChunkHolder(local)` range-checks `0 <= x,z < 1 << logSize` and indexes `chunks[z << logSize | x]`, so it takes **plot-local** chunk coords; `toLocal(global)` is `global - (plotPos << logSize)`; `newChunk` stores every holder at `toLocal(chunk.getPos())`. Hence `plot.getChunk(plot.toLocal(new ChunkPos(pos)))` is exactly the chunk the scan found, at constant cost (about 1.4 ns against 4 to 8 ns for a 4 to 9 chunk plot). `onRemove()` clears the loaded list but not the array, so the method keeps an O(1) `isEmpty()` guard. `CarriageDeckChunkInPlotTest` pins the equivalence on the real `LevelPlot`.

Rule: to read one carriage cell, call `CarriageDeck.chunkInPlot` / `blockInPlot`; loop `getLoadedChunks()` only when you genuinely need every chunk (job sites, campfires, the cinematographer).

## Attributing a slow tick from a Lag log (`[mspt]` load fields, v0.1020.0)

The `[mspt]` line (every 40 ticks per level with a train) now ends with the non-physics suspects,
so `avgTickMs − physMs` can be attributed instead of guessed:
`gcMs= gcN= heapUsedMb= heapMaxMb= chunkWaitMs= chunkWaits= chunksLoaded= pendingChunkTasks= entities= onCarriages= tickMaxMs=`.

- **`gcMs`/`gcN`**: GC *pause* time and collections in the window (G1 Young/Old, ZGC/Shenandoah "Pauses"; concurrent cycles excluded). A full `heapUsedMb` near `heapMaxMb` with large `gcMs` is heap starvation.
- **`chunkWaitMs`/`chunkWaits`**: server-thread time blocked on a synchronous chunk load (`ServerChunkCacheWaitTimingMixin`, observe-only). Only waits still pending on entry count; already-loaded cache misses are ignored.
- **`entities`/`onCarriages`**: loaded entities, and non-player entities inside a resident carriage's world box (live contents mobs ride in world space, not shipyard coords).
- **`tickMaxMs`**: the worst single tick in the last 40. Far above `avgTickMs` means a spike, not steady load.

Fields are only ever appended; `scripts/perf/analyze.py`'s `parse_mspt()` reads every vintage by name.
Full field table: `scripts/perf/README.md`. Source: `perf/ServerLoadSampler`.

**Inside the train handler (`[stuck.timing]`, v0.1701.0):** `kill=` is now only the runway sweep; the carriage floor ejector has its own `wedged=`, and `killed=` counts what the sweep removed. On older logs `kill=` includes both. To tell a server-thread stall from a whole-process pause, compare `tickMaxMs` with `max=` on the `[frame]` line covering the same moment: if the client kept drawing, only the server thread stopped.

## Where a slow tick's time went (`tickMs`, `[mspt.phases]`) and stall vs pause ([#3159](https://github.com/bh679/dungeon-train-mc/pull/3159), v0.2260.0)

The `[mspt]` line now ends `tickMs= entMs= beMs= chunkMs= evMs= otherDimsMs= restMs=`: mean ms per tick
over the same 40-tick window as the other fields. `TickPhaseClock` keeps one exclusive clock for the whole
server tick, fed by observation-only mixins at vanilla's profiler labels, so the phases add up to `tickMs`
(`restMs` near 0; a large value means a probe did not apply or the timers are off).

A slow window (`tickMs >= 40` or `tickMaxMs >= 100`) also writes `[mspt.phases]` with every phase, entity
time split `entPlayers` / `entCarriage` / `entWorld`, and `top=` the three costliest entity types.
Physics and synchronous chunk waits are taken out of whichever phase they ran inside.

Both stall watchdogs print `watchdogLateMs=` and `gcMs=` on their dump and "recovered" lines in
`latest.log`. Lateness near 0 = only that thread stalled; lateness near the stall length = the whole
process stopped (GC if `gcMs` matches, otherwise the OS). A watchdog wake 500 ms late is logged alone as
`process paused ~N ms`, and a real stall the dump budget held back leaves a one-line note naming the frame.

`/dungeontrain debug ticktimers <on|off|status>` toggles the clock; `ticktimers stall <ms>` (dev builds)
sleeps the server thread to exercise the watchdog. Field reference: `scripts/perf/README.md`.

### What makes up `chunkTick` ([#3395](https://github.com/bh679/dungeon-train-mc/pull/3395))

`[mspt.phases]` ends with two groups after `top=`. Field list: `scripts/perf/README.md`.

| Fields | Meaning |
|---|---|
| `ctFilter` `ctCount` `ctSpawn` `ctBlocks` `ctCustom` `ctBroadcast` `ctTrack` `ctRest` | the parts of `chunkTick`, mean ms per tick; they add up to it |
| `spTries` `spLookups` `spBuilt` `spAdded` `spRefused` and friends | natural spawning, totals over the window |

`/dungeontrain debug ticktimers all` writes the line every window, slow or not; `slow` goes back to slow windows only.

**Spawn tries under the bedrock.** The spawner picks a try's height between the bottom of the world and the
surface. About 3 in 4 tries started in the sealed empty space under the bedrock, where `BasementSpawnGuard`
refuses every natural spawn, and did most of the lookups. `SealedSpawnStarts` ends those tries at once, so
`spLookupsSealed` should read 0. Switching it on mid-ride cut `chunkTick` by 46% to 65%, with the same number
of mobs added.

For an A/B in one ride, use `/dungeontrain debug sealedspawns off`, then `on`. It changes spawning, so using it
puts the world into Free Play.

## Sable Pathfinder: presence line + `-PnoSablePathfinder` A/B seam (v0.1069.0)

Sable Pathfinder is `optional` in `neoforge.mods.toml` (required on Modrinth, not listed on
CurseForge), so players split into two mob-pathing behaviours. Since
[PR #1714](https://github.com/bh679/dungeon-train-mc/pull/1714) every server start logs one INFO
line from `compat/SablePathfinderPresence` (`ServerAboutToStartEvent`, integrated and dedicated):

```
[DungeonTrain] Sable Pathfinder present (v1.4.0) — mobs path across carriages; villager POI/sleep/golem logic runs in sub-level coordinates
[DungeonTrain] Sable Pathfinder absent — Sable Mob Paths carries mobs across carriages
```

Grep a Lag log for `Sable Pathfinder` before reasoning about mob behaviour on carriages.

`./gradlew runServer -PnoSablePathfinder` (or `runClient`) boots the dev classpath without the
jar, matching an absent player. The 2026-09-30 headless A/B (4 interleaved arms, 15 carriages, 40
wandering villagers, parked and moving) found **no measurable `avgTickMs` or `physMs` cost** from
it; the shared >50 ms `tickMaxMs` spikes in that scenario were DT's own contents-despawn sweep.
What it does change: villagers on a carriage resolve POIs placed in the carriage's shipyard plot
(a bell became `meeting_point`, beds `home`), but none slept on a moving carriage in the test and
untagged mobs aboard vanished once the train moved (suspect `TrainTickEvents.killEntitiesAhead`,
tracked separately). Sable Pathfinder itself has no config; the ask to its author, should a cost
ever appear, is a per-region gate in `PathNavigationRegionMixin` rather than a per-node lookup.

Headless harness traps: on the dedicated server the `dungeon_train_flat` ground is **y=0** (mobs
summoned at track height fall into the void), and lines appended to `run/logs/debug.log` from
outside are overwritten by log4j — mark windows with wall-clock times instead.

## Log levels in player builds vs dev (v0.1024.0)

FML's `log4j2.xml` runs the root logger at `all` and writes DEBUG to `debug.log` **synchronously on the calling
thread**, so any DEBUG line is a server-thread cost for every player (a Lag report once stalled 6 s inside that
appender). Since [#1658](https://github.com/bh679/dungeon-train-mc/pull/1658) (`util/DtLogging`):

- **`games.brennan.dungeontrain.jitter`** (per-event physics/train probes: `[freeze.unpark]`, `[reanchor]`,
  `[pinCorrected]`, `[subTrack]`, `[colliderBatch]`, …) is **DEBUG in dev** (`runClient`/`runServer`) and **INFO in
  shipped jars**. WARN/INFO lines on it (`[tripwire]`, `[baseline]`, `[panic.canonicalPos]`) still reach players.
- **`games.brennan.dungeontrain.perf`** carries the 2 s window summaries Lag reports are read from — `[mspt]`,
  `[freeze]`, `[gen.timing]`, `[sweep.perf]`, `[ud-drain.win]`, `[despawn] dim=`, throttled `[stuck.timing]` — and is
  left uncapped, so they stay in players' `debug.log`.
- Repeating lines go through `util/ThrottledLog` (one summary per window with a count): `[tripwire]` per train
  (`trainTrips=`), portal "copy skipped", Nether-core decoration, the force-load "kept held" line.

Switches:

```bash
./gradlew runClient -PjitterDebug=false   # log like a player: jitter capped + dev traingen trace left off
```

To get the per-event lines from a **player's** install, have them add `-Ddungeontrain.jitterDebug=true` to their
launcher's JVM arguments. Adding a new probe: per-event → the jitter logger (guard any `String.format` with
`isDebugEnabled()`); once-per-window summary a Lag report needs → `DtLogging.PERF`.

### Perf lines are written off the calling thread, and the stall watchdog needs tick work (v0.1423.0)

Since [#2201](https://github.com/bh679/dungeon-train-mc/pull/2201) the perf logger's lines never touch the
appender on the server (or render) thread. Call `AsyncPerfLog.debug(PERF_LOGGER, format, args...)`
(`util/AsyncPerfLog`) instead of `PERF_LOGGER.debug(...)`: the call queues the already-evaluated arguments
(256 entries, oldest dropped on overflow, the next drained line preceded by `[perf.log] dropped N`) and a
daemon thread `DT-Perf-Log` calls the logger. Nothing else changes about the line, except that its
`[thread]` column reads `DT-Perf-Log`, so a `grep 'Server thread.*dungeontrain.perf' debug.log` returning
anything means a new call site bypassed the helper. Why: the 2026-10 sweep of 92 player logs found
`debug.log`'s synchronous flush under `PERF_LOGGER.debug` blocking the server thread 5 s+ twenty times.
Pass values, not live game objects, as arguments; the line is formatted later.

Since v0.1701.0 the watchdog's first stack dump comes at 750 ms, under the same 60 s cooldown and the cap of 10 short dumps per run. Sampled every 250 ms, it reliably catches stalls from about 1 s up.

**Rolling budget, client at 750 ms, Sable save phases (v0.2008.0, [#2870](https://github.com/bh679/dungeon-train-mc/pull/2870)).**
A Lag report of 24 Nov 2026 held a 1.1 s client freeze and 1.0 to 1.4 s server ticks and Sable saves, and none of them had a stack.
- **Rolling budget:** both watchdogs now cap short dumps at 10 per **rolling hour** (`util/RollingDumpWindow`), not 10 per run, so a world left open for hours keeps getting stacks. When the hour's budget is spent they log `short dumps … not dumped until <time>`. Stalls of 5 s or more are always dumped.
- **Client watchdog:** `client/perf/ClientStallWatchdog` dumps from **750 ms** (was 2 s). The chat lag prompt still waits for a freeze of 2 s or more (`PROMPT_MIN_FREEZE_MS`).
- **Sable save phases:** the `[DT-SableSave]` line splits Sable's `saveAll` into its own calls, `phases: changes, deps, move, save, holding, flush, prune, tickets, other`, plus `gc X ms`.
  - `serialise`/`write`/`sync` are a finer view inside those phases, not extra shares of the total.
  - A large `other` means the time is in `saveAll`'s own loop. A large `gc` means a collection landed in the save.
  - The phase wrappers are `require = 0`: after a Sable bump, a moved call reads 0 and its time shows up in `other`. Re-verify them against the bytecode on every `sable_version` bump.

`event/ServerStallWatchdog` now has a positive test as well as the idle one: a stack is dumped only when it
carries `MinecraftServer.tickServer`/`tickChildren`, `BlockableEventLoop.doRunTask` or the off-thread
chunk-load marshal `lambda$getChunk$0` (`isInsideTick`). A paused singleplayer server spins through
`runServer` bookkeeping (`Util.getNanos`, `logFullTickTime`, ModernFix `preventTicks`, `isPaused`) that the
idle test never matched, so a pause used to dump a stack every 10 s. Checked against the 172 dumps in that
corpus: all 84 real stalls carry one of those frames, none of the 88 pause dumps does. If a future stall
shape is missed, add its frame to `isInsideTick` with a captured fixture in `ServerStallWatchdogTest`.

## Shutdown watchdog and the shutdown trace (`[DT-ShutdownDiag]`, [#2889](https://github.com/bh679/dungeon-train-mc/pull/2889))

`event/ShutdownDiagnostics` watches every server stop (Save & Quit, `stop`) from its first step. It arms in the HIGHEST-priority `ServerStoppingEvent` listener and logs phases: **stopping listeners** (mods, DT's train cleanup), **vanilla saving players and chunks** (from the LOWEST listener), **closing levels** (first `LevelEvent.Unload`), **stopped**. If a stop is still running at 10, 20, 30 or 60 s, then every minute to 15 min, it logs `still stopping, in phase: …` with the Server thread's stack, every thread caught in file I/O or a log4j appender, and each level's chunk-map state. A normal stop takes 2 to 8 s and logs no dump.

It also writes `<gameDir>/dungeontrain/session/shutdown-trace.txt` with plain `java.nio`, not log4j, because a stalled disk can block log4j and silence every thread (the 2026-11-24 report). `ServerStoppedEvent` deletes it. If it is still there at the next launch, common setup logs `previous shutdown did not finish: last phase …` with its contents once, and renames it to `shutdown-trace-previous.txt`.

Reproduce a hang in a dev build with `./gradlew runClient -PshutdownHangMs=90000` (or `runServer`): a stopping listener sleeps that long, and the dumps name `onServerStoppingDevHang`.

## Autosave writes `level.dat` off the server thread ([#3158](https://github.com/bh679/dungeon-train-mc/pull/3158))

**Symptom:** a freeze at every autosave on a slow or busy drive. Stall watchdog stacks sit in `FileDispatcherImpl.write0`, `SetEndOfFile` or `MoveFileEx` under `LevelStorageAccess.saveDataTag → NbtIo.writeCompressed`: 27 stalls from 7 players in the lag reports of 25 Nov to 9 Dec 2026, most from one slow drive.

**Cause:** vanilla writes `level.dat` at the end of every save on the server thread, and `NbtIo.writeCompressed(tag, path)` opens the file with `SYNC`, so every buffer waits for the disk.

**Fix:** [`LevelStorageAccessAsyncLevelDataMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/LevelStorageAccessAsyncLevelDataMixin.java) wraps the one `saveLevelData(tag)` call in `saveDataTag`. Inside the periodic autosave it copies the tag and hands vanilla's own write (temp file, synced write, swap into place) to [`LevelDataWriter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/world/LevelDataWriter.java). The bytes and the crash safety are vanilla's; only the thread differs.

| Rule | Why |
|---|---|
| One write at a time, in order | An older copy can never land after a newer one |
| A waiting write is replaced by a newer one | Only the newest autosave matters |
| Every other save waits for the writer, then writes in place | Save and Quit, stop, `/save-all`, the pause save, `MarketSave` and `NapWakeSave` must be on disk when they return |
| The worker is not a daemon and exits when idle | A normal JVM exit finishes the write; an idle writer never holds the JVM open |

Any new code that reads or writes the live world's `level.dat` while the server is up must call `LevelDataWriter.shared().drain()` first (`NapBoundWorld.holdsLife` does).

**Reading the log:** the autosave total line now ends with the `level.dat` step:

```
[DT-AutoSave] autosave took 85 ms (pacer on); level.dat 0 ms on the server thread, written off-thread (previous write 4005 ms)
[DT-AutoSave] level.dat written off the server thread in 4003 ms
```

The second line is WARN from 1 s, so a slow drive still shows in `latest.log` without freezing the game. `written in place` means the writer is off.

**Switches:** `-Ddungeontrain.levelData.async=false` turns it off; `/dungeontrain debug chunk-saves leveldata on|off` flips it in a running game, and `/dungeontrain debug chunk-saves` prints `level.dat writer on: wrote N, replaced M, last X ms`.

**Reproducing a slow drive (dev builds):** `./gradlew runServer -PserverDir=run-server -PlevelDataWriteDelayMs=4000` makes every `level.dat` write sleep 4 s first. `tick sprint 6100` over RCON runs the server to its next autosave. Measured that way: 4,100 ms per autosave with the writer off, 50 to 87 ms with it on.

**Not covered:** player data files use the same synced write (`PlayerDataStorage.save`) and Sable's `pruneCache` closes empty storage files with an fsync on every save. Both are on the board.

## Client frame line (`[frame]`, v0.1300.0)

Every 10 s while a world is loaded, the client writes one `[frame]` line to `debug.log` on the perf logger
([#2022](https://github.com/bh679/dungeon-train-mc/pull/2022), `client/perf/ClientFramePerf` + `FrameTimeWindow`).
Nothing is logged at the title screen.

```
[frame] fps=58.7 cap=60 vsync=off frames=587 ms avg=17.0 p50=16.6 p95=18.9 p99=41.2 max=122.0 over33=4 over50=2 over100=1 paused=0 focused=yes screen=none
```

- `fps` is measured over the window (frames / wall time), not `Minecraft.getFps()`. `cap` is the video setting's limit (`max` = Unlimited).
- Percentiles come from a 1 ms histogram (0–250 ms + overflow) and are reported as the bucket's upper edge, never above `max`.
- `over33/50/100` count hitches, so stutter shows even when the average looks fine.
- `paused` (frames drawn while paused) and `focused=no` mark windows where DT's idle throttle caps the client at about 30 fps. Read those as the throttle, not lag.
- Cost: one `nanoTime()` call and one array increment per frame, no allocation, and one log line per 10 s.

## Live Eye performance line (`[live]`, v0.1239.1)

While a client streams with the Live Eye or decodes the Live Feed (a TV, a worn TV, the pinned viewer), it writes
one `[live]` line a minute to `debug.log` on the perf logger, and nothing while Live Eye is idle
([#1943](https://github.com/bh679/dungeon-train-mc/pull/1943), `client/live/LivePerfStats` + `LivePerfWindow`):

```
[live] role=stream+view size=1280x720@20 grabs=1198 skipped=0 grabMs avg=0.67 max=4.11 encFrames=1184 dup=14 encCpu=24% | view sessions=1 width=480 decoded=1195 stalls=0 runs=0 uploadMs avg=0.10 max=1.69 decCpu=6% | fps=110 worstFrameMs=34.82
```

- `role`: `stream`, `view`, `stream+view`, or `ended` for the one trailing line in the minute activity stopped.
- Streamer: `grabs` should be about 1,200 a minute at 20 fps; `skipped` counts grabs dropped because every
  read-back buffer was still waiting on the GPU (a GPU-bound machine); `grabMs` is render-thread time per grab;
  `dup` counts frames the encoder repeated because no new one arrived.
- Viewer: `decoded` should be about 1,200 a minute; `decoded=0` with rising `runs` means the decoder cannot
  reach the stream; `stalls` counts the 20 s no-frame watchdog firing; `width` is the decode width.
- `encCpu` / `decCpu` are percent of one core from `ProcessHandle.Info.totalCpuDuration()` (no process spawned).
  Java reports them on Windows and Linux; **on macOS they always read `n/a`**.
- `fps` and `worstFrameMs` are the client's frame rate and slowest frame in the window.

Reference numbers from a 12-core Apple Silicon Mac (2026-10-12): streaming adds about 0.7 ms to the average
frame, grabs take 0.6–0.7 ms, the encoder uses 17–30 % of a core and a 480-wide decode about 7 %.

## Editor tick-cost profiling (`[editor.timing]`, v0.827.0)

The Train Editor's per-tick server work lives in [`VariantOverlayRenderer.onLevelTick`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/VariantOverlayRenderer.java) — labels, type menus, hover, outlines, stray sweep — and the `[stuck.timing] overlay=` bucket never reaches the log there because the editor world has no train (the tick handler returns early). Since [#1344](https://github.com/bh679/dungeon-train-mc/pull/1344) dev builds log a 1 Hz DEBUG line while anyone is at plot height:

```
[editor.timing] overlay avg=3.21ms max=4.20ms ticks=20 players=1 stamped=CONTENTS
```

**Read it from the `runClient` stdout** (e.g. `./gradlew runClient > client.out`), not `run/logs/latest.log` — the file appender filters DEBUG. Healthy steady state is low single-digit ms at any plot; the pre-#1344 numbers were 33–36 ms at a plain Contents plot and 85–180 ms at a group parent.

What #1344 fixed, and the shape to keep:
- `CarriageContentsRegistry.allContents()` / `CarriageVariantRegistry.allVariants()` hand out **one immutable snapshot** until a `CUSTOMS` mutation (`customsChanged()` at every mutation site). Previously every call rebuilt the list and a fresh `Custom` record per id, and the editor called it once per template per pass — O(n²) per tick.
- `CarriageContentsEditor` / `CarriageEditor` resolve plot origins through an id→slot map memoised on the snapshot's reference identity (plus the group child-set identity for contents).
- [`ProvenanceCache`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/ProvenanceCache.java) memoises `UserContentPaths.provenanceOf` (the user/imported/bundled tint), flushed by every template-store write and by `TemplateStores.reloadAll`, with a 5 s TTL safety net.

Poor-man's profiler that found it: `jstack <client pid>` in a loop, keep the `"Server thread"` block, drop samples parked in `waitUntilNextTick` (that's the pause menu — `ServerStallWatchdog` logs those as 45 s "stalls", ignore them), histogram the top frames.

Headless A/B recipe (dedicated server + `runClient -PquickJoin=127.0.0.1:25571` + RCON `execute as Dev run dungeontrain editor carriages`) works for the Carriages category; `editor contents` used to stamp ~470 plots inside the command and block the server thread ~125 s on first entry, timing the remote client out; since [#1380](https://github.com/bh679/dungeon-train-mc/pull/1380) the plots fill in across ticks (`EditorStampQueue`), so the headless recipe works for Contents too.

## Measuring memory over a long ride

The question "is memory growing because of us?" is answered by an instance count, not by the heap
graph — a heap that climbs is normal on a train that has generated 4000 blocks of terrain. The
number that decides it is **how many `ServerSubLevel` objects survive a forced GC compared with how
many carriages are actually resident**. If it tracks the resident count (~20), nothing is retained;
if it tracks the number of carriages ever *spawned*, something is holding a handle strongly (see
[Compatibility ▸ A handle to a culled carriage kept all of its chunks](Compatibility#a-handle-to-a-culled-carriage-kept-all-of-its-chunks-v08130)).

The whole thing runs headless — no screen, no hands on the keyboard.

**1. A dedicated server whose console you can type into.** `runServer` does not forward stdin, so
feed it from a file that stays open:

```bash
: > /tmp/dtcmds.txt
tail -f /tmp/dtcmds.txt | ./gradlew --no-daemon -I scripts/perf/stdin.gradle runServer
```

`run/server.properties` needs `level-type=dungeontrain\:dungeon_train`, a pinned `level-seed`,
`online-mode=false`, `enforce-secure-profile=false`, `max-tick-time=-1` and a port that no sibling
worktree is using (25571 works). Delete `run/logs/latest.log` first — the previous run's `Done (`
line satisfies a readiness wait instantly.

**2. A rider, because the train needs one.** `TrainCarriageAppender` early-returns with no players,
so a fully headless server measures an empty world:

```bash
./gradlew --no-daemon runClient -PquickJoin=127.0.0.1:25571
```

**3. Make the train work.** Carriages only spawn and cull as the player *moves along the line*.
One carriage group is 37.4 blocks, so append a teleport to the command file every 15 s:

```bash
echo "execute as Dev at @s run tp @s ~37.4 ~ ~" >> /tmp/dtcmds.txt
```

**4. Sample the live set.** `jcmd` from a Homebrew JDK attaches fine to the toolchain JVM. Find the
server with `pgrep -f -i bootstraplauncher` (both JVMs match — check `ps -o args=` for `Server`):

```bash
jcmd <pid> GC.run
jcmd <pid> GC.heap_info | grep used
jcmd <pid> GC.class_histogram | grep -E 'ServerSubLevel |ServerLevelPlot |PlotChunkHolder |SableManagedShip |TrainTransformProvider '
```

Read those against the server's own `[mspt]` line (`carriages=` is the resident count) and the
`[anchor-div]` line (`registryCount=` is how many groups have ever been spawned). A healthy build
holds `ServerSubLevel ≈ carriages` while `registryCount` climbs freely.

Sample every four minutes for half an hour. The v0.813.0 fix moved the numbers from 21 → 637 live
sub-levels over 133 spawned groups to a flat 19–22.

## Backward train-generation trace (`[bwdgen]`)

When the train seems to end behind a player walking or standing backward, arm the backward-lane decision trace (op-only, live, default **off** everywhere):

```
/dungeontrain debug traingen on|off|status     # [bwdgen] once/sec per train + stall detector + [seamgap]/[anchor-div]
```

Each `[bwdgen]` line names the gate the backward lane reached that tick (`SPAWNED`, `FILL_RUN`, `NO_NEED`, `EDGE_RELOAD`, `EDGE_DEFER`, `FRONTIER_REAP`, `GATE_PENDING`, `GATE_CULL_LATCH`, `CHUNKGEN_DEFER`, `NOT_NEAR`) with the full state behind it: the player's carriage index read in their own group's frame (`playerPIdx`) next to an independent recomputation (`occupiedPIdx`, `skew` should be 0), the needed window, registry vs visible counts, the frontier anchor being resolved, and whether the player's own group is force-loaded (`heldOccupied`). A lane blocked for 5 s escalates once to WARN + chat (`STOPPED`), and walking to within 20 blocks of the visible tail logs `AT-TAIL`. `status` prints the last sample per train in chat.

Analyse a ride with `python3 scripts/traingen/analyse-bwdgen.py run/logs/debug.log` (read `debug.log`, not `latest.log` — the dev client and its integrated server share the run directory and clobber `latest.log`). It reports groups added, the tick the lane stopped, which gate stopped it with a verdict, the player-vs-lane race in carriages/min, the closest approach to the tail, and hold-window exposure. Since [#1268](https://github.com/bh679/dungeon-train-mc/pull/1268) the backward lane fills the needed range outward from the player's own group ([`TrainCarriageAppender.backwardFrontier`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainCarriageAppender.java)), so a healthy ride shows `skew=0` throughout and `registryCount == visibleCount`.

## Authoring carriage templates that ship with the mod

**Since:** [v0.25.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.25.0) — [PR #33](https://github.com/bh679/dungeon-train-mc/pull/33)

The in-world editor can write directly into `src/main/resources/data/dungeontrain/templates/` so author-built carriages get committed and shipped as the mod's bundled defaults. See the [Features wiki](Features#in-world-carriage-template-editor) for the full feature description; the workflow you'll typically follow on a checkout:

1. **Launch the dev client** — `./gradlew runClient`. The source-tree write paths only resolve when the game directory is `<project>/run`, which is what the dev gradle task uses.
2. **Verify dev mode is on** — `/dungeontrain editor status` shows `Dev mode: ON`. **Since [v0.142.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.142.0)** ([PR #183](https://github.com/bh679/dungeon-train-mc/pull/183)) the flag auto-defaults to `on` whenever the source tree is writable (which is exactly the `./gradlew runClient` case), so you no longer need to type `/editor devmode on` before each session. The manual command still works as a mid-session override (`/editor devmode off` pauses auto-promotion); the override resets back to the writable-source default on the next world load. In a packaged jar the flag stays `off` regardless, since source writes are no-ops there anyway.
3. **Build a carriage** — `/dungeontrain editor enter <variant>`, edit blocks inside the bedrock-cage footprint, `/dungeontrain editor save`. With dev mode on, each save writes BOTH `config/dungeontrain/templates/<variant>.nbt` (your local override) AND `src/main/resources/data/dungeontrain/templates/<variant>.nbt` (the bundled default for the next build).
4. **Verify** — `/dungeontrain editor list` shows `bundled: yes` for any variant whose source-tree NBT exists. The mod logs `Wrote bundled template <TYPE> to .../src/main/resources/...` on every successful source write.
5. **Commit the NBTs** — `git add src/main/resources/data/dungeontrain/templates/*.nbt && git commit`. Use the editor only for blueprint changes; the four `.nbt` files belong in the same PR as any code changes that depend on them.

If you didn't have dev mode on while saving, run `/dungeontrain editor promote <variant>` (or `promote all`) afterwards to copy from config-dir into the source tree. Same checkout-only requirement.

### Deletes mirror the source tree too

**Since:** [v0.831.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.831.0) — [PR #1348](https://github.com/bh679/dungeon-train-mc/pull/1348)

The delete commands (`editor reset <variant>`, `editor contents reset <id>`, `editor part reset <kind> <name>`, and the track-side `reset <kind>` / portal-room `remove`) are the inverse of the save write-through. Every delete removes the template's **user-tier** sidecars — `<id>.variants.json`, the `containers/<key>.contents.json` loot links, its `weights.json` entry and its slot in any `*.group.json` — so a name you reuse later starts clean. With dev mode on and a writable source tree, a **custom** template's delete also removes the promoted `src/main/resources/...` copy of each of those files (`TemplateDeletes`). Previously only the user-tier `.nbt` went, which left orphaned `weights.json` keys and group members in `src/` that `BundledCarriageAndContentsWeightsTest` then rejected.

A dev-mode source delete also removes the **exploded classpath copy** under `build/resources/main/` (`SourceTreeFiles.deleteWithClasspathTwin`). The dev classpath serves that directory, and every store's bundled tier reads from it, so deleting only `src/main/resources/...` let the next cache miss resurrect the template until the next `processResources` — a promoted dimensional-carriage parent kept its old group in the roster that way ([PR #1360](https://github.com/bh679/dungeon-train-mc/pull/1360)). Deleting a group **parent** requires a mode (`all` / `unparent` / `promote`, see [Editor Commands](Editor-Commands)); the pure logic is `editor/ParentDeletes`.

Two deliberate limits: a **built-in** `reset` (`default`, `standard`, `portal`, …) still means "drop my override, revert to the shipped fallback" and leaves the bundled copy, weight and group slot alone; and the cleanup is best-effort — every step is isolated and named in the chat reply (`Also removed: …` / `Could not remove: …`), so a source-tree hiccup never blocks the delete itself. Parts have no built-in/custom split, so a part delete in dev mode does remove the bundled copy (the reply says so; the registry entry lasts until the next build re-reads the classpath).

### New / duplicate carries every sidecar

**Since:** [v0.855.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.855.0) — [PR #1377](https://github.com/bh679/dungeon-train-mc/pull/1377)

The editor's **New** (`tracks new` / `portals new`, `portals group new`, `editor new`, `contents new`, `part new … current`) duplicates the template you're standing in, and it now copies **everything beside the `.nbt`**, not just `<id>.variants.json`: a carriage's `.parts.json` and `.contents-allow.json`, a dimensional carriage's `.copies.json` and `.contents-allow.json`, the `containers/<key>.contents.json` loot links, and the template's `weights.json` entry (weight, gate, Stage link, mode, flip, builder credit — everything but the display label). The `mode` tag is the one that matters most: for a dimensional carriage it holds the sky, walls, copies, exits and door settings, so before this a copy came up as a bare box under no sky.

One enumeration drives it — `editor/TemplateCopy` walks `TemplateSidecars.filesFor`, the same list the rename path moves and the relay install writes — so a sidecar added there is carried by New without a change. Each role is read config-first, then from the bundled classpath (`/data/dungeontrain/<subdir>/…`), so copying a bundled-only room like `house` still brings its variants. With dev mode on, every copied sidecar and the weights entry also land in `src/main/resources/...` (the same write-through as save), so revert them after test copies. Not carried on purpose: the source's own `.group.json`, its membership in other groups, and its photo.

**Save-as carries the variants sidecar from any tier** (v0.903.0, [PR #1444](https://github.com/bh679/dungeon-train-mc/pull/1444)). `CarriageContentsVariantBlocks.rename` / `CarriageVariantBlocks.rename` / the new `CarriagePartVariantBlocks.rename` move a user-tier `<id>.variants.json` when there is one, and otherwise write the cached / package / bundled sidecar out under the new id (`Carried N … entries` in the log). Before this, `editor contents enter armor10` → `contents save phtest` found no user-tier file to move, dropped the cache entry, and the dev write-through shipped `phtest.variants.json` with `"variants": {}`; the part editor never renamed its sidecar at all. As with every dev-mode save-as, the old id's `src/` files are deleted and the new ones written — `git checkout` the templates after a test rename.

**One variant document and store for every kind** (v0.1591.0, [PR #2403](https://github.com/bh679/dungeon-train-mc/pull/2403)). Every `<name>.variants.json` (carriage, contents, part, whole, track side) is now one `editor/VariantDoc`, loaded and written by `editor/VariantSidecarStore` through a per-kind `VariantAddress` record (`CarriageVariantBlocks.address(...)` and its siblings). The `*VariantBlocks` classes are thin facades; `CarriageVariantBlocks` still owns the cell codec. Behaviour is now the same everywhere: carriage sidecars keep copy `roll`/`scope`; a sidecar with no cells and the kind's default mirror is deleted at both tiers; out-of-footprint cells warn once per footprint; rename is move-or-carry; only parts invalidate `StageBlockIndex`. `VariantDocBundledRoundTripTest` asserts every bundled sidecar is a parse/write fixed point.

The loader walks `config-dir → bundled jar resource → hardcoded legacyPlaceAt` at runtime — see [Storage — three-tier loader](Features#storage--three-tier-loader-v0250) on the Features page for the full chain.

## The textures page ([#3467](https://github.com/bh679/dungeon-train-mc/pull/3467))

`dungeon.training/textures/` lists every texture in the modpack so players can make texture packs. Players add their packs and see what is still missing; their packs and mod jars are read in the browser and never uploaded.

- **The list:** `scripts/textures/build-catalog.py <dt jar> --out <dir>` reads the DT jar (and its jarJar'd siblings), every pinned modpack jar and the vanilla 1.21.1 client jar. It writes `catalog.json` (each texture's path, size, animated and editor-only flags).
- **Pictures:** only our own mods' textures are hosted (with their `.mcmeta`, so animations play). Mojang's and other authors' are listed but never hosted; `scripts/textures/not-hosted.json` keeps out art inside our jars that isn't ours (Twemoji, brand logos).
- **Editor-only textures:** matched by `scripts/textures/editor-textures.json` and hidden on the page by default. A new editor block needs a pattern there; the build fails on a pattern that matches nothing.
- **Where it's used ([#3470](https://github.com/bh679/dungeon-train-mc/pull/3470)):** `scripts/textures/usage.py` gives each texture a sixth field, a bit mask: 1 = on the train (template palettes, `variants.json` sidecars, stage palettes, template mobs and paintings, dimensional rooms; not chunk-dimension frames), 2 = in the biomes the train passes (band mods' worldgen data, structure templates, spawns). Blocks are followed blockstate → model → textures. What counts is set in `scripts/textures/train-bands.json`; blocks placed only from code go in its `blocks` list. Editor-only textures are never "used".
- **Refresh:** `release.yml` runs `scripts/relay/sync-textures-catalog.sh` after each real release, which opens or updates one PR on dp-relay (`auto/textures-catalog`). Merge it, then deploy the public pages.

## The perks page follows tree.json ([#2984](https://github.com/bh679/dungeon-train-mc/pull/2984))

The website's perks page (Value Adders only) shows `src/main/resources/data/dungeontrain/perks/tree.json` from main: perk ids, names, descriptions, tiers, classes, links and positions. `perks-tree-sync.yml` pushes it to the relay on every merge that touches it, and goes red hourly if the relay serves anything else. The page keeps only its own dev notes, work stage, reviewed flag and icon. When the owner edits names or text on the site, that edit becomes one PR on `auto/perks-tree-from-site`. Edit locally with `scripts/perks/editor/serve.py`.

## Community item trade values

**Live chat relay env (v0.1257.0):** the Discord live chat bridge needs `LIVE_CHAT_CHANNEL_ID` and `LIVE_CHAT_WEBHOOK_URL` on the relay (plus `LIVE_CHAT_DEV_CHANNEL_ID` / `LIVE_CHAT_DEV_WEBHOOK_URL` for the dev cap), and the relay bot must be able to read that channel. Unset, the routes answer 503 and the mod stays quiet. For a local test, a throwaway bot needs the Message Content **and** Presence intents or the gateway closes with 4014.

**Twitch chat relay env (v0.1259.0):** `LIVE_CHAT_TWITCH_CHANNEL` (defaults to `TWITCH_CHANNEL_LOGIN`), `LIVE_CHAT_TWITCH_BOT_LOGIN` and `LIVE_CHAT_TWITCH_REFRESH_TOKEN` (the bot account's refresh token, scopes `chat:read chat:edit user:write:chat user:bot`), refreshed with the existing `TWITCH_CLIENT_ID`/`TWITCH_CLIENT_SECRET`; a rotated token is kept in `<ANALYTICS_DIR>/twitch-chat-token.json`. Mint the token once with `node scripts/twitch-chat-auth.js` in the relay repo (needs `http://localhost:3177/callback` registered on the Twitch app), logged into the browser as the bot. The bot must be a moderator of the channel. Which cap's ring Twitch joins follows `TWITCH_SOURCE_CAP_LABEL`, so a Gate 2 run on the dev cap works with `dev`. Local test without Twitch: wrap `server.js` and replace `live-twitch-chat`'s `start` with a `createBridge({fetchImpl, wsFactory})` built on an in-process socket and a fake fetch for `id.twitch.tv` / `api.twitch.tv`.

The [item values page](Feature-Item-Values) runs on the relay; the mod only consumes it. Three tools keep the two in step.

| Task | Command | Output |
|---|---|---|
| Refresh the page's item list | `/dungeontrain debug trade-values dump` on a dev server or client | `run/trade-values-catalog.json` → copy to dp-relay `public/dungeontrain/items/catalog.json` |
| Refresh the page's icons | `./gradlew runClient -PtradeValueIcons` (renders at the first menu, then quits) | `run/trade-values-icons/` → copy to dp-relay `public/dungeontrain/items/icons/` |
| Ship approved values | `./gradlew pullTradeValues` (`-PtradeValuesUrl=` for a local relay) | `src/main/resources/data/dungeontrain/trade_values.json` → review the diff, commit in its own PR |

- **`pullTradeValues` is never part of `build`.** CI and the auto-release cascade build offline, so each pull is a deliberate, reviewable change.
- **Re-dump the catalog after a Trade Everything bump.** The catalog records each item's real villager quote; dp-relay's `item-values-trade-quote.test.js` fails if the page's pricing port no longer matches it.
- **Re-render icons after adding mods with new items.** Items with no icon simply show none on the page.

## Development hours figure (v0.1827.0)

The "hours of work" figure lives in **one** file: `docs/dev-hours/hour-index.json` on main
(`totalHours`). The in-game Contribute card bakes it at build time; the website's Support and Update
pages fetch it live from raw GitHub (dp-relay `public/dungeontrain/dev-hours.js`, with a fallback).
Never hard-code the figure anywhere else.

`.github/workflows/dev-hours.yml` refreshes it **daily** at 03:00 UTC: it clones every repo in
`scripts/dev-hours/repos.json` from GitHub (history only), unions their commit hours, and commits the
index to main. It reads the private dp-relay with the `RELAY_REPO_TOKEN` secret. The total never
shrinks; a lower one means a repo was skipped, and the run fails instead. **New sibling mod: add it
to `repos.json`.** Run by hand: `gh workflow run dev-hours.yml` (add `-f dry_run=true` to only print).
Details: `scripts/dev-hours/README.md`.

## Mob photo collections are generated (v0.1446.0)

Most Wanted (every hostile mob) and Nature Documentary (every animal) hold one `photo_subject` criterion per mob the train can spawn. Nobody edits their criteria by hand: `scripts/advancements/generate-mob-photo-collections.py` reads the mob candidates in the bundled `contents/`, `portals/room/` and `prefabs/block_variants/` sidecars, the entities saved in `contents/` and `portals/room/` template NBTs, and the spawns decided in Java (`extra_spawns` in `scripts/advancements/mob-photos/categories.json`), then adds whatever is missing to the two JSONs.

- **Runs on every build.** `processResources` depends on `generateMobPhotoCollections`, so add a mob to a sidecar, build, and commit the updated JSON along with it. CI's `modpack-checks` job runs the script with `--check`.
- **A new mob type needs one line.** An id with no entry in `categories.json` stops the build, naming the mob and the file it came from. Set it to `hostile`, `animal` or `skip` using the same rule as the in-game photo tally: a monster is hostile, any other creature is an animal, and passengers and non-living entities are skipped. `MobPhotoCategoriesTest` checks the vanilla lines against the game.
- **Nothing is ever dropped.** Existing criteria keep their keys and order, so banked progress and album slots stay put. New ones are appended, vanilla first. Setting an id to `skip` is the only way to take one out.
- **A mob spawned from code** has to be listed under `extra_spawns`. `MobPhotoExtraSpawnsTest` pins that list to `NetherMobSpawner` and `GloomslatePotMobEvents`; extend the test when a new Java spawner arrives.
- Player sidecars in `config/dungeontrain/user/` are runtime-only and do not feed the collections.

## Authoring weight tweaks that ship with the mod

**Since:** [v0.58.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.58.0) — [PR #73](https://github.com/bh679/dungeon-train-mc/pull/73)

Every in-game weight edit (`/dt editor weight`, `tracks weight`, `contents weight`, the `[-] Weight (N) [+]` HUD row) now writes to **both** the per-install `config/dungeontrain/.../weights.json` (your local override, as before) **and** `src/main/resources/data/dungeontrain/.../weights.json` (the bundled default that ships in the next jar) — no extra command, no `devmode on` toggle.

The auto-promote is gated on `sourceTreeAvailable()`, which only returns true when `FMLPaths.GAMEDIR.getParent()` resolves to a checkout with a writable `src/main/resources/`. End-user installs see no behaviour change — the source tree is unreachable, so the second write short-circuits to a no-op.

Workflow on a checkout:

1. **Launch the dev client** — `./gradlew runClient`. Same source-tree resolution as the template editor.
2. **Tune weights in-game** — use the editor menu's `[-] Weight (N) [+]` row, or `/dt editor weight <variant> <n>`. The success chat line lists only the config path, but the server log shows `Wrote bundled <kind> weights to .../src/main/resources/...` on every successful source write.
3. **Commit the JSON** — `git add src/main/resources/data/dungeontrain/**/weights.json && git commit`. The three weight files (`templates/weights.json`, `contents/weights.json`, `<track-kind>/weights.json`) belong in the same PR as the code that depends on them.

If the source-tree write fails for any reason (read-only mount, file lock), the in-game state stays correct — the config write already succeeded. A warn log surfaces the failure without breaking the command.

Before v0.58.0, dev-mode weight tweaks lived only in `run/config/` (git-ignored), so a session of in-game tuning was silently lost on commit unless you remembered to copy the JSON by hand.

### The player-side `weights.json` is an overlay of edits, not a snapshot

**Since:** [v0.876.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.876.0) — [PR #1404](https://github.com/bh679/dungeon-train-mc/pull/1404)

The per-install file (`<gameDir>/dungeontrain/user/.../weights.json`, all three kinds) holds **only the entries that differ from the bundled record** — `TemplateWeightOverlay.diff(merged, bundled)`, structural `TemplateMeta` equality on weight, gate, Stage link, mode, flip, label and builder. Each store keeps the bundled tier beside its merged view for exactly this comparison. Two consequences:

- **Bundled retunes reach every player.** Before, any setter wrote the *whole* merged map, so one edit to one room froze every other room's weight as shipped that day — and the overlay wins on reload, so a room later retired to weight 0 (`outsidethebox`) kept spawning for anyone who had ever touched a room setting. An old snapshot self-heals on its next write: redundant entries drop, entries that genuinely differ are kept as overrides (they are indistinguishable from deliberate ones).
- **A world with custom content disabled reads no overlay at all.** `openConfig()` returns nothing while `EditorContentIntegrity.isSuppressed()`, matching what `UserContentPaths.searchDirs` already does for every other store; the reload barrier re-runs the three `reload()`s when the choice flips. Previously the weights were the one store that bypassed suppression, which is how stale weights leaked into real (non-Free-Play) runs.

Dev mode is unchanged: `saveToSource` still writes the full merged map to `src/` — that *is* the bundled file. Note the overlay is diffed against the **classpath** copy (`build/resources`), which lags `src/` until a rebuild; the merged view stays correct either way, and the leftover delta entries prune themselves after the next build + write.

## Renaming and re-parenting templates without moving files

**Since:** [v0.825.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.825.0) — [PR #1339](https://github.com/bh679/dungeon-train-mc/pull/1339)

A template's **id is its file basename** (`book.nbt` is `book` in the registry, in `weights.json`, in every `<parent>.group.json` and in the plot layout), so an id change is a multi-file move and is refused for a bundled template — there is nothing in the user tier to move and the classpath copy would keep answering to the old name. The editor therefore renames the way a Stage does: a stable id plus a free-text **display label**.

- The label is the optional `"name"` field on the id's entry in the kind's `weights.json` (`"book": {"weight": 3, "name": "Tome"}`), so it overlays a bundled entry from the user tier, follows the id through a real `rename`, and writes through to `src/` in a dev checkout like every other weights edit (see the section above). Nothing at spawn time reads it.
- **X menu → Rename** now sets the label (works on built-ins, bundled rooms and sub-variants; blank clears it). Rows, tiles, plot signs and the sub-variant chips draw the label; the tooltip shows `Label · id` and the data sheet adds an `Id:` line, and every command still sends the id.
- Commands: `/dt editor label <id> <name…>`, `/dt editor contents label <id> <name…>`, `/dt editor <tracks|portals> label <kind> <name> <label…>`. The id-changing `rename` verbs are unchanged and stay on the command line.

Sub-variant membership already lives in the parent's `.group.json` rather than in the child, so **re-parenting never moves a file either**. `group move <child> <new_parent>` (contents and dimensional carriages) carries the member's weight, inline gate and Stage links across in one step — `remove` then `add` would reset them — and the **X menu → Move to…** picker offers *Top level* plus every eligible parent (move / promote / demote). The pure half is `editor/VariantGroupMoves`; refusals mirror `group add` (self, single-hop nesting, cycles).

Both are dev write-through paths: after an in-game session, `git diff --name-only origin/main HEAD -- src/main/resources/data/` lists the `weights.json` and `.group.json` files your test edits touched — keep the ones you meant to ship and `git checkout` the rest.

## Crediting a template's builder

**Since:** [v0.841.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.841.0) — [PR #1363](https://github.com/bh679/dungeon-train-mc/pull/1363)

Every template can carry **who originally built it**: the optional `"builder": {"uuid": "<undashed>", "name": "<display name>"}` on the id's entry in the kind's `weights.json`, beside the weight, gate and label (`TemplateMeta.builder`, `BuilderCredit`). Same tiering as the label — overlays a bundled entry from the user tier, writes through to `src/` in a dev checkout — and nothing at spawn time reads it. The uuid is the identity (what the relay counts); the name is a cache for display. A name with no uuid is allowed (thanked on the Credits page, never counted on a board).

- **X menu → data sheet → Built by.** Read-only in play. In dev mode the cell is a picker: it opens *Find a Builder* in credit mode with **Me** / **No builder** above the relay search (dark light = dev pool, green = live pool through the admin URL). A downloaded build with no authored credit shows its `BuildCredits` creator as a fallback (display only).
- **Commands:** `/dt editor builder <id> <uuid|none> [name…]`, `/dt editor contents builder <id> …`, `/dt editor <tracks|portals> builder <kind> <name> <uuid|none> [name…]`. `-` as the uuid means name-only.
- **Relay mirror.** After the local write the command posts the credit to the relay's operator route (`POST /<ADMIN_CAP>/templates/credit?cap=live`, `TemplateCreditClient`) and the second chat line says whether that happened (`recorded` / `saved locally only — no relay admin URL` / `unreachable`). A release jar has no admin URL and never posts. The relay feeds the **Most Templates Built** board and the Credits page's relay half from it.
- **Catch-up:** `python3 scripts/relay/sync-template-credits.py [--dry-run] [--cap live|dev]` walks every bundled `weights.json` and upserts each credit (idempotent) — run it after committing credits set without an admin URL, or to make the relay match a fresh jar. Reads the admin URL from `$DUNGEONTRAIN_RELAY_ADMIN_URL` or `~/.config/dungeontrain/relay-admin-url.txt`.
- **Advancement requirement values** are the same shape: relay `GET /<CAP>/advancement-requirements` (anonymous, fetched once per launch, applied at datapack load — see [Feature-Advancements](Feature-Advancements#requirement-values-one-home-relay-editable-v08480-pr-1366)), edited at `/<ADMIN_CAP>/advancement-requirements[/<id>|/log]?cap=` from the explorer, imported back by `scripts/advancements/import-requirement-edits.py`. Lang descriptions carry `%s` for the number; `scripts/localization/requirement-placeholders.py` is the one-off that converted the locales.
- **Advancement flags** (`disabled` / `notRequired`, v0.885.0) ride the same payload as `flags`, edited at `/<ADMIN_CAP>/advancement-flags/<id>/<flag>?cap=` from the explorer's Enabled / Burrito checkbox columns; nothing to import back (the jar carries no per-advancement flag). See [Feature-Advancements](Feature-Advancements#enabled--burrito-switches-relay-settable-per-advancement-v08850-pr-1416-dp-relay-576).
- **Local relay for testing:** `./gradlew runClient -PrelayBaseUrl=<dev cap url> -PrelayLiveBaseUrl=<live cap url> -PrelayAdminUrl=<admin url>` points the dev pool, the live pool (Credits page reads, My Builds' live toggle) and the operator route at a local `dp-relay` run with `CAP`, `DEV_CAP` and `ADMIN_CAP` set.
- **Dev write-through gotcha:** the whole merged store (bundled + your user tier) is promoted into `src/` on every save, so stale test credits in `run/config/dungeontrain/user/**/weights.json` reappear in the diff until you clear them there. Keep the credits you meant to ship and `git checkout` the rest before Gate 3.

## The editor screen: tabs, filter bar and the Layout table

**Since:** v0.833.0 — [PR #1353](https://github.com/bh679/dungeon-train-mc/pull/1353)

The inventory-style editor screen (`client/menu/editorscreen/`) is four pages (`EditorScreenPage`: TEMPLATES, LAYOUT, NAV, SETTINGS — Nav is the picker's four tiles indoors, `EditorNavPane`, and owns both columns while active) over one shared filter state in `EditorScreenState`. Things to keep straight when extending it:

- **Category is a filter.** `EditorCategoryFilter` (ALL, CARRIAGES, CONTENTS, TRACKS, DIMENSIONS) owns the parts-under-Carriages fold and the "Dimensions" naming; `EditorTabBar.layout` takes a label function, not a positional list.
- **`EditorFilterBar`** is the single row above both columns (`InventoryEditorLayout.filter` spans the full inner width; both columns start under it). Collapsed it shows the active chips from the pure `activeChips(...)`; expanded it adds the chip row and the two strips in the left column. `InventoryEditorLayout.of(w, h, expanded)` returns zero-height strips when collapsed; the preview gives way so the sheet and test row fit at 427×240.
- **Layout rows are pure.** `EditorLayoutPage.rows(index, Folds, Query, select, toggleSection, toggleGroup)` builds `CommandMenuEntry.Cells` rows (the new N-column record; `MenuRowPainter` / `MenuEntryDispatcher` decompose it). `Folds` holds what is *opened* — sections and groups default to folded; `Query` is the filter state. `EditorLayoutPane` caches the rows on roster/folds identity + `Query` equality and handles the weight cell itself (inc / shift dec / cmd → `InlineEdit`). Never route a typed value through `EditorModalHost.beginTyping` from a pane: its Enter path is `runAndClose` and shuts the screen.
- **Where X opens** is `EditorScreenGate.opensInventoryScreen(inPlot, inEditorWorld, screenspace)`; `EditorRosterClient.prefetch()` asks for the roster on the editor-world tick and on `EditorStatusPacket`, so the screen has rows on open. `EditorRosterRequestPacket` logs `[editor.timing] roster … built in N ms` at DEBUG (stdout of `runClient`).
- **HUD category is an id.** `EditorStatusPacket.category` is `EditorCategory.id()` (`"portals"`), never `displayName()` (`"Dimensions"`) — `PlotCategory.fromId`, `EditorTemplateJumpBridge`, `EnterCategoryMenuScreen` and `BuilderProfileScreen` all compare it to command tokens. `EditorStatusHudOverlay.categoryLabel` maps it to the label only at draw time (PR #1395).
- **Trap fixed:** `EditorTemplateJumpBridge` used the HUD category, which is empty between plots, and `runEnterCategory` clears + restamps every plot unconditionally — it now falls back to `EditorRosterIndex.stampedCategory()`. Anything else that "switches category" must be sure it is actually switching.

## Loading player builds from the relay as sub-variants

**Since:** v0.832.0 — [PR #1351](https://github.com/bh679/dungeon-train-mc/pull/1351)

The editor screen's creator browser (**Find a Builder** → a builder's profile or *All builders*) loads relay builds into this install's library. For the two kinds that have sub-variants — **contents** and **dimensional carriages (portal rooms)** — the Load slot is two buttons: **Load as sub-variant** and, to its right, the **variant parent** the build lands under (`▸ User builds` by default). The parent button opens *Load under*, listing *User builds (new)* while no such parent exists plus every top-level template of that category (never a member, never the `default` room). The choice is remembered per category for the session. Carriages, parts and tracks have no group system and keep the plain Load.

- Server side: `BuilderRelaySubVariant.join` runs after `BuilderRelayInstall` reports `INSTALLED`, with the same refusals as `group add` (self, single-hop nesting, cycles, built-in parents). A refused join logs `installed at top level, not under '<parent>' — <why>` and the build stays a top-level template.
- A missing parent is created with **`selfWeight: 0`** — the bundled `contents/traps.group.json` precedent, a parent that only exists to hold its members. A contents parent needs no `.nbt` (the registry lists group parents from `.group.json` basenames); a **room parent must be a real room** (rooms are discovered by `.nbt` scan and the editor stamps the parent plot), so `user_builds.nbt` is written from the first build loaded under it and never spawns as itself. Room-group writes go through `PortalRoomEditor.relayout`, like the editor's own group verbs.
- The Find a Builder panel header carries a small **relay light**: green while it asks the live relay, dark for dev ("Live"/"Dev" on hover). Clicking it flips the same switch as **Settings → Relay**, re-requests the starred builders and re-searches the typed name against the other pool.
- Dev write-through applies: a test session mirrors `user_builds.group.json`, the weights label and (for rooms) `user_builds.nbt` into `src/main/resources/data/dungeontrain/…` — `git checkout` / delete those before a PR, since the group would reference an `.nbt` that is not in the repo.

## Reviewing player builds from a dev build (v0.1133.0)

The operator's verdict on a submitted build (`review` on the relay: `none|submitted|accepted|declined|
feedback|resubmit`) can be set from inside the game. The gate is `BuilderReviewEdits.canReview`: a dev
build (`DungeonTrain.isDevBuild()`) that resolves a relay admin URL (`RelayTarget.adminSearchBase()` —
`DUNGEONTRAIN_RELAY_ADMIN_URL`, `<gamedir>/relay-admin-url.txt`, or `~/.config/dungeontrain/`) and is
not the build's owner. It is checked on the server; the client only shows the buttons when the hints
answer says `canReview`.

Flow: X menu → Find a Builder → a player → a build → sheet page 2 (Submitted answers). Four icon
cells (the My Builds tile badges): accept, feedback, resubmit in version, decline. Each opens
`BuilderReviewCommentScreen`; **resubmit** adds a version source (Latest release from the title-screen
check, This build = `VersionInfo.VERSION`, or a typed dotted version) and a qualifier (or above /
exactly / or below). Save flips the tile at once (`BuilderProfileState.noteReview`) and sends
`BuilderReviewPacket` → `SharedCarriageClient.adminSetReview` → `POST /<ADMIN_CAP>/carriages/<id>/review
{review, comment, by, version, versionOp}`. Accept, feedback and resubmit post the build, its picture and the comment
through `BuildReviewReporter` (`announces(review)`) on the same route as a submit announcement
(build-submissions on `main`, the dev channel on a dev build); the embed's one field reads `#155 · carriage`. The reviewer never sees Edit answers — that button is the owner's.

Relay side (dp-relay ≥ 0.215.1): every `/carriages/publish` carries `dtVersion`; a build in `resubmit`
is only re-queued when that version satisfies the rule, otherwise the publish answers
`{ok:false, reason:'needs_version', version, op}` and the player sees the rule in chat. The web admin's
`#/builds` page has the same four verdicts plus the comment and version inputs; a verdict set there
does not post to Discord.

Testing locally: run the relay branch with throwaway `DEV_CAP`/`ADMIN_CAP`, seed a build under another
uuid via `/carriages/submit` + `/publish`, and launch with
`./gradlew runClient -PrelayBaseUrl=http://127.0.0.1:<port>/<DEV_CAP> -PrelayAdminUrl=http://127.0.0.1:<port>/<ADMIN_CAP>`.
The server drops builder packets until `run/config/discordpresence-client.toml` has `networkConsent = "GRANTED"`.

## Whole carriages: stores, pools and the whole-group rate

**Since:** v0.927.0 — [PR #1477](https://github.com/bh679/dungeon-train-mc/pull/1477)

`EditorCategory.WHOLE` (first in the enum, so first in every bar) with `PlotCategory.WHOLE` (rooms)
and `PlotCategory.WHOLE_GROUP` (groups, the PARTS-style extra whose `owner()` is WHOLE;
`browsesUnder` replaces the old `CARRIAGES && PARTS` folds). `Template.WholeCarriage` gained a plot
and `Template.CarriageGroup` / `TemplateKind.CARRIAGE_GROUP` are new. Plots: `WholeCarriageEditor`
— rooms at `Z=0`, groups at `EditorLayout.WHOLE_GROUP_FIRST_Z` (the parts band; safe because only
the resident category answers `plotContaining`). A group plot is `groupSize × length` long, from
`DungeonTrainConfig.getGroupSize()`.

- **Stores** `WholeCarriageTemplateStore` / `CarriageGroupTemplateStore` are three-tier now
  (bundled `/data/dungeontrain/whole/{room,group}/`, user `wholecarriages/` / `carriagegroups/`
  — the old subdirs kept on purpose — dev promote). Registries are bundled + user via
  `BundledNbtScanner.scanBasenames`. `TemplateStores.reload()` now reloads the group store too
  (it never did). Both stores judge dims per call, not in the cache (`CarriageTemplateStore`'s rule).
- **Weights** `WholeWeights` keyed by `WholeKind {ROOM, GROUP}` (modelled on `TrackVariantWeights`:
  one `weights.json` per kind, overlay-diffed, gates/stages/labels/credits). Since v0.1103.0 the whole-group rate is the weight of the `wholegroup` Group template (`WholeGroupSelection.VARIANT_ID`), and `WholeGroupSettings` keeps only the forced test cadence. Before that, **`every N`** lived in
  `WholeGroupSettings` — bundled `whole/group/settings.json`, whole-file user override
  `carriagegroups/settings.json` — editor content, not world SavedData, so it ships and travels in
  packages. `WholeVariantBlocks` is the Z/C sidecar (`<id>.variants.json` beside the template) and
  `BlockVariantPlot.WholePlot` (keys `whole:<id>` / `whole_group:<id>`) is what makes the Z and C
  menus resolve inside a whole plot.
- **Spawn** `WholeCarriageSelection.pickRoom` runs beside `tryLeaseShared` in
  `TrainAssembler.spawnGroup` when the shell roll is the `whole` variant (portal slot → null; pool
  empty / gated out / wrong dims → null → `whole.nbt` places as a plain carriage). `WholeGroupSelection`
  decides the group before the slot loop (`SeededDraw.hit` with `GROUP_SALT`; portal group wins;
  `WholeGroupSettings.force(n)` is a session-only periodic override) and stamps the run at the first
  enclosed slot before `Shipyards.assemble`; every slot then skips shell, lease, room and contents
  passes. `WholeOverlay` rolls the sidecar pools and container prefabs after either stamp. Log lines:
  `whole room pIdx=N → ROOM_HIT id=…|POOL_EMPTY|NO_FIT|PORTAL_SLOT`, `whole group anchorPIdx=N →
  GROUP_HIT id=…`, and `whole=group=<id>` / `rooms=[…]` on the `Spawned group` line.
- **Wire** `EditorTypeMenusPacket.wholeGroupEvery` rides every push (the Settings page reads it);
  protocol 74 → 75. The Group companion's header carries the value beside the title
  (`EditorTypeMenuSettingsRow.headerEvery`); the nav menu draws it as a settings row.
- **Relay** `BuilderRelayWholeRoom`: the sentinel parent id `whole:room` (never a valid template id)
  routes a CARRIAGE or CONTENTS download into the room pool; contents are baked onto the bundled
  `standard` shell by stamp-into-scratch-then-capture (no stage scope, so placeholders survive).
- **Commands** `/dungeontrain editor whole …` (`WholeEditorCommand`, incl. `stage apply
  whole|whole_group`) and `/dungeontrain whole …` (`WholeCarriageCommand`). Dev write-through applies
  to whole weights, settings and sidecars — `git checkout` those before a PR.
- Headless Gate 2 recipe: seed `run-server/dungeontrain/user/wholecarriages/<id>.nbt` (a shell is a
  valid room) and a tiled 27×7×7 `carriagegroups/<id>.nbt`, `portal carriage off`, `whole group
  force 1` → every group logs `GROUP_HIT`; then `whole group off` + `editor weight whole 100` →
  `ROOM_HIT` on `whole` slots.

## Loot prefabs travel with relay-saved builds

**Since:** v0.857.0 — [PR #1378](https://github.com/bh679/dungeon-train-mc/pull/1378) · relay [dp-relay#573](https://github.com/bh679/dp-relay/pull/573) (v0.185.1)

`TemplateSidecars` carries a template's chest → prefab **links** (the `containers` store) but not the prefabs, which are a library shared by every template. `TemplateLootPrefabs` now carries them: on every profile upload (`BuilderRelayUpload`, both reconcile paths) it collects the **config-tier** prefabs the template's containers store links (`ContainerContentsStore.linkedPrefabIds()`; bundled prefabs are on every install and are skipped) and sends them as the relay's `lootPrefabs {id: json}` field. The relay files them under the row's owner in a per-author `loot_prefabs` table (never on the carriage row — one prefab serves many builds) and records the linked ids on `carriages.lootPrefabIds`; `/carriages/fetch` joins them back.

On download, `BuilderRelayDownload` asks `TemplateLootPrefabs.conflicts` **before writing anything** — once the name collision is settled, so the two questions are each asked once. An incoming id that exists locally with different *parsed* contents comes back as `Outcome.PREFAB_CONFLICT` carrying both texts; the client's `BuilderProfilePrefabConflictScreen` (comparison model in `LootPrefabDiff`, MC-free and unit-tested) shows Yours/Theirs and the answer replays the exact same download press with a `PrefabAnswer` (overwrite set + `old → new` renames). After the template and sidecars land, `install` writes missing ids, overwrites the chosen ones and files renamed ones under their new id; `relink` re-points the installed template's containers store at renamed ids; then `PrefabRegistrySyncPacket` is pushed so the creative tab shows them without a rejoin. Protocol 66 → 67.

- Relay env: `LOOT_PREFABS_MAX_PER_OWNER` (default 500) — past it, **new** ids are skipped and reported as `lootPrefabsSkipped`; never evicted, since an evicted prefab would break a live build's links. Reads: `POST /<cap>/carriages/loot-prefabs {uuid}` (metadata) and `GET /<ADMIN_CAP>/carriages/loot-prefabs?cap=&uuid=` (with json). Schema is created lazily by `carriages.ready()` on the first carriages call after boot.
- The store seam is `TemplateLootPrefabs.Library` (defaults to `LootPrefabStore`), which is what makes collect/conflicts/install testable without a game directory (`TemplateLootPrefabsTest`).
- Dev write-through applies to prefabs too: a Gate 2 session mirrors installed prefabs into `src/main/resources/data/dungeontrain/prefabs/loot/` — `git checkout` / delete those before a PR, or the bundled-data tests fail on the leaked files.
- Test-setup trap: two local relays on the same port answer the same cap (`aaaa…`) — a dev client pointed at `127.0.0.1:<port>` silently talks to whichever session's relay owns it. Pick a port per session.

## Cloning the wood stages (`clone-wood-stage.py`)

The wooden stretch of the run is one Stage per timber, each the same seven parts as
`wood_oak` (floor `mudbricks_`, walls `mudbricks_` / `mudopen_` / `mudwindows_`, roofs
`mud_` / `mudopen_`, door `mud_`) with the oak block ids swapped. Rather than copying them
one at a time in the editor, `scripts/parts/clone-wood-stage.py` builds a wood from the oak
originals:

```bash
python3 scripts/parts/clone-wood-stage.py          # write whatever is missing
python3 scripts/parts/clone-wood-stage.py --check  # report only; exit 1 if anything is missing
```

Per wood in its `WOODS` table it (1) clones each oak `.nbt` with the palette ids mapped and
each `.variants.json` with the same map applied to every `minecraft:` id, as
`<family>_wood_<type>`; (2) adds / re-bands the Stage in `stages.json`; (3) appends a
manifest entry beside every `wood_oak` entry in the seven templates that carry them
(`standard, shared, black, cracked, fancywood, pen, windowed`); (4) syncs the legacy
`parts/<kind>/manifest.json` files. Idempotent — existing parts, stages and entries are left
alone, so adding a wood is one line in `WOODS` and a re-run. The id map handles the
non-standard woods: Nether woods use `hyphae` / `stem` for wood / log, bamboo uses
`bamboo_block` / `stripped_bamboo_block`, and `bamboo_mosaic` swaps the pillar blocks so the
mosaic reads against them. The NBT codec is `scripts/portal/nbt.py` (byte-exact round-trip).

Woods authored in the editor before the script existed (`darkwood`, `spruce`, `acacia`)
keep their editor names (`mudbricks_wood_oak_darkwo_spruce` — the copy dialog truncates)
and have block map `None` in `WOODS`, so the script only manages their bands.

## Authoring part-variant assignments that ship with the mod

**Since:** [v0.60.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.60.0) — [PR #75](https://github.com/bh679/dungeon-train-mc/pull/75)
**Updated:** [v0.144.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.144.0) — [PR #185](https://github.com/bh679/dungeon-train-mc/pull/185) — auto-promote now also covers shipping **custom** carriages (any variant whose `<id>.nbt` exists in `src/main/resources/data/dungeontrain/templates/`, e.g. `pen`, `black`). Previously gated on `CarriageType` enum membership only, which silently dropped pen/black part toggles into the config dir without source-tree write-through.

The same source-tree write-through applies to per-carriage **part assignments** edited via the in-world block-variant menu (Walls / Floor / Roof / Doors panels — Add / Remove / Clear / BumpWeight / CycleSide). On a dev checkout, every menu mutation now writes to BOTH `config/dungeontrain/templates/<id>.parts.json` AND `src/main/resources/data/dungeontrain/templates/<id>.parts.json`, mirroring the weights flow shipped in [PR #73](https://github.com/bh679/dungeon-train-mc/pull/73). The same dual-tier behaviour also applies to the per-variant **contents-allow** sidecars edited via the X-menu's `carriage-contents <variant> <contents> on|off` rows (`<id>.contents-allow.json`).

Restrictions:

- **Shipping variants only** — auto-promote fires when a corresponding `<id>.nbt` is committed to `src/main/resources/data/dungeontrain/templates/`. Covers built-in (`standard`/`windowed`/`flatbed`) AND custom shipping (`pen`/`black`/...) variants. Per-install user-only variants (no shipped NBT) stay config-dir only — correct, since they don't have a shipping home.
- **Dev mode is not required** for parts/contents-allow (unlike the template auto-promote above) — the gate is purely whether `src/main/resources/` is writable, which is true on any `./gradlew runClient` from a checkout.

Look for `Wrote bundled parts assignment <TYPE> to .../src/main/resources/...` in the server log to confirm a write. A menu Clear also propagates to the bundled file via `tryDeleteFromSource`, so deleting a variant in-game doesn't leave a stale promoted file shadowing the cleared state on the next reload.

Before v0.60.0, dev-mode part-variant edits lived only in `run/config/` (git-ignored), so a session of in-game wall/floor/roof/door authoring was silently lost on worktree switch — exactly the same defect [PR #73](https://github.com/bh679/dungeon-train-mc/pull/73) fixed for weights.

## Authoring creative-menu prefabs that ship with the mod

**Since:** [v0.78.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.78.0) — [PR #112](https://github.com/bh679/dungeon-train-mc/pull/112)

Block-variant prefabs (V-key menu's Save button) and loot prefabs (C-key menu's Save button) saved in dev mode now write to BOTH `config/dungeontrain/prefabs/<kind>/<id>.json` (your local override) AND `src/main/resources/data/dungeontrain/prefabs/<kind>/<id>.json` (the bundled default that ships in the next jar). Mirrors the dual-write pattern used by the carriage-template editor.

Workflow on a checkout:

1. **Launch the dev client** — `./gradlew runClient`. Same source-tree resolution as the rest of the editors.
2. **Verify dev mode is on** — `/dungeontrain editor status` shows `Dev mode: ON`. Auto-on by default in `./gradlew runClient` sessions [since v0.142.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.142.0) ([PR #183](https://github.com/bh679/dungeon-train-mc/pull/183)) — manual `/editor devmode on|off` only needed to override the default mid-session.
3. **Save a prefab** — open the V-key (block-variant) or C-key (loot) menu, hit Save, type a name. The action-bar feedback tells you which tiers were written:
   - `Saved prefab 'foo' (→ src)` — both config and source tree (dev mode on, source writable)
   - `Saved prefab 'foo'` — config only (dev mode off)
   - `Saved prefab 'foo' (no src tree)` — dev mode on but running from a packaged jar (e.g. dedicated server)
   - `Saved prefab 'foo' (src write failed)` — config write succeeded but the source-tree file write hit an IO error (rare; check log)
4. **Visual confirmation in the creative tabs** — uncommitted prefabs (config-only) render with a translucent yellow tint behind the icon in the prefab side-tabs. Committed prefabs (in source tree or bundled jar) render normally. The tint is driven by an `NBT_PREFAB_UNCOMMITTED` marker set on the creative-tab `ItemStack` when the server-side `isCommitted()` check returns false.
5. **Commit the JSON** — `git add src/main/resources/data/dungeontrain/prefabs/**/*.json && git commit`. The next mod build packages them as bundled resources for all players.

If you didn't have dev mode on while saving, run `/dungeontrain editor prefab promote <kind> <id>` to copy the config-dir file into the source tree without re-saving in-game. (Or just re-save with dev mode on — it overwrites both tiers cleanly.)

The reload chain is `bundled jar resource` ∪ `config-dir` → server-side `IDS` `TreeSet`. `delete()` only removes the config-dir copy — bundled prefabs are read-only from the running jar's perspective and stay registered.

Before v0.78.0, prefab saves landed only in `run/config/` (git-ignored), so a session of in-game prefab authoring was silently lost on commit unless you copied the JSONs by hand.

## Adding a new bundled template

**Since:** [v0.59.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.59.0) — [PR #74](https://github.com/bh679/dungeon-train-mc/pull/74)

All four template registries — [`CarriageVariantRegistry`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageVariantRegistry.java), [`CarriageContentsRegistry`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContentsRegistry.java), [`CarriagePartRegistry`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/CarriagePartRegistry.java), and [`TrackVariantRegistry`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/variant/TrackVariantRegistry.java) — now use a shared [`BundledNbtScanner`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/util/BundledNbtScanner.java) that walks the classpath at server start. **Drop a new `.nbt` into `src/main/resources/data/dungeontrain/...` and it auto-registers** — no manifest update required.

```
src/main/resources/data/dungeontrain/
├── templates/<id>.nbt          # carriage shells       → CarriageVariantRegistry
├── contents/<id>.nbt           # carriage interiors    → CarriageContentsRegistry
├── parts/<kind>/<id>.nbt       # FLOOR/WALLS/DOORS     → CarriagePartRegistry
├── tracks/<id>.nbt             # open-air track tiles  → TrackVariantRegistry
├── pillars/<section>/<id>.nbt  # pillar / stairs       → TrackVariantRegistry
└── tunnels/<kind>/<id>.nbt     # tunnel section/portal → TrackVariantRegistry
```

The scanner handles three URL schemes: `file:` (dev mode, exploded resources under `build/resources/main/`), `jar:` (production builds), and Forge's `union:` (the transformer-pipeline filesystem used during `runClient`). Built-in NBTs (`standard.nbt`, `flatbed.nbt`, `default.nbt`, etc.) are filtered via existing `isReservedBuiltinName` checks before drift comparison so they don't shadow the enum-driven types.

### Legacy manifests (transitional)

Before v0.59.0, each registry maintained its own JSON manifest:

| Registry | Legacy manifest |
|---|---|
| `CarriageVariantRegistry` | `templates/customs.json` |
| `CarriageContentsRegistry` | `contents/customs.json` |
| `CarriagePartRegistry` | `parts/<kind>/manifest.json` (one per kind) |
| `TrackVariantRegistry` | _(never had one — bug; see [Feature-Track-Variants § v0.59.0](Feature-Track-Variants))_ |

These manifests are still in the repo and still read by the scanner — but only for a **drift cross-check**. The scan is authoritative; a WARN fires if any manifest disagrees with what's actually on the classpath:

```
[DungeonTrain] Bundled drift in parts/floor: 'standard' scanned but not in manifest
[DungeonTrain] Bundled drift in parts/walls: 'cracked' scanned but not in manifest
```

If you see drift WARNs after editing the resource tree, either delete the stale manifest entry or commit the new `.nbt`. The manifests will be removed entirely in a follow-up commit once a few releases ship with clean drift logs.

The four `parts/<kind>/manifest.json` files are regenerated from the `.nbt` files on disk by `scripts/parts/clone-wood-stage.py` (v0.860.0 — they had drifted to 388 WARN lines per boot). `contents/customs.json` is not yet synced the same way and still warns.

### Implementation note

Forge's `UnionFileSystem` doesn't implement `getPathMatcher`, so the scanner uses `Files.newDirectoryStream(dir)` (no glob) and filters by `.nbt` suffix in code. Don't pass `"*.nbt"` to `newDirectoryStream` from anywhere that might run against a `union:` path — it throws `UnsupportedOperationException` at server start.

## Authoring Lost City buildings that ship with the mod (`scripts/lost-city/`, v0.1032.0)

DT's own Lost City templates are generated, never edited by hand — the NBT under `src/main/resources/data/dungeontrain/structure/lost_city/` and the pools/structures/processor lists under `worldgen/*/lost_city/` are build outputs.

```bash
python3 scripts/lost-city/test_lostcity.py            # generator unit tests
python3 scripts/lost-city/build-templates.py          # recipes → <name>.nbt + manifest.json (byte-identical re-runs)
python3 scripts/lost-city/generate-variants.py        # designs → template_pool / structure / processor_list JSON + structure_set entries
python3 scripts/lost-city/build-templates.py --check  # CI: outputs up to date?
python3 scripts/lost-city/generate-variants.py --check
```

- **Add a building:** a recipe module in `lostcity/archetypes/` exposing `ARCHETYPE = Archetype(SPEC, draw)`, listed in `archetypes/__init__.py`; its designs in `lostcity/variants.py`. `ArchetypeSpec` declares size, margin, weight and the exact `floor_period` / `bay_period_x` / `bay_period_z` the stretch may use (`None` when the building has no clean repeat — the wrecks). `draw` lays the pad (`footprint_pad`), the shell, interiors (`furnish.kit`, `spawners_and_loot`), then `finish()` from `archetypes/common.py`; anything that must survive the damage pass (a summit chest, dangling chunks) goes after `finish()`.
- **Conventions the checks enforce** (`lostcity/check.py`, `LostCityTemplatesTest`): pad at `y = 0` over the whole footprint (natural ground the world may take, paving it may not); nothing inside the margin; the top of the box within four layers of the roof; no fallable block unsupported; no iron/gold/diamond/netherite blocks; block-entity NBT only on spawners and loot chests; declared periods must be real repeats (Jaccard ≥ 0.45 of full-cube mass, as `LostCityStretchProcessor#findBand` measures).
- **Licensing rule:** the generator never reads Big Lost City's jar; `datagen.py` refuses to write any file naming a `big_lost_city:` resource except the shared structure set. See `scripts/lost-city/README.md`.

## Conflict-free changelog + versioning (v0.1627.0)

A PR that conflicts with `main` gets no CI run on GitHub, so two shared lines kept costing a manual sync plus a full re-run. Both are gone:

- **Unreleased changelog entries are one file each**, `.github/release-notes/unreleased/<id>.json`. `append-entry.py` writes only that file; `changelog.json` holds released entries and is written only by `release.yml`'s mark step, which moves shipped files into it. Scripts read both through `changelog_io.load_changelog` (one merged `entries` list). Outside readers of `changelog.json` (Versions page, update notifier, web update page) only use released entries.
- **Feature branches don't bump `mod_version`** (project exception to the global per-commit PATCH rule, in CLAUDE.md "Versioning"). `version-bump.yml` bumps MINOR on every merge; it skips only a merge whose own diff set `mod_version` to `X.Y.0` (a deliberate MAJOR/MINOR bump).

## Changelog ledger tags (v0.861.0)

Every changelog entry (`changelog.json` or `unreleased/<id>.json`) carries `tags[]` — the in-game Versions page
filters release notes by them, and the rendered notes (GitHub / Modrinth / CurseForge / Discord) open
with a tag-count line. At Gate 3:

```bash
python3 scripts/release-notes/append-entry.py --id <slug> --type feat --title … --summary …   --tag editor --tag train
```

The type-derived tag (`feat`→`feature`, `fix`→`fix`, `content`→`content`, `perf`→`performance`) is
automatic; `--tag` adds topical ones. **Tag what the change is about, not what its prose mentions** —
the ledger's summaries say "rides the train" / "the books other players wrote" constantly, and a tag
that fires on narration is noise the filter can't be trusted with. The 17 tags and what each means are
in `.github/release-notes/README.md` § Tags; the list must agree across `changelog_io.VALID_TAGS`, the
schema enum and the client's `ChangelogTag`, and each tag needs a lang key in all locales.

`scripts/release-notes/backfill-tags.py` classified the pre-tag history by keyword rule; it is a no-op
on tagged entries. After tuning a rule, `--retag <tag>` recomputes that one tag across the ledger
(`--show <tag>` lists what a rule catches; `--dry-run` reports counts). Tags whose vocabulary doubles as
narration (`multiplayer`, `train`) match the **title only** (`TITLE_ONLY`). Open follow-up: [#1385](https://github.com/bh679/dungeon-train-mc/issues/1385)
audits the remaining body-matched tags.

`scripts/notify-discord.sh` accepts `RELEASE_NOTES=<text>` to preview an announcement without a tag —
post it to the dev channel with `DISCORD_WEBHOOK_URL=<dev relay cap>/hook`.

## CI/CD

**Since:** [v0.69.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.69.0) — [PR #94](https://github.com/bh679/dungeon-train-mc/pull/94)

Two GitHub Actions workflows run automatically:

### `build.yml` — PR and push validation

Triggers on every PR and every push to `main`. Steps:
1. Check out code with full git history
2. Cache Gradle wrapper + Forge Gradle home
3. `./gradlew build`
4. Upload `dungeontrain-*.jar` as a workflow artifact (downloadable from the Actions tab)

Alongside it run three stdlib-Python guard jobs (`modpack-checks`, `localization-checks`, `net-checks`) — no Gradle, so they finish in seconds.

#### `net-checks`: the build works out `PROTOCOL_VERSION` (v0.2771.0, [PR #3699](https://github.com/bh679/dungeon-train-mc/pull/3699))

`DungeonTrainNet.PROTOCOL_VERSION` (passed to `PayloadRegistrar.versioned`) is the only thing that keeps an older client off a newer server: NeoForge negotiates payload types, not their layouts, so a packet that gains a field would pass the login handshake and then kick the client mid-session. Mismatched versions get the standard NeoForge mod-mismatch screen at login instead.

**Nobody bumps it.** `scripts/net/protocol-version.py` hashes the registrar, every `src/main/java` file that mentions `StreamCodec` or a network byte buffer (`FriendlyByteBuf`, `RegistryFriendlyByteBuf`, `ByteBuf`, `ByteBufCodecs`; not `java.nio.ByteBuffer`), and every enum those files decode out of a file that is not itself hashed ([PR #3735](https://github.com/bh679/dungeon-train-mc/pull/3735)), with comments stripped, whitespace collapsed and entries sorted by path, and takes the first 12 hex characters of the SHA-256. The Gradle task `generateProtocolVersion` (`gradle/protocol-version.gradle`) writes it to `GeneratedProtocolVersion.VALUE` before `compileJava`. Until this change it was one hand-bumped number, which every packet PR edited, so open packet PRs conflicted with each other.

- A comment or formatting edit keeps the version. So does an `import` line, and any edit inside a handler (a method that takes an `IPayloadContext`): what a packet does on arrival is not what it sends ([PR #3725](https://github.com/bh679/dungeon-train-mc/pull/3725)). Any other code edit to a hashed file changes it: records, codecs, read/write methods, enums, constants and helper methods.
- Hashing codec code alone was measured and rejected: over 40 packet merges it would have missed a JSON string payload gaining a key in a helper method (#3205).
- An enum from another file counts once a hashed file reaches it through the type: `X.class`, `X.values()`, `X.fromId(..)` or `X::fromId`, handler bodies included (some packets carry a raw id only the handler turns back into the enum). Only the enum's own declaration is hashed, not the class around a nested one; `--list` shows it as `path#Enum`. An enum that is only mentioned as `X.CONSTANT` is not followed.
- Menu-open data and entity spawn data are hashed too (their files use a byte buffer), though they never pass the registrar.
- The HTTP relay clients in `net/relay/` are not hashed as files. Cascade micro-releases touch no packet code, so they keep the version.
- Not covered: a wire layout that lives in another mod's class; an enum sent on the wire that no hashed file ever names as a type; the keys inside a JSON or NBT blob, or a handler that starts reading one differently. Touch the packet's codec or a helper in its file to force a new version.

`net-checks` runs `python3 scripts/net/protocol-version.py --check` (every payload registered in `DungeonTrainNet` has its file in the hash, handler bodies are still being found, and nobody wrote `PROTOCOL_VERSION = "…"` by hand) and `scripts/net/test_protocol_version.py`. Other modes: no argument prints the version, `--list` prints the hashed files and enums.

### `release.yml` — tag-driven releases

Triggers on `v*.*.*` tag push, or manually via `workflow_dispatch` with a `tag` input.

Steps:
1. Verify the tag matches `mod_version` in `gradle.properties`
2. Build the release jar
3. **Compute release type** — tag MAJOR = 0 → GitHub Pre-release + Modrinth/CurseForge `beta`; MAJOR ≥ 1 → Release + `release`; `test_release=true` → `alpha` ([PR #101](https://github.com/bh679/dungeon-train-mc/pull/101)).
   **Since v0.904.0 ([PR #1445](https://github.com/bh679/dungeon-train-mc/pull/1445)) the rule lives in one script, `scripts/release/release-type.sh`**, called by `release.yml`, `reupload-curseforge.yml` and both modpack publish scripts. It was previously copy-pasted per publisher and the CurseForge re-upload path had drifted to a hardcoded `release` — which is how `dungeontrain-0.692.0.jar` became the only full-release file on CurseForge (its GitHub/Modrinth copies are beta). Any new upload path must call the script rather than name a channel.
4. Create the GitHub Release (pre-release flag set automatically)
5. Run `scripts/publish-wiki.sh` to update `Downloads.md` and `Downloads-Archive.md` ([PR #96](https://github.com/bh679/dungeon-train-mc/pull/96))
6. Publish to Modrinth + CurseForge via `Kir-Antipov/mc-publish@v3.3` ([PR #97](https://github.com/bh679/dungeon-train-mc/pull/97)). Modrinth gets the main jar and CurseForge the `-curseforge` jar ([PR #2129](https://github.com/bh679/dungeon-train-mc/pull/2129))
7. **Push shipped-template fingerprints to the relay** — `./gradlew bundledFingerprints` writes
   `build/bundled-fingerprints.json` (the relay-side SHA-256 of every shipped template, computed by
   `tools/BundledFingerprints` through the same `fromTemplateTag` + `encode` path a reconcile upload
   uses) and `scripts/relay/push-bundled-fingerprints.py` POSTs it to
   `/<ADMIN_CAP>/carriages/bundled-fingerprints`. The relay keeps the set cumulatively and uses it to
   tell an untouched copy of a stock template from a build (see [Build Profiles](Feature-Build-Profiles)).
   `continue-on-error` — never blocks a release; needs the `RELAY_ADMIN_BASE` secret. To backfill
   older template versions by hand, extract them from git history into trees of the same layout and
   run `./gradlew bundledFingerprints -PfingerprintExtra=<dir>,<dir>…` ([PR #1434](https://github.com/bh679/dungeon-train-mc/pull/1434)).

Steps 5 and 6 emit workflow warnings (not failures) if the required secrets/variables are not configured: `WIKI_TOKEN`, `MODRINTH_TOKEN`, `MODRINTH_PROJECT_ID`, `CURSEFORGE_TOKEN`, `CURSEFORGE_PROJECT_ID`.

To retro-publish an existing tag on Modrinth/CurseForge after adding secrets, trigger `workflow_dispatch` with the tag name.

### Modpacks — `release-modpack.yml` / `release-modpack-modrinth.yml`

Two **modpacks** (CurseForge project `1556213`, Modrinth `bEFyz3ji`) are published from one
config, `modpack/modpack.config.json`, after every real mod release — never by hand. Each
bundles that release's DT file + the pinned Sable and companion mods. Full detail lives in
[`modpack/README.md`](https://github.com/bh679/dungeon-train-mc/blob/main/modpack/README.md).

**CurseForge approval and the catch-up** ([PR #1349](https://github.com/bh679/dungeon-train-mc/pull/1349), v0.830.0).
A CurseForge pack manifest references the DT jar by file id, and CurseForge rejects a pack
whose file it has not approved yet. `release-modpack.yml` therefore waits for approval
(`scripts/modpack/wait-for-approval.py`) — but approval routinely takes **longer than an
hour**, and until #1349 a timeout *failed* the run and nothing retried, so the pack fell 41
releases behind while every one of those files had since been approved.

Now a timeout **defers**: the run ends green with a warning, nothing is uploaded, and
`modpack-reconcile.yml` (every 6h) runs `scripts/modpack/catch-up.py`, which publishes the
**newest** release once its DT file is publicly listed (= approved). Newest release only — older
gaps are left as they are by design. Preview with `python3 scripts/modpack/catch-up.py --dry-run`
or `gh workflow run modpack-reconcile.yml -f dry_run=true`. The Modrinth pack has no approval
step and follows every release directly.

Set the `CURSEFORGE_API_KEY` secret (a *read* key; `CURSEFORGE_TOKEN` is upload-only) to make
the approval and publish checks authoritative instead of reading the lagging cfwidget mirror.

## Data Explorer

**Since:** dp-relay [v0.15.0](https://github.com/bh679/dp-relay/pull/8) · DT echo-usage reporting [PR #635](https://github.com/bh679/dungeon-train-mc/pull/635)

A private web dashboard for the community telemetry the mod sends through the
relay (via the bundled Discord Presence mod). Lives at
**https://brennan.games/dt-data/** and is gated by an admin capability — enter
it once on the lock screen (stored in the browser afterwards).

**Access key:** the relay's `ADMIN_CAP` (falls back to `LOGS_ADMIN_CAP`) from
`/home/bitnami/server/dp-relay/.env` on the box — read it with
`grep -E '^(ADMIN_CAP|LOGS_ADMIN_CAP)=' …/.env`. It is **not** shipped in the
jar and never appears in a page URL.

**What it shows:**
- **Players / Games** — searchable, sortable: games started, estimated play
  time (per-session, derived from the event stream — the mod suppresses
  disconnect reports, so it's a heuristic), deaths, version.
- **Player detail** — the player's Discord thread with each message badged
  **PLAYER SEES** vs **DEV ONLY** (a faithful port of the in-game
  `MenuChatFilter`), plus their sessions, deaths, and bug-report logs.
- **Game explorer** — a session's event timeline interleaved with the matching
  thread messages / death photos.
- **Deaths** — every death report with the number of times its echo has been
  re-used in another world.
- **Surveys** — rating aggregates + the live feedback-answer feed.
- **Dimensional carriages** (dashboard tile, since DT
  [v0.781.0](https://github.com/bh679/dungeon-train-mc/pull/1273) · dp-relay
  [#537](https://github.com/bh679/dp-relay/pull/537)) — share of portal
  crossings that broke, with the connected/broke split and the leading reason.
  Built from `POST /<CAP>/telemetry/portal-stats`, which the mod's
  `PortalStatsReporter` sends once per death for lives that met a portal
  (`connected`, `broken`, `reasons{TWIN_NOT_LOADED|NO_LANDING|NO_TWIN_STRUCTURE|SEVERED}`).
  Follows the version filter, so it answers whether a release moved the rate.
- **`#/portals` — Dimensional carriages** (dp-relay [#538](https://github.com/bh679/dp-relay/pull/538),
  0.175.0): break rate over time (by ISO week or day, gaps where nothing crossed), crossings per
  day, a per-build table (the "did the fix help" view) and the reasons with a gloss each. Backed by
  `GET admin/stats/portals?from&to&vfrom&vto` (`portal-rollup.js`), bucketed by each event's own
  `modVersion`.
- **Flagged leaderboard runs** (dp-relay [#725](https://github.com/bh679/dp-relay/pull/725),
  0.244.0 · DT [#1889](https://github.com/bh679/dungeon-train-mc/pull/1889), 0.1199.0): the relay
  runs plausibility checks on every one-life run summary (impossible band for the position, a
  version never released, an identical run under another player, displacement beyond what the
  life's clock allows, a missing or disagreeing death record). **Nothing is excluded automatically**
  — `LEADERBOARD_PLAUSIBILITY_MODE=report`, enforce list empty. The Games page lists every flagged
  run with reason-code chips and `cheat` / `legit` verbs; each call is recorded and
  `GET /<ADMIN_CAP>/leaderboard/plausibility/accuracy` reports the checks' precision per code and
  per board, which is what decides whether a code is ever enforced. Free Play and status-less runs
  are now stored as non-eligible evidence too, so they show in the session's Runs card. The mod
  sends `lifeSec` (vanilla time-since-death) with each run summary because `runSec` is active time
  only. Retro report: `scripts/leaderboard-plausibility-report.js`. Design:
  `docs/leaderboard-threat-model.md` §7 in dp-relay.
- **`#/books` — bundled books** (dp-relay [#581](https://github.com/bh679/dp-relay/pull/581),
  0.190.0): the random loot books, narrative stories and starting/welcome books that ship in the
  mod list here **whether or not anyone has read them**, with the Viewer text served by the relay.
  The relay pulls the corpus itself: `bookcorpus.js` checks the latest
  [dungeon-train-mc release](https://github.com/bh679/dungeon-train-mc/releases) tag hourly and,
  when it changes, walks `src/main/resources/data/dungeontrain/narratives/{random_books,stories,starting_books/**}`
  at that tag (GitHub Contents API) into `data/book-corpus.json`. So: **add a book JSON under
  `narratives/` and it appears on the Books page after the next release** — nothing to regenerate
  or commit on the relay side (the old hand-run `tools/build-book-content.js` bundle is gone). Every
  folder under `starting_books/` is a context (`StartingBookContext`); the page header names the
  synced tag and **↻ Sync books** re-pulls on demand (`POST /<ADMIN_CAP>/book-corpus/refresh`).
  `/health` → `bookCorpus` shows the tag, counts and last error.

**Where it lives / how to deploy:** the site is the `web/` directory of the
[bh679/dp-relay](https://github.com/bh679/dp-relay) repo, plus an
`ADMIN_CAP`-gated read API in that server (`admin.js`). Deploy = copy the relay
`.js` files to `/home/bitnami/server/dp-relay/` and `web/` to
`/opt/bitnami/apache2/htdocs/dt-data/`, then `pm2 restart dp-relay` — see the
relay repo's (gitignored) `DEPLOY.local.md`. Echo-usage counts populate because
the mod's `EchoUsageReporter` POSTs `/<CAP>/reincarnations/used` when a remote
echo spawns.

## Official Links (relay-served)

**Since:** DT [v0.488.0](https://github.com/bh679/dungeon-train-mc/pull/815) · dp-relay [v0.51.7](https://github.com/bh679/dp-relay/pull/166)

The Discord invite, Patreon, direct-donation (Revolut, $25 AUD default) and
Kinetic Hosting affiliate URLs are no longer only hardcoded: the client fetches
`GET /<CAP>/links` from the relay once per session on the title screen
(anonymous — no uuid/session params, not gated on network consent) and overlays
the values on baked-in fallbacks. Offline or against an old relay, the baked
links keep working. This lets a rotated link reach already-shipped jars and
protects against redistributed jars pointing at stale destinations.

- **Client:** `client/links/OfficialLinks` (holder + per-key http(s)
  validation) and `client/links/OfficialLinksFetcher`; call sites read
  `OfficialLinks.*()` at click/init time. Success logs
  `official links updated from relay (N keys)` at INFO.
- **Server:** `links.js` in dp-relay; values come from `.env`
  (`DISCORD_INVITE_URL`, `PATREON_URL`, `PAYMENT_URL`, `AFFILIATE_URL` —
  unset ⇒ baked defaults, documented in `.env.example`). Rotate a link =
  edit `.env` + `pm2 restart dp-relay`. Invalid (non-http(s)) values are
  dropped server- and client-side, degrading to the baked fallback per key.
- **Keep in lock-step:** the baked fallbacks in `OfficialLinks.java` and the
  `DEFAULTS` in the relay's `links.js` are intentionally identical.
- **Local testing:** `./gradlew runClient -PrelayBaseUrl=http://127.0.0.1:<port>/<CAP>`
  against a local relay.

## Named price points (support pages)

**Since:** DT [v0.547.0](https://github.com/bh679/dungeon-train-mc/pull/891) · dp-relay [v0.126.1](https://github.com/bh679/dp-relay/pull/384)

Both donation surfaces — the title screen's **Ways to Help** (`client/support/SupportScreen`)
and the death screen's **Contribute** window (`client/DonationOptionsScreen`) — lead with three
named amounts, with Custom Amount (Revolut) and Recurring (Patreon) demoted to a shorter, narrower
row underneath.

- **A tier is a quantity, not a price.** `client/support/SupportTier` maps each tier to a `qty`
  (1 / 3 / 7) which `PaymentLinks.tierUrl()` appends to the relay's checkout route; the relay
  multiplies its Stripe unit price ($10 AUD, the "Dungeon Train Priority Book") by it. **The
  reachable amounts are therefore exactly the multiples of that unit price** — which is why the
  middle tier is $30 and not a rounder-sounding $25. Re-pricing the unit in the Stripe Dashboard
  silently re-prices every tier, so the figures live in the lang keys
  (`gui.dungeontrain.support.tier.*`), never in Java.
- **One route, two audiences.** The route is `GET /<CAP>/pay/cn` — China-*named* but not
  China-limited: its sessions already request `card` alongside `wechat_pay`. The client reads it
  from the relay's new `payment_checkout` key (env `PAYMENT_CHECKOUT_URL`), falling back to
  `payment_cn_checkout`. The two keys are separate because the latter doubles as the China route's
  kill switch — unsetting it to pull the China button must not also strip the price points from
  everyone else.
- **Who loses the open-ended row:** Simplified Chinese only (`zh_cn`, `lzh`) via
  `PaymentLinks.hidesOpenEndedOptions()`. This is deliberately **narrower** than
  `useChinaPayment()`'s whole-`zh`-family gate: that one decides what to *offer*, this one decides
  what to *take away*, and Taiwan/Hong Kong players genuinely can reach Patreon and Revolut. Don't
  collapse the two predicates.
- **Degrade:** no checkout route served ⇒ `tiersAvailable()` is false and both screens render the
  pre-tier layout. There is no baked Stripe fallback on purpose — three buttons leading nowhere
  would be worse than the two they replace.
- **Analytics:** `donate_help_dev` / `donate_big_fan` / `donate_server_costs`, which must stay in
  lock-step with the allowlist in the relay's `ui-events.js` — it 400s `bad_target` on anything it
  doesn't know, so **the relay ships first**. `donate_cn` goes quiet wherever tiers are available,
  since the price points replace the WeChat button on the same route.

## Payment confirm screen

**Since:** DT [v0.1345.0](https://github.com/bh679/dungeon-train-mc/pull/2100) · dp-relay [v0.247.0](https://github.com/bh679/dp-relay/pull/825)

Every payment link on both donation surfaces (the three price points, Custom Amount / Revolut,
Recurring / Patreon, WeChat Pay) and the title-screen Patreon icon opens through
`client/support/PaymentConfirmScreen` instead of vanilla's `ConfirmLinkScreen`. The funnel showed
most players backing out on the vanilla screen, which prints the raw checkout URL (query string,
player name and all) above Open / Copy / Cancel.

- **What it says.** A provider-named question ("Open Stripe checkout for $30 AUD?", "Open Patreon
  in your browser?"), one line on where the browser goes and why the name is attached ("In your
  browser, at brennan.games. Your Minecraft name is filled in for the board."), Open and Cancel. No
  URL on the panel; a small gold chain-link glyph in the corner (`client/menu/CopyLinkIconButton`)
  copies it to the clipboard.
- **Which copy.** `client/support/PaymentConfirmCopy.forTarget(target, url)` resolves the lang keys
  from the analytics target, so there is no second list of money buttons to drift from
  `SupportTier` / `UiAnalytics`. Non-payment targets (Discord, affiliate, inline links) resolve to
  null and the callers fall through to the vanilla screen. A Stripe link whose host is not
  `brennan.games` (the raw Payment Link fallback) gets the `body.stripe_direct` line instead of the
  relay wording. The amounts come from `SupportTier.amountKey()` (`gui.dungeontrain.support.tier.*.amount`),
  in the lang file like the labels.
- **Analytics are unchanged.** The caller still records the `click`; the screen records
  `UiAnalytics.confirm(surface, target, yes)` once on Open, Cancel or ESC and returns to the calling
  screen either way. On the relay, `revenue-report.js` `FUNNEL_ORDER` now lists the three tier
  targets and the `death_screen` payment targets, so the explorer's Finances funnel shows them.
- **Keys:** `gui.dungeontrain.support.confirm.*` (titles per provider, bodies, open, cancel,
  copy_link, copied), all 21 locales.

## Localization (translating the mod)

All player-facing GUI text resolves through translation keys in
`src/main/resources/assets/dungeontrain/lang/en_us.json`. **21 locales ship in
the jar** — de_de, es_es, es_mx, fil_ph, fr_fr, id_id, it_it, ja_jp, ko_kr, ms_my,
nl_nl, pl_pl, pt_br, pt_pt, ro_ro, ru_ru, th_th, uk_ua (v0.1159.0, [PR #1833](https://github.com/bh679/dungeon-train-mc/pull/1833)),
vi_vn, zh_cn, zh_tw — each with a GUI lang file, sibling-mod lang files,
`data/dungeontrain/narrative_localizations/<loc>/` (all 57 books) and
`data/dungeontrain/ain_localizations/<loc>/` (item names). Adding a locale is
content plus one line in `plural_rules.json` and, for a new number system, a
speller in `LocaleNumberWords` / `LocaleOrdinalWords`; the importer, parity and
provenance checks discover locales from `lang/*.json`. A locale that is **not**
bundled cannot receive approved book translations — `NarrativeContentLocale.isSupported`
needs the narrative tree — which is how Ukrainian came to be added. As of **v0.444.0** the last hard-coded strings on the config,
world-options, spawn-cinematic, and dev-message screens were moved into keys, so
the whole in-game **UI** can be translated with a resource pack — add an
`assets/dungeontrain/lang/<locale>.json` (e.g. `es_es.json`) overriding the keys
you want; no code or bytecode-patching mod required. `Done`/`Cancel` reuse
vanilla `CommonComponents`, so Minecraft already translates them.

Conventions:
- GUI text uses the `gui.dungeontrain.*` prefix; chat/system text uses
  `chat.dungeontrain.*`.
- Placeholders are Minecraft-style `%s` / positional `%1$s`, substituted via
  `Component.translatable(key, args…)`.
- A **literal** percent sign must be written `%%` in the value (e.g.
  `"Behind %%:"` renders `Behind %:`) — `Component.translatable` runs MC's format
  parser, and a bare `%` throws `TranslatableFormatException` at render.

- **Mod vs modpack copy** (v0.496.0): a key may declare a `.modpack` sibling
  (e.g. `gui.dungeontrain.support.share.desc.modpack`). `SupportScreen.copyKey()`
  picks the variant when the install looks like the modpack (≥2 of the
  companion mods appleskin/ferritecore/modernfix/advancementplaques loaded)
  **and** the current language defines it — otherwise the base key, so
  translations can adopt the variant independently per locale. Currently used
  by the three Support-page section descriptions (Chinese wording says
  整合包 vs 模组/模組).

**Editor UI and command feedback — keyed as of v0.906.0 (PR #1447).**

- The world-space editor menus (`client/menu/**` — X-menu rows, plot labels, block-variant /
  container-contents / parts / stage-palette / template-blocks panels, Options, Packages, the
  status HUD) resolve every label through `client/menu/MenuLang` under
  `gui.dungeontrain.editor_menu.<screen>.<label>`. Labels stay plain `String`s (the menus rebuild
  each tick, so a language switch shows on the next frame; `MenuRowPainter.ellipsize` trims a
  label that outgrows its cell). `MenuLang.named(group, id, fallback)` translates data-driven ids
  (portal-room settings, stage-palette rows, part kinds), `MenuLang.typeName` translates the
  English type names the server pushes *at the draw seam only* — the English string stays the
  identity the roster compares by. Count-dependent labels go through `MenuLang.plural`, which
  picks the `.one/.few/.many/.other` form via `PluralRules`. `MenuLangKeysTest` pins every
  `MenuLang` literal to an `en_us` line and every `editor_menu.*` key back to a call site.
- Every player-facing line the editor commands send (`command/EditorCommand`, `SaveCommand`,
  `ResetCommand`, `PortalCommand`, `PortalTestCommand`, `PackageCommand`, `TrainCommand`,
  `ExportCommand`/`ImportCommand`/`DtpCommand`, the label/builder sub-commands) is
  `Component.translatable` under `chat.dungeontrain.{editor,save,portal,package,train,common}.*`,
  resolved on each client in its own language. ON/OFF badges (`chat.dungeontrain.common.on_caps`
  …) and counted nouns (`chat.dungeontrain.common.noun.<x>.singular|plural`) are translatable
  pieces slotted into `%s`; the server cannot know a client's plural rule, so those are
  singular/plural only. Dev-only listing dumps (`/dt editor … list`, `/dt debug …`) stay literal.
- The in-game Translate tool's *From* cycle has a **Build editor** body
  (`TranslationFilters.isEditorKey` — the `editor_menu.`, `editor_screen.`, `builder.`,
  `block_variant.`, … roots), so *Menus & messages* is the game a player sees and the editor's
  jargon can be taken or left whole.
- Unit tests that assert on menu labels run under `MenuTestLanguage`
  (`@ExtendWith`), which installs the shipped `en_us.json` as the active `Language` for the class
  and restores it afterwards. A global `META-INF/services` registration does not work here — it
  loads in a different class loader from the tests under the dev classpath's union filesystem.

### Shipped languages

Beyond English, Dungeon Train bundles full translations (GUI + generated item
names + in-world books + death-screen ledger + companion-mod compat packs) for:

- **v0.464.0** — Simplified Chinese, Spanish (Spain & Mexico), Brazilian
  Portuguese, Indonesian, Malay, Filipino, Vietnamese, Thai.
- **v0.467.0** — German, French, Italian, European Portuguese, Dutch, Polish,
  Russian, Japanese, Korean, Traditional Chinese.
- **v0.619.0** — no new languages; a catch-up wave bringing all 19 back to full
  `en_us` parity after three weeks of features shipped English-only (see
  *Keeping locales in sync with new text* below).

All except the human-reviewed ones are AI-translated (Opus 4.8), disclosed on the
title screen ("Localized by …") and shown with a **faded** logo in the vanilla
language menu (solid = human-reviewed; set `"human_reviewed": true` in the
locale's `assets/dungeontrain/localization_credits/<loc>.json`). The goal is to
cover every vanilla MC 1.21.1 language, rolled out in per-family batches.

### Keeping locales in sync with new text (v0.619.0)

Locales drift the moment a feature adds a key, and for a long time nothing caught
it. Both gates were self-referential — `validate-locale.py` checked shape against
the **es_es** tree, and `check-provenance.py` checks each locale's sidecar against
*its own* lang file — so when a feature added keys to `en_us` only, every locale
(es_es included) stayed internally consistent and **CI stayed green on a real
gap**. That shipped twice: 109 keys by v0.619.0 and 144 more by 2026-08-30.

**Fixed as of v0.740.0.** `localization-checks` in `build.yml` now runs two things
on every PR:

- `check-lang-parity.py` — the only check measured against **`en_us`**, projected
  through each language's plural rules (Russian must carry `.few`/`.many` that
  English has no word for; Japanese must not carry a `.one`). Missing keys fail;
  extra keys only warn, since zh_cn and zh_tw legitimately ship 14 English lacks.
- `validate-locale.py` with **no flags** — the full structural suite against es_es:
  key sets, file sets, and shape. It ran `--values-only` for a while because it was
  red on eight locales over unrelated AIN-overlay debt; that debt is paid off, so it
  asks the whole question again. **If it goes red, fix the locale, don't narrow the
  gate** — a permanently-failing check is one nobody reads. `--values-only` still
  exists for exactly that: unblocking work while a locale is being repaired.

The weekly relay import (`import-approved-translations.yml`) runs the full suite
too. It was narrowed for the same reason and for a sharper cost — a player's
approved Vietnamese translation was being refused over `item_types` missing
elsewhere in the vi_vn tree, which is a tool punishing today's correct work for
yesterday's unrelated debt.

The v0.619.0 wave cleared three weeks of that drift: 115 GUI keys and 10 in-world
books that had accumulated since 2026-08-05. The catch-up recipe, if you are doing
it again:

1. Diff the locales against **`en_us`**, not es_es — `[k for k in en_us if k not in loc]`
   — and diff `narrative_localizations/<loc>/` against the English
   `data/dungeontrain/narratives/` + `death_lore/` file set. The English source is
   the only honest reference; es_es is just as likely to be behind.
2. `git blame` the missing keys in `en_us.json` to see which features shipped
   untranslated — useful for the changelog and for spotting a feature that needs a
   term added to a locale's glossary.
3. Translate one locale per agent (both GUI and books together) so each language
   keeps one voice, reading that locale's existing lang file and books for
   established terminology.
4. Verify against the English source, not es_es: key parity, printf placeholder
   parity (and no bare `%`), narrative shape including array lengths and the
   structural `id`/`ref`/`page`/`weight`/`generation` fields, `%TOKEN%` parity,
   book-title limits, and line endings (**zh_cn is CRLF**, the rest LF).
5. `stamp-provenance.py --sync` **and** `stamp-narrative-provenance.py --sync`,
   both with `--author`. The narrative one is easy to forget — its sidecars and
   the shipped `localization_provenance/` manifests are a separate body from the
   lang side.

Two things worth knowing for step 4: array-length drift is a real failure mode
(the English `quiet_rules` and `train_glossary_entry` had each grown two variants
past every locale copy), and structural string fields such as `_translator_note`
go missing quietly — six locales had lost the Death Note one, which carries the
15-character trigger-title rule to whoever translates it next.

A third, added in v0.740.0: in the AIN overlays
(`data/dungeontrain/ain_localizations/<loc>/pools/type_synonyms.json`), an entry
whose **`item_types` is empty matches every item**. A locale that drops the tag
does not crash or go blank — it silently names swords "Boots". vi_vn, fil_ph and
zh_cn shipped like that for months. `type_synonyms` is the only one of the 31 pools
whose entries carry anything besides `text`, so it is the only one where array
length is still enforced; the other 30 are flat word lists drawn at random, where a
locale holding a few more synonyms than Spanish is fine. The es_es tree is a
verified mirror of the English source in `bh679/adventureitemnames-mc` — when a
locale disagrees with it, the locale is wrong.

### Adding a locale (content-only)

The overlay engine is `ResourceManager`-driven and locale-agnostic — a new locale
is pure content (mirror the `es_es` tree exactly), plus one optional code touch: a
cardinal number speller in `narrative/LocaleNumberWords.java` so death-ledger
figures spell out in-language (languages without one fall back to Arabic digits).
Two reusable scripts under `scripts/localization/` support the workflow:

- `validate-locale.py <loc>…` — structural gate: GUI key parity vs `en_us`,
  narrative/AIN shape identical to `es_es`, book-note offsets in range, and the
  ≤15-char Death Note trigger-title limit.
- `build-compat-pack.py <loc> --jars <dir> [--gaps <dir>]` — assembles the
  `modpack/overrides/resourcepacks/DungeonTrain-<loc>-compat.zip` companion-mod
  pack deterministically (upstream mod translations where shipped, else supplied
  gap translations, else English runtime fallback).

### Per-line translation provenance (v0.498.0)

Every localized line in the 19 non-English lang files has a repo-side provenance
record in `localization/provenance/<locale>.json` — `{"author": …, "reviewer": …,
"source_hash": …}` per key, in lang-file order (`""` reviewer = not human-reviewed;
`source_hash` = 16-hex SHA-256 of the English the line was last stamped against,
**since v0.874.0**, `""` for the siblings whose English is not in this repo). Author names are
classified `ai`/`human` in `localization/authors.json`, which makes the headline
metric computable: **how much of each locale is AI-generated text no human has
reviewed**. Nothing under `localization/` ships in the jar.

- `check-provenance.py [--report]` — CI guard (`localization-checks` job in
  `build.yml`): sidecars must stay in key set+order lockstep with their lang
  files, authors must be registered, reviewers must be registered humans.
  `--report` prints per-locale AI-authored / AI-unreviewed / reviewed counts.
- `stamp-provenance.py` — the workflow tool. New wave:
  `--sync --author 'Opus 4.8 (Claude)'` (CI fails any PR that adds lang keys
  without this). Review pass: `--reviewer <name>` with `--keys`/`--prefix`/`--all`;
  restamping `--author` resets the reviewer (a re-translation invalidates review).
- `backfill-provenance.py` — the one-off July 2026 git-history backfill, kept as
  the audit trail of the initial attribution (do not rerun).
- **Outdated lines (v0.874.0, [#1403](https://github.com/bh679/dungeon-train-mc/pull/1403)).**
  Every stamp (`--author`, `--reviewer`, or a new key under `--sync`) records the current
  English's `source_hash`; `--sync` leaves existing hashes alone, so an `en_us` edit shows up
  as a mismatch. The shipped `localization_provenance/<locale>.json` manifests carry
  `source_changed` / `books_source_changed` lists built from that comparison — the in-game
  editor's ↻ badge and "Outdated" filter. **Consequence:** after editing `en_us.json` or an
  English book, re-run `stamp-provenance.py --sync` (no `--author` needed when no key is new)
  or `check-provenance.py` fails on manifest drift; `import-english-edits.yml` does this
  itself. `build-review-package.py` classifies `source_changed_since_review` from the same
  hash (git only dates the CSV columns). `backfill-source-hash.py` seeded the hashes from the
  English at each entry's last stamp commit (one-off, do not rerun) — it surfaced ~100
  outdated lines and ~25 outdated books per locale that had never been re-translated.

See `localization/README.md` for the schema, registry rules, and the zh_cn/zh_tw
crediting decisions (老本願's #770-attested review; 阿世xAsh's #823 Support-page
revision pass).

### Credited-name changes and opt-outs

**Credited-name changes (v0.825.0).** A translator can rename themself from the in-game
Credits page; the relay rewrites their rows at once and logs it
(`GET /<ADMIN_CAP>/translations/renames`). The import workflow runs
`scripts/localization/apply-translator-renames.py` **before**
`import-approved-translations.py`: it renames the `authors.json` key (keeping the object
form and `url`) and every `author`/`reviewer` in the lang and narrative sidecars, then
`stamp-provenance.py --sync` regenerates the shipped credits. Order matters — the approved
rows already carry the new name, and importing them against a registry still holding the old
one would register the new name as a second person. It never merges onto a name already in
`authors.json` and cannot rename a name the repo never credited; both are listed in the
import PR's body for a person. `--dry-run` / `--from-file` mirror the importer.

**Opt-outs (v0.849.0).** The same Edit button offers **Remove my name**: the translator keeps
their count but is listed as *Anonymous* everywhere the relay names them (reversible with
**Restore**). After the renames, `apply-translator-renames.py` reads
`GET /<ADMIN_CAP>/credits/optouts?section=translations` and writes the object form with
`"credit": false` for every registered name that uuid was credited under; the sidecars are not
touched, but `build_contributors` leaves the name out of `translation_contributors.json`. A
restore drops the flag on the next import; the PR body lists hidden and restored names.
`--optouts-file` mirrors the relay for tests.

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

## Worldgen determinism (seed → band layout)

Since v0.491.0 ([#818](https://github.com/bh679/dungeon-train-mc/pull/818)) the
per-world `generationSeed` in `DungeonTrainWorldData` is **derived from the level
seed** (salted splitmix64) instead of session entropy — the same level seed always
produces the same band front (`NetherMountainTerrain.wavyX`), highland biome
palette, mountain relief, chuncks-band gates, spheres-band field, stacks-band gates + tower picks, mirror dither, and track/tunnel
layout. Existing saves keep their persisted seed. The `NetherBandContext`
snapshot also publishes on every server-side `LevelEvent.Load` (before
spawn-region chunk generation), not just `ServerStartedEvent`, so the first
chunks can never bake without band context; silent biome-fallback errors are
logged via `util/LogFirstN`.

**Determinism harness** (headless): run `./gradlew runServer -PgenDetLog` twice
against a fresh world with the same `level-seed` in `run/server.properties`, RCON
`forceload` the windows under test (e.g. `forceload add 5400 0 5695 47`), stop,
and diff (a) the region files per-chunk (section biome + block palettes, not raw
bytes — file layout/timestamps differ) and (b) the sorted `[gen.det]` log lines
(`worldgen/GenDeterminismLog`, enabled by the `-PgenDetLog` project property),
which record every decoration/stamping input per chunk — band-context state,
core biome lists, stairs anchor decisions, sweep coverage.

Since v0.495.0 ([#822](https://github.com/bh679/dungeon-train-mc/pull/822)) all
**DT-owned block output is deterministic** too: twin same-seed runs bake 0
differing DT blocks. Key mechanisms:

- **Stairs anchor grid** — trackside stairs / down-stairs shafts place only at
  seed-phased anchors (one per 100 blocks of X, phase = splitmix64(worldSeed)),
  decided by the chunk containing the anchor from own-chunk terrain probes.
  `StairsRegistryData` records placements (and defers frontier chunks to
  pre-anchor saves' racing-era stairs) but no longer arbitrates.
- **Sweep drain-on-stop** — `CorridorCleanupEvents` drains its pending queue
  fully on `ServerStoppingEvent`, so cleanly-stopped saves are always fully
  swept (the sweep is *convergent*: a crash can persist transient spillover,
  repaired on next load).
- **`StampRandom`** — worldgen template stamps pass a position-pure random to
  `placeInWorld` (1.21.1 consumes it only for container `LootTableSeed`s), so
  chest loot is seed-reproducible.

**Known & accepted residual:** vanilla features (ore/stone blobs, lush-cave
vegetation) write up to ~8 blocks into neighbour chunks; which chunk's write
wins a shared cell depends on adjacent-chunk decoration order, which DT's
variable band-chunk gen cost reshuffles per run. This is a vanilla-class
last-writer-wins order sensitivity — DT writes none of those blocks — and is
documented as intentional (fixing it would require deterministic cross-thread
feature-stage scheduling). Runtime train-driven track painting is likewise
deterministic in *content* but timing-dependent in *coverage*.

## Live Feed renditions (v0.1239.0)

Relay [PR #748](https://github.com/bh679/dp-relay/pull/748) + mod [PR #1942](https://github.com/bh679/dungeon-train-mc/pull/1942). The streamer still uploads one 1280x720 / 2.5 Mbit/s HLS stream, but viewers no longer pull or decode it. A pm2 worker on the relay box, **`dt-renditions`** (`live-renditions.js`, `scripts/live-renditions-worker.js`), follows the live channel like `dt-twitch` does (both are `live-follower.js` subclasses) and, while someone is live, runs one ffmpeg that pulls the source playlist, decodes it once and encodes **640x360 at 700 kbit/s** and **320x180 at 220 kbit/s** (libx264 veryfast/zerolatency, keyframe every 2 s, 10 s segments). An upload loop PUTs each complete segment and then the playlist beside the source — `main/<session>/r640/…`, `r320/…` — through the same presigned PUTs and cache headers the streamer uses. `GET /<cap>/live/status` lists the ready ones as `variants` (width ascending); the mod ([`LiveFeedClient.Status#mediaUrlFor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/relay/LiveFeedClient.java)) feeds ffmpeg the smallest variant at least as wide as its decode width, else the source. A `LiveHlsSession` keeps the source playlist as its identity and reads a separate media URL, so a variant appearing (the worker needs ~25 s to warm up) or vanishing (worker down or stale — the relay stops listing after three missed polls) switches through the normal pending-session handoff. The streamer's own pinned box therefore decodes the 180p copy; a TV at the default 640 viewer width the 360p one. A rendition sits one segment (~10 s) further behind the streamer than the source. A finished session stays listed while the relay drains its tail. The worker is started once by hand (`pm2 start scripts/live-renditions-worker.js --name dt-renditions --cwd /home/bitnami/server/dp-relay --kill-timeout 8000 && pm2 save`); `deploy-relay.sh` restarts it afterwards; `/health.renditions` shows its state; `.env` knobs are `LIVE_RENDITIONS` (`<width>:<kbps>,…`), `LIVE_RENDITIONS_SOURCE_CAP_LABEL` (live|dev), `LIVE_RENDITIONS_ENABLED`. Costs ~0.5 core and ~150 MB on the box only while someone streams. The decoder logs `live decoder: <media> at WxH (a rendition of <source>)`, which is how a client's pick is verified. Local test: fake R2 + `scripts/dev-home-page.js --env` + the worker with `LIVE_RENDITIONS_SOURCE_CAP_LABEL=dev DEV_CAP=localdevcap00000 PORT=3998`; plain-http variants are accepted only when the source playlist is plain http too.

## Admin inventory restore (support only, v0.1481.0 + relay 0.277.5)

This is for returning a player's gear after a bug on our side cost them their items. It's admin-only and never advertised. The first case was AshSeven, whose run flipped to Free Play with no confirmation on 2026-10-23.

1. **Get the save.** Ask the player for `.minecraft/saves/<world>/level.dat`. On a server, use `<world>/playerdata/<uuid>.dat` instead. `level.dat_old` is the save before that one. Their Ender Chest is not part of this: Ender Chest Persistence keeps the survival chest at `%USERPROFILE%\AppData\Roaming\enderchestpersistence\<uuid>.dat`, and any clean run shows it again.
2. **Decode it.**
   ```bash
   python3 -I scripts/restore/decode-player-items.py --uuid <uuid> --name <name> --level level.dat --note "why" --out snapshot.json
   ```
   This prints a readable list and writes the snapshot, keeping every stack's full NBT: enchantments, names, lore, AIS stats and container contents.
3. **Queue it.** In the Data Explorer, go to the player page → **🎒 Inventory restore**. Paste or choose the snapshot, check the preview, and click **Queue one-time restore** twice. Use the live pool for players and the dev pool for testing. A player can have only one restore pending at a time.

What the game does (`player/InventoryRestoreEvents`, `player/InventoryRestore`):
- It asks the relay once per login and applies the restore 30 s after login.
- **It never applies in a Free Play run.** The restore waits and the player sees "Some of your items are waiting to be restored…". `RUN_CHEATED` is never touched, and applying a restore doesn't flag the run.
- Each stack goes back into its own slot. Anything the player was holding in those slots goes into a **Before restore** chest item.
- It applies once (`dungeontrain/outbox/restores-applied.txt` plus the relay ack). The panel's history shows the placed, displaced and skipped counts.

Test locally against a local relay by running `runServer` and `runClient` with `-PrelayBaseUrl=http://127.0.0.1:<port>/<CAP>`.

## Player backups: Ender Chest + playerdata on the relay (v0.2197.0 + relay 0.391.0)

Since [PR #3096](https://github.com/bh679/dungeon-train-mc/pull/3096) (relay [dp-relay #1425](https://github.com/bh679/dp-relay/pull/1425)) the game keeps a copy of each player's gear on the relay, so a restore no longer needs the player to send their save.

**When a backup is taken** (`backup/PlayerBackupEvents`), only with internet consent:
- `logout` / `server_stop`: Save & Quit in singleplayer, leaving a server, or a server stopping. Consent is read at HIGHEST of `PlayerLoggedOutEvent` (before `NetworkConsentMirror` forgets the player), the backup taken at LOWEST, after ECP's own logout save.
- `echest_change`: 30 s after the player's live Ender Chest last changed (each change restarts the countdown), never within 2 min of their previous backup; changes in that window wait for it (`backup/BackupDebounce`). Loading the chest at login is not a change.

**What it holds** (`backup/PlayerBackupSnapshot`, `schemaVersion` 1.0): inventory with full item NBT, XP level, the live Ender Chest and its ECP slot key (`survival|easy`, `creative`, ...), every slot in ECP's store file, and the full playerdata NBT. Free Play runs are backed up too, marked `freePlay`.

**Progress** (`backup/PlayerProgressSnapshot`, since [PR #3431](https://github.com/bh679/dungeon-train-mc/pull/3431) + [dp-relay #1557](https://github.com/bh679/dp-relay/pull/1557)): an optional `progress` block with earned advancements and half-finished collections, kept apart per difficulty, plus the shared Train Editor ones. "On trust" advancements stay listed separately. A new earn also triggers a backup of its own, `progress_change`, 30 s later and within the same 2 min limit. If an upload is too big, the raw playerdata is dropped first, then the progress, never the items.

**Delivery** (`backup/PlayerBackupSpool`): one file per player in `dungeontrain/backup-spool/<uuid>.json`, newest replaces the waiting one, sent off-thread to `POST /backups`. Offline, 5xx, 404, 408 and 429 keep the file for the next server start; other 4xx drop it.

**On the relay** (`player-backups.js`): identical item contents are deduped (only `seenTs` moves). Kept per player: the newest 20, the newest 10 logout/server-stop copies, and one per day for 30 days. 45 uploads per player per hour, 1.5 MB body cap. `/health` → `playerBackups`.

**Restoring one:** Data Explorer → player page → **🗄 Backups**. Pick a backup, check the preview, and queue it as a one-time restore through the same path as the section above. A restore built from a backup can carry the Ender Chest too: it is served only to jars that ask with `?ec=1`, and is placed only if the player's current ECP slot matches the backup's (otherwise the chest half is skipped and the inventory still goes back). Displaced chest stacks go into a **Before restore** chest like inventory ones; the ack records `chestPlaced`.

**Restoring progress:** tick the progress box beside **Restore this**. It is served only to jars that ask with `?prog=1` (`player/ProgressRestore`) and only ever adds: nothing the player has is removed or lowered. Restored advancements count as "on trust", ones revoked from that player are left out, and it waits while the run is Free Play. The relay always keeps each player's fullest progress copy.

**Seeing it:** the player page's **🧰 Ender Chest and advancements** section draws the newest backup as Minecraft screens, with one Peaceful / Easy / Normal / Hard / Free Play switch for both. The inventory shows only on the one they were last playing. Players on an older jar show the advancements the relay saw announced instead.

## Kept-chest files are read through a checked copy (PR #3664)

Since [PR #3664](https://github.com/bh679/dungeon-train-mc/pull/3664) the Dungeon Chest, Tribute Chest, Ender Chest and older-items files are read through `player/CheckedNbtCache`, so a close, save or backup no longer unzips a file that hasn't changed.

- **Every use checks the file.** The copy counts only while the file's time, size and id still match. Any mismatch is a fresh read, because `/dtrestore` and Ender Chest Persistence also write these files.
- **Just-written files aren't trusted.** A file read within 2.5 s of its own timestamp is not kept, as another write could share that timestamp. Our own writes are stamped before the move and kept.
- **Never edit what `read` returns.** It is shared. Copy it first.
- **Read chest files through their store** (`DungeonChestStore`, `TributeChestStore`, `EnderChestFile.shared`), not with `NbtIo`.
- **Buying a set still saves twice** when emeralds were just banked, or on a tribute visit. One save could leave a free set after a crash.

## Editor template stores: `ThreeTierStore` (v0.1580.0)

Every editor template and sidecar store reads the same three tiers: the active package (then every enabled package), the bundled classpath copy, then absent. Since v0.1580.0 that logic lives once, in `editor/ThreeTierStore`. A store is a typed facade that builds one from a `StoreDescriptor`:

- `subdir`, `fileName`, `bundledUnder` / `bundledResource`, `sourceRelDir` say where each tier keeps a key.
- `codec`: `StoreCodecs.json(...)` for sidecars, `StoreCodecs.structureTemplate(repairOnSave)` for NBT templates.
- `sourcePolicy` decides when a save or delete is mirrored into `src/main/resources`: `NEVER`, `ALWAYS`, `DEV_MODE`, or `SHIPS_WITH_GAME` (only when the key's `.nbt` already ships).
- `deleteCachePolicy`: `REMOVE` (default) so deleting an override of a shipped id falls back to the bundled copy at once; `TOMBSTONE` only by deliberate choice.
- Hooks `onSave`, `onDelete`, `onRename`, `onClear` for side caches (provenance, stage index, flatbed pads).

Rules:
- The cache holds what is on disk. Footprint checks against the world's dims are the facade's per-call filter, never cached.
- `existsInActive` (may I overwrite or promote?) and `existsInPackages` (is there any user copy?) are different questions; pick one.
- Each store registers with `StoreRegistry`, and `TemplateStores.clearCaches()` loops it. A store with its own cache shape registers a `Runnable` by hand.
- `SourceTree` is the one answer for the dev checkout's root and whether `src/main/resources` is writable.
- `TemplateStore` adapters are built with `template/TemplateAdapters.of(...)` / `noBundledTier(...)`.

Not yet migrated: the prefab stores, `ContainerContentsStore`, `WorkbenchVariantStore`, the manifest stores, and the Pillar/Tunnel/Track/PortalRoom store internals.

## Editor menu controllers and X-menu panes (v0.1583.0)

**Server.** Every world-space editor menu controller extends `editor/PlayerMenuController<S>`: per-player open state, `forget` / `onLogout` / `clearAll`, `resyncOpen` / `resyncAfterHistory`, the `requireOp` (action bar) and `authorise` (OP + open-menu key) gates, and `armUndo` (config snapshot; block-variant overrides to a sidecar snapshot). `editor/MenuControllers` is the one list; `EditorMenuResync.afterHistoryStep`, logout and server stop loop over it. **A new menu = extend the base + add it to `MenuControllers`.** Each `applyEdit` calls `armUndo` after its guards; packet handlers no longer arm undo. Shared helpers: `MenuPanelGeometry` (computeUp, clampToFootprint, faceAnchor) and `EditorFeedback.actionBar`.

**Client.** World-space panel input handlers delegate press-arm / release-fire to `client/menu/WorldPanelInput<Hit>`. In `editorscreen/`, `SectionPages` is the one paging model (`DetailPages` is built on it), `DetailPainters` holds the shared icon strip / row list / tint, and `EditorGuiScreen` routes click, right-click, scroll and tooltip through an ordered list of `EditorPane` adapters. `ScreenInputGate` fixes which layer (modal, search, inline edit, filter box, stage dropdown, panes) takes an input; `ScreenInputGateTest` pins it. Creator-build load/stage/submit lives in `EditorCreatorLoadController`.

## Carriage ids (v0.1768.0)

Every carriage has an id that rebuilds it exactly in a world with the same seed ([PR #2603](https://github.com/bh679/dungeon-train-mc/pull/2603)), e.g. `NOPI K 0C9-J`: world mark (4 letters from the seed), carriage number in base 36, stage character plus 2-character version, extras only when set (`L` level, `N` bands, `B` behind the start, `P` portal, `T` transition flatbeds, `F` admin forcing, `S` shared build), and one check character. What a group was built with is saved per world in `data/dungeontrain_carriage_ids.dat` (`train/id/CarriageIdLedger`).

```
/dungeontrain debug carriage-id                # the id of the carriage you're in (click to copy)
/dungeontrain debug carriage-id rebuild <id>   # stand it up again in the basement and go there
/dungeontrain debug carriage-id verify         # rebuild yours and compare cell by cell with the train
/dungeontrain debug carriage-id back           # return
```

Shared builds rebuild the locally generated carriage, and admin forcing only warns. Players see ids in the [Shift details](Features#gear-remembers-where-it-came-from-shift) of gear.


## POI read-ahead and the move guard (PR #3702)

In 1.21.1 the first touch of a chunk column's POI data waits for a file read on the server thread. DT reads it ahead instead (`world/PoiColumnPrefetch`): with every chunk load, and for carriage plots at server start, on sub-level load and ahead of new carriages (`ship/sable/PlotPoiWarmup`). A read that still waited is counted in debug.log as `[poi.cold] reads= totalMs= slowCallers={...}`. Off: `-Ddungeontrain.poiPrefetch=false`.

A move packet whose path is over 512 blocks, or touches a chunk that is not loaded, is refused and the client is put back (`world/MoveSweepGuard`); the log gets one `Refused move for <player>: TOO_FAR|UNLOADED` warning. Off: `-Ddungeontrain.moveGuard=false`. Vehicle moves are not guarded.

## Two clients on one machine (`-PclientDir`, PR #3746)

`./gradlew runClient -PclientDir=run-guest -PclientUsername=Guest -PquickJoin=127.0.0.1:<port>` runs a second client in its own game folder (`run-guest/`, gitignored), so it does not share options, logs or saves with the first one in `run/`. Copy `options.txt` and the client configs across first.

For a LAN test in dev the host world must be in offline mode or the guest is refused: from code, `server.setUsesAuthentication(false)` before `server.publishServer(GameType.SURVIVAL, false, port)`. Publishing with cheats on opens the Free Play prompt. After killing a client, delete `<gameDir>/dungeontrain/session/run-state.json` or the next launch stops at the crash recovery card.
