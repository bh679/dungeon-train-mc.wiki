# Compatibility

Notes on interactions with [Sable](https://github.com/ryanhcode/sable) (the sub-level physics dependency that replaced Valkyrien Skies in v0.83.0) and any non-obvious 1.21.1 behaviour we've hit. This page is a running log — add an entry each time something bites us.

For the archived Forge 1.20.1 / VS 2.4.11 notes, see [Compatibility (VS legacy)](Compatibility-VS-Legacy).

## Sable 2.0.6+mc1.21.1 (current, DT v0.2111.0+)

DT pins Sable to **exactly 2.0.6** (`sable_mod_version`, `[2.0.6]` in `neoforge.mods.toml`); [PR #2980](https://github.com/bh679/dungeon-train-mc/pull/2980). Moving from 2.0.5 was needed because the Modrinth app updates Sable on its own, and DT's exact pin then refused to load.

- **Jar diff 2.0.5 → 2.0.6:** one class changed. `TheFasterEntityCollisionContext.canStandOnFluid` had a single wrong-argument instruction fixed. The nested `sable_rapier` jar differs only in its manifest and `fabric.mod.json`, and the Sodium floor (`0.8.12-alpha.2`) is unchanged. Every DT Sable mixin target is byte-identical, so the "Bytecode-verified against" stamps simply moved to 2.0.6.
- **Sable: Ragdolls 0.8.1 + Ragdoll Patch 1.9.2:** the Modrinth app installs these alongside 2.0.6, so the modpack pins moved with it. Patch 1.9.2 requires Ragdolls ≥ 0.8.1.
  - 0.8.1 removed only the `UUID` overload of `RagdollAPI.isRagdollSubLevel`. DT calls the `SubLevel` overload, which is still there.
  - The death body behaves the same as on 0.7.5: spawned, thrown, all 6 parts.
  - 0.8.x turns every mob a player kills into a ragdoll corpse. Mobs must never leave corpses, so the pins were held at 0.7.5 ([PR #3003](https://github.com/bh679/dungeon-train-mc/pull/3003)) until [PR #3011](https://github.com/bh679/dungeon-train-mc/pull/3011) added `compat/RagdollMobCorpseBlocker`. It cancels Ragdolls' own `MobRagdollStartEvent`, which every mob launch posts first: the kill path, the on-hit path and the admin `spawnMobless` command. Mobs then die as in vanilla, with drops and no body. Player ragdolls and DT's death body never post that event, so they are untouched. Re-check the event before moving the Ragdolls pin.
  - CurseForge still only carries Ragdolls 0.7.2, and the floor stays there.
- **Siblings:** Sable Mob Paths and Sable Fence & Trapdoor Fix declare `[2.0.5,)`, and their mixin-target scripts pass against 2.0.6, so neither needed a release.
- **Not Sable:** the crash players saw after *downgrading* to 2.0.5 was Vista 5.6.6+ removing `getFFmpegFuture()`, fixed separately in #2983.

## Sable 2.0.2+mc1.21.1

All entries below apply to `dev.ryanhcode:sable:2.0.2+mc1.21.1` running on NeoForge 1.21.1 (21.1.228). (Upgraded from `1.2.1` in DT v0.319.0; the public API DT consumes is unchanged, so the earlier notes still apply.)

### Upgrade 1.2.1 → 2.0.2 — verification & benchmark (DT v0.319.0)

Sable shipped a major upstream release (1.2.1 → 2.0.0 → 2.0.2). DT bumped `sable_version` to `2.0.2+mc1.21.1`. Upstream notes: <https://github.com/ryanhcode/sable/releases>. Changes relevant to DT: reworked sub-level load/unload, fixed POIs not updating on assembly, fixed item-dup on assembly, a client render-pose caching fix, graceful Rapier-panic handling, and a new force-load ticket API (`ServerSubLevelContainer.addForceLoadTicket`).

**API compatibility — verified by bytecode diff of all 15 Sable classes DT imports:** every difference is *additive* (new methods/config only); no method DT calls was removed, renamed, or had its signature changed. The bundled `sable-companion` math jar is **byte-identical** (`1.6.0` in both versions). The NeoForge floor `[21.1.228,)` is exactly DT's version, and `create`/`flywheel` are optional deps, so the "DT + Sable" modpack is unaffected. → DT compiles and runs against 2.0.2 with **zero source changes**.

**Functional tests (DT v0.319.0):**

- Build clean; unit tests pass.
- Runtime: DT + Sable 2.0.2 + Sable Companion 1.6.0 load, all Sable mixin configs apply, and the train assembles and runs (dedicated server **and** client).
- **Save & Quit** — the old [Sable #679](https://github.com/ryanhcode/sable/issues/679) hang (`ChunkMap.hasWork()` never clears while leaked `PlotChunkHolder`s sit in `updatingChunkMap`) **no longer fires**: a clean world exit took ~0.4 s with **0 leaked PlotChunkHolders swept**. Sable 2.0.0's sub-level-unload rework fixes the leak upstream, so [`ShipShutdownEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/ShipShutdownEvents.java)' PlotChunkHolder sweep is now a no-op for that path (its separate vanilla-ticket drain still runs).

**Performance A/B — server tick time, 2.0.2 vs 1.2.1:** headless dedicated server, fixed seed `1234567890`, DT preset, one riding player keeping a ~10–12-carriage train loaded, simulation-distance 10. 4 runs/version × 8 `tick query` samples after a 30 s warmup = **32 samples each**; machine otherwise idle.

| Metric | **2.0.2** (new) | **1.2.1** (old) | Δ |
|---|---|---|---|
| Mean avg MSPT | 18.6 ms | 18.2 ms | +1.7% (≈ equal) |
| Mean P95 | 25.8 ms | 29.9 ms | −13.7% |
| Peak P99 | 115.8 ms | 264.2 ms | **−56%** |
| MSPT / carriage | 1.69 | 1.78 | −5.3% |

**Read:** average tick time is statistically unchanged (within run-to-run noise, sd ≈ 4 ms), and 2.0.2 roughly **halves the worst-case lag spikes** (peak P99 116 ms vs 264 ms) — consistent with the sub-level / render-pose reworks. 2.0.2 even carried slightly more carriages per run, so the comparison mildly understates it. Server-side physics only; client FPS not measured.

### Why Sable?

VS 2 upstream has not shipped a NeoForge 1.21.1 build (as of 2026-04). Sable is actively maintained, ships 1.21.1 builds, and exposes a similar primitive — a "sub-level": a kinematically-driven volume of blocks, separate from the main world chunk grid, that the player can walk around inside while it moves. The migration is one-file behind a `Shipyard` abstraction (`games.brennan.dungeontrain.ship`) so swapping physics backends remains a one-file change for everything else in the codebase.

Cosmetic: Sable's coordinate system has a per-`ServerLevel` "shipyard" region (millions of blocks from origin) where each sub-level's blocks actually live. The `TrainTransformProvider` driver translates between shipyard space and world space.

### `SubLevelContainer.getAllSubLevels()` is asynchronous after assembly

**Symptom:** A `Trains.byTrainId(level)` call right after `TrainAssembler.spawnGroup(...)` returns an empty map (or a map missing the just-spawned group) for one to several server ticks afterward.

**Cause:** Sable registers new sub-levels on the next tick after assembly, not synchronously. `SubLevelContainer.getAllSubLevels()` returns a snapshot that excludes the freshly-created sub-level until Sable's manager pumps.

**Fix patterns:**

- For the **bootstrap → first-login race**: a deferred-retry queue keyed by player UUID, drained on each `LevelTickEvent.Post`. See [`PlayerJoinEvents.onLevelTick`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) for the canonical implementation. Capped at `MAX_RETRY_TICKS = 100` so a stuck race never hangs the player forever.
- For the **per-tick appender**: an authoritative `Trains.SPAWNED_GROUPS` registry — populated synchronously by `TrainAssembler.spawnGroup` — is the source of truth for "what anchors does this train own?", regardless of whether Sable's `findAll()` has pumped yet. The throttle in [`TrainCarriageAppender`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainCarriageAppender.java) caps spawns at 1 group per tick to avoid bursting past the lazy load.

### Vanilla `setSpawnPoint` / `adjustSpawnLocation` clashes with our cached placement

**Symptom:** First-time players spawn 5–10 blocks off the placement that `TrainBootstrapEvents` carefully cached at server start, leaving a visible jump as our login retry teleports them back.

**Cause:** `ServerPlayer.adjustSpawnLocation(level, sharedSpawnPos)` (the 1.21.1 successor to 1.20.1's `fudgeSpawnLocation`) searches a `spawnRadius=10`-block square around `sharedSpawnPos` via `PlayerRespawnLogic.getOverworldRespawnPos`, which uses the `MOTION_BLOCKING` heightmap and stops on leaves. Our `findGroundY` descends *through* leaves to find the trunk top, so the two heuristics disagree.

**Fix:** [`PlayerFudgeSpawnMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PlayerFudgeSpawnMixin.java) injects at HEAD of `adjustSpawnLocation` and short-circuits to the cached placement when one is set, so the `ClientboundLoginPacket` carries our coords directly. See [Feature-Login-Spawn](Feature-Login-Spawn) for the full pipeline.

### `Shipyards.of(level)` must be cached per `ServerLevel`

**Symptom:** Kinematic driver appears attached at assembly time but `getKinematicDriver()` returns `null` a moment later — train doesn't move.

**Cause:** Each `Shipyards.of(level)` call returns a fresh `SableShipyard` wrapping the level's container, and that wrapper holds a `WeakHashMap<ServerSubLevel, SableManagedShip>` cache of `ManagedShip` wrappers. Stateful wrapper data — most importantly the kinematic driver attachment — would be silently lost between calls because each fresh `SableShipyard` starts with an empty wrapper map.

**Fix:** A static per-`ServerLevel` cache in [`Shipyards`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/Shipyards.java) backed by a `WeakHashMap`. Always go through `Shipyards.of(level)` — never construct `SableShipyard` directly.

> **Correction (v0.813.0):** that `WeakHashMap` did *not* stop unloaded levels leaking, because `SableShipyard` holds its `ServerLevel` strongly — a value that references its own key makes a weak map permanent. It is now cleared on `ServerStoppedEvent`. See "A handle to a culled carriage kept all of its chunks" below.

### Per-carriage architecture: each carriage = one sub-level

Pre-v0.83.0, a whole train was a single VS ship with a rolling-window manager that painted carriages in/out of the ship's voxel grid. PR #119 replaced that with a per-carriage architecture: every carriage is its own Sable sub-level, identified by `(trainId, anchorPIdx)`. Implications:

- **No 128-chunk shipyard wall.** Each sub-level has its own shipyard allocation; there's no upper bound on a train's length. The successor-train chain (Feature-Train-Chain) was retired as a result.
- **Per-tick work is bounded by the active group count, not the all-time carriage count.** Old long-session lag from accumulated pIdx drift is gone.
- **Player ↔ sub-level handoff happens at carriage seams.** Sable tracks which sub-level the player is "in" via `getContaining(level, pos)`. The seam between adjacent carriages is mostly invisible to the player but is the validation boundary `DebugCommand.runPair` (the `/dt debug pair` probe) was added to exercise.

### One Rapier scene per level → adaptive `substepsPerTick` on long trains

Sable runs **one Rapier physics scene per `ServerLevel`**, and `SubLevelPhysicsSystem.tickPipelinePhysics` steps **every resident carriage sub-level together** each substep — cost scales with the resident body count, not with how much content is near the player. On a long train (dedicated servers, multiplayer, or the transient resume/save whole-train holds) that means dozens of bodies get physics-ticked though the player rides only a few. Measured: `MSPT ≈ 26.4 ms + 0.65 ms × resident-sub-levels`.

The obvious fix — `pipeline.remove()` the distant carriages — **crashes** (bytecode-verified against 2.0.2): `SubLevelPhysicsSystem.updateAllPoses()` reads the native pose of every non-removed resident sub-level each tick, so a body-removed-but-still-loaded carriage segfaults on a freed handle. So [`PhysicsSubstepTuner`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/PhysicsSubstepTuner.java) instead adaptively lowers the level's `PhysicsConfigData.substepsPerTick` from 2 → 1 once the resident count crosses a threshold (hysteresis **12/8** since v0.922.0; 24/18 before), restoring the baseline when it drops. `tickPipelinePhysics` reads that field live as its loop bound over the whole per-substep block (four `getAllSubLevels()` pre-physics loops + the native `Rapier3D.step`), so 2 → 1 halves all of it. Pure public-API (`SubLevelPhysicsSystem.get(level).getConfig()`), no fork, no mixin — it never removes a body, unloads a sub-level, or touches residency, so the cull→reload hold fixes are unaffected.

**A/B (oscillating 2↔1 on one world, matched body counts, identical terrain):** −28% at 19 bodies (15.3 → 11.0 ms), −25% at 20–24 bodies; absolute saving grows with body count. Single-player caps ~22 resident bodies (integrated-server view distance), so with the original 24/18 band the tuner never engaged there. Introduced for [issue #642](https://github.com/bh679/dungeon-train-mc/issues/642); the durable body-count decoupling (a DT-side mixin gating Sable's per-tick native-body readers) is tracked as [#646](https://github.com/bh679/dungeon-train-mc/issues/646).

**v0.922.0 ([#1470](https://github.com/bh679/dungeon-train-mc/pull/1470)) — the band moved to 12/8 because single-player was the regime that hurt.** A survival rider reported digs and hits landing seconds late; the dev client showed MSPT 40–105 ms at 18–22 resident sub-levels with ~70 % of the Server thread inside native `Rapier3D.step` (jstack). Two things worth knowing before touching this again:

- **Soft-freeze ([#646](https://github.com/bh679/dungeon-train-mc/issues/646) as shipped) does not reduce the native step.** It leaves every body in the Rapier scene by design (removal crashed) and only skips Sable's per-body Java loops, so freezing more carriages is not a lever for `Rapier3D.step` cost. Substeps are.
- **One substep is free for DT's scene.** Every carriage is kinematic and teleported once per server tick; there are no constraints, ropes, boxes or dynamic bodies, and entities meet the deck through Sable's own OBB collision, which reads the pose rather than solver output. Seam gaps stayed at 0.40 blocks through a 23-minute ride at one substep.

Why it read as *seconds* rather than a slow tick: in survival `ServerPlayerGameMode` counts break time in **server** ticks (`delayedDestroy`), so a 2–3× slow tick turns a 1.5 s dig into a 1.5–3 s late break; combat has no such amplifier and simply runs at tick rate. Creative hides the symptom. The `[mspt]` line now carries `physMs=` (mean native step per tick, from `RapierPipelineTimingMixin`), `substeps=` and `blockChanges=` — read those before reaching for jstack, and `/dungeontrain debug substep-tuner off|on` gives a matched A/B in one ride (see [Development](Development#worldgen-perf-debugging-gentiming--band-early-outs)). Result of the fix on the reporting world: 14–20 ms steady, `physMs` 4–5, zero `Can't keep up` in 23 min (nine in six minutes before).

### Slow physics lowers the substeps on short trains too ([#3394](https://github.com/bh679/dungeon-train-mc/pull/3394))

`PhysicsSubstepTuner` used to look at carriage count only, so a train under 12 carriages kept two substeps however slow physics was. It now reads the measured native step (`physMs`) as well, over the same 40-tick windows.

- **Lower to one substep:** 12 or more carriages (at once), or `physMs` of 15 or more for two windows in a row.
- **Back to the baseline:** five windows in a row with 8 carriages or fewer and `physMs` of 4 or less. The wide gap stops it flipping, because one substep costs about three quarters of two, not half.
- **A landing ragdoll needs two substeps.** Ragdolls are dynamic bodies, unlike carriages, and at one substep a hard landing can end inside solid deck: 2 of 24 varied falls on a long train, 0 of 24 with this rule. So a new ragdoll gives any lowered level its baseline back for 10 seconds (200 ticks), at any train length, from the tick it appears ([#3399](https://github.com/bh679/dungeon-train-mc/pull/3399)). Only while it lands: a body lies there until its player respawns, up to 15 minutes, and one at rest is fine at one substep. Cost: about 4 ms more physics per tick on a long train for those 10 seconds. v0.2471 to v0.2475 protected short trains only, for as long as the body existed.
- **Measured** on a busy Mac, dedicated server, short moving train, medians of 10 rounds each way: physics 29.6 to 22.5 ms, whole tick 39.2 to 35.2 ms. Trust the direction more than the size.
- **Logs:** `[substep-tuner]` debug lines give the reason for each switch. `[mspt] substeps=` is now what that window ran with; before this change it was the next window's setting. `/dungeontrain debug substep-tuner status` shows `physMs` and the reason.
- **Return to two substeps, seen live:** with physics down at 2 to 4 ms and no player connected, it went back by itself and held for the next minute.
- **Mobs, items and players do not depend on the substeps.** A cow, dropped items and a walking, jumping player landed at the same height with no drift at one and two substeps (3 runs each on a short train). Repeats of the same hard ragdoll landing went into the deck 12 of 12 times at one substep and 0 of 12 at two.
- **Not tested live:** two players, a body still in the air after 10 seconds, and bodies thrown by explosions or arrows.

### World blocks touching the train are left out of Sable's physics ([#3374](https://github.com/bh679/dungeon-train-mc/pull/3374))

Worldgen clears the corridor exactly as wide as the train, so leaves, logs and stone stand flush against the carriages.
Rapier rebuilt a contact for every touching pair of blocks on every step, then threw the result away, because a carriage
has zero inverse mass (`ImmovableMassData`). In a dark oak forest that made `[mspt] physMs=` climb at a constant
carriage count.

- **Fix:** `ship/sable/TracksideColliderFilter` uploads those cells as empty, through
  `RapierPipelineTracksideFilterMixin` on `Rapier3D.addChunk` and `Rapier3D.changeBlock`. The box is the train's
  cross-section plus one block each side and one above, along the whole overworld track. Rails and bed stay in.
- **Measured:** same parked train in the forest, 6.7 ms off and 2.4 ms on (median of 4 rounds).
- **Still sees the blocks:** vanilla collision, the footprint sweep that breaks terrain, and player-built blocks
  breaking off the train. None of them read the native scene.
- **Cost:** other Sable bodies fall through the strip. A ragdoll on the edge of a hillside beside the track dropped about
  8 blocks in testing.
- **Toggle:** `/dungeontrain debug trackside on|off|status` re-uploads the sections beside the track, for an A/B on one
  parked train. Compare rounds close together: `physMs` also rises a lot when the machine is busy.
- Re-verify the mixin targets on any Sable bump.

### The physics step waits for CPU: slow steps on busy machines ([#3690](https://github.com/bh679/dungeon-train-mc/pull/3690))

Sable's native library runs every `Rapier3D.step` on a rayon worker pool, one thread per logical core, and the server
thread sleeps until the workers finish. When the cores are busy the step takes longer with no extra work in it.
Sable also steps every dimension each tick, sub-levels or not: 7 native steps a tick (overworld at 1 substep, the
Nether, the End and Deeper Dark at 2 each, since the substep tuner only touches the train's level).

- **Seen in player logs (16-24 Dec 2026, trains of 5-20 carriages):** train step 3.5 ms when the empty dimensions' steps
  take under 0.6 ms, 13 ms at 2-4 ms, 30 ms at 8-16 ms. 94% of steps over 20 ms come with slow empty-dimension steps.
- **Hardware:** physics p90 of 28 ms on 8 or fewer logical cores, 11 ms on 10-12, 6 ms on 16 or more.
- **`physMs` is every dimension together.** The train's own step is `physMs` minus `otherDimsPhysMs`, or `phys` on the
  `[mspt.phases]` line.
- **Fields:** `physCpuMs` (CPU the server thread used inside the steps; far below `physMs` means waiting), `physSteps`,
  `physMaxMs`, `otherDimsPhysMs`, `procCores`, `sysLoad`, `cores` on `[mspt]`; `dims=name:tickMs/physMs` on
  `[mspt.phases]`. In older logs `otherDimsMs` is the gauge: under 1 ms healthy, 2 ms or more short of CPU.
- **Not fixed.** The fields only record it. Not tested on Windows; a one-thread pool (`RAYON_NUM_THREADS=1`) was no better.
- Do not A/B physics on a machine other sessions are loading: check its load first.

### A player far from the train gets it restarted beside them ([#3489](https://github.com/bh679/dungeon-train-mc/pull/3489))

With no rider within 128 blocks, Sable culls the whole train; it keeps moving +X while held. The remote catch-up only reaches a player within 64 groups (~2,400 blocks, groups are ~37 blocks) of a registered group, so a player further away never saw it again (OscarCarogna, report 9Q1CFPZ7).

Now a player on the track line past that cap for 5 s gets one new group of the **same** `trainId` at their own carriage index (`RemoteSeed`, `TrainCarriageAppender#seedFarPlayers`), and the usual lanes rebuild around them. It is placed from the line fix's world **origin**: the sub-level's world AABB face sits about 0.5 block off it, which opened the seam where the two runs later meet to 0.9 instead of 0.4. The registry can now hold two runs, so the forward lane grows the run the player is in (`forwardRunTop`) instead of the registry maximum. The far run stays in Sable holding with its contents. Not yet handled: two players on two separate runs (each run then grows only one way).

### A bed on a carriage pulls a respawned player back to the train ([#3493](https://github.com/bh679/dungeon-train-mc/pull/3493))

A bed slept in on a moving carriage gives the player a Sable ship respawn point (a tracking point on the
sub-level). On `PlayerList.respawn`, Sable queues a "freeze to sub-level" and sends the client a
`ClientboundFreezePlayerPacket`. On the next tick, both server (`ServerPlayer.tick` → `sable$kick`) and
client (`LocalPlayerMixin`) teleport the player onto that bed, which overrides any `teleportTo` made
right after the respawn. When the tribute room respawn was overridden this way, the client stood on
the train while the server had the player in the room, ~100k blocks apart. The next move packet then
made the server collide across that whole distance (`handleMovePlayer → collide → getChunk`), freezing
it for up to a minute.

`portal/tribute/TributeRespawnPoint` clears the respawn point for the respawn itself (Sable drops its
tracking point and queues no freeze), then sets it back silently on the new player, so the bed still
works afterwards. Anything else that respawns a player and moves them elsewhere must do the same.

### Moving a whole train back in one tick ([#3613](https://github.com/bh679/dungeon-train-mc/pull/3613))

`TrainMotionFreeze.rewind` moves every carriage of a train back along the line at once: a per-train
"rewound ticks" count that `TrainTransformProvider` subtracts after the elapsed-time clamp, so carriages
appended long ago and just now move by exactly the same amount. A one-tick jump of hundreds of blocks
meets three Sable behaviours:

- **Landing in unloaded chunks.** Sable parks a sub-level whose pose lands in an unloaded chunk, then
  both Sable and DT bring it back ("Failed to load sub-level ... Plot already exists"). Load the landing
  chunks synchronously, with a short ticket, before the jump.
- **Riders are not reliably carried.** Loose items and mobs stay where they stood (in front of the train,
  where kill-ahead removes them), and the player may stay behind or be flung: Sable's inherited velocity
  reads the jump as speed (469+ blocks in testing). Move loose riders in the same tick as the rewind;
  a few ticks later put the player on their spot with `SableEntityCarry.shed` on the server and on the
  client, and zero the client's inherited velocity for 2 s after.
- **The jitter tripwire.** The jump is deliberate, so the carriage re-baselines instead of tripping.

### Low blocks on a carriage drop players into a crawl ([#3724](https://github.com/bh679/dungeon-train-mc/pull/3724))

Kept as a feature, with a per-player off switch (Train Crawl, see [Features](Features)). Where it comes from:

- **Sable's pose check is tighter than its collision.** `player_standup/PlayerMixin` adds
  `CanFallAtleastHelper` to vanilla's "does this pose fit" test: 0.05 of side margin, judged against the
  sub-level's last pose (0.1 block behind at 2 blocks/s). Collision leaves up to 1/16 of sideways overlap,
  so brushing the side of an overhead block mid-jump counts as being inside it.
- **Singleplayer: the server judges the pose after its own move.** Sable skips sub-level collision for
  `ServerPlayer`, so a jump is judged 0.4 to 0.6 inside a 2-high ceiling and the crawl is synced to everyone.
- **Dedicated server: the server-side pose never changes on a train.** The player sits 0.078 into the
  floor there, every pose fails, and the pose stays standing; the crawl is drawn by the player's own game.

For a player with the option off, `ship/sable/SubLevelPoseFit` answers the fit test instead (head of
`Player#canPlayerFitWithinBlocksAndEntitiesWhen`): judged where the client last confirmed the player,
exact in height, 0.1 of side margin, and refused only if the block overlaps at both the last and the
current pose. It copies about 40 lines of Sable's block walk, so re-measure on a Sable bump. Left over:
about one crawl tick in 12 s of jumping at a ceiling edge.

**FIXED** ([#3754](https://github.com/bh679/dungeon-train-mc/pull/3754)): left to Sable, sprinting at a one-block hole mostly stops the player flush against the block above it. FIXED refuses the upright poses for a moment when a sprint starts beside such a hole, so the player drops into a crawl; every other case is still Sable's. A player pressed against a block never reads as sprinting (the game cancels the sprint on the tick it collides), so holding sprint and forward counts as one.

### Carriages share `trainId` UUIDs, not `shipId`

Don't key per-train state on `ManagedShip.id()` — that's the per-sub-level id. The grouping key is `TrainTransformProvider.getTrainId()` (a `UUID` shared across all sub-levels of the same train). [`Trains.byTrainId(level)`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/Trains.java) is the canonical aggregation helper.

### `KinematicDriver` is the contract; `TrainTransformProvider` is the implementation

`ManagedShip.getKinematicDriver()` returns a `KinematicDriver` interface. Our `TrainTransformProvider` implements it and adds train-specific state (trainId, pIdx, dims, canonicalPos). When you find a sub-level via `Shipyards.of(level).findAll()`, the canonical pattern is:

```java
for (ManagedShip ship : Shipyards.of(level).findAll()) {
    if (ship.getKinematicDriver() instanceof TrainTransformProvider provider) {
        // ... your per-carriage work, using provider.getTrainId() etc ...
    }
}
```

Anything that's *not* a `TrainTransformProvider` is some other Sable user (or a probe carriage from `/dt debug pair`); skip it.

### `getCanonicalPos()` returns world-space, `currentWorldPosition()` may not

**Symptom:** Spawn placement code lands the player at coordinates `~20,481,000` (the shipyard offset).

**Cause:** Sable's `currentWorldPosition()` can return shipyard-translation coordinates in some code paths rather than the world-space pivot. Our `TrainTransformProvider.getCanonicalPos()` gives the kinematic driver's authoritative world-space center; use it instead.

**Fix:** [`PlayerJoinEvents.resolveTrainCenter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerJoinEvents.java) calls `getCanonicalPos()` first and only falls back to the spawn anchor if the driver hasn't ticked yet.

### Only Sable's plot grid is carriage space: the track ran out at ±10M (#3178)

**Symptom:** The track and tunnels stopped at X = -10,000,000 and +10,000,000. The world kept going without them.

**Cause:** `TrackGenerator.isShipyardChunk` still held the Valkyrien Skies 2 rule that every chunk past ±10M on X or Z belongs to ships, so track, tunnels, corridor cleanup and the growth guards all skipped those chunks. Sable keeps its sub-levels in one plot grid: `ServerSubLevelContainer(level, 7, 7, 10000, 10000)`, which is blocks 20,480,000 to 20,742,143 on both X and Z, positive only.

**Fix:** `isShipyardChunk` now tests exactly that grid (`SABLE_LOG_PLOT_SIZE`, `SABLE_LOG_SIDE_LENGTH`, `SABLE_ORIGIN`). `ShipyardChunkTest` pins the constants to Sable's `SubLevelContainer`, so a Sable bump that moves the grid fails the build. Chunks that were already generated past ±10M keep their missing track; new chunks get it.

### Carriage-contents entities live at shipyard-absolute coords — kill-ahead must spare them

**Symptom:** After a Dungeon Train ran for ~30 seconds, animals, villagers, and armor stands stopped showing up in newly visible carriages. Soak diagnostics ([PR #180](https://github.com/bh679/dungeon-train-mc/pull/180)) revealed every armor stand was discarded at `ageTicks=0` — same tick it spawned.

**Cause:** Two interacting things:

1. Sable transforms `Mob` (villagers, animals — entities with AI) into ship-local coords on `addFreshEntity`, so their `getX()` returns small ship-relative numbers. But non-`Mob` `LivingEntity` (e.g. `ArmorStand`) stays at *shipyard-absolute* world coords (e.g. `(20481038, 126, 20489226)`).
2. [`TrainTickEvents.killEntitiesAhead`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainTickEvents.java) sweeps the train's runway each tick. Its "spare interior" filter is `train_aabb.contains(e.getX(), …)` where `train_aabb` is computed in *visible-world* coords. Armor stands at shipyard coords fail that check and get killed. Mobs survive the first tick but eventually drift out of the contains window as the train moves and get killed too.

**Fix:** Every contents-spawned entity is now tagged `dungeontrain_contents_pidx_<N>` (see [`CarriageContentsPlacer.DT_CONTENTS_TAG_PREFIX`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageContentsPlacer.java)). The kill-ahead filter exempts anything carrying that tag prefix. The tag is persistent NBT, so it survives save/load and chunk reload.

**Defensive additions in the same PR:** entity spawn is now deferred until the carriage's placement-collision tracker confirms `placedSuccessfully` (60 clean ticks), and `Mob` instances get `PersistenceRequired=true` so vanilla despawn can't silently remove them either.

**Diagnostics:** opt-in via `/dungeontrain debug contents-entities on` — emits per-entity JOIN/LEAVE log lines with stack trace at LEAVE, plus per-entity spawn lines with UUID. See [`ContentsEntityDiagnostics`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/ContentsEntityDiagnostics.java).

### Walked-off mobs vanished: kill-ahead and the contents sweep reached the ground (v0.1397.0)

**Symptom:** mobs that *walked* off a moving carriage onto the ground or track bed beside it disappeared. Mobs that were knocked or shot off were fine. Sable was not involved: every walked-off mob had no tracking sub-level and normal world coordinates.

**Cause:** two DT removers, proven with a headless probe that logged each removal's stack trace ([PR #2174](https://github.com/bh679/dungeon-train-mc/pull/2174)):

1. `killEntitiesAhead` picked victims by **bounding-box overlap** with the whole-train box (+8 blocks ahead) but spared them by **centre point** inside it. A mob whose feet sat under the carriage floor overlapped the box with its centre outside, so it was discarded anywhere along the train's length, not only ahead. A knocked-off mob flies clear of the box, which is why it survived.
2. The contents despawn sweep (`ContentsEntitySnapshot#sweepableMobsAboard`) took tagged mobs inside the carriage box grown by a block each way. That reaches the ground beside and under the carriage, so a walked-off contents mob was frozen into a snapshot that is only restored if the player returns.

**Fix:** [`RunwayZone`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/RunwayZone.java) clears only entities whose centre is ahead of the leading face and within the train's lateral span (height by box overlap, so a mob on the track bed ahead still goes). The sweep also requires [`ContentsDespawnController.isAboard`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/ContentsDespawnController.java): Sable carrying the mob on that carriage, or its centre in the box with feet at deck level. Anything on the ground beside or under the train is now left alone; only the runway ahead is cleared.

### Contents-despawn snapshots are written off the server thread (v0.2188.0, [#3082](https://github.com/bh679/dungeon-train-mc/pull/3082))

**Symptom:** player lag reports caught the server thread frozen for 1 to 24 s inside `NbtIo.writeCompressed` while the despawn gate swept a carriage's mobs to disk (slow disks hurt most).

**Fix:** [`ContentsSnapshotWriter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/ContentsSnapshotWriter.java) writes them on one worker thread (`.tmp` + move, newest operation per file wins).
- **Source of truth until written:** the queued snapshot is what `ContentsSnapshotStore.load` returns until its file lands.
- **Reads are off the server thread too** (v0.2222.0, [#3119](https://github.com/bh679/dungeon-train-mc/pull/3119)):
  - **Restore:** loads a landed file on its own reader thread ([`ContentsSnapshotReader`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/ContentsSnapshotReader.java)). It returns `RESTORE_LOADING` until the read is done, and that wait doesn't count toward forcing a restore.
  - **Market and trader checks, and pet rescue:** answered from a memory index of each snapshot's mob ids and pets ([`ContentsSnapshotIndex`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/ContentsSnapshotIndex.java)), kept in step with the write queue.
  - **Only exception:** the bootstrap wipe still reads a previous session's files from disk.
- **A failed write is held in memory,** never dropped, and retried in the background (5 s, doubling to 60 s; [#3109](https://github.com/bh679/dungeon-train-mc/pull/3109)). While a write has failed, or more than 8 are queued, no new carriage is swept, so those mobs stay live; sweeping resumes on its own once the retry lands. A failed delete keeps the group reading as gone and is retried the same way.
- **Deletes and clears use the same queue,** so a restore or cull can never be overtaken by a late write.
- **Shutdown** (v0.2211.0, [#3109](https://github.com/bh679/dungeon-train-mc/pull/3109)): only pets survive a restart (the next start wipes the folder and hands pets back), so `ServerStopped` turns every queued snapshot with no pet into a delete, then waits for the rest with no fixed cap. It gives up only after 5 min in which no write finished, after 3 retries of a failing write; anything unwritten is logged as an ERROR with its pet count. (The 30 s cap in #3082 lost pets on a slow disk.)
- **Capture stays on the server thread:** `saveAsPassenger` costs about 1 ms per villager warm, and more on a cold JIT. A tick stops sweeping once sweeps have cost 25 ms.

**Testing:** in dev builds, `/dungeontrain debug contentsdespawn disk <normal|slow ms|fail>` fakes a slow or failing disk (slow also delays reads; reads are never failed).
- **Reuse a test world with care:** a reused test world keeps the mobs earlier runs summoned in its entity files. They load again near the same spot, and that looks like duplication. Use a fresh world when counting mobs.

### Riding Trader: the contents sweep is not a despawn (v0.2199.0, [#3080](https://github.com/bh679/dungeon-train-mc/pull/3080))

**Symptom:** walking away from a Riding Trader's carriage ended every open visit with them, and the offers the seller was deciding went back, even though the trader came back with the same id when the player returned.

**Cause:** the contents sweep removes mobs with `RemovalReason.DISCARDED` and restores them from the snapshot later. `BrokerEvents.onLeaveLevel` treated every discard as the trader leaving for good.

**Fix:**
- **A swept trader keeps its visits.** A discard whose carriage snapshot holds the trader (or whose carrier is unknown) is recorded as SWEPT in the world's `dungeontrain_market_traders` data ([`MarketVisits`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/market/MarketVisits.java)); the trader joining the level again clears it.
- **When a swept trader counts as gone:** its snapshot no longer holds it, or the server restarted since (every start clears contents snapshots).
- **Off the train:** a trader standing off every carriage (`ContentsDespawnController.isAboard` against all Sable sub-levels) for 30 s leaves for good, which ends its visits.
- **Visits survive death:** the visit tag lives under `Player.PERSISTED_NBT_TAG`.

### New chunks skip fluid ticks that cannot change anything (v0.2212.0, [#3111](https://github.com/bh679/dungeon-train-mc/pull/3111))

When a freshly generated chunk starts ticking, vanilla's `LevelChunk.postProcessGeneration` ticks every fluid position that worldgen marked. That is 2,000 to 3,000 per ocean chunk, and DT's `FlowingFluid*Mixin` vetoes make each tick cost 5 to 18 µs. Under a train it froze the server for up to 21 s.

`LevelChunkPostProcessFluidMixin` (`@WrapOperation` on `FluidState.tick`) skips any vanilla water or lava source whose four sides and the block below are each a same-type source or a solid block that is not a fluid container. `world/InertFluidSource` holds the no-op proof. The skip covers about 99.5% of the marks.

- **Sable:** its `fluids_on_sub_levels` hook only vetoes, and only when the block below is air, so it never sees a skipped position.
- **Other mods:** modded fluids always tick. A mod that *adds* spreads through a `FlowingFluid` hook, rather than only vetoing them, would miss its spread at those positions; none is known.
- **Dev A/B:** `/dungeontrain debug postprocess-fluid on|off|status`.

### Mobs shot up through ceilings when pushed hard into a wall ([#3767](https://github.com/bh679/dungeon-train-mc/pull/3767))

A mob knocked into a carriage wall, or running into one at high Speed, could rise 2 or more blocks in one tick and come out through the roof or wall.

- **Cause:** Sable's `SubLevelEntityCollision.collide` runs up to 10 sub-steps with 4 passes each, and every pass may step the mob up by `maxUpStep()` (0.6). Nothing added those lifts together.
- **Fix:** `SubLevelEntityCollisionStepCapMixin` with `StepUpBudget` limits the total lift in one `collide` call to `maxUpStep()`. Mobs only; players are unchanged.
- **Why not turn step-up off:** mobs then cannot climb slabs or stairs on the train at all.
- **Measured on a moving train, fix off and on:** launched over 1 block 115 of 1081 and 1 of 1076 (a normal hop onto a ledge); out of a sealed room 17 of 388 and 1 of 403. That last one was a Speed VIII zombie pushed sideways through a fence line.
- **On a Sable bump:** re-check that `tryStepUp` and `collide` still exist with the same shape.

### Mobs in a moving carriage slid to the back: Sable's pose read-back is single precision (v0.1398.0)

**Symptom:** mobs and armor stands standing inside a moving carriage slowly drifted toward the back of the train. The drift grew with distance from X=0: about 1e-4 blocks a tick near spawn, and 0.11 to 0.17 blocks a second at X≈494,000 (speed 2). Players were never affected, because their carry is worked out client-side from the exact poses the server sends.

**Cause:** every tick, three things happen in this order:

1. At the head of the tick, Sable steps physics. `SubLevelPhysicsSystem.updatePose` copies Rapier's body pose into the carriage's `logicalPose()`. Rapier stores that pose in **f32**.
2. The tick's entities run. Sable carries each mob standing in the carriage by that float pose.
3. On `LevelTickEvent.Post`, DT's per-tick teleport (`SableManagedShip.applyTickOutput`) writes the **exact double** pose. `RapierPhysicsPipeline.teleport` sets `logicalPose()` directly.

So the carriage's blocks jumped forward past its mobs by the float rounding error every tick, and the mobs never got it back. A headless probe on Sable's `collide` showed the float value (`308.424407959`) where the pose after the teleport read `308.424506` ([PR #2175](https://github.com/bh679/dungeon-train-mc/pull/2175)).

**Fix:** carriages are kinematic, so DT already knows the exact pose. `applyTickOutput` records the teleport position and velocity in a per-sub-level [`KinematicPoseTarget`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/KinematicPoseTarget.java). Then [`SubLevelPhysicsSystemKinematicPoseMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/SubLevelPhysicsSystemKinematicPoseMixin.java), at the same `updatePose` RETURN site as the rotation lock, overwrites each substep's read-back with `position + velocity × elapsed time`. A record from any tick but the previous one is ignored, so a frozen or handle-less carriage keeps Sable's own value. After the fix, an idle armor stand held its exact carriage spot on every tick except its spawn tick and a speed change.

**Known leftover:** when `/dungeontrain speed` changes, every mob still jumps by one tick's travel. That comes from how the driver handles a speed change, not from this.

**Re-audit on any Sable bump:** the mixin depends on `updatePose`, `getPartialPhysicsTick` and `teleport` still writing `logicalPose()`.

### Saddled mounts were stuck on the train ([#3780](https://github.com/bh679/dungeon-train-mc/pull/3780), own mod in [#3787](https://github.com/bh679/dungeon-train-mc/pull/3787))

Sable's client keeps a stored on-board spot for every living entity and puts it back there each tick. Only server position packets move that spot, and vanilla ignores those for a mount this client steers, so a saddled horse was pulled back every step.

- **Fix:** while you steer a mount, its stored spot follows it. It lives in [Sable Mount Fix](https://github.com/bh679/sable-mount-fix-mc), jarJar'd into every DT jar, client side only.
- **On a Sable bump:** run its `scripts/verify-sable-targets.sh`, then ride a horse on the train.
- **Still open:** on a badly lagging server a mount can be put back about 2.4 blocks and slide off the train. The server logs `moved wrongly` for it.

### Mobs crossing carriages: Sable Mob Paths on CurseForge, Sable Pathfinder on Modrinth (v0.1686.0, #2515)

Sable paths a mob around the one sub-level it or its target is on. It can't change frame: ground to deck, deck to ground, or one carriage group to the next. Sable Pathfinder solves this, but it's All Rights Reserved and not on CurseForge.

[Sable Mob Paths](https://github.com/bh679/sablemobpaths-mc) is our clean-room equivalent, jarJar'd into every DT jar, with no listing or modpack entry. It turns itself off when Sable Pathfinder is loaded, so:

| Install | Pathing |
|---|---|
| CurseForge | Sable Mob Paths |
| Modrinth | Sable Pathfinder |
| Manual, without Sable Pathfinder | Sable Mob Paths |

The boot log says which is running. **Never open Sable Pathfinder's source or decompile its jar**, even to debug: see the mod's `CLEANROOM.md`. Compare by running both, with and without `-PnoSablePathfinder`.

Ground mobs, spiders and hostile targeting match Sable Pathfinder in headless trials. Boarding is 0.45 s slower and alighting 1 s slower. Amphibious mobs are untested.

**Crowds crossing (Sable Mob Paths 0.3.0, #2538):** vanilla and Sable hand back the path in hand while the target matches, and on a deck it stays matched, so crowds walked stale paths into the join. A mob still asking now gets a fresh path at most once a second. Clearing `targetPos` forces the search, and the mob keeps walking until the answer is adopted. With 60 mobs: 182.5 trips against Pathfinder's 187.5 (140 before), average tick 30.3 against 30.1 ms, whole-server CPU per tick 64 against 84 ms.

**Room mobs froze the server (Sable Mob Paths 0.4.1, DT #2597):** a mob spawned in a carriage room stands at plot coordinates, so Sable nulls its tracking sub-level. Sable Mob Paths 0.3.0 set tracking to the search frame during its search, and Sable's own pathing hooks then converted the already plot-space position again, landing near 40.95M blocks. Vanilla `trimPath` read a block there, the chunk generated past the 30M edge, the aquifer threw, and the integrated server died while the client played on (train, mobs and chests stopped). 0.4.1 converts each position once (`CrossFrameSearch.toFrame`) and takes the carrier from the plot the mob stands in (`carrierOf`). DT's `ServerChunkCacheWorldEdgeMixin` is the safety net: a loading chunk request past the edge, outside Sable's plot grid, gets an empty chunk and one WARN with the caller's stack.

**Villagers (Sable Mob Paths 0.2.0, #2524):** jobs, work, sleep, breeding, golems and bell meetings tie Sable Pathfinder on a moving train. Raids go further: the centre follows the carriage and raiders spawn, where Pathfinder's raid stays behind with none. Same sub-level only, so a site on another carriage or across a boarding isn't taken; harvesting and hearing a bell ring are poor on both. With 30 villagers over 6 alternating rounds, the average tick is 25.3 ms against Pathfinder's 30.7 ms.

**Open on both mods:** a villager can lose its carrier for seconds and stand still while the deck slides away, then drop off the back edge. It looks like falling through the floor; trace plot-local coordinates before believing that. Cause not found.

### Strafing mobs and evoker fangs read the world, not the carriage (#2784)

Two vanilla probes look at "the block beside me" in world space. On a moving carriage that is the open air above the track, because the deck lives in the plot.

- **`MoveControl.isWalkable`** never answered walkable. The STRAFE branch then swapped the strafe for "walk forward", so skeletons charged the player and fired point-blank into the deck: 13 of 14 shots missed.
  - `MoveControlCarriageWalkableMixin` asks the carriage plot again. It only turns false into true.
  - It covers everything that calls `strafe()`: `RangedBowAttackGoal` and `BackUpIfTooClose`.
- **`Evoker$EvokerAttackSpellGoal.createSpellEntity`** searched the world column for a floor, so no fangs ever appeared on a deck.
  - `EvokerFangCarriageFloorMixin` searches the evoker's carriage plot first, then any sub-level under the column, since fang lines cross carriages.

All plot reads go through `ship/sable/CarriageMobAi`, guarded by `getChunkNow`.

When staging fights with commands, note that `/summon` with any NBT skips `finalizeSpawn`. Pillagers and skeletons then spawn without a crossbow or bow.

### Mob AI carriage lookups come from the per-tick carriage index (v0.2021.0, #2888)

Mob goals ask "which carriage is at this point?" and "which carriages are near me?" several times per mob per tick. Both used to walk every carriage (`Trains.allCarriages`: a shipyard walk, a list, a record and a new box per carriage), so the cost grew with mobs times carriages. Now they read [`train/NearbyCarriages`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/NearbyCarriages.java), built on the train-only index `ResidentCarriageBoxes.trainsForTick` (one walk per tick, also rebuilt when a train driver is attached). Candidates come from the grown boxes and are settled against each carriage's live box.

- `MobDigGoal` asks for the nearest two carriages, including the one it stands on (`nearestTwo`), once per tick. It only reads cells next to the mob, so two is always enough.
- PlayerMob's `DungeonTrainEnvironment.carriageAtPos` (behind `isOnTrain`, `sharesBlockFrame`, `toBlockFrame`, `fromBlockFrame`) asks DT through PlayerMob's `installCarriageLocator` seam (PlayerMob 0.132.0+, [playermob-mc #274](https://github.com/bh679/playermob-mc/pull/274)): [`compat/PlayerMobCarriageLocatorBridge`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/PlayerMobCarriageLocatorBridge.java) installs `NearbyCarriages.at` at boot ([#2898](https://github.com/bh679/dungeon-train-mc/pull/2898)). PlayerMob also remembers each mob's carriage for the rest of the tick while it has not moved, so a goal pass asks once per entity. Same tie-break as before (first carriage in shipyard order), resident carriages only. Until #2898 this went through a stopgap DT mixin on that method, now removed.
- Off the server thread both fall back to the old walk.

### Pets following a rider landed in the carriage floor, then fell off the side (v0.1555.0, PR #2359)

**Symptom:** a tamed wolf following its owner along a moving train died from "fell from a high place". Before that, the log showed `Moved wolf out of a carriage floor` once per catch-up teleport.

**Cause:** two steps.

1. Vanilla's follow-teleport (`TamableAnimal.tryToTeleportToOwner` → `canTeleportTo`) wants a WALKABLE main-level block within 3 blocks of the owner. A Sable deck is air in the main level, so the only ground it finds is the track bed **under** the carriage, and the pet lands in the floor.
2. [`WedgedMobEjector`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/WedgedMobEjector.java) moved wedged mobs sideways, just outside the carriage, at the same height. It never checked for ground, so on a bridge the mob dropped about 40 blocks.

**Fix:** [`TamableAnimalFollowTeleportMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/TamableAnimalFollowTeleportMixin.java) cancels the vanilla teleport when the owner has a Sable tracking sub-level, and `CarriagePets.followOntoDeck` places the pet at the owner's feet instead. Sable's collision carries it from there. The ejector now only uses a side spot when there is ground within 3 blocks below it (`WedgedUnderFloor.MAX_SAFE_DROP_BLOCKS`). A wedged pet with an online owner is sent to the owner, and pets are never discarded.

### Shared-carriage capture reads the sub-level plot; placement runs pre-assembly at world coords

**Context:** [Shared Carriages](Feature-Shared-Carriages) round-trips a carriage's blocks to the relay — capture the live blocks, place them back verbatim in another world.

**Gotcha:** A live carriage's voxels exist **only in its Sable sub-level's plot chunks**. A host-level read at the same world coordinates — `level.getBlockState(pos)`, or Sable's `EmbeddedPlotLevelAccessor` which just offsets and delegates to the host — returns **air**, and the failure is silent (everything reads as empty, so it presents as "the feature does nothing" rather than as an error).

**Capture** therefore reads directly from `ship.subLevel().getPlot().getLoadedChunks()` (the idiom already proven in [`CarriageDeck`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/CarriageDeck.java) and `VillagerJobSiteAssigner`), never from the host level — see [`CarriageBlockSnapshot.capture`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageBlockSnapshot.java).

**Placement** is the inverse and runs at **spawn time, before Sable assembly lifts the blocks into a sub-level** — so `CarriageBlockSnapshot.place` writes at plain **world coordinates**, exactly like the normal template stamp, and hands the placed positions to Sable's `assemble`. Placing after assembly would hit the same host-reads-air trap.

### Drifting Engine Block: plot reads, assembly removal and the fuel count

**Context:** the [Drifting Engine Block](Feature-Drifting-Engine-Block) lives in a carriage's Sable plot, and its fuel count travels to the relay with the carriage.

- **Placement** runs on the relay snapshot before the stamp (or in plot space after assembly for a fresh carriage), so the engine lands holding the right count. The relay's count wins over the blob's, because a blob only changes when someone edits.
- **Assembly calls `onRemove`** on the world-space copy when Sable lifts a freshly stamped carriage into its sub-level. Nothing is registered as drifting yet, so no fuel is touched, and the input is empty then, so nothing spills.
- **Unloaded plot chunks read as air.** Scanning a carriage whose plot chunks are not loaded finds no engine even though it is there; check `level.hasChunk` before concluding an engine is missing.

### A Nether portal built on a carriage has a plot-space position: never pair it

**Fixed in v0.1329.0** ([PR #2080](https://github.com/bh679/dungeon-train-mc/pull/2080)).

**Symptom:** a player built a Nether portal on a carriage, went through to the Nether band, came straight back, and fell forever at x≈20,483,097 / z≈20,585,480 (also earning the Caves of Chaos advancement, because that X reads as the band past the Far Lands). The client log filled with Sable's `Cannot add chunk at … in nonexistent sub-level plot`.

**Root cause:** a block on a carriage lives in its sub-level's **plot** coordinates, millions of blocks out. `NetherPortalBlock#getPortalDestination` hands `NetherPortalBandJump` that plot position, and `NetherPortalLinks` stored it as the Nether-side frame's partner. The outbound leg was fine (it routes on the player's world X), but the return followed the link and `getExitPortal` placed the player at the raw plot coordinate in the overworld.

**Fix:** `Shipyards.isInPlotGrid(level, pos)` wraps Sable's `SubLevelContainer.inBounds(BlockPos)`, a pure coordinate test of the whole plot grid that holds even when the carriage's sub-level is gone. A frame on a carriage is never paired (both legs band-jump, so the return lands beside the track); a stored link with either end in the plot grid is dropped on use (worlds that already hold one repair themselves); and an exit inside the plot grid is refused. The trip's log line carries `onCarriage=true`.

**General rule:** any position a block event, block entity, or `getBlockState` hands you for a carriage block is a plot coordinate. Never persist it as a destination, or teleport anyone to it, without converting it to world space.

### Returning to a frame on a carriage: name the carriage, never the plot position

**Added in** [PR #2508](https://github.com/bh679/dungeon-train-mc/pull/2508). The rule above still holds: nothing persists a plot position as a destination.

[`TrainFrameReturns`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/TrainFrameReturns.java) names the carriage by its sub-level id and the frame by its offset from the carriage's plot origin, in memory only. A return runs only when `Trains.findById` finds that exact sub-level live and `findAt` confirms it owns the frame's position with the portal block still there, because `PlotWorldPositions.worldPoint` silently answers raw plot coordinates when no ship owns the position. An anchor can respawn as a new sub-level with the player's edits gone, so the anchor alone is not an identity.

A held carriage is woken with `TrainCarriageAppender.wakeHeldGroup`, which reloads the nearest held group rather than a chosen one, so the return re-checks the id each tick. The frame's world position is read only after that, and reloaded groups are settled to their canonical pose at adoption (#2378).

### Vanilla's `PortalForcer` treats a Nether core's roof as open ground

Vanilla scans for exit-portal space from the level's top down, so over a band's core it can build on top of the bedrock roof, and it reuses any portal POI in range, including a block copied into a twin room below the world floor. [`PortalForcerRoofCapMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PortalForcerRoofCapMixin.java) caps the scan at the core's top row during a band trip, through `getLogicalHeight`, and rejects a found portal above the cap or inside `PortalTwinSpace`. `NetherPortalBandJump` drops a pair with a frame in either place.


### Vaults on a carriage never woke: player detection measured from the plot (v0.1549.x, #2353)

**Symptom:** trial keys did nothing on vaults in train carriages; the vault also never lit up or showed its spinning item.

**Root cause:** a vanilla vault only takes a key while it is `ACTIVE`, and `VaultSharedData#updateConnectedPlayersWithinRange` turns it active when its `PlayerDetector` finds a player within ~4 blocks of the vault's block position. On a carriage that position is a plot coordinate millions of blocks from every player, so the vault stayed `INACTIVE` and `VaultBlock#useItemOn` passed on every key. Sable does not remap `PlayerDetector`.

**Fix:** `mixin/VaultSharedDataMixin` swaps the `detect` call's position for `ship/PlotWorldPositions#worldBlock` (the carriage's current world position of the block; unchanged off the train). The same helper backs `compat/CreakingHeartPositions`, which hit the same gap with VanillaBackport's creaking heart. Reward ejection at the plot position works as-is: the loot reaches the rider.

**General rule:** any block or block entity that measures distance to players from its own `BlockPos` (confirmed: vaults, creaking hearts; likely but unchecked: trial spawners) is blind on a carriage until it measures from `PlotWorldPositions` instead.

### VanillaBackport spears on a moving train: plot-space ray hits and mixed speed frames (v0.2350.0, [#3264](https://github.com/bh679/dungeon-train-mc/pull/3264))

**Symptom:** spear jabs often missed mobs on the train; spear charges toward the front of a moving train never did damage, and toward the back got a bonus.

**Root cause (jab):** a spear finds its targets server-side with its own ray (`ProjectileUtils#getHitEntitiesAlong`): a block clip to full reach, then a search for mobs up to the clip's hit location. On a carriage, `level.clip` returns a carriage block's hit in plot coordinates (x ≈ 2.048e7), so with any carriage block behind the mob within reach (floor, wall) the ray was cut toward the plot and found nothing.

**Root cause (charge):** `KineticWeapon#damageEntities` compares `KineticWeapon.getMotion` for attacker and target. A server player's reading is their client movement with Sable's carry left out (standing on a moving carriage reads 0); a riding mob's is its world position step, carry included. On a 2 blocks/s train a sprint-charge forward closed at about 3.6 blocks/s, under every spear's 4.6 damage threshold.

**Fix:** `mixin/vanillabackport/SpearRayPlotHitMixin` reads the ray's cut point through `Sable.HELPER.projectOutOfSubLevel` (the returned block hit is untouched). `mixin/vanillabackport/SpearChargeTrainFrameMixin` passes both readings through `compat/SpearChargeFrame`, which puts each in world space, then in the attacker's carriage frame (trains are rotation-locked, so the carriage's position step is its velocity). Off a train both are no-ops. The spear's 2-block minimum reach still applies on and off the train.

**General rule:** never cut a ray at a `level.clip` hit location on the train, and never compare a player's known movement with a mob's on a carriage without putting them in one frame. See also the Warlock Sacrificial Lightning fix (#2922).

### Water on a carriage in the Nether placed instead of sizzling ([#3590](https://github.com/bh679/dungeon-train-mc/pull/3590))

`BucketItemMixin` makes water evaporate in the Nether core by testing the clicked block's X. A carriage block's X is its plot X (around 20.48M), never in the band, so water placed normally on the train. It now takes a carriage block's world position from `Sable.HELPER.getContaining(level, pos).logicalPose().transformPosition(...)` at the moment of the pour (both sides; the client tests the same `netherRamp >= 0.5` edge). A train crossing the edge sizzles on the blocks already inside the Nether and places water on the rest. Any location check (band, biome, distance) on a carriage block needs this world position, not the plot one.

### Wet sponges on a carriage in the Nether never dried ([#3660](https://github.com/bh679/dungeon-train-mc/pull/3660))

Same cause as the water bucket above: the check read the block's plot X. `WetSpongeBlockMixin` now dries a wet sponge as soon as it appears in the Nether core (placed, pushed or just soaked), judged at its world position by `NetherSpongeDrying`. Wet sponges also take random ticks, so ones that ride in on the train dry over a few minutes. They stay wet in the Deeper Dark and in dimensional carriage rooms.

### Arrows and thrown items went through mobs near a carriage wall or floor ([#3428](https://github.com/bh679/dungeon-train-mc/pull/3428))

**Symptom:** arrows passed through mobs with a carriage block close behind them. With a wall behind, 8 of 20 test arrows hit.

**Root cause:** the same plot-space cut as the spear jab above. `AbstractArrow#tick` and `ProjectileUtil#getHitResult` clip blocks along one tick's movement, cut the path at the hit's location, then look for mobs along it. A carriage hit's location is in plot coordinates, so the path bent toward the plot.

**Fix:** `mixin/AbstractArrowPlotHitMixin` and `mixin/ProjectileUtilPlotHitMixin` pass only the cut point through `ship/sable/ProjectileRayCut`. The block hit keeps its plot location, which Sable's `onHitBlock` redirects need to stick an arrow in a carriage. 20 of 20 after.

**Still open:** about 8% of snowballs thrown toward the back of a moving train miss, with or without a wall. Parked: none.

### Paintings on carriages drawn without their master cell ([#3415](https://github.com/bh679/dungeon-train-mc/pull/3415))

**Symptom:** some Fast Paintings block paintings on spawned carriages lost their top-left cell: a 1x2 showed half, a 3x4 lost a corner, a 1x1 was invisible.

**Root cause:** Sable marks a carriage's sections dirty while the chunk packet is still being handled. NeoForge only requests block-entity model data in `BlockEntity.onLoad`, on the next client tick, and does not mark the section dirty afterwards. A frame drawn in between meshed the master cell with no data, and nothing meshed it again. The other cells read the master's block entity directly, so only the master was lost.

**Fix:** `mixin/client/LevelChunkModelDataMixin` requests the model data as soon as the client adds the block entity. It applies to every block entity, not only paintings.

**General rule:** a block on a carriage can be meshed before its block entity's `onLoad` has run. Anything `onLoad` sets up that changes the mesh must be ready earlier, or mark the section dirty itself.

### Autosaves and resumes woke every held carriage group at once (v0.1683.0, #2514)

**Symptom:** about 0.3 s after each autosave or singleplayer resume, a burst of `re-pointed to resurfaced sub-level` lines, with extra carriage groups and about 1,100 extra chunks loaded for a few seconds.

**Root cause:** Sable wakes a held sub-level as soon as the chunks under its stored bounds are loaded, and `HeldGroupWakeVeto` tells it to leave groups outside the rider's window alone. Saves and resumes both start a 60-tick train hold, and `maintainTrailingForceLoadWindow` dropped the veto during that hold. Every group waiting on it woke in one tick, got force-loaded, then was culled and serialised again when the hold ended.

**Fix:** the veto window no longer depends on the hold (`HeldGroupWakeVeto.windowApplies`). A rider a resume throws off reads as not near, which still stands the veto aside, and DT's own reloads use `snatchAndLoad`, which never reaches it.

**Measured, same seed, before and after:** groups woken with a stretch held ahead 75 → 0, after an Esc resume 19 → 0, peak chunks 8,359 → 6,523, with identical spawning (63 groups, no holes). The save and GC cost itself is unchanged.

### World load crashed when Sable's natives file was still in use (Windows, #2595)

**Symptom:** a crash at world load titled "Sable linking with Rapier natives", caused by `AccessDeniedException` on `<gameDir>/.sable/natives/sable_rapier_x86_64_windows.dll`, thrown from `Files.delete` in `Rapier3D.loadLibrary`.

**Root cause:** Sable 2.0.5 deletes and re-extracts its Rapier natives on every launch. Windows can't delete a DLL that another process still has loaded, such as a crashed `javaw.exe` left running, a second instance on the same game directory, or antivirus.

**Fix:** `RapierNativeLockedDllMixin` hands Sable's natives path to `RapierNativePath.choose`. That method does the delete itself. If the delete fails, it returns `<stem>.dt-<pid><ext>`, and Sable extracts and loads a fresh copy there. Older `.dt-*` copies are deleted when they're no longer locked. Anything unexpected falls back to Sable's own path. Re-check the single `Path.resolve(String)` call in `loadLibrary` on every Sable bump.

**Reproducing it on macOS:** `chflags uchg run/.sable/natives/sable_rapier_aarch64_macos.dylib` makes the delete fail with EPERM (`FileSystemException`), and the stack is the same. Undo with `chflags nouchg`.

### Save hangs on `Saving worlds` after rapid world-switch — `ChunkMap.hasWork()` never clears

**Symptom:** After clicking **New World** or **Title Screen** on the death screen (or running `/new-world`), the save sequence sometimes hangs on the `Saving worlds` log line and never reaches `Saving chunks for level …`. The integrated server has to be force-killed; in-memory progress is lost.

**Cause:** Sable's [`dev.ryanhcode.sable.plot.ChunkMapMixin`](https://github.com/ryanhcode/sable) tries to filter `PlotChunkHolder` entries out of vanilla's `ChunkMap.hasWork()` check via a `@Redirect` on `Long2ObjectLinkedOpenHashMap.isEmpty()`. Its own javadoc admits the fix is incomplete: *"TODO: Remove when plot chunks are unloaded with their plots."* When DT sub-levels are removed, Sable evicts them from `getAllSubLevels()` quickly but the `PlotChunkHolder` entries linger in `ChunkMap.updatingChunkMap` until async cleanup completes. If vanilla's `MinecraftServer.stopServer()` wait loop starts before that cleanup finishes, it spins on `chunkMap.hasWork()` returning true forever.

**Upstream tracker:** [ryanhcode/sable#679](https://github.com/ryanhcode/sable/issues/679). DT side tracker: [bh679/dungeon-train-mc#226](https://github.com/bh679/dungeon-train-mc/issues/226).

**Partial mitigation** (since [v0.181.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.181.0)):

- [`DeathScreenLayoutHandler.preDrainTrainSubLevels`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DeathScreenLayoutHandler.java) deletes DT sub-levels and runs `container.tick()` in a wall-clock-bound loop (~1 s) with `Thread.yield()` between ticks BEFORE the disconnect chain — giving Sable's async chunk-map cleanup threads CPU time before the stop sequence begins.
- [`ShipShutdownEvents.onServerStopping`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/ShipShutdownEvents.java) runs a second wall-clock drain (~1 s per Sable-active level) unconditionally on every shutdown — catches the cull-race case where DT sub-levels were already evicted from Sable's list before this event fired.

**Why wall-clock-bound, not tick-count-bound:** `container.tick()` is a synchronous queue-pump that returns instantly when nothing's queued, but Sable's plot-chunk cleanup runs on OTHER threads. A tight tick-count loop completes in milliseconds — too fast for those threads to be scheduled. Wall-clock looping with `Thread.yield()` gives them CPU time.

**Why this is "mitigation" not "fix":** the wall-clock drain reduces hang frequency dramatically but doesn't eliminate it. The proper fix would be a DT mixin into vanilla `ChunkMap.hasWork()` that polls Sable's plot-chunk-holder state directly and returns false when all DT sub-levels are truly cleaned up — tracked in [#226](https://github.com/bh679/dungeon-train-mc/issues/226).

**Cost:** ~3 s extra on every clean shutdown for default 3-dimension worlds. Acceptable trade for the rate of hangs prevented.

### Plot-culled pending spawns stall the appender forever

**Symptom:** Train extends normally for ~15 carriages, then a far-edge spawn stops settling and *no* new carriages spawn in that direction for the rest of the session. Server log shows `Appender about to spawn forward=true(N) backward=true(M)` every tick with no actual `Spawned group` lines following.

**Cause:** Two-step interaction with Sable's player-relative plot:

1. The lane-placement gate in [`TrainCarriageAppender.isLanePlacementGateClear`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainCarriageAppender.java) waits for the previous spawn's `placedSuccessfully` flag to flip. That flag flips inside the per-tick `runPlacementCollisionTracker`, whose loop iterates only ships in `Shipyards.findAll()`.
2. When a fresh spawn at the edge of the train drifts outside Sable's plot before reaching 60 clean ticks, Sable transitions it to `SubLevelRemovalReason.UNLOADED` (cached in `HoldingSubLevel` storage, not currently visible). The tracker never sees it again, the flag stays false, and the gate stays closed.

**Fix** ([PR #221](https://github.com/bh679/dungeon-train-mc/pull/221)): the gate now also clears the lane when the pending sub-level has dropped out of `currentTrain` for longer than `CULL_DETECTION_GRACE_TICKS = 60` (matches the normal placement window so registration lag doesn't false-trigger). To prevent a cull-then-clear cascade from spawning unboundedly past the player, the cull-clear path is gated by a one-shot `CULL_CLEARED_FORWARD` / `_BACKWARD` latch — armed only after the next natural `placedSuccessfully` (i.e. the train has caught up). A separate proximity check in `updateTrain` re-arms the latch when the player's pIdx passes the registry edge (on foot or in creative flight), at which point `cleanupGhostAnchors` unregisters every anchor past the visible end *and* calls `Shipyards.delete(ship)` on each one, so Sable's holding-storage entry is dropped (`SubLevelRemovalReason.REMOVED`) and the freshly-respawned anchor can't collide with a resurrected ghost. `needsForward` was also made symmetric with `needsBackward` — the old unconditional `needsForward = true` had relied on the placement gate as a rate limiter, which the cull-clear path removes.

**Sable API notes (collected while building this fix):**
- `SubLevelRemovalReason` is a two-value enum: `UNLOADED` (plot moved away, retained in `HoldingSubLevel` cache, may reload if the plot returns) vs `REMOVED` (gone for good).
- `SubLevelContainer.addObserver(SubLevelObserver)` fires `onSubLevelAdded(SubLevel)` / `onSubLevelRemoved(SubLevel, SubLevelRemovalReason)` / `tick(SubLevelContainer)`. Currently unused; a future refactor could replace the polling-with-grace approach with event-driven cull detection.
- [`SableShipyard.delete`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableShipyard.java) calls `SubLevel.markRemoved()` which the container converts to `REMOVED` on its next tick.

**Cosmetic side-effect:** the client occasionally logs `[Sable/ERROR] Received a sub-level movement packet for a non-existent sub-level` clustered ~170ms after each cleanup — a stale-packet race between the server's delete and the client's processing of a few last movement updates. Benign; gameplay is unaffected.

### Player rides the flatbed on spawn; the spawn-cinematic camera is render-only

**Since:** v0.293.0 ([PR #365](https://github.com/bh679/dungeon-train-mc/pull/365)).

On first entry the player is now teleported **onto a flatbed deck of the live train** (feet at `trainY + 1`; front-pad-centre X derived from the group's `canonicalPos` plus `halfPadLen` / `subLevelStride` geometry — see `PlayerJoinEvents.computeFlatbedTarget`) and **rides it via Sable's normal entity carry** — there is no DT carry code; it's the same path carriage contents and PlayerMobs already use. The player body needs none of the `dungeontrain_contents_pidx_*` tagging the kill-ahead exemption requires: [`TrainTickEvents.killEntitiesAhead`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrainTickEvents.java) already spares `Player` unconditionally.

The [spawn cinematic](Feature-Spawn-Cinematic) camera is a **pure render-viewpoint override** (`CameraCinematicMixin` on `Camera.setup`) — it never touches the player's position or Sable physics, so detaching it has no effect on the ride, and it tracks the local player each frame so the framing stays correct even if the player slips off the deck. Verified in-game: the player is carried along the moving flatbed after the cinematic ends.

### Jade (WAILA) tooltip is blank for blocks on the moving train  — RESOLVED (v0.517.0)

> **Resolved as of v0.517.0** ([PR #853](https://github.com/bh679/dungeon-train-mc/pull/853)) by
> bundling the third-party **[Jade Sable Compat](https://www.curseforge.com/minecraft/mc-mods/jade-sable-compat)**
> mod (`sablejade`, MIT, by Maks_gaming) in the modpack. It adds a Sable-aware client retrace path
> that resolves the correct block under the crosshair on Sable sub-levels — the piece Sable's own
> bundled `compatibility.jade.*` mixins didn't fully cover for the always-moving train (hypothesis
> (b) below). Verified in a dev client (Jade 15.10.5 + sablejade 1.2.1): both Sable's bundled
> `RayTracingMixin` and the standalone mod apply with **zero mixin conflicts**, and Jade tooltips
> now show the right block on the train deck. Because the fix landed, DT now ships **Jade enabled
> by default** in the modpack alongside Jade Sable Compat (both `required:true`). The historical
> investigation below is kept for reference.

**Since:** observed with [Jade](https://www.curseforge.com/minecraft/mc-mods/jade) `15.10.5+neoforge` on Sable `1.2.1+mc1.21.1` (NeoForge 1.21.1). DT ships Jade as an opt-in add-on from v0.305.0 ([PR #395](https://github.com/bh679/dungeon-train-mc/pull/395)).

**Symptom:** With Jade installed, aiming at a block that sits **on the train** (carriage chest, lantern, deck block — anything in a Sable sub-level) renders **no tooltip**. Jade works normally for every block **off** the train (terrain, structures, the station).

**This is not a missing-compat problem.** Sable already ships explicit Jade compatibility in `sable.mixins.json` (common section):

- `compatibility.jade.BlockAccessorImplMixin` → `snownee.jade.impl.BlockAccessorImpl`
- `compatibility.jade.RayTracingMixin` → `snownee.jade.overlay.RayTracing` — a MixinExtras `@WrapOperation` on `AABB.clip(Vec3, Vec3)` that re-projects the look-ray into sub-level space via `ActiveSableCompanion.getContaining` + `ClientSubLevel.renderPose().transformPositionInverse`.
- `compatibility.jadeaddons.CreatePluginMixin`, plus the general `clip_overwrite.*` raytrace overrides (`BlockGetter` / `ClientLevel` / `GameRenderer` / `ClipContext` / `HitResult` / `Entity`) so vanilla block picks resolve sub-level blocks.

Both Jade mixins log `Mixing compatibility.jade.* into snownee.jade.*` with **zero apply failures** against Jade 15.10.5 (confirmed in a dev-client `debug.log`). So the compat layer loads and applies — the blank tooltip is a deeper sub-level/runtime gap, not an unsupported Jade version. DT itself has no Jade plugin (`grep -ri jade src/` is empty).

**Leading hypotheses (unconfirmed):** (a) DT trains are *always* moving, so a render-pose-timing problem in the `@WrapOperation` reprojection; or (b) `RayTracingMixin` re-projects the entity `AABB.clip` path while Jade's **block** pick takes a route the `clip_overwrite.*` mixins don't fully cover. Pinning it down needs an in-world repro (drop the Jade jar into `run/mods/` + `runClient`, load a train world, aim at a carriage chest).

**Status:** **Resolved in v0.517.0** — see the banner at the top of this section. The modpack now bundles Jade Sable Compat and ships Jade enabled by default; on-train tooltips render correctly. (Previously: known limitation, documented-not-fixed, Jade recommended for off-train use only.)

### Jade shows the real book title on chiseled bookshelves (PR #3696)

Jade names the book in the shelf slot you aim at. Community books are chosen per player, and used to be chosen only once a player held the book, so the shelf showed a stand-in title. A chiseled bookshelf now chooses its books when it is filled or loaded ([`narrative/ShelfBookLoader`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/ShelfBookLoader.java)), so the title Jade shows is the book you take. The book counts as found only when taken. A shelf that unloads and loads again chooses new books. One exception: with Kid mode or the political filter on, a book that does not suit the taker is swapped as they take it. Chests, pots and drops are unchanged. Tested on a moving Sable train.

### Jade hides infested blocks behind their host block in survival (v0.1425.0)

**Since:** [PR #2204](https://github.com/bh679/dungeon-train-mc/pull/2204).

Wall-miner carts and the abandoned room stamp `minecraft:infested_*` blocks into ordinary-looking stone. Jade's tooltip would name them "Infested Stone Bricks", spoiling the trap. DT's optional Jade plugin ([`compat/jade/InfestedBlockJadeClient`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/jade/InfestedBlockJadeClient.java)) registers a `JadeRayTraceCallback` that swaps an `InfestedBlock` hit for its host block's default state (no block entity) unless the viewer is creative or spectator, so name, icon and registry id all read as the host block. Client-only, nothing loads without Jade. The swap acts on Jade's finished accessor, so it holds on Sable decks via the Jade Sable Compat retrace path above.

### World-load log burst: a movement snapshot races the sub-level full-sync at join

**Since:** Sable `2.0.2+mc1.21.1`. Fixed (DT-side mitigation) in **v0.383.0** ([PR #630](https://github.com/bh679/dungeon-train-mc/pull/630)).

**Symptom:** at the exact world-load/join instant, Sable logs a one-time burst of ~13–18 `Received a sub-level movement packet for a non-existent sub-level` errors (client-side, logger `dev.ryanhcode.sable.Sable`). Benign and self-healing — it does not affect gameplay.

**Root cause — a transport-ordering race.** Sable's `SubLevelTrackingSystem.tick()` adds a joining player to a sub-level's tracking set and sends the **full-sync over TCP** (`ClientboundStartTrackingSubLevelPacket`, which synchronously `allocateSubLevel`s the `ClientSubLevel` client-side). In the **same tick**, `sendMovementUpdates()` sends a **movement snapshot over UDP** (`ClientboundSableSnapshotDualPacket`). UDP is used even in singleplayer for the local owner (`SableUDPServer.isConnectedTo` → true over `LocalAddress` when `ATTEMPT_UDP_NETWORKING`, the default). The UDP snapshot can be processed **before** the TCP full-sync lands, so the `ClientSubLevel` doesn't exist yet → `LOGGER.error` at `ClientboundSableSnapshotDualPacket.java:107` (unconditional; the STOP path uses a prod-disabled `assert`, so only the MOVE path spams). DT makes it fire because every carriage moves each tick from tick 0.

**DT's mitigation — hold the fresh train still until the client has registered every sub-level.** A stationary carriage emits **no** movement snapshot at all (Sable's `sendMovementUpdates` skips a sub-level whose pose is within tolerance of its last-networked pose), so the race can't happen while the train is parked. [`TrainTransformProvider`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) keeps a per-dimension `MOTION_HOLD_UNTIL` deadline (opened once in `TrainBootstrapEvents.ensureTrainSpawned`, ~20 ticks / ~1 s); `effectiveElapsedTicks = max(0, tick − max(spawnGameTick, holdUntil))` pins `canonicalPos` at the spawn position for the window, then releases **smoothly** (elapsed steps 0 → 0 → 1, no jump). In SP the integrated server keeps game-time paused until the player joins, so the bootstrap-keyed window is still active during the client's first tracking ticks. Carriages **appended during normal play** (`spawnGameTick > holdUntil`) are unaffected and stay in lockstep.

**Scope:** this hold eliminates the **world-load burst** (the ~13–18 eager-filled carriages present at join are held, so there are zero errors at the join instant). It cannot cover a carriage **appended while the train is already moving**, because holding it would break lockstep. The mid-ride fix below covers that case.

**Mid-ride fix: ordered snapshots after every full sync (v0.1016.0, [PR #1648](https://github.com/bh679/dungeon-train-mc/pull/1648)).**
- **The bigger source:** appended carriage groups, not world load. In a 2026-09-29 ride, 44 of 53 errors landed within 160 ms of an appender `Spawned group`, about one error per two spawns.
- **Why every new group races:** a new `ServerSubLevel`'s `lastNetworkedPose` starts at the origin, so its first tracked tick always sends a MOVE, even if the carriage were stationary. The same race hits range-entry and reload-from-holding full syncs.
- **The fix:** [`SubLevelTrackingOrderedSnapshotMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/SubLevelTrackingOrderedSnapshotMixin.java) records each `SubLevelTrackingSystem.sendFullSync` per player. For 10 ticks afterwards it makes `SableUDPServer.isConnectedTo` report false inside `sendMovementUpdates`, so Sable falls back to its own bundle on the ordered connection, which is handled after the full sync. Poses and timing are unchanged.
- **Result:** same-save A/B went from 13 errors to 0 over 51 s. A fresh 5.5-minute ride had 90 spawns and 1 error.
- **Residual (~1 per 5 min):** most likely the reverse race. A stop-tracking packet (range exit or removal, sent over the ordered connection) is handled before a MOVE for the same sub-level that is still queued in the UDP event loop.
- **Maintenance:** the mixin targets Sable internals (the private `sendFullSync` and the single `isConnectedTo` call site). Re-verify it on any `sable_version` bump.

**Upstream:** the general fix (every join scenario, every Sable mod) is a one-line client-side downgrade of that `LOGGER.error` → `DEBUG` (the full-sync is guaranteed in-flight over reliable TCP and registers the sub-level momentarily). Prior art for benign Sable log-spam: [sable#1319](https://github.com/ryanhcode/sable/issues/1319).

### A culled portal carriage seals the player inside its Train Dimension

**Since:** the portal carriages landed. Fixed in **v0.562.0** ([PR #970](https://github.com/bh679/dungeon-train-mc/pull/970)).

**Symptom:** a player who walked several rooms deep into a Train Dimension found that *no* corridor took them back — neither the one they came in through nor any of the extra ways out scattered through an endless room. The room repeats forever and is sealed, so there was nowhere else to walk and no way out but dying.

**Root cause — the room is nowhere near its train.** Every portal swap is driven from `PortalCarriageEvents`' per-tick walk over live carriage groups. A pocket room is stamped in its carriage's own chunk columns but in the basement below the world, so a player inside it is not *near* the train in any sense Sable cares about: nothing holds the group in the simulation bubble, Sable culls the sub-level to holding, the walk skips it (`ManagedShip.isResident()` false), and every corridor in the room goes inert in the same tick. `Trains.knownGroups` is keyed by train id and reaching a train id means finding a **loaded** carriage of that train — so at exactly that moment the group is in no train-side lookup either.

**DT's fix, in three parts.**

1. **The train stops.** Nobody can see it — everyone who could is inside its room — so it has no reason to move. [`TrainMotionFreeze`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainMotionFreeze.java) counts ticks that "do not count" per train, and `TrainTransformProvider` subtracts them from the elapsed term. That is the only place a position built as a pure function of elapsed time *can* be stopped: there is no per-tick step to skip, and zeroing `targetVelocity` would re-evaluate the whole history of the formula and yank the train back to its spawn position. Because the frozen ticks were never counted, resuming needs no code and produces no jump. The count is captured per carriage at spawn and re-based wherever `spawnGameTick` is (including the post-gap re-anchor) — a carriage appended after an earlier freeze must not subtract time it was never present for.
2. **The group is force-loaded** while anybody is in its room ([`PortalPairResidency`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalPairResidency.java), via `Shipyard.forceLoad`), and released the moment they leave. Sable persists tickets to disk, so a ticket left live at save is swept by the bootstrap `releaseAllForceLoads()` in `TrainAssembler` before the train re-fills. **The ticket must be the room's own — see the entry below.**
3. **A group already culled is snatched back** from holding ([`PortalCarriageRevival`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalCarriageRevival.java) → `Shipyard.reloadFromHolding`), once per held episode — re-issuing every tick only re-triggers Sable's benign "wasn't present in the holding chunk" error. Nothing is teleported off a culled group's **stale pose**: it still answers `worldAABB()` with its last position, and swapping against that would drop the player where the carriage used to be, on open track at speed.

**The freeze rule:** somebody inside one of the train's rooms **and** nobody on its footprint (`CarriageDeck.isOnTrainFootprint`) or within 96 blocks. Players inside a portal structure are excluded from that proximity half — a room sits directly under its carriage, so a player at the base tile is a couple of hundred blocks away in a straight line and would otherwise read as "near" in precisely the case this exists for. A rider keeps their train moving; so does a bystander beside the track.

**And its bodies park** ([PR #2107](https://github.com/bh679/dungeon-train-mc/pull/2107), v0.1348.0). Stopping the train did not stop its physics: a room ~100-140 blocks under its carriage is well inside Sable's 320-block `SUB_LEVEL_TRACKING_RANGE`, so the room's player kept *tracking* every carriage overhead and the soft freeze (#646) counted them all as watched. Player log of 17 Oct 2026: `frozen=0 activeTracked=7` for a three-minute stay. [`PortalTrainFreeze`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalTrainFreeze.java) now records, per level, the players inside a portal structure and on no train footprint (`isSecluded`, the same predicate as the freeze rule below), and [`PhysicsFreezeController`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/PhysicsFreezeController.java) treats a carriage whose only trackers are secluded as untracked. Swapping back to the carriage side drops the player from the set and eagerly thaws the pair's group (`PhysicsFreezeController.thaw`). A/B on a dedicated server with a 16-carriage train: `physMs` 0.65 vs 3.54, `avgTickMs` 3.6 vs 6.6. Toggle with `/dungeontrain debug physicsfreeze rooms <on|off|status>`; `[mspt] secluded=` counts carriages parked for this reason.

**Diagnosing it:** `/dungeontrain portal diagnose` answers from inside a room — which pair's room you are in, whether its group is resident and force-loaded, whether its train is stopped, and whether its corridors are live this tick.

**Untested:** multiplayer (several players on one train, one of them in a room) and dedicated server.

### One force-load ticket type per holder — sharing one is a silent revoke

**Since:** the portal rooms started force-loading carriage groups (v0.562.0). Fixed in **v0.563.0** ([PR #974](https://github.com/bh679/dungeon-train-mc/pull/974)).

**Symptom:** the fix above did not work. A room still lost its train, with the ticket taken and never released by the portal code:

```
18:36:48  Portal pair 12 force-loaded — somebody is in its room     (no release, ever)
18:51:29  PAIR_NOT_WALKED for pair 12 — group gone, and not in holding
```

**Root cause — a Sable ticket type is the holder's identity.** `container.addForceLoadTicket(sub, TYPE, value)` is keyed on the type (and value), not on who called it, so two DT subsystems using the same `SubLevelLoadingTicketType` are indistinguishable: **either one's release drops the other's hold**. `SableShipyard` originally carried a single type, with the assumption stated in its own javadoc — *"there is only ever one DT ticket per sub-level"* — which held until the portal rooms became a second holder. [`TrainCarriageAppender`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainCarriageAppender.java)'s trailing window reconciles every tick and releases the ticket on every sub-level *outside* it; a portal room's group is normally outside it (nobody is near the train), so the window revoked the room's hold within a tick or two and Sable culled the group.

**Fix:** `Shipyard.Hold` names the holder — `TRAILING_SEGMENT` and `PORTAL_ROOM` — and each maps to its own registered ticket type (`dungeontrain:trailing_segment`, `dungeontrain:portal_room`). `forceLoad`/`releaseForceLoad` take a `Hold`; the no-arg forms default to `TRAILING_SEGMENT` so existing appender call sites are unchanged. `releaseAllForceLoads()` sweeps **both** types, since one sub-level can carry both at once and neither may survive a session boundary.

**Confirmed in play:** with the split, an occupied pair's group stayed resident for a whole ~4½-minute room visit (`18:56:38 force-loaded` → `19:00:56 released`) while other anchors on the same train were culled repeatedly around it throughout.

**If you add a third holder,** give it its own `Hold` constant and ticket type. Do not reuse an existing one to "save" a registration — the failure is silent, delayed, and looks like a Sable bug rather than a DT one.

### `saveAll()` evicts held sub-levels from memory — "is it held?" is not a durable question

**Since:** always, but only reachable in play once remote catch-up landed (v0.783.0, [PR #1276](https://github.com/bh679/dungeon-train-mc/pull/1276)). Fixed in **v0.806.0** ([PR #1313](https://github.com/bh679/dungeon-train-mc/pull/1313)).

**Symptom:** leave the train, walk back to the track, and find **two identical trains stacked on top of each other** — every overlapping carriage the same variant, the same contents, the same seed. It needed a save to happen while you were away, so it looked random.

**Root cause — Sable's in-memory holding map is a cache, not a record.** When a sub-level is culled it is filed into a holding chunk and registered in `SubLevelHoldingChunkMap.allHoldingSubLevels`. But `saveAll()` — which runs on every autosave, every Esc-menu pause in singleplayer, and every `/save-all` — writes the hidden holding chunks to disk and then **evicts them, calling `allHoldingSubLevels.remove(uuid)` for each sub-level in them.** The data is still on disk and Sable will resurrect it when the chunk loads again; it has simply stopped being listed.

`SableShipyard.isHeld` read that map, so after any save it answered "gone for good" about a carriage group that was merely asleep. `TrainCarriageAppender.isReapableGhost` (`!held && !resident`) then unregistered the anchor and called `Shipyard.delete` — which is a **no-op on a non-live sub-level**, since `markRemoved()` only flags the live wrapper — and the spawn lanes rebuilt the group. `Trains.gateWorldXOrRecord` deliberately pins a re-spawned anchor's worldgen gate so it rebuilds identically, which is why the twins matched. Walking back near the cull-time chunk let Sable resurrect the original onto the same canonical slot, and both stayed: `Trains.byTrainId` does not de-duplicate by pIdx.

**Hook `acceptHoldingSubLevel`, not `moveToUnloaded`.** This is the trap. `moveToUnloaded` looks like the cull funnel but across all 826 classes in the jar its only caller is `PhysicsChunkTicketManager` — it misses the chunk-status cull entirely, because the private `SubLevelHoldingChunkMap.processUnload` files to holding inline without going through it. `SubLevelHoldingChunk.acceptHoldingSubLevel` is the one method all three filing paths share (physics cull, chunk-status cull, and re-materialising a chunk from disk), it is referenced by no class outside `SubLevelHoldingChunkMap`, and each call site is immediately followed by `allHoldingSubLevels.put`. It also supplies its own `getChunkPos()`, so the position comes from the owner rather than a caller's argument.

The matching load funnel is `loadHoldingSubLevel` — both `snatchAndLoad` and `processChanges` → `collectReadySubLevels` end there — and it drops its own entry **unconditionally**, outside the `fullyLoad != null` branch. So a failed deserialize means the data is unreachable through Sable's holding store and nothing will ever retry it; DT must drop its record too, or it would tell the spawn lanes to keep waiting for something that can never come back.

**Fix:** [`SableHoldingIndex`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableHoldingIndex.java) records `uuid → ChunkPos` from `SubLevelHoldingChunkFileMixin` and clears it from `SubLevelHoldingChunkMapLoadMixin`. `isHeld` now answers *recoverable* (`Sable's map OR the index`), which is what its interface javadoc always promised and what all eight call sites want. `reloadFromHolding` re-materialises the recorded chunk from disk via the existing `getOrLoadHoldingChunk` handle when Sable's map has lost it, and the recorded chunk is the first probe candidate, so the ±4 pose scan is now a fallback. A per-tick duplicate-anchor sweep is the safety net for anything this misses; it refuses to act on split lineage or an ambiguous registry, waits three ticks, and never deletes a carriage a player is standing in.

**Making `isHeld` truthful exposes a latent deadlock — fix both together.** `claimReloadIssue` fires once per `(trainId, direction, subLevelId)` and is re-armed only by `clearEdgeUnresolved`, which runs on the SPAWN and REAP_DEFER branches and **never on RELOAD_DEFER**. A held edge therefore got exactly one reload attempt, and `isHeld` going false by accident was the only thing that ever unparked the backward lane. Correcting `isHeld` without also adding a bounded retry trades a visible duplicate carriage for an invisible, permanent stall of backward generation — strictly worse. The retry is a 40-tick re-issue capped at three attempts, after which the index retracts its claim and the anchor becomes reapable again.

**The index only claims what it can deliver.** If the reflective `getOrLoadHoldingChunk` handle cannot be resolved, `SableShipyard`'s static initialiser disables the index outright and logs an ERROR — claiming a group is recoverable without the means to recover it would park the lanes on a promise DT cannot keep. Both mixins are `required`, so a Sable rename fails loudly at class-transform time rather than silently restoring the bug. **Re-verify both targets on any `sable_version` bump.**

### Held groups outlive the train: delete them on wake (v0.1668.0)

[PR #2495](https://github.com/bh679/dungeon-train-mc/pull/2495). Trains do not persist across a restart, but a group culled to Sable holding is on disk, so the shutdown sweep (loaded sub-levels only) misses it, while its `KinematicDriver` lives only in memory. Sable wakes the group as soon as the chunks under it load, which for groups near spawn is during world load. With no driver it is an ordinary physics body: measured on a fresh world with no debug commands, 8 groups woke before anyone had rejoined, then tumbled off the line, sank, or rode along on top of the new train, and a player could stand on them. In the logs this shows as `totalShips` above `withTrainProvider`.

[`DriverlessCarriageReaper`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/DriverlessCarriageReaper.java) deletes them on wake, which also covers a crash and saves that already hold them. Two Sable facts shape it:

- **Only a live sub-level can be deleted for good.** `delete` on a held one is a no-op. Live, `removeSubLevel(REMOVED)` then `queueDeletion` drops its holding pointer. Entities are kicked out, not deleted.
- **`loadHoldingSubLevel` is the one wake funnel**, force-load tickets included (`loadForceLoadedSubLevels` goes through `snatchAndLoad`). It runs mid-pass, so the mixin only queues and the next tick decides. Groups woken during world load are judged at `ServerStartedEvent`, ahead of the bootstrap train.

[`DriverlessCarriageRule`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/DriverlessCarriageRule.java) must never match another mod's sub-level. A driver always keeps. A marker in Sable's persisted `user_data`, set in `SableManagedShip.setKinematicDriver`, proves a carriage. A group saved before the marker existed is matched on exact plot size, only in a world with a train (37x7x7 at the default 9x7x7 carriage in groups of 3). Plot size is used because it survives tumbling; a group re-culled after falling is saved wherever it landed, so its pose says nothing.

`/dungeontrain debug dupe-guard status` prints `leftover groups deleted=N`; each deletion logs `Deleting leftover carriage group`. Re-verify the mixin and `user_data` round trip on any `sable_version` bump.

### Autosaves froze on slow disks: Sable syncs every empty storage file as it closes it ([#3391](https://github.com/bh679/dungeon-train-mc/pull/3391))

**Symptom:** `[DT-SableSave] ... prune 1558` with serialise, write and sync near 0: a 1 to 2 s freeze per autosave on a slow disk.

**Cause:** every save ends in `SubLevelStorage.pruneCache()`, which closes each empty storage file, and `SubLevelStorageFile.close()` always runs `force(true)`.

**Fix:** on saves that are not flush saves, [`SubLevelStoragePruneMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/SubLevelStoragePruneMixin.java) hands the sync and channel close to one background thread ([`SableFileCloser`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableFileCloser.java), in order, at most 128 waiting). Padding the file stays on the server thread, because the path can be reopened while the old channel waits. Flush saves and `SubLevelStorage.close()` wait for the queue first.

**Don't skip the prune instead:** the files are then synced at Save & Quit, or mid-play once Sable's 128-file cache fills.

**Test it:** `-PsableSyncDelayMs=250` fakes a slow disk; `-PsableAsyncPrune=false` turns the fix off. Off switch for players: `-Ddungeontrain.sable.asyncPrune=false`. On a Sable bump, `SablePruneTargetsTest` fails if the hooked code moved.

### Singleplayer pause-save is throttled to once a minute

**Since:** v0.1349.0 ([PR #2106](https://github.com/bh679/dungeon-train-mc/pull/2106)).

**Symptom:** reading books one after another in singleplayer stuttered on every book. A player browsing a Stat Room logged 23 world saves in 3 minutes, each 50-400 ms, plus Sable's `saveAll` every time.

**Cause:** every book screen is a pause screen (`BookViewScreen` inherits `Screen.isPauseScreen() == true`), and vanilla `IntegratedServer.tickServer` calls `saveEverything(false, false, false)` on every not-paused to paused edge. The same applies to the Esc menu and focus loss.

**Fix:** [`IntegratedServerPauseSaveThrottleMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/IntegratedServerPauseSaveThrottleMixin.java) wraps that one call and skips it when any save ran in the last 60 s ([`PauseSaveThrottle`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PauseSaveThrottle.java)). The game still pauses. `MinecraftServerSaveMixin` restarts the clock on every save (autosave, `/save-all`, a pause-save that runs), and it resets on server stop. A skip logs `[DT-PauseSave] skipped pause save (last save Ns ago)`. Worst case, a hard kill while paused loses 60 s of play, less than the normal 5-minute autosave window. Quit, death and window close still save through `stopServer`.

**Resume hold:** `ResumeWatchdog` now skips its whole-train hold when no player is within 128 blocks (`NEAR_RADIUS`) of a loaded carriage, for example while reading in a portal room. It logs `no player near a train, hold skipped`.

**Measured** (10 books, dev client): 10 saves (769 ms) before, 1 save (162 ms) and 9 skips after. Resume holds on the train were unchanged.

### Blocks that check their own surroundings die during a carriage stamp

**Since:** always. Surfaced by template-saved wheat; fixed for crops in **v0.584.0** ([PR #1004](https://github.com/bh679/dungeon-train-mc/pull/1004)).

**Symptom:** wheat saved into a carriage template was gone by the time the carriage appeared in the train — and gone from the editor preview when its author reopened the template.

**Root cause — nothing is wrong with the capture or the write.** The crop round-trips into the template NBT correctly, and `SectionLocalStampProcessor` writes it with a raw palette write that never consults `canSurvive`. It is deleted *afterwards*, by the first neighbour-shape cascade that reaches it: `CropBlock.canSurvive` demands farmland below **and** `getRawBrightness(pos, 0) >= 8`, and `BushBlock.updateShape` swaps the block for air the moment either fails. A carriage interior is a windowless box, so the light half fails in any unlit carriage. Three moments trigger it, and all three are the light half:

1. **Source world, pre-lift** — the shell is stamped section-local (`relight=false`), so the light engine has not processed the carriage's own lanterns when the very next pass (`applyVariantBlocks`, flags `2|32`) cascades over it. This is why the bug looked intermittent: a carriage spawning under open daylight passed the check, one in a tunnel or at night did not.
2. **The Sable lift** — at shipyard coordinates.
3. **The carriage's whole later life** — any neighbour update in an unlit carriage.

**Fix:** `CropBlockCarriageSurviveMixin` injects on `CropBlock.hasSufficientLight` (not `canSurvive`) and returns `true` when the position is in the shipyard region, or while `CarriageStampGuard` is held. Injecting at the light seam leaves `super.canSurvive` untouched, so the **soil requirement stays enforced everywhere, including mid-placement** — break the farmland under carriage wheat and it still pops. Growth is untouched: `randomTick` gates on its own inline `>= 9`, so an unlit carriage holds its crops at the saved age.

**The guard exists for the coordinate gap.** Windows 2 and 3 are at shipyard coordinates and are covered by the cheap `TrackGenerator.isShipyardChunk` test. Window 1 and the editor plots are at *ordinary* coordinates, which that test cannot see — hence `CarriageStampGuard`, a thread-local depth counter held across `TrainAssembler.spawnGroup` and **both** `CarriagePlacer.placeAt` methods (the 4-arg editor preview is a separate method, not an overload of the 10-arg spawn path — a fix applied to one silently misses the other).

**The Sable lift is not a block-ordering hazard.** `SubLevelAssemblyHelper.moveBlocks` is four *sequential* passes — write every destination cell (`LevelChunk.setBlockState`, no cascade), then `markAndNotifyBlock(..., 3, 512)` over all of them, then air the source cells, then notify clients. Every block, substrate included, is already in place before the first cascade runs, so a lift can never destroy a block through ordering. Verified against `sable-2.0.2+mc1.21.1` bytecode (loop bounds 303/685/827/939) — **re-verify on any Sable bump**, as with `SableBlockChangeGuardMixin`.

**Dimensional carriages — twin space (fixed [PR #1573](https://github.com/bh679/dungeon-train-mc/pull/1573)).** A dimensional carriage's room is not a Sable sub-level. It is stamped once into *twin space*, meaning the sealed basement under the bedrock or the attic over the upside-down band's lid (`PortalTwinSpace`). That is ordinary world coordinates, which neither the shipyard test nor the stamp guard covered. It is pitch dark down there, and `placeInWorld`'s own shape pass runs before the light engine. So every crop in the room popped on load, and survivors died on the next harvest next door. The editor plot sits in daylight at y≈250, so authors never saw it.

The mixin now also returns `true` in twin space (overworld only). Server and client answer from one pure rule, `PortalTwinRegion.twinSpaceContains`. On the server it is used through `PortalTwinSpace.isInside`, on the client through `ClientUpsideDownBand.isInPortalTwinSpace`, so the two cannot disagree and flicker a crop. The client counts the attic only inside the band's **core**, like the server does. The broader `ClientUpsideDownBand.isInTwinSpace` would wrongly count high mountains outside the band.

**The sunk zone ([PR #1584](https://github.com/bh679/dungeon-train-mc/pull/1584)).** Inside Amplified's slot and the `ow:sunk` approach, the terrain fills the basement. So twin space there is the attic above a barrier lid, with no basement fallback. The rule is `PortalTwinSpace.amplifiedTwinSpaceContains`, shared by server and client. The client render seal (`ClientPortalSeal` → `PortalSealPlane.cutForAmplified`) cuts at the sunk floor near the zone, since the stock cut at y32 culled every valley below it. It hides the world below the lid only from inside an attic twin. There is deliberately no cut above the lid from the world side: fade chunks mix in ordinary peaks that pass the lid height.

**The upside-down attic's lid ([PR #2065](https://github.com/bh679/dungeon-train-mc/pull/2065), v0.1319.0).** From inside an attic twin, the seal used to keep the band's bedrock lid row, so it showed as a bedrock floor through every window. It also hid nothing at all for a twin the train had carried on into the Reassembly, because the client's attic test (`ClientUpsideDownBand.isInBand`) stops at the band's end. Now:
- `PortalSealPlane.cutFor` hides from `roofY + 1` down. The twin's own underside sits on the row above the lid (`PortalTwinLanes.FLOOR_MARGIN`), so the room stays whole.
- Cuts made from *inside* sealed space carry a block-level trim (`Cut.trimMinY`/`trimMaxY`). It covers the rows of a straddling section that the section-sized cut has to keep. Block models (vanilla and Sodium) and fluids skip those rows while meshing, and the section layer is re-meshed once when the trim changes (only at a portal swap). The world view never trims.
- The trim only applies within render reach of the camera. Sable sub-level plots keep world Y, so a row test alone would strip a passing train.
- `ClientPortalSeal` also counts a camera inside a dimensional carriage (`ClientPortalRoomDepth.isInsideStructure`) as being in the attic, which covers the Reassembly.

`PortalCarriageBuilder.stampRoomAt` (with its contents and variant passes) and `stampRoomFromLive` also run under `CarriageStampGuard`. That covers the stamp moment in Compatible Terrain worlds, which have no basement. After the stamp, an *unlit* room's crops there still follow vanilla rules. Twin space is unreachable except through a portal, so no vanilla farm is affected. A headless A/B (ripe wheat in a dark pocket, neighbour written with `UPDATE_ALL`) showed: basement wheat pops on main and survives with the fix; ordinary dark-rock wheat pops on both.

**If another support-needing block turns up broken in a carriage** — sugar cane (needs adjacent water), cactus (needs sand, no neighbours), torches on a wall the parts overlay replaced — it is this same shape, but each has its own `canSurvive` rule and needs its own decision. Do not reach for a blanket `BushBlock.updateShape` bypass: it would silently rescue saplings, flowers, mushrooms and nether wart too, and hide genuine build errors behind floating blocks.

### A carriage's rendered position is not where its blocks are — client-side region effects cannot use a box

**Since:** always. Surfaced while smoothing the dimensional-carriage lighting in **v0.667.0** ([PR #1106](https://github.com/bh679/dungeon-train-mc/pull/1106)).

**Symptom:** none, directly. This is a design constraint that bites anything trying to answer "what is the light/biome/state *where the player is standing* while they ride the train".

**Cause:** Sable sub-levels are not a separate dimension. A carriage's blocks live in the same `ServerLevel` at far **shipyard coordinates**, while the player's position — and every piece of DT's own train arithmetic, [`PortalFrames`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalFrames.java) included — is in *rendered* track space. The rendered geometry is the shipyard meshes drawn through a transform. So:

- `level.getRawBrightness(cameraBlockPos)` while riding a carriage reads **the open world beside the train**, not the carriage interior. Same for any other positional world read at the camera.
- The already-documented mirror of this is [`CropBlockCarriageSurviveMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/CropBlockCarriageSurviveMixin.java) — carriage crops die because the *light engine* sees the shipyard while the check runs there too.

**What this rules out.** DT's client-side region effects — [`ClientPortalRoomFog`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/ClientPortalRoomFog.java) and `ClientPortalRoomSky` — cache a **box** and test the camera against it each frame. That shape is chosen deliberately: a box outlives a dropped packet, so a player who disconnects inside a region never needs a "you have left" message and can never come back permanently fogged. **A carriage cannot be described that way.** The only box a client could test is the rendered one, and it moves with the train every tick — so re-sending it every tick is exactly the cost the box form exists to avoid.

**The pattern that works instead.** Send the *value*, not the place, and expire it client-side on a countdown. `PortalCrossingPacket` is one byte; [`ClientPortalCrossing`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/ClientPortalCrossing.java) drops the effect if nothing restates it within ~20 lightmap rebuilds. That countdown is what buys back the stale-state safety the box was giving away for free — a disconnect, a lost packet and a server that stopped caring all land on the same harmless fade-out. The server side already computes the value each tick to run the swap, so it costs a dedupe rather than a measurement.

**Quantise anything derived from a rider's position.** A rider's coordinates disagree between client and server by ~0.17 blocks and the ship's pose drifts ~0.4 — the jitter [`PortalFrames.SWAP_HYSTERESIS`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalFrames.java) exists to absorb. `PortalFacing.depthFromTrainDoor` and `PortalCrossingLight` both floor to the block for this reason: a continuous read would shimmer while the player stood still.

### Sable tracks a sub-level by its Java pose — a soft-frozen carriage must keep that pose current

`SubLevelTrackingSystem.tick` decides whether a player is close enough to track a sub-level from `subLevel.logicalPose().position()` (distance < `SUB_LEVEL_TRACKING_RANGE`, default 320). That Java pose is written from the native Rapier body by exactly one method, `SubLevelPhysicsSystem.updatePose`, which DT's soft physics freeze ([#646](https://github.com/bh679/dungeon-train-mc/issues/646), [`SubLevelPhysicsSystemFreezeMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/SubLevelPhysicsSystemFreezeMixin.java)) cancels for a parked carriage. Until v0.781.0 that left a parked group's pose at the spot it was parked while its true slot in the train moved on at train speed. Once the slot had moved more than (tracking range − render distance) away, the player could stand in the slot with the group's pose still out of range: never re-tracked, never unfrozen, a group-sized **hole in the train**, with the group itself stacked hundreds of blocks back on other parked groups (every group ahead of a player walking backward at train speed parks at the same world X), and serialized with the stale pose if an autosave landed meanwhile.

**DT's fix** ([#1272](https://github.com/bh679/dungeon-train-mc/pull/1272)): while a carriage is frozen, [`SableManagedShip.applyTickOutput`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableManagedShip.java) writes the kinematic driver's output into the Java pose and calls `updateBoundingBox()` ([`PhysicsFreeze.followParked`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/PhysicsFreeze.java)) — a plain field write, no native call, so the physics saving is untouched. The native body stays parked; the existing unfreeze teleport lands it on the already-correct pose. Verified against the 2.0.2 bytecode: Sable's whole sub-level pipeline runs at `ServerLevel.tick` HEAD, DT writes at `LevelTickEvent.Post`, and next tick `updateLastPose` (ungated), the cancelled `updatePose`, `ServerSubLevel.tick → updateBoundingBox` and then tracking all read the written pose. Sable's entity collision (`SubLevelEntityCollision`) also lerps the Java pose, so entities and clients meet the carriage at its true slot. Accepted side effect: `PhysicsChunkTicketManager` tickets follow the true position (the same chunks the group loads when unfrozen). Diagnose with `/dungeontrain debug seamgap-trace on` + `scripts/traingen/analyse-seamgap.py`; `[freeze.unpark]` (DEBUG) logs each resume's parked ticks and healed body lag, `[reanchor]` (INFO) logs the cull→reload catch-up. **Rule for any Sable bump:** anything that reads `logicalPose()` — tracking, culling, holding-chunk placement, serialization, entity collision — sees a parked carriage where DT's driver says it is; only Rapier-vs-Rapier contact sees the parked body.

### A held (culled) sub-level cannot be snatched back by its pointer once it has moved since the last save

*DT v0.783.0 ([PR #1276](https://github.com/bh679/dungeon-train-mc/pull/1276)), verified with `javap -c` on `sable-2.0.2+mc1.21.1`.*

`SubLevelHoldingChunkMap.moveToUnloaded(subLevel, chunkPos)` (the cull) files the sub-level in the holding chunk of the chunk that failed the load check — i.e. where the sub-level **is** — but records `subLevel.getLastSerializationPointer()` on the `HoldingSubLevel`: the pointer from the **last world save**. `snatchAndLoad(pointer, uuid)` looks only in `pointer.chunkPos()`. A train group moves a chunk every few seconds, so for almost every group culled since the last save the snatch logs `Attempted to snatch sub-level … but the requested sub-level wasn't present in the holding chunk`, loads nothing, and returns normally. Sable's own reload (`collectReadySubLevels` when a holding chunk's world chunk loads) walks the chunk directly and is unaffected — which is why the bug only shows when DT asks for a group back explicitly (the lane's held-edge reload, and the remote-player wake).

`SubLevelData.getOriginLoadedChunk()` is *not* set by the holding code; `SubLevelData.pose()` (the cull-time pose) is. `SableShipyard.reloadFromHolding` therefore locates the filed chunk by probing the last-save pointer's chunk and then ±4 chunks in X / ±1 in Z around the pose through a reflective handle to the private `getOrLoadHoldingChunk(ChunkPos, boolean)` (which loads from disk when needed), and snatches with a pointer built from that chunk (only `chunkPos()` is read by the snatch). If the reflective handle is unavailable it logs a WARN and falls back to the pointer. **Re-verify the private method on every Sable bump.**

### Sable wakes a held group as soon as its chunks load — a pinned neighbour did that every 16 blocks (v0.1244.0)

*DT v0.1244.0 ([PR #1946](https://github.com/bh679/dungeon-train-mc/pull/1946)), verified with `javap -c` on `sable-2.0.5+mc1.21.1`.*

`SubLevelHoldingChunk.collectReadySubLevels` (Sable's automatic wake, run from `processChanges` every container tick) loads a held sub-level the moment `canLoadSubLevel` — every chunk under its stored bounds `isChunkLoadedEnough` — says yes. A force-loaded carriage group's physics chunk tickets travel forward with the train, so a group held **directly ahead** of a pinned one had its holding chunk loaded every 16 blocks: Sable woke it, its driver re-anchored it 16 blocks on (`[reanchor] gapTicks=160 deltaBlocks=16.000`), past the loaded chunks, and Sable culled and re-filed it on the next tick — forever, with no DT reload log at all. Groups behind the lowest pin never wake (the pins move away from them).

DT now (a) never takes trailing force-load pins from below the players' needed window, (b) keeps one group of slack above the window's front edge, and (c) vetoes the automatic wake: `SubLevelHoldingChunkAutoLoadVetoMixin` makes the private static `canLoadSubLevel` (its only caller is `collectReadySubLevels`) answer false for a train group wholly outside the window the appender holds this tick (`train/HeldGroupWakeVeto`). DT's own reloads use `snatchAndLoad`, which never calls it. The veto applies only while a player is near (a window fresh within 20 ticks); at world load, with nobody near, or during a resume hold, Sable decides as before — its own wake is how a train reappears for a player arriving from the side. **Re-verify the target and its single caller on every Sable bump.**

### A force-load ticket costs chunks, synchronously — pinning the whole train after a save froze the server (v0.1322.0)

*DT v0.1322.0 ([PR #2068](https://github.com/bh679/dungeon-train-mc/pull/2068)), from a player log on v0.1286.0.*

A sub-level holding a force-load ticket has Sable's `PhysicsChunkTicketManager.inhabitChunk` load the chunks around it, through `Level.getChunk` **on the server thread** — generating them if they are new. The #547/#622 resume/save hold (`MinecraftServerSaveMixin` → `holdAllLoadedTrains`) used to pin every visible group, and while its grace ran the trailing window targeted every visible group each tick. Because the wake veto above stands aside during a resume hold, Sable woke more held groups as those chunks loaded; they became visible and were pinned the next tick. After an autosave the player's train went from 16 to 151 pinned groups, 3.9k to 13.1k chunks, with 10 s of chunk waits. `ResumeWatchdog` then read that stall as a pause and re-armed the hold.

DT now pins on a save or resume only groups within 128 blocks of a player or not yet serialized (`TrainCarriageAppender#shouldHoldForResume`). While held, the window keeps what is already held rather than adding newly visible groups. `ResumeWatchdog` measures the **idle** gap between ticks (`ServerTickEvent.Post` → next `Pre`), so a stall inside a tick no longer counts as a resume. Repro: ride the tail to ~90 groups, pause once, then watch the next natural autosave. A `/save-all` alone shows nothing, because the groups are still held from settling.

### Sable's carriage-impact damage reads as "experienced kinetic energy" (v0.1370.0)

*DT v0.1370.0 ([PR #2139](https://github.com/bh679/dungeon-train-mc/pull/2139)), from a player log where a PlayerMob died this way.*

Vanilla deals `fly_into_wall` only to an entity gliding with an elytra. Sable reuses it: `LivingEntityMixin#sable$computeCollisionEffects` (`sable-2.0.5+mc1.21.1`) hurts any living entity whose **first sideways contact** with a sub-level it is not riding closes faster than 0.15 blocks/tick, for `magnitude * 12 - 8`. At DT's ~5 b/s train speed that deals nothing. A one-hit kill needs ~47 b/s, so the deaths come from a carriage whose pose jumps in a single tick (a spawn, unpark or re-anchor teleport).

[`SableImpactDamageGuard`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/SableImpactDamageGuard.java) treats `fly_into_wall` on an entity that is **not** fall-flying as a Sable impact. It cancels the damage for every non-player (elytra crashes stay vanilla) and logs each hit, players included, as `[DungeonTrain] [sable-impact]`. The log lists every sub-level within 2 blocks with its pose `step` (b/s; a teleport shows as a huge value), `pointVel`, or `parkedTicks`/`lag` if it is parked. Read those lines to find the spike before deciding whether players should be protected too.

### A kinematic carriage is not immovable — Rapier contacts and centre-of-mass recomputes both move it

*DT v0.810.0 ([PR #1319](https://github.com/bh679/dungeon-train-mc/pull/1319)), verified with `javap -c` on `sable-2.0.5+mc1.21.1`.*

DT drives every carriage kinematically: [`TrainTransformProvider`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) returns identity rotation and [`SableManagedShip.applyTickOutput`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableManagedShip.java) teleports the body onto that pose, zeroes its velocity and clears its queued forces. That is **not** enough to keep a carriage steady, because the correction lands once per *server* tick while `SubLevelPhysicsSystem.tickPipelinePhysics` steps physics `substepsPerTick` times inside it. Three separate paths move a carriage in that gap, and building on the train excites all three by moving its centre of mass:

1. **Gravity torque.** With the centre of mass off the pivot, the body tilts during the substeps. `updatePose` writes the tilted pose into `logicalPose()` *every substep*, and collision, tracking, networking and the renderer all read it before DT flattens it again.
2. **Centre-of-mass recompute.** `MergedMassTracker.uploadData()` is the single writer that pushes a changed centre of mass into `Pose3d.rotationPoint`, calls `updatePose`, and issues a compensating body teleport. Since the world mapping is `position + R·(voxel − rotationPoint)`, moving the pivot **translates every block in the carriage**. Deleting one side of a carriage walked the pivot half a block across ~90 recomputes, one per block broken — each one corrected after the fact by [`CarriagePivotPin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/CarriagePivotPin.java), which is a correction chasing a moving target.
3. **Rapier's contact solver.** A carriage whose collider brushes a world block (or a neighbouring carriage at a seam, or a player on the deck) is *shoved* every substep, with no pipeline call to intercept — DT teleported it back every tick, which reads as heavy jitter.

**DT's fix** — a rotation-lock flag carried on the `ServerSubLevel` instance ([`DtRotationLockable`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/DtRotationLockable.java), set when a `TrainTransformProvider` is attached, alongside the soft-freeze flag), read by four mixins:

| Mixin | Target | Effect for a locked carriage |
|---|---|---|
| `SubLevelPhysicsSystemRotationLockMixin` | `updatePose` (RETURN) | Orientation forced to identity, and `latestAngularVelocity` — which Sable derives from the pose delta and networks — zeroed |
| `RapierPipelineRotationLockMixin` | `RapierPhysicsPipeline` (string target) | Angular argument of `applyLinearAndAngularImpulse` zeroed, point-impulse `applyImpulse` cancelled, `teleport` rotation forced to identity, and the `MassData` on `onStatsChanged`'s way to `Rapier3D.setMassPropertiesFrom` swapped for [`ImmovableMassData`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/ImmovableMassData.java) |
| `ServerSubLevelRotationLockMixin` | `applyQueuedForces` (HEAD) | Native angular velocity cancelled once per substep; also triggers the one-per-body immovable-mass push |
| `MergedMassTrackerPivotFreezeMixin` | `uploadData` (HEAD, private) | Cancelled outright — the pivot never moves, so there is no compensating teleport to undo |

The load-bearing piece is **zero mass + zero inertia on the native body**. Rapier reads that as zero *inverse* mass: contacts and forces cannot change the body's velocity or turn it, while DT's per-tick velocity still moves it — which is exactly kinematic-train semantics, and the only thing that stops the contact solver. Rapier accepts it without complaint (no `Invalid position or orientation` from `updatePose`'s NaN guard). Only the **native** body sees it: `ServerSubLevel.getMassTracker()` still returns Sable's live merged tracker, so Java-side entity-vs-carriage collision (`MassData.getInverseNormalMass`) and DT's `captureInertia` are unchanged.

**Gotchas for any Sable bump:**
- `MergedMassTracker.uploadData` is **private** — a refactor that renames or inlines it silently drops the pivot freeze. `CarriagePivotPin` remains behind it as a backstop, and its `[pinCorrected]` DEBUG line with a drift materially above `1e-6` is the tripwire that the freeze stopped applying.
- The substep hook targets `ServerSubLevel.applyQueuedForces`, verified as the last per-body call before `pipeline.physicsTick(dt)` inside the `substepsPerTick` loop. Re-verify that ordering.
- Sable **re-creates `ServerSubLevel` instances** (world load, cull→reload) while DT's driver survives in `SableManagedShip`'s UUID-keyed map without `setKinematicDriver` being called again — so an instance flag alone reads as "not locked". `TrainRotationLock.isLocked` falls back to that map and caches a positive on the new instance.
- Bodies are re-created too, so the immovable-mass push is keyed on `getRuntimeId()`, not on the sub-level.

### Rapier never reports a contact on the kinematic train — player-block break-off probes for it (v0.1014.0)

Player-added carriage blocks break off when they touch another physics object; see [Train § Collisions](Feature-Train#collisions-train-blocks-vs-player-added-blocks-v010140). DT can't hear that contact from Sable:
- The train body has zero mass, so Rapier resolves each contact by pushing the other body away.
- Sable's per-block `BlockSubLevelCollisionCallback` is attached per `BlockState`, so using it would mean hooking every block type.

Instead, `PlayerBlockBreakOff.checkPhysicsContacts` probes each player block's world-space centre, corners and face centres (pushed 0.1 outward) against the plots of nearby non-train sub-levels. Two notes:
- **Placement position.** A player placement aimed at a carriage arrives in `EntityPlaceEvent` at the **plot** position, which was verified in game. `CarriagePlotResolver` maps it straight to the sub-level.
- **Re-verify on a Sable bump.** Check that the plot-position placement still holds and that `LevelPlot.getChunkMin()` (the key origin for `PlayerPlacedTrainBlocks`) is unchanged.

### Sable carries a rider outside `deltaMovement` — shed it when you teleport them off the train (v0.822.0)

A rider on a moving carriage gets the train's motion two ways, neither of them the entity's
velocity: `entity_sublevel_collision/LivingEntityMixin` keeps a per-entity
`sable$inheritedVelocity` (the sub-level's velocity in blocks per tick, applied to position on its
own and decayed at ×0.7 a tick on the ground), and `entities_stick_sublevels/ServerPlayerMixin`
re-derives a tracked rider's position from the sub-level's pose every tick. Both outlive a
teleport. Put a standing player down in a static room and they slide `0.100 → 0.069 → 0.048…`
blocks a tick — the train's speed at Sable's drag constant — with no sub-level carrying them.

Subtracting the train's velocity from `deltaMovement` cannot fix this and only removes the
player's own walking, because `deltaMovement` never held the carry. `ship.sable.SableEntityCarry.shed`
zeroes the inherited velocity (`LivingEntityMovementExtension.sable$getInheritedVelocity()`) and
drops the tracking sub-level (`EntityMovementExtension.sable$setTrackingSubLevel(null)`). For a
player the client is authoritative, so the client sheds too — `PortalSwapPacket(leftCarrier)`.
Never shed on the way *onto* the train; Sable re-engages the carry by itself. Also note
`TrainTransformProvider.getTargetVelocity()` is blocks per **second** (2.0 = 0.1/tick).
Related: a multi-second server stall leaves the client extrapolating the train while server
game-time stands still, displacing the rider along it on resume — tracked in #1335.

### Blocks placed against a carriage join its sub-level and grow its bounding box (PR #2323)

A block a player places against a moving carriage is added to that carriage's Sable sub-level, so `ManagedShip.worldAABB()` grows by a block on that side. Anything that anchors carriage geometry on the box's min corner moves with it: dimensional carriage frames did, which let a player bridging along the outside of a corridor be counted as inside it and teleported through the wall. Anchor on the shell instead: `TrainTransformProvider.getShipyardOrigin()` taken through `ship.shipToWorld`, which is the clean box corner (to within the box's sub-block lag) and never moves when blocks are added. `portal/PortalGroupOrigin` does this and falls back to the box if the shell corner lands more than 0.75 below it.

### Sable lifts a plot entity on its first tick — spawn shell decor after the contents sweep (v0.826.0)

An entity added at shipyard (plot) coordinates is moved to the carriage's world pose on its **first
tick**, not by `addFreshEntity`. The deferred entity pass used to spawn a carriage's shell/parts
decoration first and then run the contents pass, which opens with
`CarriageContentsPlacer.discardEntitiesAt` — a sweep of every non-player entity in the interior,
meant for a previous occupant's leftovers at that shipyard slot. The freshly spawned pictures, mobs,
stands and minecarts were still standing at plot coordinates and went with the sweep, the same tick,
logged as spawned and never seen. No bundled template carried an entity, so nothing shipped ever
showed it. `CarriagePlacer.applyContentsEntitiesAt` now spawns decor on every exit of the pass, after
that sweep, and logs `Shell decor: spawned N entities for variant=… pIdx=…`.

What Sable then does with the entity depends on its type
(`data/sable/tags/entity_type/*.json` in the Sable jar): `retain_in_sub_level` — armor stands, every
minecart, displays, markers, leash knots and the `wall_entities` (paintings, item frames) — stay at
plot coordinates and are drawn at the carriage pose, exactly as the shipped armor-stand contents are;
everything else (mobs, boats) is kicked to world space beside the carriage and rides along through
Sable's ordinary carry. Boats do not behave once there, which is why templates that ride the train
refuse them (`TemplateDecor.Rule.CARRIAGE`) while dimensional carriages keep them (`Rule.ROOM`).

### Zombified locks the Edible Backpacks backpack too (v0.1846.0)

**Since:** DT v0.1846.0 ([PR #2687](https://github.com/bh679/dungeon-train-mc/pull/2687)), pinning [Dungeon Totems 0.19.0](https://github.com/bh679/dungeontotems-mc/pull/22) and [Edible Backpacks 0.24.0](https://github.com/bh679/ediblebackpacks-mc/pull/18). Floors unchanged: the install is guarded.

Dungeon Totems locks a Zombified player's 27 main-inventory slots (`curse/ZombiePack`), but Edible Backpacks' `BackpackSlot` uses its own container and overrides `mayPlace`, and its pickup mixin fills the backpack directly, so the backpack stayed usable. [`compat/ZombifiedBackpackLockBridge`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/ZombifiedBackpackLockBridge.java) wires the two siblings: `EdibleBackpacksApi.setAccessLock(ZombiePack::isLocked)` (slots refuse place/pickup on both sides, pickups skip the backpack) and `ZombiePack.addPackSlots(slot instanceof BackpackSlot ...)` (the slots grey out with the pack). Slots stay visible.

**Weakness exception (v0.2057.0, [PR #2927](https://github.com/bh679/dungeon-train-mc/pull/2927)).** Potions of Weakness (drunk, splash, lingering; not tipped arrows) and the Totem of Weakness can still be taken out of the locked pack and backpack, and their slots aren't greyed; nothing new goes back in. The rule is Dungeon Totems' `ZombiePack#reachable` (0.26.0, [dungeontotems-mc#31](https://github.com/bh679/dungeontotems-mc/pull/31)), used by its `SlotMixin#mayPickup` and overlay. Edible Backpacks 0.31.0 ([ediblebackpacks-mc#26](https://github.com/bh679/ediblebackpacks-mc/pull/26)) added `EdibleBackpacksApi.setTakeOutException(BiPredicate<Player, ItemStack>)`, honoured by `BackpackSlot#mayPickup`; `ZombifiedBackpackLockBridge#installWeaknessException` sets it to `ZombiePack.reachable`, in its own try so an older sibling (e.g. a CurseForge pack pinning an earlier top-level copy; floors were not raised) keeps the plain lock.

Same change, Dungeon Totems side: curse hints on the wide effect list used to hit-test vanilla's list position, which Edible Backpacks moves above or beside its right panel, so hovering backpack items showed the Zombified cure hint. Totems now records the rows where they are drawn (`DrawnEffectRows`, via a read-only `@ModifyArg` on `renderBackgrounds`' `blitSprite` y that composes with EB's `topPos` redirect).

### PlayerMobs and the Creaking on carriages (PlayerMob 0.139.0)

**Since:** DT ([PR #3043](https://github.com/bh679/dungeon-train-mc/pull/3043)), requiring [PlayerMob 0.139.0](https://github.com/bh679/playermob-mc/pull/285) (`playermob_min_version` raised: DT reads `PlayerMobConfig.creakingHunt()` in `cheat/PlayerMobConfigCheck`, so turning it off moves a world to Free Play).

PlayerMob decides how a mob handles a Creaking by aggression (Fight/Flight) first, then reaction speed: 6-10 engage (fight, break visible pale oak wood, or dig to the heart by reaction tier), 3-5 sprint through its room into the next carriage, 0-2 hide in the room before it and slip past when the way is clear. A timid mob with Building reaction above 3 and blocks to tower with may go over the top: dig through the ceiling, walk the roof, and break back in one room past the Creaking.

Sable notes:
- All of it works in the carriage block frame (`TrainConfinement.toBlockFrame`): the heart, logs and roof are read and broken in the carriage's sub-level. Scans visit loaded chunks only and never load one (plot chunks outside the carriage don't exist).
- The carriage's stone-brick shell is normally protected as track material; only the roof route may break it, and only overhead (ceiling and roof), never at or below the mob's feet.
- The roof route stays hidden when the Creaking's room is the last in its carriage group, so a mob never tries to cross a group gap on the roof.
- The pass only runs while the mob stands on the carriage. A mob outside beside the train still resolves to that carriage's frame but stands on the world; it is left to PlayerMob's train recovery.
- Tested on a parked train (all behaviours) and a moving one (digging to the heart); the roof route on a moving train is untested.

### PlayerMob's wild-spawn items are switched off in Dungeon Train (v0.1845.0)

**Since:** DT v0.1845.0 ([PR #2684](https://github.com/bh679/dungeon-train-mc/pull/2684)), pinning [PlayerMob 0.123.0](https://github.com/bh679/playermob-mc/pull/254). The floor stays where it was: the install is guarded, so an older PlayerMob simply has no such items.

On its own, PlayerMob gives a wild PlayerMob (natural, chunk-generation or structure spawn) 2-6 random items on its first tick, drawn from the nearest real player's best material tier or below (`NaturalSpawnGear`, `GearTier`). Dungeon Train gears its PlayerMobs by difficulty tier (`difficulty/DifficultyApplier`), so [`compat/PlayerMobNaturalGearBridge`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/PlayerMobNaturalGearBridge.java) calls `NaturalSpawnGear.setEnabled(false)` at boot. Check with `/playermob naturalspawngear`: in a DT game it reports "OFF - another mod gives PlayerMobs their own gear".

### End Crystals ride the carriage they are placed on (v0.1597.0)

**Since:** DT v0.1597.0 ([PR #2401](https://github.com/bh679/dungeon-train-mc/pull/2401)), requiring [PlayerMob 0.117.0](https://github.com/bh679/playermob-mc/pull/243) (`playermob_min_version` raised: DT installs its new `RigSurfaces` seam).

**Symptom:** an End Crystal placed on carriage obsidian was left hanging in the air as the train drove off. End crystals are not in `sable:retain_in_sub_level`, so Sable kicks a crystal spawned at plot coordinates out to world space before `EntityJoinLevelEvent` fires, and nothing carried it after that. A PlayerMob riding the train could not rig crystals at all: its rig code read the carriage deck through the world, where carriage cells are air.

**Fix:**
- **Player-placed crystals:** `TrainStaticContentsCarrier.adoptPlacedCrystal` adopts a freshly placed crystal (never one loaded from disk) whose base cell, half a block under it in plot space, is obsidian or bedrock on a resident carriage. It persists the plot anchor the way placed decor is, so the crystal is re-anchored to the carriage pose every tick and synced through `CarriedStaticEntityPacket`. Logged as `adopted player-placed entity.minecraft.end_crystal at plot … on carriage …`.
- **PlayerMob rigs:** PlayerMob's `EndCrystalCombatGoal` resolves a `RigSurface` once per rig. [`compat/PlayerMobRigSurfaceBridge`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/PlayerMobRigSurfaceBridge.java) supplies the plot of the carriage under the mob: reads go through `CarriageDeck.blockInPlot`, writes land at the plot cell and are marked `PlayerPlacedTrainBlocks` (they break off against terrain), and the crystal spawns over the plot obsidian, where the adoption above picks it up. With no carriage, or on an older PlayerMob, rigs stay in the world.
- **Rig no longer interrupted:** the goal is not interruptable during BUILD/BRACE. Before, DT's `MobDigGoal` (higher priority) took the mob's move flags mid-brace and dug out its own cover, so the punch never came.

**Not covered:** PlayerMob's TNT bombing and track-bed bridging still place blocks in world space.

### Sable pushes riders out of overlapping boxes — a fence post under a trapdoor jitters (v0.862.0)

Sable resolves an entity against sub-level blocks with SAT minimum-translation pushes
(`SubLevelEntityCollision.collide`), not vanilla's swept per-axis clip. The difference shows when a
box already overlaps the entity: vanilla never clips an existing overlap, so on static ground you can
stand on a closed trapdoor laid over a fence even though the 1.5-tall post pokes 0.3125 into your
feet. On a carriage the same overlap yields a push — sideways whenever you are off-centre — which
counts as a horizontal collision, which `tryStepUp` answers by lifting you onto the post top, and
gravity drops you straight back. Eight substeps a tick of that is a visible bob that fights input.
Walls, and carpets or slabs over fences, do the same.

**Since DT v0.891.0 ([PR #1421](https://github.com/bh679/dungeon-train-mc/pull/1421)) the clip lives in the sibling mod [Sable Fence & Trapdoor Fix](https://github.com/bh679/sable-fence-trapdoor-fix-mc)** (`sable_fence_trapdoor_fix`, jar-in-jar inside DT and a required external mod on CurseForge — see [Hybrid siblings](#hybrid-siblings-dungeon-backup--sable-fence--trapdoor-fix--keep-trim)); DT's own copy of the classes below was deleted so Sable's call is wrapped exactly once. The mechanism is unchanged:

`ProtrudingShapeClip` + `SubLevelEntityCollisionShapeClipMixin` (now in the sibling; originally DT's `ship/sable/`, `mixin/`) wrap both
`getCollisionShape` calls in Sable's sweep and cut any box rising above the unit cube down to
`y=1.0` **only** when the block above rests flush on top and its bottom face covers that box's
footprint. A bare fence keeps its full post (you still stand on it at 1.5); a chain on a fence does
not cover the post so it is left alone. Results are cached per (lower, upper) shape pair; blocks with
dynamic shapes bypass the cache. Off-train collision is vanilla and untouched. The mixin targets
Sable-internal names (`remap=false`) and was bytecode-verified against `sable-2.0.5+mc1.21.1` —
re-verify on any Sable bump. This is not a general cure for the push-vs-overlap difference; any
other geometry that leaves a box inside a standing entity would still push.

### A moving carriage's ladder hauls a rider up by itself — a ship push is not climb input (v0.1143.0)

**Since:** v0.1143.0 ([PR #1809](https://github.com/bh679/dungeon-train-mc/pull/1809))

**Symptom:** step onto a ladder while the train is moving and release every key — you rise to the top anyway. Standing on the deck is fine; only a rider on the ladder (feet off the floor) is affected, and only on a ladder whose wall faces along the direction of travel.

**Root cause:** vanilla climbs when `horizontalCollision && onClimbable()` (`LivingEntity.handleRelativeFrictionAndCalculateMovement`) — the collision flag is its proxy for "the player is walking into the ladder". Sable's `entity_sublevel_collision/EntityMixin` ORs its own `subLevelHorizontalCollision` into that flag, and that one is set whenever a sub-level block's SAT push resolves a horizontal overlap. A rider standing on the deck is *tracking* the sub-level, so Sable moves their bounds with the carriage before testing — no push. A rider on a ladder is off the ground, so they are not tracking; the wall catches up with them every tick, the flag is true every tick, and vanilla climbs every tick with no input. Sable's `climbing_sub_levels` mixin only lets `onClimbable()` see ship ladders; it does nothing about the flag. Mobs on a train ladder got the same free ride, server-side.

**Fix:** `ship/sable/SableClimbPush` + `mixin/LivingEntityClimbPushMixin` (`@ModifyExpressionValue` on the method's single `horizontalCollision` read, `require = 1`, common side). Sable's `CollisionInfo` keeps the pieces apart — `horizontalCollision` (own motion clipped by world blocks), `subLevelHorizontalCollision` (the push), `preDeltaMovement` (own motion before the collide) and `firstCollisions` (push direction per sub-level, the normalised MTV) — so a ship push counts as climb input only when the entity's own horizontal motion was into the pushing block. World clips and the no-Sable case pass through unchanged; jumping still climbs. `ServerPlayer` is short-circuited by Sable's `collide`, so the server-side player stays on the vanilla path (player movement is client-simulated anyway). Verified against Sable `2.0.5+mc1.21.1` and MC 1.21.1 — re-verify the target method on any MC/NeoForge/Sable bump.

### Sable's `LevelAccelerator` sync-loads chunks on the server thread — three DT seams keep it non-loading (v0.940.0)

**Symptom:** the server thread freezes for 5 s to several minutes and the stall watchdog stack ends in
`LevelAccelerator.grabChunkFast → Level.getChunk → ServerChunkCache.getChunk (managedBlock)`. Players
report it as "frozen again" when they break or place blocks on a carriage, or as items dropping through
the train, or as a permanent hang at first spawn.

**Root cause:** Sable's `LevelAccelerator` is a cached block-state reader. Its fast path uses the
visible chunk holder, but when the chunk isn't loaded it falls back to `Level.getChunk(x, z)`, which on
the server **synchronously loads and generates** the chunk on the main thread. Train plot chunks use
Dungeon Train's expensive worldgen, so that fallback costs seconds to minutes, and when it fires inside
another `managedBlock` (forced worldgen) it deadlocks. Sable has three callers that reach it:

| Sable caller | DT seam | Since |
|---|---|---|
| `SubLevelEntityCollision.collide` (items/mobs sweeping against sub-levels) | `SubLevelEntityCollisionNoLoadMixin` flags the per-sweep accelerator `noSyncLoad` | v0.5xx, [#831](https://github.com/bh679/dungeon-train-mc/pull/831) |
| Block changes during DT's forced spawn worldgen (`postProcessGeneration` fluid ticks) | `WorldgenForceGuard` + `SableBlockChangeGuardMixin` cancel the physics hook inside a forced load | v0.513.0, [#846](https://github.com/bh679/dungeon-train-mc/pull/846) |
| `RapierPhysicsPipeline.handleBlockChange` and `handleChunkSectionAddition → VoxelNeighborhoodState.getState` (every block change in a sub-level, and every chunk section the physics ticket manager adds as the train moves) | `RapierPipelineNoSyncLoadMixin` flags the pipeline's lifetime accelerator `noSyncLoad` in its constructor. Both methods read the same `accelerator` field (bytecode-checked, sable 2.0.5) | v0.940.0, [#1509](https://github.com/bh679/dungeon-train-mc/pull/1509) |

All three route through one wrap, `LevelAcceleratorNoSyncLoadMixin`, which turns the loading fallback
into a lazily built `EmptyLevelChunk`: an unloaded neighbour reads as air, and the real state arrives
with that chunk's own block-change events when it loads. `setBlockFast` writes are deliberately left
on the loading path so no block write is ever dropped into an unloaded chunk. The Rapier class ships
in Sable's jar-in-jar, so the mixin uses a string `targets` + `remap = false` and must be re-verified
against the bytecode on every `sable_version` bump (each `new LevelAccelerator` site is counted in the
javadoc).

**What this does not fix:** the autosave stall in the same player logs is a separate cause, covered
in the next section. NeoForge's own `FluidInteractionRegistry` neighbour lookup can still sync-load
([#1450](https://github.com/bh679/dungeon-train-mc/issues/1450) item 2).


### Sable's train save waited on the disk for every write — DT drops `DSYNC` (v0.954.0)

**Symptom:** "Saving world" freezes: 5–15 s at nearly every autosave or pause, and one ~500 s autosave
on a Windows player with Distant Horizons. Stall watchdog stacks sit in native disk I/O
(`FileChannel.force0` / `write0` / `SetEndOfFile`) under
`SubLevelHoldingChunkMap.saveAll → SubLevelStorageFile.write/flush/close`.

**Root cause:** Sable saves trains **on the server thread** (`ServerLevel.save → saveAll`), unlike
vanilla chunks, which go through the IOWorker. `SubLevelStorageFile` opens its channel with
`CREATE, READ, WRITE, DSYNC`, so every header, sector and padding write blocks until the disk confirms
it, and `flush()` then `force()`s every open file. Distant Horizons writing its SQLite LOD database to
the same disk queues each of those synced writes behind its own I/O.

**DT's fix** ([#1536](https://github.com/bh679/dungeon-train-mc/pull/1536)):
`SubLevelStorageFileNoDsyncMixin` removes `DSYNC` from the constructor's open options and skips
`flush()`'s `force()` for files with no writes since the last flush. Changed files are still forced
at flush, so a completed save is on disk exactly as before. `SubLevelRegionFile` (holding chunks)
extends the class, so both file kinds are covered. What is saved, when, and what Sable moves to
holding are all unchanged; the on-disk format is byte-identical.

**Tradeoff:** writes made *outside* a save (e.g. a carriage filed to holding on chunk unload) wait in
the OS cache until the next save's flush. A game or JVM crash loses nothing; a power cut or OS crash
in that window could. Vanilla singleplayer chunk saves work the same way.

**Second step, v0.1419.0 ([#2200](https://github.com/bh679/dungeon-train-mc/pull/2200)): no sync on
autosave at all.** A 2026-10-20 sweep of 92 player logs still showed 1.7 s median (p90 2.5 s, max
6 s) per autosave for only 11-20 synced files: roughly 100 ms per `force()` on a typical drive, on
the server thread. Vanilla never syncs region files on an autosave: `ServerLevel.save(progress,
flush, skipSave)` only reaches `RegionFile.force` when `flush` is true (shutdown, Save & Quit,
`/save-all flush`); the periodic autosave, the singleplayer pause save and plain `/save-all` pass
`false`. Sable's `ServerLevelMixin` runs `saveAll` inside that same method but ignores the flag.
`ServerLevelSaveFlushFlagMixin` relays it (`SableStorageSync.shouldForce()`), and
`SubLevelStorageFileNoDsyncMixin` now leaves a changed file dirty in the OS cache on a non-flush save;
the next flush save or `close()` syncs it. DT's own in-game catch-up save
(`SableShipyard.saveSubLevelsNow`, every ~30 s on a moving train) marks itself non-flush too, since it
bypasses `ServerLevel.save`. Measured on one world: autosave 101-121 ms before, 20-38 ms after (the
sync was 55-72 ms of it); flush saves unchanged. A hard `kill -9` after autosaves reloaded the train
identically to a graceful quit. Same durability contract as vanilla chunks: only a power cut between
an autosave and the next flush save can lose train state. `-Ddungeontrain.sable.forceOnAutosave=true`
restores the sync on every save.

**Diagnosing:** `SubLevelHoldingChunkMapSaveTimingMixin` logs every holding save as
`[DT-SableSave] saveAll <dim> took N ms (flush=…; F files synced, D deferred, S unchanged skipped;
serialise a ms, write b ms, sync c ms)`: WARN above 1 s, DEBUG otherwise, so a bug report's
`debug.log` shows every save and where its time went (serialising live sub-levels, gzip + file
writes, or `force()`). `SubLevelSerializerTimingMixin` supplies the serialise figure. If saves still
run long with `sync 0 ms`, the remaining cost is serialising never-saved groups and gzip; the next
step would be moving the writes off the server thread ([#1508](https://github.com/bh679/dungeon-train-mc/issues/1508)).
All three Sable mixins target Sable's own classes and must be re-verified on every `sable_version` bump.


### `handleBlockChange` also reads each neighbour straight through the `ServerLevel` — a second non-loading seam (v0.1004.0)

**Symptom:** the same freeze class as the section above, on a build that already has
`RapierPipelineNoSyncLoadMixin`: a player log at DT 0.994.0 shows a 35 s stall plus five more of 5 s,
every stack ending in `RapierPhysicsPipeline.handleBlockChange:395 → ServerLevel.getBlockState →
ServerChunkCache.getChunk (managedBlock)`, triggered by a fluid tick in `LevelChunk.postProcessGeneration`
setting a block on the edge of a sub-level plot chunk.

**Root cause:** inside the six-neighbour loop of `handleBlockChange`, the statement after the
accelerator read (`VoxelNeighborhoodState.getState`, covered by v0.940.0) calls
`level.getBlockState(neighbourPos)` **directly** on the `ServerLevel` to fetch the neighbour's physics
data. On a server that is `getChunk(FULL, true)`: a synchronous generation when the neighbour chunk isn't
loaded. Bytecode of `sable_rapier-1.21.1-2.0.5`: exactly one `ServerLevel.getBlockState(BlockPos)` call
in the method (offset 103, line 395); the second `getPhysicsDataForBlock` takes the changed block's own
`BlockState` parameter and reads no chunk.

**DT's fix** ([#1640](https://github.com/bh679/dungeon-train-mc/pull/1640)):
[`RapierPipelineBlockChangeNoLoadMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/RapierPipelineBlockChangeNoLoadMixin.java)
wraps that one call: if `getChunkNow` says the neighbour chunk is not loaded, the neighbour reads as air,
otherwise the original read runs. Same tradeoff as v0.940.0 — the unloaded chunk's voxels are not in the
scene anyway, and Sable adds them when the chunk loads. String target + `remap = false`; **re-verify
against the bytecode on every `sable_version` bump** (the javadoc records the offset/line).

**Third seam, outside Sable:** the same fluid tick also reached an unloaded chunk through NeoForge's
`FluidInteractionRegistry` — see [NeoForge 1.21.1 → Fluid interactions sync-load neighbour chunks](#fluidinteractionregistrycaninteract-sync-loads-neighbour-chunks--defer-dont-skip-v010190) (v0.1019.0).

### The fluid barrier reads carriage boxes from a per-tick snapshot, not the shipyard (v0.1573.0)

**Symptom:** the 2026-10-28 lag-report sweep's largest live stall class was fluid-spread storms in
`LevelChunk.postProcessGeneration → FlowingFluid.tick` (21 watchdog dumps, 666 s, 12 players). DT sits in
that path: `FlowingFluidExternalWaterMixin` (keeps world water and lava out of carriages) delegates every
`canSpreadTo` to `TrainFluidBarrier`, which called `Shipyards.findAll()` and `worldAABB()` per call, a list
plus a box allocation per carriage, thousands of times per promoted water chunk.

**DT's fix** ([#2383](https://github.com/bh679/dungeon-train-mc/pull/2383)):
[`ResidentCarriageBoxes`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/ResidentCarriageBoxes.java)
snapshots the resident carriages' boxes once per level per server tick into a primitive-array
`CarriageBoxIndex` (boxes grown by 2 blocks, twice the 1 block/tick top speed, plus a union box). The
barrier rejects almost every position with one bounds test; a candidate is settled against the ship's
**live** `worldAABB()`, so the answer is unchanged. The snapshot is also invalidated by the new
`Shipyard.generation()` counter, which `SableShipyard` bumps on assemble, delete and reloadFromHolding;
ships Sable loads or culls by itself appear next tick, inside the margin. Server thread only; other
threads keep the old walk. **Any new per-block "is this inside a carriage?" test should read
`ResidentCarriageBoxes.forTick(level)` rather than `findAll()`.**

### A soft-frozen body left behind its pose costs Rapier per block of gap — re-park it (v0.1004.0)

**Symptom:** the "constant" lag players describe — item pickups and the train's own movement land
late — whenever the rider is away from the train (`[mspt] near=0`): `physMs` 45–205 ms in four players'
logs. Reproduced on a headless dev server with **no player at all**: 13 carriages, 12 parked by the
soft freeze, `physMs` 3 ms at 16 blocks of body lag → 45 ms at 128 → 109 ms at 368 → 262 ms at 414,
until the vanilla watchdog killed a 60 s tick. An RCON A/B with `/dungeontrain debug physicsfreeze off`
(every body teleported per tick) dropped it to 4.5 ms flat.

**Root cause:** the soft freeze ([#646](https://github.com/bh679/dungeon-train-mc/issues/646)) parks the
native body where it was frozen while the Java pose keeps following the train (previous section). Sable's
native step turned out to cost roughly linearly in the distance between the two — the gap, not the
teleport, is what is expensive. Why Rapier charges for it is not established (a question for the Sable
author); the empirical curve is in the `PhysicsFreeze` javadoc.

**DT's fix** ([#1640](https://github.com/bh679/dungeon-train-mc/pull/1640)):
[`PhysicsFreeze.reparkIfLagging`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/PhysicsFreeze.java)
— once a parked body lags `REPARK_LAG_BLOCKS` (8) behind its pose, one park-at-rest pass teleports it onto
the pose with the freeze gate lifted for that call, and the parked position is re-based there. The
per-tick Java work the freeze skips is still skipped; the body just never drifts far. Same headless
server, five minutes: 7.6 ms tick, 5.6 ms physics, lag capped at 7.7 blocks, ~800 re-parks. The `[mspt]`
line now carries `activeTracked/activeEntity/activeSettling/frozen/maxBodyLag/reparks/reanchors` so a
slow-physics report can be attributed from the log. Repro recipe: `./gradlew runServer` in a worktree
with RCON enabled — the train bootstraps and runs with nobody aboard, so `[mspt]` samples appear every
2 s in `debug.log`.

### PlayerMobs wedged on carriage doors — the reflex now assumes the train axis and probes when stuck (v0.886.0)

**Since:** DT v0.886.0 ([PR #1414](https://github.com/bh679/dungeon-train-mc/pull/1414)) requiring [PlayerMob 0.98.0](https://github.com/bh679/playermob-mc/pull/201). The behaviour lives in PlayerMob's `neoforge/compat/TrainDoorReflex`; DT only raises the floor.

**Symptom:** an echo marching the train stood against a closed corridor door for good. Vanilla's `DoorInteractGoal` never fires on a Sable carriage (it inspects nav path nodes + world collision, and the carriage blocks live in the sub-level frame), so PlayerMob has its own per-tick door reflex. That reflex decided which door was "in the way" from the mob's own displacement — and shoving a closed door produces no progress along the door's axis but a small slide *along* the panel, which re-latched the heading to the panel's axis. A closed door does not obstruct travel along its own panel, so the reflex went idle with the mob wedged. A mob that stalled before ever moving never got a heading at all.

**Fix (PlayerMob):** while a march goal is driving, doors are judged against the **train axis** (carriages run along X; rotation is locked to identity, so sub-level and world axes agree) — X-facing corridor doors are opened ahead of the mob and Z-facing side doors are left alone. Off a march, a decayed displacement heading applies (a one-tick panel slide can't flip it). If the mob still makes no headway for ~1.5 s (progress measured in the carriage frame, like the dig reflex), it **probes**: toggles the nearest train-axis-blocking door, toggles it back on the next strike, then moves to another door, with growing pauses so nothing flaps; the probed door is pinned so the reflex can't undo it. The probe is withheld at the forward group edge, where the mob is waiting to leap the gap. Set `debugSpawnLog=true` in `playermob.properties` for `[DoorReflex]` / `[DoorProbe]` / `[DoorStuck]` / `[Objective]` server-log traces.

**Still open:** a mob can stall *inside* a doorway whose next cell is **carpet** (the narrative room, a brown-carpet room) with the door open and the path live — toggling the door does nothing, so this is Sable's sub-level collision/step-up or seam navigation, not door state. Door-only seams clear after one probe. Tracked on the board; the `[DoorStuck]` trace prints the 3×2×3 block neighbourhood for repro.

### A PlayerMob is an Exposure camera holder — the shot is rendered by the gifting player's client (v0.1146.0)

**Since:** DT v0.1146.0 ([PR #1813](https://github.com/bh679/dungeon-train-mc/pull/1813)), requiring [PlayerMob 0.106.0](https://github.com/bh679/playermob-mc/pull/220) (`playermob_min_version` raised: DT calls its new `PlayerMobPickupHooks`, the stack-carrying `GiftObserver.onPlayerGift(giver, mob, stack)` and `PlayerMobEntity.isInCombat()`).

**How a mob can take a photo at all:** Exposure captures on a *client*. `CameraItem.release(holder, stack)` sends `CaptureStartS2CP` to `holder.getServerPlayerExecutingExposure()`, whose client renders the frame from the holder entity's eyes (`CameraCaptureTemplate` → `setCameraEntity(level.getEntity(cameraHolderId))`) — the camera-stand model. [`PlayerMobCameraHolderMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PlayerMobCameraHolderMixin.java) makes `PlayerMobEntity` a `CameraHolder` whose executing player is the photo's subject (session-only `PlayerMobPhotoSubject`, within 64 blocks); with no subject set, Exposure refuses to capture, so an idle mob can never be made to shoot. It is also a `CameraOperator`, so Exposure's `HumanoidModel` mixin poses its arms around the viewfinder on every client once the server sends `CameraInHand#createSyncPacket()` (and `ActiveCameraRemoveS2CP` when the camera comes down).

**Traps hit on the way:**
- `CameraHolder` and `CameraOperator` are injected interfaces whose non-trivial **defaults throw** — override all of them, including `getExposureCameraOperator()` (called from `onShutterOpen`; crashed the server mid-shot) and the three operator methods.
- Nothing ticks a mob's held item: DT calls `cameraItem.tick(holder, stack)` itself until the shutter closes. `release()` puts the frame on the stack **synchronously**, and Polaroid's `InstantCameraItem.tick` prints any frame it finds as a dropped `ItemEntity` — which DT's burn-on-drop rule ignites — so the frame is taken off `photograph_frame` right after `release()` and before every tick, into the same pending data `DisposableCameraEvents` uses for players.
- `Photographer(holder)` names a non-player by entity type (`playermob:player_mob`); the frame is re-credited to the mob's display name through `Photographer.CODEC` before it is stored (also what the burn read-out and the Discord title show).
- `getPlayerAwardedForExposure()` is empty: the subject would otherwise receive Exposure's "frame exposed" stat and advancement for a photo it did not take.
- `EntityJoinLevelEvent` fires *inside* `spawnAtLocation`, so a mark on the returned entity is too late; `EchoDropCreditMixin` opens a `PlayerMobDrops` scope around a PlayerMob's `spawnAtLocation` instead, and the photo goal's own toss carries an entity flag. Either (or a PlayerMob thrower) exempts the drop from ignition.

### A PlayerMob's friend-pair companion skips `finalizeSpawn` — DT names it through the spawn seam

**Since:** DT ([PR #1639](https://github.com/bh679/dungeon-train-mc/pull/1639)), built against [PlayerMob 0.100.0](https://github.com/bh679/playermob-mc/pull/205). `playermob_min_version` was deliberately **not** raised.

**Symptom:** when two PlayerMobs boarded together, the second one had no nameplate. PlayerMobs are named by Adventure Item Names' `Mob.finalizeSpawn` mixin (`NameComposer.applyMobName`). On a DT (`EVENT`) spawn, PlayerMob rolls a 10% random friend inside the leader's `finalizeSpawn` and builds it with `EntityType.create` + `addFreshEntity`. That **skips `finalizeSpawn`** on purpose, so pairs never chain. As a result, AIN never saw the companion.

**Fix:** PlayerMob fires `PlayerMobSpawnHooks.SpawnObserver#onCompanionSpawned(companion, leader)` just before the companion is added. [`PlayerMobSpawnBridge`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/PlayerMobSpawnBridge.java) overrides it to run the same `applyMobName` call, so AIN's chance, category and colour config still apply. On an older PlayerMob the default method is never called, so the companion stays unnamed as before, with no crash. Friend-echoes are titled "Echo of X" by PlayerMob and are unaffected.

**Also skipped:** anything else DT does only in `PlayerMobGroupSpawner#spawnPlayerMob` (difficulty gear, the `dungeontrain_contents_pidx_*` tag, persistence) never reaches the companion either. This seam is the place to add it.

### PlayerMob spawns pick a clear floor cell in Sable shipyard coords (v0.1323.0)

**Since:** DT v0.1323.0 ([PR #2069](https://github.com/bh679/dungeon-train-mc/pull/2069)).

**Symptom:** DT's group, behind-the-player and Death/Love Note echo spawns dropped the PlayerMob on the carriage's interior floor centre without checking it. A contents template with a log, table or pillar there spawned the mob inside the block, where it suffocated.

**Fix:** [`CarriageSpawnSpot`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/CarriageSpawnSpot.java) walks the interior floor outward from the centre in square rings and takes the first cell where the PlayerMob's bounding box passes `level.noCollision`. When the floor cell itself has collision (a carpet or slab), it tries one block up. The check runs against the carriage's **shipyard** position. Sable plot blocks are real level blocks there, so the vanilla collision query sees them (verified in-game: `spruce_log` and carpet centres were all detected). If the floor is full, the group spawn tries the group's other enclosed carriages and otherwise logs `no room`. The behind spawn skips. The echo defers, so the note stays pooled and retries, and `/dtechotest` names the reason. Off-centre picks log at DEBUG (`Spawn spot: centre … blocked (<block>)`).

**Not covered:** the friend-pair companion PlayerMob places beside its leader (see above). It lands at the leader's now-clear spot.

### `worldAABB()` lags `logicalPose()` by one tick — mirror through the pose

**Since:** v0.875.0 ([PR #1402](https://github.com/bh679/dungeon-train-mc/pull/1402))

**Symptom:** a portal puppet (a twin-side mob drawn on the carriage, or vice versa) sat a constant fraction of a block off its floor, and the "snap to the corridor floor" that hid it drew anything on a stair or trapdoor a block too low. Measured live: the box-derived carriage origin, taken into plot space, was exactly **−0.100** off an integer on every pair — one tick of train motion, constant, not jitter.

**Root cause:** `SableManagedShip.worldAABB()` reads `subLevel.boundingBox()`, which Sable refreshes from the *previous* pose; every transform (`worldToShip`, `shipToWorld`, the rider carry) reads `logicalPose()`. The corridor origin handed to the portal tick comes from `bb.minX()`, so anything that mixes that origin with a pose-based transform inherits the one-tick gap.

**Fix (puppets only):** `PortalPuppets.poseAligned` takes the box-derived origin into plot space, rounds it to the block grid the corridor is stamped on, and lets the pose put it back — the origin then moves with the pose and only the pose, and the floor snap is gone. The residual it removed is logged once per pair (`snapped to plot grid — residual (…)`); a value near ±0.5 would mean a corridor not on the grid. The swap and facing logic still use the box frame with `SWAP_HYSTERESIS` sized for it.

### Puppet motion: a packet sets a target, the client tick moves

**Since:** v0.875.0 ([PR #1402](https://github.com/bh679/dungeon-train-mc/pull/1402))

A still puppet was fine; a walking one stuttered. The server pose was applied when its packet arrived — at an arbitrary point inside a client tick — while render interpolation measures from the tick's start, so the puppet leapt forward by the elapsed fraction and then back when the tick rolled over. Vanilla never does this: a tracked entity's move packet only records a target and `LivingEntity.tick` advances `xo → x` over `lerpSteps = 3`. Puppets now do exactly that in `ClientTickEvent.Post`. Not a Sable issue, but the same lesson as Sable's `renderPose(partialTick)` (verified = `lerp(lastPose, logicalPose)`): anything drawn against the carriage must interpolate in phase with the carriage.

### A player in the twin is 140 blocks from the train — vanilla despawns the carriage side

**Since:** v0.875.0 ([PR #1402](https://github.com/bh679/dungeon-train-mc/pull/1402))

**Symptom:** summon a horde in the portal carriage, walk into the twin, and every mob is gone within one tick — no death, no drops, nothing in the save. Puppets vanished 60 ms after the swap.

**Root cause:** not culling. The pair's group stayed resident under its `PORTAL_ROOM` hold and `ContentsDespawnController` swept nothing. `Mob.checkDespawn` discards a non-persistent hostile the tick the nearest player is more than 128 blocks away, and the twin sits at y ≈ −61 under a train at y ≈ 79 (`[despawn] … distSq=20454`). `protectStructureOccupants` already defeated the rule for the twin and room (`PortalOccupants` + `PortalDespawnEvents` → `MobDespawnEvent.DENY`), but the structure box cannot see the carriage — it is on the train.

**Fix:** both corridors of every walked pair are registered with `PortalOccupants` each tick, so the carriage side gets the same 400-tick grace. Mobs in *other* carriages still despawn while a player is in the room — same as walking 130 blocks down the train; DT's own contents mobs are snapshotted regardless. Board item filed to decide whether a player in a room should count as "on the train".

### A sub-level's biome is frozen at assembly — a carriage born in the Nether stays "Nether" (v0.920.0)

**Since:** v0.920.0 ([PR #1467](https://github.com/bh679/dungeon-train-mc/pull/1467), [#1448](https://github.com/bh679/dungeon-train-mc/issues/1448))

**Symptom:** a player placed a bed inside a carriage well after the train had left the Nether band and it exploded with `badRespawnPoint`, ending a one-life run.

**Root cause:** Sable gives every sub-level plot **one biome, chosen once at assembly** from the world biome under the ship's spawn pose (`ServerSubLevelContainer.createSubLevel` → `plot.setBiome`). Every block of that plot reports it for the plot's whole life. A carriage appended while the train is in the Nether core is therefore an `IS_NETHER` plot forever — and `BedBlockMixin`, which explodes beds by the baked biome at the bed's block position, saw "Nether" 1,000 blocks into the overworld. The same holds for End-core-born carriages.

**Fix:** anything biome-gated *aboard* must not trust `level.getBiome(plotPos)`. `BedBlockMixin` now resolves the carriage (`Shipyards.of(level).findAt(pos)`) and samples the parent world at `ship.shipToWorld(pos)` — the bed follows where the train actually is. Ground beds are untouched (`findAt` is `null` off-plot). Other readers of a carriage block's baked biome (mob-spawn biome checks inside carriages, grass/foliage tint on carriage blocks) inherit the same stale value; none are lethal and none are changed here.

### Raw section writes leave a chunk's light stale — stamp it, don't recompute (v0.930.0)

Every band that rewrites terrain after generation (End erosion, chuncks slices, the upside-down mirror, the spheres carve) writes through `LevelChunkSection.setBlockState(…, false)`, the Sable-safe path that bypasses `LevelChunk.setBlockState` and therefore the light engine. The chunk keeps the sky light computed for the terrain it *used* to have: anything that was underground before the rewrite stays dark when it ends up in open air. The spheres band ([PR #1484](https://github.com/bh679/dungeon-train-mc/pull/1484)) is the first band to fix this, and it does so without a light pass: [`SunlitChunks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SunlitChunks.java) hands the engine a full-daylight `DataLayer` per sky section through `queueSectionData` — the call the chunk loader uses for saved light — and resends the chunk two ticks later so a first send to a player can't beat the light thread. Block light is untouched. The stamp is band-agnostic; the other three bands could take it in one line each. Riding the moving train through the band was verified headless (dedicated server + auto-joined client, four rides): carriages carry the rider through, the corridor is preserved as bed + rails only, and tick time stays where the resident carriage count puts it.

### Sable never cancels carriage section rebuilds on logout — DT closes them at level teardown (v0.1094.0)

**Since:** v0.1094.0 ([PR #1744](https://github.com/bh679/dungeon-train-mc/pull/1744))

**Symptom:** a rare client crash a moment after leaving a world, reported as `Batching sections`: `NullPointerException … "container" is null` in `SectionCompiler.handler$…$sable$preCompile` on a chunk-render worker. It looks like a mid-ride crash, but the log shows the disconnect first; the crash screen only appears once the title screen is up.

**Root cause:** `LevelRenderer.setLevel` cancels the rebuild tasks of the sections it owns (`ViewArea.releaseAllBuffers` → `RenderSection.reset` → `cancelTasks`). Sable's sub-level sections (`VanillaChunkedSubLevelRenderData`) schedule their rebuilds on the same dispatcher but live outside the `ViewArea`, and Sable only closes them through `removeSubLevel` — never on logout. A task still waiting on a worker runs after the world is gone. It fails first in Sable's `dynamic_directional_shading.SectionCompilerMixin`, which reads the global `Minecraft.getInstance().level`; with that guarded, the same task fails in vanilla's `SectionOcclusionGraph.onSectionCompiled`, whose graph was reset at teardown. A train keeps about 20 carriages rebuilding next to the player, so DT raises the odds without causing the bug.

**Fix:** `mixin/client/LevelRendererSubLevelTeardownMixin` closes every sub-level's render data at the HEAD of `LevelRenderer.setLevel` when the outgoing level is replaced or cleared — the same `SubLevelRenderData.close()` Sable's `ClientSubLevel.onRemove()` calls. `RebuildTask` re-checks `isCancelled` after compile and before `setCompiled`, so a cancelled task is dropped at whichever stage it has reached. `mixin/client/SectionCompilerNoLevelGuardMixin` skips a compile that starts with no client level, covering the instant between `Minecraft.level = null` and `setLevel`. Use `this.level` in that hook, not `Minecraft.level`, which is already null on a disconnect.

**Reproducing:** the natural race is rare (40 forced disconnect/reconnect cycles on unpatched code did not hit it). Holding every `RebuildTask` 400 ms across the disconnect crashes an unpatched client on the first cycle; every surviving task is at Sable plot coordinates. With the fix, 17 cycles ran clean and all 132 held tasks woke cancelled.

**Not exercised:** a real dimension change, single-player leave, and the Sodium render path. Both mixins can be removed once Sable tears its render data down upstream.

### A block changed inside Rapier's step re-enters Rapier and freezes the server — DT defers it (v0.1242.0)

**Since:** v0.1242.0 ([PR #1945](https://github.com/bh679/dungeon-train-mc/pull/1945)). Affects Sable 2.0.5 and 2.0.6.

**Symptom:** the server thread stops for good, at 0% CPU. `[DT-StallWatchdog]` reports the same tick forever, the game freezes, and only `kill -9` stops a dedicated server because shutdown waits on the server thread. A frozen game cannot upload logs, so players never report it. It hit 2 of 4 fresh boots of one test world.

**Root cause:** `Rapier3D.step` (native) holds Rapier's world `RwLock` while it calls back into Java. When a carriage hits a block with Sable's FRAGILE property (glass, ice, non-persistent leaves) at 4 m/s or more, Sable's `FragileBlockCallback.onHit` breaks it from inside that callback. The resulting `setBlockState` reaches `RapierPhysicsPipeline.handleBlockChange`. If that state, or a neighbour's new shape, needs a voxel collider Rapier has not built yet, `Rapier3D.newVoxelCollider` takes the same lock on the same thread and waits forever. `jstack` only shows the thread RUNNABLE in the native method; `sample <pid>` shows `std::sys::sync::rwlock::queue::RwLock::lock_contended` → `semaphore_wait_trap`.

**Fix:** `mixin/SubLevelPhysicsStepColliderDeferMixin` wraps the one `PhysicsPipeline.physicsTick(D)V` call per substep in `SubLevelPhysicsSystem.tickPipelinePhysics` in a forced `ColliderBatch` scope (`ColliderBatch.callForced`). Inside the scope, `SubLevelPhysicsBlockChangeBatchMixin` records the changed section instead of pushing it to Rapier. The scope's exit re-uploads the section after the step has returned and released the lock. This covers every callback that sets a block mid-step, not only the fragile one. The scope is forced, so the `colliderbatch off` A/B kill switch cannot re-open the deadlock. A deferred collider is stale for the rest of one substep.

**Observing it:** `[mspt] … stepDeferred=` (the last field) counts in-step block changes deferred per window. A non-zero value means the path fired and was handled. Every patched test run showed it, and none froze.

**Re-verify on a Sable bump:** `tickPipelinePhysics` must still contain exactly one `physicsTick` call. Report the re-entry upstream; the mixin can go once Sable stops changing blocks inside the step.

### Train wind shelter and weather render under Sable and Iris (v0.1407.0, v0.1408.0)

The wind's shelter test (`client/wind/WindVisualShelter`, cached per block per tick by `AmbientWind`) is what keeps streaks, drifting particles and the close snowflakes out of carriage interiors; particles are checked at their own world position, so a campfire inside a moving carriage smokes straight up while one beside the track blows downwind. The rain slant is a per-vertex shear inside `LevelRenderer.renderSnowAndRain`, not a matrix push, so the Nether/End band mixins that cancel that method cannot leave a pose unbalanced, and Iris's weather pass (verified with Complementary, which reads `gl_Vertex`) draws the same leaned sheets. The snow scroll captures vanilla's `d0`/`d1` half-axis locals with `@Local`; if another mod reshapes the method so they are no longer a unit axis, the snow is drawn as vanilla draws it.

### Rain lean under Complementary (Iris): faint sheets and the pack's own sway (v0.1414.0)

[PR #2192](https://github.com/bh679/dungeon-train-mc/pull/2192). "Rain doesn't work under that shader" was a legibility problem, not an Iris routing one. Iris 1.8.14 only brackets `LevelRenderer.renderSnowAndRain` (sets the RAIN_SNOW phase and flips the depth mask) and Sodium leaves it alone, so `LevelRendererWeatherSlantMixin`'s per-vertex shear reaches Complementary's `gbuffers_weather` through `gl_Vertex` unchanged. What hid it:

- **On macOS Complementary compiles out `IMPROVED_RAIN`** (`!defined MC_OS_MAC`) and draws the vanilla sheets with `color.a *= rainTexOpacity`, where `rainTexOpacity = 0.25` at the default `WEATHER_TEX_OPACITY`. One pass is a quarter as opaque as vanilla. Windows gets the screen-space rain path instead (data buffer, `gl_Position.z = 0`); untested.
- **`WAVING_RAIN` (default on)** adds its own vertex shear, `position.xz += eyeBrightnessM2 * (0.4*y + 0.2) * vec2(sin(t*0.3)+0.5, sin(t*0.5)*0.5)`: a slow sway of up to ~0.6 blocks per block of height, as large as DT's vanilla lean cap. Near the wind's start the push-scaled lean (~0.28 at 29k blocks past it) sat inside that sway and read as straight-down rain.

The fix is DT-side and shader-only (`GraphicsCapabilities.shaderPackActive()`, sampled per client tick in `AmbientWind.set`): under a pack any wind leans the rain at least 0.7 per block of height, rising with the push (2.5x the vanilla rate) to a cap of 1.0, and while it leans the rain batch is drawn three times. After vanilla's `BufferUploader.drawWithShader` (which leaves the batch in the still-bound `PARTICLE` immediate buffer) the mixin redraws that buffer twice more through the same shader, each pass 0.35 blocks further downwind, with no re-upload. Snow is never redrawn and the no-shader path is unchanged. The pack's sway cannot be steered from the mod (no custom-uniform API in `IrisApi` v0); cancelling it exactly would need Iris's frame clock and the pack's option file, so it is out-leaned instead.

### Reload-from-holding returns a group at its cull-time pose (v0.1568.0, PR #2378)

Sable restores a held sub-level exactly where it was culled. The train has moved on since, so a group that comes back after a player walked back along the train and returned later surfaces on top of the carriage that player is now standing in. Sable's tracking tick (`ServerLevel.tick` HEAD) then sends every client that stale pose, the client's collision latches the player onto the overlapping floor, and DT's kinematic ticker re-anchors the body to its true slot one tick later (`LevelTickEvent.Post`), carrying the player six to eight carriages forward (three reports on 0.1547.0).

**Fix:** [`TrainCarriageAppender.settleReloadedGroup`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainCarriageAppender.java) runs the driver's `nextTransform` + `applyTickOutput` in the tick the group surfaces, for DT reloads (`adoptReloadedGroup`) and for groups Sable restores on its own (`adoptResurfacedGroups`). The Rapier body already exists at that point (Sable adds it synchronously on `onSubLevelAdded`), so the teleport lands before the next HEAD sync and no client ever sees the stale pose. Player logs carry the settle as `[reload-settle] anchor=N movedBlocks=…` on the jitter logger; dev logs also show the matching `[reanchor] deltaBlocks=` line. The #547 resume hold covers only pause/resume and never fired for this trigger.

## BetterNether: New Dawn — required worldgen dependency (v0.936.0)

[PR #1501](https://github.com/bh679/dungeon-train-mc/pull/1501) makes **BetterNether: New Dawn** (Reijin2312's MIT NeoForge continuation of BetterNether; the official build is Fabric-only on 1.21.1) a required dependency, with its libraries **BCLib**, **WorldWeaver** and **WunderLib** (same `*-neoforge` slugs on Modrinth and CurseForge). All four are pinned ON in both modpacks. Things learned wiring it in:

- **WorldWeaver injects BetterNether biomes into the vanilla Nether preset**, not just the live Nether source — `MultiNoiseBiomeSource.createFromPreset(NETHER)` returns BetterNether biomes too. DT's vanilla bands build their source from `MultiNoiseBiomeSourceParameterList.knownPresets()` filtered to `minecraft:`.
- **WorldWeaver also injects BetterNether ores into the vanilla Nether biomes.** `biome_modifications/default_ores.json`, `ruby_ore.json` and `ruby_ore_dense.json` add cincinnasite, ruby, lapis and redstone ores to nether_wastes, crimson/warped forest, soul sand valley and basalt deltas. The Nether band's core runs its biome's live feature list, so the vanilla-style bands were full of BN ores (14,396 BN ore blocks in one 432-chunk core). Since [PR #1538](https://github.com/bh679/dungeon-train-mc/pull/1538), `NetherCoreFeatureFilter` lets a `minecraft:` core biome place only `minecraft:` and `dungeontrain:` features. Rejected features are skipped before they take a seed index. BetterNether core biomes and structures are unaffected. The real Nether dimension still gets the BN ores.
- **The overworld biome source is NOT replaced**, so `MultiNoiseBiomeSourceMixin`'s instance gate keeps working; the End band's live End source sampling is also unaffected (verified from region files).
- **Dedicated servers (fixed in [PR #1548](https://github.com/bh679/dungeon-train-mc/pull/1548)):** with `config/wover/main.json` → `server.force_default_world_preset` at its default `true`, WorldWeaver's `DedicatedServerPropertiesMixin` replaces **every** `level-type`, explicit or not, with its own `wover:normal`. When `level-type` is missing, it also writes `level-type=wover\:normal` into server.properties. Before #1548, every new DT server world therefore got the vanilla overworld (no y=32 floor or DT bedrock layer) and BetterX Nether/End, and the `dungeontrain:dungeon_train_*` floor presets couldn't be chosen. The bands still worked, because they only check `Level.OVERWORLD`. [`DedicatedServerPropertiesLevelTypeMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/DedicatedServerPropertiesLevelTypeMixin.java) is server-only and a `@ModifyArg` at priority 2000, so it runs after WorldWeaver's. It applies [`ServerLevelTypePolicy`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/ServerLevelTypePolicy.java): a `dungeontrain:*` level-type is kept, an unset / `minecraft:normal` / `wover:normal` one becomes `dungeontrain:dungeon_train`, and anything else is left to WorldWeaver. Look for `[DT-LevelType]` in the server log. Existing worlds keep the preset baked into their `level.dat`. To check, decode `level.dat` → `WorldGenSettings.dimensions."minecraft:overworld".generator.settings`.
- **Create World:** WorldWeaver changes the default preset in `openFresh` / `WorldCreationUiState.<init>`, both before DT's `CreateWorldScreenDefaultPresetMixin` (`<init>` TAIL), so Dungeon Train stays default-selected.
- **First launch:** WorldWeaver would show a one-time "Welcome to BetterX" screen plus an updates screen, and check for new versions (`config/wover/client.json` → `did_present_welcome_screen`, `check_for_new_versions`). Since v0.939.0 ([PR #1507](https://github.com/bh679/dungeon-train-mc/pull/1507)) DT cancels `VersionCheckerClient.presentUpdateScreen` with the client mixin `mixin/wover/WoverStartupScreensMixin`, so neither screen appears and the version check never runs. `did_present_welcome_screen` therefore stays `false`; that's expected. It no longer blocks `--quickPlayMultiplayer` auto-join in headless harnesses. WorldWeaver's experimental-settings warning is a separate hook and is unaffected. Since v0.1064.0 ([PR #1711](https://github.com/bh679/dungeon-train-mc/pull/1711)) the cancel is behind the client config key `dungeontrain-client.toml` → `[betterX] suppressStartupScreens` (default `true`); set it `false` to get WorldWeaver's screens and version check back. It runs at the title screen, before any world exists, so it cannot be a per-world choice.
- **BCLib's "incompatible world" prompt (v0.1064.0, [PR #1711](https://github.com/bh679/dungeon-train-mc/pull/1711)):** when a save's recorded BetterX patch level is behind (or missing), `DataFixerAPI.fixData` opens `ConfirmFixScreen` and waits for Proceed. `mixin/bclib/BclibFixPromptMixin` answers it automatically (proceed, no whole-world backup) **only for Dungeon Train worlds**; any other save gets BCLib's own prompt. Before #1711 it auto-answered every save, including plain BetterNether/BetterEnd worlds. The check runs before the world opens, so it reads the save's `level.dat` (`world/DungeonTrainSave`): a `dungeontrain:` overworld dimension type or noise settings means DT. `data/dungeontrain_world.dat` cannot be the signal, because DT writes it into every world it runs in. Known blind spot: the `dungeon_train_compat` (Compatible Terrain) preset stores the vanilla overworld, so those worlds get BCLib's one-click prompt. Dungeon Backup does not cover world saves (only `<gameDir>/dungeontrain` player data), so DT worlds still get no backup before BCLib patches them — the accepted trade-off for one-life runs.
- **BCLib fog:** `config/bclib/client.json` has its own Nether fog rendering (`custom_fog_rendering`, `nether_thick_fog`); no conflict seen with DT's band fog.
- Deptest **Case I** (BetterNether missing) fails with `betternether [21.0.27,)`.
- **Decoration never replaces a standing block in the Nether core (v0.1333.0, [PR #2083](https://github.com/bh679/dungeon-train-mc/pull/2083)):** BetterNether's crimson glowing woods are prebuilt trees (`betternether:trees/crimson_glow_tree_*`, stamped by WorldWeaver's `wover:template` twelve to a chunk) whose weeping-vine chains hang from shroomlight, stem and hyphae. Three writers land `betternether:wall_moss` on those chains: a second tree stamped over the first, the biome's wall-moss patches (`wover:place_block` only asks that the cell is not solid, so a vine segment beside a trunk qualifies), and a tree's own chain written through another tree's side moss. Wall moss has no sturdy underside, so on the chunk's first tick every chain beneath failed `GrowingPlantBlock#canSurvive` and popped, one item per segment: ~2 items per chunk, ~2,300 around a riding player, 55-61 ms server ticks. `worldgen/feature/StandingBlockKeep`, applied at the `WorldGenRegionFloorMixin` seam while `NetherCoreDecoration.isActive()` (a thread-local set around `NetherTransitionFeature#decorateCoreChunkWithNetherFeatures`), drops a write short of a full cube where a full block or a vine segment already stands; decoration still overwrites decoration so a chain passes through side moss. Note wall moss keeps a thin collision slab (`BlockPlantWall#getShape`), so "no collision" is the wrong test. Measured on the reported seed: 1,100 dropped items in a 640-block strip -> 62. BetterNether's own Nether is unchanged (the rule is gated to DT's pass).
- **BetterNether structures in BetterNether band cores ([PR #2643](https://github.com/bh679/dungeon-train-mc/pull/2643)):** cities, altars, pillars, pyramids, ghast hives, mega lava lakes, respawn points, gardens, portals, spawn altar ladders and jungle temples now generate in the BetterNether pass, sited by BetterNether's own code. While it sites and builds a structure, [`BandBetterNetherStructures`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/structure/BandBetterNetherStructures.java) hands it the band core's column (`getBaseColumn`), its BetterNether biome and its lava sea (`getSeaLevel`, so pyramids sit on y 67), and cities get the band's y 40 through `mixin/betternether/BetterNetherCityCenterMixin`. A seed/type/chunk hash keeps half the tries (about 2.4 per 1,000 chunks, against about 2.2 for the vanilla Nether structures in the same band). The five floor-picky types try a 5x5 grid of spots within 8 blocks (16 for jungle temples, which still need the nether jungle biome and are rare). None generate in vanilla, BoP or Deeper Dark bands. The same PR stops the band's re-targeted ore features from placing BetterNether's disabled ores (they have no registry id, so the id veto missed them), turns any disabled ore a structure places into netherrack and empties disabled items from its pre-filled containers (`compat/StructureDisabledContentCleanup`). It also disables the Cincinnasite Anvil, because city cincinnasite smelts into the forged cincinnasite that crafts it.

## BetterEnd: New Dawn — required worldgen dependency (v0.937.0)

[PR #1503](https://github.com/bh679/dungeon-train-mc/pull/1503) makes **BetterEnd: New Dawn** (Reijin2312's MIT NeoForge port; paulevs' BetterEnd is Fabric-only on 1.21.1) a required dependency. It shares BCLib, WorldWeaver and WunderLib with BetterNether (one declaration, floors `bclib_min_version` etc.). Things learned wiring it in:

- **Dev-only boot crash:** in a dev environment (`!FMLEnvironment.production`, i.e. runClient/runServer/JUnit) BetterEnd's `EndItems.ensureStaticallyLoaded` builds `DebugDataItem`s *after* item registration, and the registry freeze fails with "Some intrusive holders were not registered". Production is unaffected. DT cancels that method with `mixin/betterend/BetterEndDebugItemsMixin`.
- **`TheEndBiomeSource` is patched by both WorldWeaver and TerraBlender**, so even a freshly `create()`d instance doesn't return vanilla's layout (see *The End's biome source* below for what it does return). DT's vanilla End bands (chorus, End-city gating, biome labels) use [`VanillaEndBiomes`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/VanillaEndBiomes.java), a reimplementation of vanilla's rule (verified against the 1.21.1 bytecode). The same trap caught the BoP End piece until v0.1649.0 ([PR #2469](https://github.com/bh679/dungeon-train-mc/pull/2469)): `BopEndBiomeSource` delegated to a fresh `TheEndBiomeSource` and got BetterEnd biomes back, so the piece showed one BetterEnd biome; it now reproduces TerraBlender's End rule itself (erosion zones → its `LayeredNoiseUtil.biomeArea` per zone), see [World disintegration](Feature-World-Disintegration).
- **The End terrain density is unchanged**: vanilla band islands are block-for-block identical to pre-BetterEnd (A/B vs main). Chorus *sites* move, because added placed features shift DT's decoration-RNG feature index.
- BetterEnd also changes the real End dimension — the `dungeon_train_end` start preset and the spheres band's End spheres.
- The JUnit launcher boots the full mod set; with these mods it needs `maxHeapSize = '2g'`.
- Deptest **Case J** (BetterEnd missing) fails with `betterend [21.0.35,)`.
- **Chorus cosmetic forced off (v0.949.0, [PR #1525](https://github.com/bh679/dungeon-train-mc/pull/1525)):** BetterEnd's `generator.json` → `cosmetic.change_chorus_plant` (default `true`) swaps the vanilla `chorus_plant` / `chorus_flower` block models for its `custom_chorus_*` on the client (`BlockStateModelLoaderMixin`) and changes the flower hitbox. A model swap is global, so it restyled the chorus DT grows on the vanilla End bands. `mixin/betterend/BetterEndChorusCosmeticMixin` answers `false` from `GeneratorOptions.changeChorusPlant()`, the single getter every reader uses. Chorus is vanilla everywhere, including BetterEnd's own bands. Since v0.1064.0 ([PR #1711](https://github.com/bh679/dungeon-train-mc/pull/1711)) this is behind the common config key `dungeontrain-common.toml` → `worldgen.keepVanillaChorus` (default `true`); `false` hands the decision back to BetterEnd's own `change_chorus_plant`. It cannot be per-world: the models are chosen when they load, before any world, and the flower's hitbox must match its model on both sides, so keep client and server on the same value and restart after changing it.
- **Sampled End bands clip features at chunk borders — `endBandFeatureSpill` (v0.1073.0, [PR #1720](https://github.com/bh679/dungeon-train-mc/pull/1720)):** a BetterEnd (or BoP) End-band chunk is a real End chunk generated off-thread by `EndBandSampler` and copied onto track level. It used to be decorated inside a `WorldGenRegion` whose eight neighbours were blank throwaway chunks (`OfflineChunkSampler.regionAround`), so anything a feature wrote past the chunk edge was discarded and nothing from the neighbours' features spilled in: BetterEnd's trees, pillars, crystals and cave carves (all grown outward from an origin by BCLib's `SDF.fillRecursive`) ended in flat faces on chunk lines. The common config key `worldgen.endBandFeatureSpill` (**default `false`**, the existing look) decorates each chunk beside copies of its real neighbours' undecorated ground (`EndBandGroundCache`, shared between the sampler threads) and writes what spilled into those neighbours (`EndBandSpill`, applied by `WorldEndBandEvents`: adds only into air, carves only where the ground block they dug through still stands). Only chunks generated after enabling it change. Two things it does not touch: BetterEnd's structure-based mega lakes, mountains and bridges never appear in sampled bands (the offline sampler runs no structure starts), and a copied all-air chunk section must be rebuilt block by block — `PalettedContainer.copy()` leaves its palette resize hook on the original.
- **Vanilla End patches in the BetterEnd band — `endBandBetterEndOnly` (v0.1141.0, [PR #1807](https://github.com/bh679/dungeon-train-mc/pull/1807), closes [#1785](https://github.com/bh679/dungeon-train-mc/issues/1785)):** WorldWeaver's End map (`wover:end_biome_source`) keeps vanilla's End biomes beside BetterEnd's — about two fifths of it — and vanilla `end_barrens` / `small_end_islands` place no features at all, so the band copied them faithfully as flat bare end stone beside lush BetterEnd islands. A region-file census of a fresh 0.1126.2 world put 20 of 21 bare band chunks on those two labels (BetterEnd-labelled chunks were 398 vegetated to 1 bare); swallowed decoration exceptions, `isSampling()` re-entrancy, the ground cache and the world preset were all ruled out. [`EndBandBiomeRemap`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/EndBandBiomeRemap.java) wraps the live End source for BetterEnd-style samples only: the four vanilla land biomes become a `wover:is_end/land` biome and `small_end_islands` a `wover:is_end/small_island` one, picked per End quart by seed-stable jittered Voronoi cells (64 quarts) so replacements come in coherent clumps. `OfflineChunkSampler.Workspace` carries the biome source so noise fill, surface rules, carvers, the spill ring and in-sample lookups all read it, and `EndCoreBiomes` resolves the display label through the same instance, so label, surface and decoration agree. The real End dimension, BoP passes and vanilla passes are untouched. Common config key `worldgen.endBandBetterEndOnly` (**default `true`**); only chunks generated after the change are affected, so an existing world keeps its vanilla patches next to remapped new chunks. Headless A/B on the zone the bare chunks were found (seed 424242, X 36272–36719, Z −16..207, 392 chunks): vanilla-labelled chunks 144 → 0, bare 53 → 2 (BetterEnd ice starfield fragments), ore-only 2 → 0; a twin run differed in 0 chunks. Two traps: WorldWeaver tags vanilla `minecraft:small_end_islands` **into** `wover:is_end/small_island` at runtime (the jar's tag file lists three BetterEnd biomes, the registry tag four), so the pools drop `minecraft:` ids or they map vanilla to itself; and BetterEnd injects flavolite / thallasium / ender ore into vanilla End biomes, so a census counting any `betterend:*` block as "decorated" hides vanilla chunks — `scripts/endband/count_decorations.py` (branch `dev/endband-decoration-ab`) classes those `ore-only` and reports `vanilla_end_quarts` from the section biome palettes.
- **Spill is scoped to its own pass, re-lit once per tick, held one per neighbour (v0.1095.0, [PR #1745](https://github.com/bh679/dungeon-train-mc/pull/1745)):** an `EndBandSpill` carries the pass it was sampled for and the chunk it came from. `WorldEndBandEvents#writeSpill` only writes a spilled cell into a column whose `WorldGenCycle#endSourcePassAt` is that same pass (`EndBandSpill#ownedBy`) — a spill holds blocks from its own pass's End offset, so across a joined seam of two sampled End looks it would otherwise land as the wrong half of another pass's feature. Chunks that spill is written into are collected and re-lit/resent once at the end of the tick instead of once per neighbour (headless A/B on a 320-chunk strip: 631 → 256 relights), and spill waiting for a chunk is held one per neighbour in `EndBandSpillWaiting` (a re-sampled neighbour replaces its earlier spill). Known and open: with spill on, two fresh same-seed worlds are not block-identical in part of a joined seam ([#1746](https://github.com/bh679/dungeon-train-mc/issues/1746)).

### Mod enchantments are disabled (v0.1331.0)

[PR #2081](https://github.com/bh679/dungeon-train-mc/pull/2081) makes every non-vanilla enchantment unobtainable. Today there are four: BetterNether's `obsidian_breaker` and `ruby_fire`, and BetterEnd's `resonance` and `end_veil`. No other mod in the modpack adds one. They stay **registered**, because removing a registry entry fails every tag that names it (BetterNether puts its two in `#minecraft:curse` and `#minecraft:double_trade_price`) and the mods look them up from code. DT closes each way in instead:

- **Enchanting table and librarians:** `data/minecraft/tags/enchantment/in_enchanting_table.json` and `tradeable.json` are additive (`replace: false`) and use NeoForge's tag `remove` list, with `required: false` so that a mod update dropping an enchantment can't break the tag. Only `resonance` was actually in these tags. DT's own rollers (`ContainerContentsRoller`, `DifficultyApplier`, `TradeGearScaler`) read `#in_enchanting_table`, so the same files cover them. Mob spawn gear and villager gear trades use vanilla-only tags.
- **Loot:** `StripDisabledItemsLootModifier` strips any non-`minecraft:` enchantment, applied or stored, from every loot table. This matters because `enchant_randomly` with no `options` draws from the whole registry. A book left with nothing stored is dropped.
- **Creative:** `DisabledModContent.isDisabledItem(ItemStack)` flags an enchanted book that stores only disabled enchantments, so `DisabledModCreativeTabs` hides those books from tabs and search.
- **Guard:** `event/NonVanillaEnchantmentCheck` logs a WARN at server start for any non-vanilla enchantment still in `#in_enchanting_table` or `#tradeable`. The tag files must name each enchantment, so a mod update that adds a new one shows up here. The loot and creative rules key on namespace and catch new enchantments automatically.

Not covered, by design: `/enchant` and `/give` by operators, and items in existing saves that already carry these enchantments. Headless A/B, 270 whole-registry `enchant_randomly` books: 27 carried a mod enchantment with the protections moved aside, 0 on the branch.

### The End's biome source and determinism (v0.974.0)

[PR #1583](https://github.com/bh679/dungeon-train-mc/pull/1583). Until then the BetterEnd End band had **no BetterEnd biomes at all**, and its layout changed between runs of the same seed. Measured causes and fixes:

- **Wrong End biome source.** DT's presets created the End as `minecraft:noise` + `minecraft:the_end`. WorldWeaver and TerraBlender both HEAD-cancel that source. In the exported mixin class, TerraBlender runs first in `getNoiseBiome` and WorldWeaver first in `collectPossibleBiomes`. The End therefore returned vanilla + Biomes O' Plenty End biomes (0 BetterEnd on a 201×201 grid), while `/locate` could only see vanilla + BetterEnd. WorldWeaver's own `TheEndBiomeSource` hook wouldn't help either: End `temperature()` is 0 everywhere, so it picks one biome per erosion zone. **All 15 End-bearing DT presets now use `wover:betterx` + `wover:end_biome_source`** (config copied from WorldWeaver's own preset; `seed: 0` is re-seeded by WorldWeaver at level init). Noise settings stay `minecraft:end`, so island density is unchanged. `EndPresetBiomeSourceTest` pins it.
- **BoP kept out of the End:** `data/wover/config/biome_config.json` → `{"exclude": {"*:is_end": ["biomesoplenty:*"]}}`. Without it, WorldWeaver imports TerraBlender's End biomes (`TerraBlenderEndBiomeCompat`) in a boot-order-dependent way.
- **Biome layout changed every boot.** `WoverBiomePicker.rebuild` iterates a `HashSet` and `consumeSubBiomesForSource` a registry `entrySet()`, both keyed on identity-hashed `ResourceKey`s. `mixin/wover/WoverBiomePickerOrderMixin` feeds both in biome-id order.
- **Feature seeds changed every boot.** WorldWeaver keeps `possibleBiomes` as a `Set.copyOf` set (salted iteration order per JVM). `FeatureSorter` builds the per-step feature list from it, and each feature's decoration seed comes from its index in that list. `WoverPossibleBiomesOrderMixin` (`collectPossibleBiomes`) and `WoverPossibleBiomesCompatOrderMixin` (`LithostitchedBiomeSourceCompat.replacePossibleBiomes`, which writes the memo directly) keep it in biome-id order.
- **BetterEnd shuffles static arrays in place.** Tenanea, Lucernia, bushes, wall plants (`WallScatterFeature.DIR`), geysers, sulphuric caves and BCLib's `StructureErode` shuffle a `static Direction[]` and walk it, so each placement depended on every earlier one in the JVM. `mixin/betterend/BetterEndStaticShuffleMixin` / `BetterEndWallScatterShuffleMixin` reset the array to `Direction` order before each shuffle. The arrays are also shared across threads (DT's sampler threads + the End's worldgen thread), so `BetterEnd{Dir,Directions,Horizontal}PerThreadMixin` redirect every read to a per-thread copy (`worldgen/PerThreadArrays`).
- **BetterEnd re-configures static SDF graphs per placement (v0.1112.0, [PR #1771](https://github.com/bh679/dungeon-train-mc/pull/1771)).** `MossyGlowshroomFeature` (foggy mushroomland) and `OreLayerFeature` (violecite / flavolite layers) build their BCLib SDF shape once in `<clinit>` and then set radii, blocks, offsets and angles on those shared static nodes inside every `place()`. With End-band chunks decorated on every worldgen worker plus the sampler threads, two placements at once filled with each other's settings: headless same-seed runs differed by ~1.6k glowshroom and ~330 rock cells with three sampler threads, and were identical with one. `mixin/betterend/BetterEndGlowshroomPerThreadMixin` and `BetterEndOreLayerPerThreadMixin` redirect every static read in `place()` (and the glowshroom's `lambda$static$2`, which reads `CENTER`) to `worldgen/PerThreadSdf.of(...)`, a per-thread reflective clone of the whole reachable graph (identity-mapped so the wiring survives; `Vector3f` scratch and the post-process list copied; functions shared). Two traps found while testing: BCLib's own lambdas live in `org.betterx.bclib.sdf` and have no no-arg constructor, so clone by `instanceof SDF`, not by package; and `SDFFlatWave`'s constructor makes a lambda that reads its own node, so a copy must keep its constructor-made lambda rather than inherit the original's (`isOwnLambda`), or stems come out the wrong shape. `BiomeIslandFeature` has the same bug class and gets `BetterEndBiomeIslandPerThreadMixin` + `BiomeIslandState`, but nothing in the pinned build places `betterend:overworld_island`, so that mixin is unexercised. With the fix on, two band runs are identical to each other and to a single-thread reference; in the real End (11 workers) runs still differ by whole glowshrooms, and that is **not** a DT race (investigated 2026-10-03, below).
- **Real-End glowshroom variance is vanilla decoration order, not a race (investigated 2026-10-03, no code).** Six headless same-seed worlds (seed 7741953, the 8×8-chunk dust_wastelands / foggy mushroomland area X 2096..2223, Z -352..-225 of `minecraft:the_end`, forceloaded one chunk at a time in a fixed order): three DT-preset worlds with the default 11 workers, one DT-preset world with `-Dmax.bg.threads=1`, and two `minecraft:normal` worlds. They fell into three outcomes, each shared across arms: one 11-worker DT world; two 11-worker DT worlds **and** one vanilla-preset world (60 identical stems, 1 cell apart); the single-worker DT world **and** the other vanilla-preset world (58 identical stems, 0 glowshroom cells apart). Between outcomes 4–7k cells differ, all of them whole mushrooms added or removed inside one chunk's 3×3 neighbourhood (centre (2176,-336)) plus ~120 flavolite cells where a cap now stands. A single worker reproducing an 11-worker outcome block for block rules out shared-state races; the vanilla preset showing the same outcomes rules out DT's End machinery. The mechanism is the placed feature itself: `betterend:mossy_glowshroom` uses `minecraft:count_on_every_layer`, whose `getPositions` reads the live heightmap and walks each column's block states at placement time, drawing randoms per solid layer it finds. A glowshroom cap spilled in from a neighbour chunk that decorated first adds a layer, so the number of random draws and every later origin in that chunk change. Which neighbour decorates first is scheduling order, and vanilla has exactly the same variance. The ~0.4% `end_moss ↔ end_mycelium` churn in every pair is BetterEnd's unseeded `MHelper.RANDOM` in its surface-noise conditions, also not ours. Scan of BCLib `util`/`noise`/`api.v2.levelgen.features` and BetterEnd `util`/`world.{biome,generator,surface}` for other mutable statics found only `IslandLayer.RANDOM` (setSeed-then-draw, used by BetterEnd's own terrain generator, which DT's presets do not use) and the unseeded `MHelper.RANDOM`; none is a determinism target. Nothing to fix: in-band chunks are decorated alone, so bands stay identical; the real End varies exactly as it does without DT. Dev toggle for A/B: `-Ddungeontrain.betterendPerThreadSdf=false`. Also seen there: in the default `endBandTerrain = WORLDGEN` mode every headless world had a bare end-stone BetterEnd band (fix on or off), so the A/B ran in `BACKGROUND` mode — fixed in v0.1117.0, see *The inline End sample and the void erosion* below.
- **Result:** twin fresh-world runs, 240 End-band samples, 2 sampler threads: 0 samples and 0 blocks differ (was 29–33 samples, 13–20k blocks). The vanilla End band is block-identical to before. Only new worlds get the new End (the End stem is saved in `level.dat`). The real End, the `dungeon_train_end` start preset, End spheres and BetterEnd dimensional carriages all get BetterEnd's layout, and WorldWeaver's Nether pickers (BetterNether) are boot-stable too.
- **Mixin gotcha:** a multi-target mixin's `@Shadow` needs `remap = false`. Otherwise Mixin logs `Found a remappable @Shadow annotation` at ERROR and silently skips the whole mixin, without crashing. Grep `[mixin/]` ERROR after adding one.
- **Cost:** BetterEnd decoration is heavier than the vanilla-biome End it replaced. Rough wall-clock sampling time is about +45% per End-band chunk; a profiled review is pending.

## Offline sample chunks — decoration correctness (v0.949.0)

[PR #1525](https://github.com/bh679/dungeon-train-mc/pull/1525). `OfflineChunkSampler` runs a dimension's real generator into a throwaway `ProtoChunk` for foreign spheres, BetterEnd End-band copies and dimensional-carriage rooms. Three things it got wrong, all fixed there:

- **Heightmaps went stale during decoration.** `ProtoChunk.setBlockState` only maintains the heightmaps in `getPersistedStatus().heightmapsAfter()`; at `SURFACE` that is just the `*_WG` pair, so every heightmap-placed feature (trees use `OCEAN_FLOOR`) read the noise-fill ground for the whole pass. Trees stacked at ground level; a jungle tree whose trunk column was already logs passed `TrunkPlacer.isFree` (allows logs) but `placeLog` rejected every log, and `CocoaDecorator` threw on the empty log list. `fillGround` now raises the sample to `FEATURES` after priming (still below `INITIALIZE_LIGHT`).
- **`DUMMY` block-entity placeholders.** `WorldGenRegion.setBlock` records a data-less `{id:"DUMMY"}` tag for a block-entity block in a proto chunk; vanilla promotes it in `LevelChunk.promotePendingBlockEntity`. DT's copy-outs forwarded it and `BlockEntity.loadStatic` logged `Block entity has invalid type: DUMMY` and dropped the block entity. `OfflineChunkSampler.isPlaceholderBlockEntity` filters them so the apply side creates the block entity fresh.
- **DT's own features ran inside samples.** The track bed is added to every DT dimension's biomes, so a sample laid its own corridor at `trainY` and the copy carried it 20 blocks above the real track in BetterEnd bands (and into lifted spheres). `OfflineChunkSampler.decorate` sets a thread flag and `ChunkGeneratorDecorationMixin` vetoes every `dungeontrain:` feature while it is set. Local overworld spheres had the same symptom by another route — `WorldSpheresEvents` lifted the corridor's own bed/rail rows with the column — and now leave those rows behind.

- **BCLib's feature-seed counter raced across sampler threads** ([PR #1570](https://github.com/bh679/dungeon-train-mc/pull/1570), v0.969.0). BCLib's `ChunkGeneratorMixin` rewrites every `setFeatureSeed` seed inside `applyBiomeDecoration` to `rotateRight(seed, counter++)`. The counter is one `int` field per `ChunkGenerator` *instance* (`bclib_featureIteratorSeed`), not per thread. Live worldgen never overlaps: in 1.21.1, FEATURES tasks run one at a time in each level's `"worldgen"` mailbox. The samplers, though, decorate with the dimension's *live* generator from their own pools (`spheresSamplerThreads`, default 2). Two at once reset and bump the same counter, so End-band and foreign-sphere decoration depended on thread timing (measured: 64 and 11 corrupted calls per run). `mixin/BclibFeatureSeedCounterMixin` (priority 1100, so it applies after BCLib's handler) replays the same formula from `worldgen/FeatureSeedCounter`'s per-thread state. Output is bit-identical to BCLib wherever no race happened (verified on 204k live seeds). **Re-check BCLib's mixin on every BCLib bump** (note beside `bclib_version`).

Verification harness: fresh dedicated dev server, `forceload add` a chunk-aligned 64×4 slab (the 256-chunk cap; an unaligned X gives 65 columns and the whole command is refused), wait for the samplers, `save-all flush`, then scan region files. `/locate` is not a usable check here — a set absent from `possibleStructureSets` answers in 0 s, and DT's re-sited band sets answer "Could not find" in 0 s too.

## WWOO + Biomes O' Plenty — required worldgen dependencies (v0.938.0)

[PR #1506](https://github.com/bh679/dungeon-train-mc/pull/1506) makes **William Wythers' Overhauled Overworld** (+ **Cristel Lib**) and **Biomes O' Plenty** (+ **TerraBlender**, **GlitchCore**) required dependencies, pinned ON in both modpacks (CurseForge slugs `william-wythers-overhauled-overworld`, `cristel-lib`, `biomes-o-plenty`, `terrablender-neoforge`, `glitchcore`; Modrinth `wwoo`, `cristel-lib`, `biomes-o-plenty`, `terrablender`, `glitchcore`). BoP's floor `21.1.0.14` is not strict semver, so its modpack entry carries no `gradle_property` (same as Fast Paintings). Things learned wiring them in:

- **TerraBlender HEAD-cancels `MultiNoiseBiomeSource.getNoiseBiome(x,y,z,sampler)`** from its own mixin, so a `@ModifyReturnValue` on that method never runs once TerraBlender is installed. DT's biome override is now a cancellable HEAD inject at mixin `priority = 500` (applied first ⇒ runs first).
- **TerraBlender fills each chunk's biomes through an `Object.clone()` of the overworld source** (its region-noise cache isn't thread-safe). An identity gate on the published source therefore skips real chunk generation while `/locate` and debug samples on the original still look right — DT's Nether-core / End-core / highland biomes were being silently lost on disk. The source is now marked with a `@Unique` field the shallow clone inherits (`OverworldBiomeSourceMark`). Verify from region files (`sections[].biomes.palette`), never from the source object.
- **A lost biome context must never fall through to TerraBlender** ([PR #1543](https://github.com/bh679/dungeon-train-mc/pull/1543), v0.955.0). DT used to clear `NetherBandContext` + `OverworldStretchBiomes` on `ServerStoppingEvent`, but NeoForge fires that *before* `stopServer()` drains in-flight chunk generation and saves it. Those last chunks got TerraBlender's pick, BoP anywhere, and were saved for good (reproduced: 87 chunks with `biomesoplenty:*` in a vanilla stretch after stopping with a player mid-teleport). The contexts are now cleared on `ServerStoppedEvent`. As a backstop, the mixin answers a marked overworld source with a vanilla pick (`OverworldStretchBiomes.vanillaFallback`: a cached vanilla climate table plus holders from the source's own `possibleBiomes()`) whenever it has no context, no stretch tables, or throws. It logs at DEBUG only. (Vanilla's stronghold-ring search used to hit it on every boot. Since PR #1562 it waits for `publish()`, see below.) To reproduce, use a real player: RCON `forceload` generates synchronously, so nothing is in flight at `stop`.
- **Stronghold rings wait for DT's biome context** ([PR #1562](https://github.com/bh679/dungeon-train-mc/pull/1562), v0.967.0). Vanilla starts the overworld's concentric-ring search (128 async `findBiomeHorizontal` jobs at y=0) inside the `ServerLevel` constructor, before `LevelEvent.Load`. That meant the jobs raced `NetherBandContextEvents.publish()`, and the same world could compute different rings on different boots. Reproduced on seed 424242: ring #23 moved 3 chunks between two reloads, so eyes of ender could point where no stronghold was generated. `ServerLevelDeferRingGenMixin` skips that eager start for the overworld only, and `StrongholdRingGate.start` runs it from a `finally` at the end of `publish()`, on the server thread, before `setInitialSpawn`/`prepareLevels`. The ring jobs stay async. Later republishes can't change their answers: y=0 is below `BandBiomeDecision`'s sea-level gate, and the legacy-band and stretch biomes depend only on the overworld, seed and config. The band columns were never involved.
- TerraBlender only initialises stems whose dimension type is in `#terrablender:overworld_regions`; DT's `dungeontrain:overworld*` types join it via `data/terrablender/tags/dimension_type/overworld_regions.json`. Without it BoP never appears on the classic preset (no regions, no surface rules, not in `possibleBiomes`).
- **TerraBlender replaces the surface rule for `minecraft:` biomes** ([PR #1541](https://github.com/bh679/dungeon-train-mc/pull/1541), v0.954.0). Its `MixinNoiseGeneratorSettings` HEAD-returns `SurfaceRuleManager.getNamespacedRules`, which maps `"minecraft"` to TerraBlender's own hard-coded vanilla rule. DT's `surface_rule` only ran as the fallback, so its 1-thick `bedrock_floor` (`above_bottom: 1`) became vanilla's 5-layer random gradient (bedrock specks at floor+1..+4). `mixin/terrablender/SurfaceRuleManagerMixin` drops the `minecraft` entry for DT's own `dungeontrain:` noise settings (identified by registry identity in `worldgen/DtSurfaceRules`). Vanilla biomes then use DT's rule, and `biomesoplenty` biomes keep BoP's rules. The surface pass got slightly cheaper (one fewer rule tree per chunk). Log line: `Surface rules: dungeontrain:overworld keeps its own rule for vanilla biomes`.
- `/locate biome` pre-filters by `possibleBiomes()`, so it can never find DT's forced Nether/End biomes in the overworld — sample `getNoiseBiome` directly (the debug command does).
- **`VanillaRegistries.createLookup()` fails once WorldWeaver is present** ("Unreferenced key … betternether:…"): it patches the biome-source parameter lists to reference its biomes, which aren't in vanilla's biome bootstrap. `VanillaWorldgenLookup` builds only carvers, processor lists, configured/placed features and biomes — self-contained.
- **"Differs from vanilla" is the wrong scope for WWOO confinement**: BetterNether (WorldWeaver) patches the vanilla Nether biomes and BetterEnd the End ones, and those edits must stay everywhere. `WwooDatapack` reads the `data/minecraft/worldgen/{biome,placed_feature,configured_feature}` files out of WWOO's jar and scopes both confinement layers to exactly those.
- **WWOO's `minecraft:` tags are global and can't be confined to its stretch** ([PR #1539](https://github.com/bh679/dungeon-train-mc/pull/1539), v0.955.0). Cristel Lib registers WWOO's packs (`wwoo:resources/wwoo_main`) at `Pack.Position.TOP`, above DT's mod resources, so a DT override file loses to WWOO's `replace: true`. `TagLoaderWwooFilterMixin` + `WwooTagFilter` therefore drop WWOO's copy of the tags none of its features use: `snow_layer_cannot_survive_on` (snow settled on ice), `spawns_{warm,cold}_variant_frogs` (swapped frog colours), `deepslate_ore_replaceables` (+smooth basalt) and `mangrove_logs` (+bamboo/roots → `#logs`, so leaves never decayed). Kept because WWOO features need them: `sand` (+packed mud), `mushroom_grow_block` (+mushroom stem), `mangrove_{logs,roots}_can_grow_through`. Verify with the `Ignoring minecraft:tags/…` INFO lines at boot or `/reload`. `fillbiome` can't be used to probe biome tags in the overworld (DT answers the biome read), so probe at `/locate biome` results instead.
- WWOO's biome effects leak visibly if unconfined: cyan beach water (`#43D5EE`), near-black old-growth-taiga water, tan flower-forest fog, yellow taiga leaves — a "colour plane" seen from the train on lap 0 was the first symptom.
- **Foliage and water tint are confined per block, not per camera** ([PR #1549](https://github.com/bh679/dungeon-train-mc/pull/1549), v0.958.0). `Biome.getFoliageColor()` / `getWaterColor()` take no position, so gating them on the camera's X tinted every visible chunk by which side of the stretch the player stood on, and `ClientLevel`'s per-chunk tint cache kept those colours after crossing. `client.BiomeColorsTwinMixin` instead wraps those calls inside `BiomeColors.FOLIAGE_COLOR_RESOLVER` / `WATER_COLOR_RESOLVER`, which receive the block's `(biome, x, z)`, and swaps in the vanilla twin there. Those resolvers are vanilla's only callers of the two getters; Sodium and Distant Horizons tint through the same `ColorResolver`. Grass was already per block (`getGrassColor(x, z)`). Water fog, sky, fog, sounds, music and particles still follow the camera, because they describe where the player is.
- Deptest **Case K** (WWOO + BoP missing, libraries present) fails with `wwoo [2.6.7,)` + `biomesoplenty [21.1.0.14,)`.

## Big Lost City — required worldgen dependency (v0.981.0)

[PR #1599](https://github.com/bh679/dungeon-train-mc/pull/1599) makes **[Big Lost City](https://modrinth.com/mod/big-lost-city)** (modId `big_lost_city`; Modrinth `big-lost-city`, CurseForge 1472594) a required dependency. Its ruined cities fill the legacy run's [Lost City era](Features#lost-city--ruined-cities-between-amplified-and-beta-v09810).

- **Structure-only.** An MCreator datapack-in-a-jar: 42 jigsaw structures, 42 `random_spread` sets, 4 chest loot tables. No blocks, items, mixins or registries, and every block and entity in its NBTs is `minecraft:`, so Sable, the editor and stamping see nothing foreign. It does place 154 zombie spawners and its own chest loot, which bypass DT's loot roller.
- **All Rights Reserved**, so it can't be jarJar'd. Declared `big-lost-city(required)` in both `release.yml` relation lists, `big_lost_city [${biglostcity_min_version},)` in `neoforge.mods.toml`, pinned in `modpack.config.json` with `mod_ids: ["big_lost_city"]` (whitelisted for fair play).
- **Confined by id, not by biome.** The mod's structures accept only vanilla overworld biomes, so on their own they'd scatter across every vanilla overworld stretch. `StructureBasementMixin` returns `INVALID_START` for any `big_lost_city:*` (and DT's `dungeontrain:lost_city/*` copies) outside the era, keeping `/locate` and chunk references clean.
- **DT's data depends on it.** The `lost_city` structure set and the 13 trackside structure copies carry `neoforge:conditions` `mod_loaded big_lost_city`, so a forced load without the mod doesn't break datapack loading.
- Pins live in `gradle.properties` (`biglostcity_version` = Modrinth version id, `biglostcity_min_version`). Run `scripts/deptest/run-all.sh` before the first release that ships it.

### Template cache — pre-load and eviction (PRs #1719, #1773)

The mod ships 1.20.1 NBT, so each template vanilla loads is datafixed first (~0.5 s). A city can place 42 of its 75 templates (`worldgen/LostCityTemplateIds`); together they hold ~135 MB of heap. `event/LostCityTemplatePreloadEvents` loads them on a background thread (`DungeonTrain-lostcity-preload`) before worldgen asks, and removes them from `StructureTemplateManager`'s cache once nothing needs them.

- **What holds the cache is where chunks are generated, not where a player stands** (`worldgen/LostCityTemplatePreload`, since #1773). Each player — and each absent player's last overworld X — is RUN (the run within 3000 blocks: load all 42), FORETASTE (the WWOO stretch within view distance + 10 chunks + 1024 blocks: load this world's foretaste pick only), HOLD (within those plus 1000 blocks: keep, load nothing) or QUIET. Eviction needs every position QUIET for 30 one-second scans.
- **Demand signal** (`worldgen/LostCityTemplateDemand`). Every approved Lost City start reports in from whichever thread is generating. With the cache cold it starts an urgent pre-load at once, that structure's templates first; and no eviction happens until starts have stopped for 120 s. This is what covers **Distant Horizons**, whose LOD workers (`DH-World Gen Thread[N]`) generate far beyond any lookahead: the first city a DH worker meets may load a template or two on that DH thread, then the cache stays put while DH keeps generating there. DT reads no DH config for this.
- **Teleports:** a jump of 128+ blocks in a tick runs the scan immediately. Measured A/B (same seed): a `tp` into a cold run blocked the tick 40.8 s and dropped the client under the old rule, 9.7 s with the client staying under the new one.
- **Diagnosing:** `/dungeontrain debug lost-city-templates` prints the scope, cached count, pre-loads, evictions, approved starts and *cold lookups by thread kind* (`StructureTemplateManagerLoadMixin` times every `big_lost_city` lookup that misses the cache). Anything outside `PRELOAD` was a stall. `at <x>` shows what a player at X would need; `legacy` / `reach` switch to the pre-#1773 rule and back for an A/B.

## VanillaBackport — required worldgen dependency (v0.1059.0)

[PR #1701](https://github.com/bh679/dungeon-train-mc/pull/1701) makes **VanillaBackport** (BlackGear, MIT) a required dependency, with its library **Platform** (LGPL-3.0). Both are needed on client **and** server — a client without them is rejected at login ("Incompatible client"), and vice-versa. Pinned ON in both modpacks; deptest **Case M** (VanillaBackport missing) fails with `vanillabackport [1.1.7.10,)`.

- **Nether-exit caves:** the mountain interior after every Nether core rolls deep dark 50% · sulfur caves 30% · lush/dripstone 20% over 512-block regions (`worldgen/NetherBandBiomes#pickCavePost`). Without the sulfur biome the original 3-in-4 deep-dark roll is kept pick for pick.
- **Overworld biomes confined:** VanillaBackport registers Pale Garden / Sulfur Caves / Dappled Forest in the `minecraft` namespace and Platform *appends* their climate points to vanilla's `OverworldBiomeBuilder`. DT keeps them to the vanilla overworld stretches (and spheres / chuncks / stacks); WWOO, Lost City, BoP and legacy-band chunks pick from `OverworldStretchBiomes#vanillaTableWithoutBackport`. `mixin/terrablender/RegionsMixin` drops VanillaBackport's TerraBlender region, which DT never reads but which would reshuffle the BoP stretch's region layout. A/B vs main: WWOO and BoP stretch censuses byte-identical.
- **Surface rule:** VanillaBackport injects its sulfur/cinnabar rule into every `NoiseGeneratorSettings` constructor, so `dungeontrain:overworld*` carry it with no DT code; `event/VanillaBackportSurfaceRuleCheck` warns at server start if that stops.
- **No overworld decoration in the Nether core:** found while adding this — the core is stamped at CARVERS, so later overworld features (cave features, and the core's own low overworld-labelled rows) decorated it. `worldgen/feature/OverworldDecorationGuard` refuses `WorldGenRegion` writes into core columns while a non-DT feature places (decoration loop + `WwooDecorationPass` extras).
- **Tunnels:** sulfur, potent sulfur, cinnabar, dripstone block and pointed dripstone count as underground material (`TunnelPalette`).
- **Performance:** smoke-tested before adopting — no measurable tick or chunk-gen cost; no Sable crash on a moving train (VanillaBackport issue #403 did not reproduce).

## Exposure + Exposure: Polaroid — required photography dependencies (v0.1106.0)

[PR #1762](https://github.com/bh679/dungeon-train-mc/pull/1762) makes **Exposure** (mortuusars, MIT, 1.9.19) and its add-on **Exposure: Polaroid** (1.1.6) required dependencies, on client **and** server. Polaroid needs Exposure itself, so the two travel together (`exposure(required)` / `exposure-polaroid(required)`, same slugs on both platforms).

- **What players get:** only DT's [Disposable Camera](Features#disposable-camera-v011060). Exposure's original camera, films, developed films, lightroom and chromatic sheet, and Polaroid's reloadable instant camera and its four instant slides ([PR #1867](https://github.com/bh679/dungeon-train-mc/pull/1867)), are disabled — recipes, loot and creative (`compat/DisabledModContent`, `HIDDEN_ITEMS` plus the stack-level instant-camera rule).
- **Creative menu:** Exposure's tab is hidden with the other bundled mods' tabs and comes back with the Mod Block Tabs / Mod Blocks in Search settings.
- **Vanilla chests:** Exposure appends its own `exposure:chests/*` tables to five vanilla chest tables through a global loot modifier. `compat/ExposureLootSuppressor` cancels those tables at load, so nothing is appended.
- **DT compiles against both mods** (`compat/DisposableCamera*`): camera item, frame, photograph and photograph-screen classes. An Exposure update that changes those needs a DT rebuild.
- **Disposable camera prints on its own timer (v0.1121.0, [PR #1782](https://github.com/bh679/dungeon-train-mc/pull/1782)):** two Polaroid behaviours don't fit several cameras in one inventory.
  - **Item cooldowns are per item, not per stack.** Polaroid's `printing` model predicate and vanilla's hotbar sweep both read the instant camera's cooldown, so one shot animated and locked every disposable camera.
  - **Polaroid prints from the camera's `exposure:photograph_frame` component on the client as well.** When the server fell behind the client during the print, the client produced a ghost photo, a duplicate.

  How DT now handles a shot (`compat/DisposableCameraEvents`):
  - The frame moves into the camera's custom data (`dt_pending_frame`, encoded with `Frame.CODEC`), so Polaroid never sees it on either side.
  - Each camera runs its own timer (`dt_shot_tick` → `dt_print_start`). The item cooldown is lifted when the viewfinder closes; until then it is what blocks a second shutter release.
  - A spent camera can't be raised again (`RightClickItem` cancelled).
  - `client/DisposableCameraClient` replaces the `printing` predicate for disposable cameras, and draws vanilla's cooldown sweep as an `IItemDecorator` on the shooting stack only.
- **Capture path:** Exposure forces its "direct" capture whenever Veil is installed, and Veil ships with Sable — so every DT photo is taken from the real framebuffer for a frame, not its background render.
- **Photo storage:** each photo is `<world>/data/exposures/<id>.dat` (one byte per pixel, gzip); the item only carries the id, so a photo does not survive leaving its world. Relay upload is tracked in [#1753](https://github.com/bh679/dungeon-train-mc/issues/1753).
- **Runtime compatibility run (2026-10-02, [PR #1763](https://github.com/bh679/dungeon-train-mc/pull/1763)):** both mods' mixins apply with no injection errors; the only method both touch is `Camera.setup`, where DT's handler runs last. Direct capture gave correct photos in every band, mid shader crossfade and under a shader pack, at the cost of a two-frame flicker (HUD off, then one frame at the photo's zoom/brightness).
- **Do not switch to background capture:** removing `veil` from Exposure's `force_direct_capture_default_mods` is seamless with no shader pack, but aborted the client on every attempt (3 of 3, macOS GL driver) with Complementary Reimagined active. With Distant Horizons **and** Iris installed Exposure hard-codes direct capture whatever the config says.
- **Ride snapshots vs the viewfinder (v0.1107.0):** the snapshot's extra render pass goes through `GameRenderer.getFov`, so it used to inherit the viewfinder's (or a spyglass's) zoom. `GameRendererSnapshotMixin` now hands that pass the player's own FOV setting, and `RideSnapshotCapture` holds a pending shot while `compat/ExposureCaptureState.captureInFlight()` is true (HUD hidden **and** Exposure overriding FOV) — under a shader pack the two passes otherwise spoiled each other's image.
- **Flash does not light a carriage:** the flash light block is placed at the player's world position, and a carriage is a sub-level lit from its own plot.
- **Camera stand:** using the item on a carriage block creates no entity (a vanilla armor stand placed the same way works). `CameraStandItem.useOn` spawns at the clicked block position, which on a carriage is a shipyard coordinate. Tracked in [#1750](https://github.com/bh679/dungeon-train-mc/issues/1750).
- **Photo frames ride as blocks (v0.1182.0, [PR #1864](https://github.com/bh679/dungeon-train-mc/pull/1864)):** Exposure's `PhotographFrameEntity` is a `HangingEntity`, so on a carriage it has the same problem as paintings: Sable keeps it at the shipyard position and never draws it at the carriage's pose.
  - A wall-hung frame, plain or glass, now places DT's `dungeontrain:photograph_frame` block instead. `mixin/PhotographFrameItemPlaceMixin` hooks the start of `PhotographFrameItem.useOn` → `compat/photo/PhotoFrameBlockPlacer`; the clicked block still gets its own use first.
  - A 1×1, 2×2 or 3×3 frame is a block group sharing Fast Paintings' `facing`/`x_offset`/`y_offset` master convention. Because of that, `PaintingTransformProcessor` re-lays frames under mirrored, rotated and flipped stamps unchanged.
  - The master cell's block entity (`PhotographFrameBlockEntity`, same NBT keys as the entity) holds frame item, photo, rotation and glow.
  - `client/render/PhotographFrameBlockRenderer` draws Exposure's own frame models and `photographRenderer()`. Exposure's pixel-perfect frame option is not mirrored.
  - Floor and ceiling frames still use Exposure's entity, and existing frame entities are not converted.
- **Photo metadata** records `minecraft:overworld` and the overworld biome in every band — the bands are not separate dimensions.
- **Not yet verified / deferred:** the camera stand on a moving train ([#1750](https://github.com/bh679/dungeon-train-mc/issues/1750)), the Interplanar Projector's URL loading policy ([#1751](https://github.com/bh679/dungeon-train-mc/issues/1751)), an upstream dedicated-server camera report ([#1752](https://github.com/bh679/dungeon-train-mc/issues/1752)).
- **Client setup can run twice (v0.1932.0, [PR #2787](https://github.com/bh679/dungeon-train-mc/pull/2787)):** when any mod fails during the first resource load, vanilla logs "Caught error loading resourcepacks, removing all selected resourcepacks" and reloads, and NeoForge 21.1 runs mod setup again. `ExposureClient.init` and `ExposurePolaroidClient.init` throw `CameraPoses ... already registered` on that second run, and so did DT's `client/WornPhotographStyles`. The crash report then named them instead of the mod that failed. `mixin/client/ExposureClientInitOnceMixin` and `ExposurePolaroidClientInitOnceMixin` (`require = 0`) run each init once per launch; their registries are static, so skipping the repeat is safe. `client/SetupOnce` is the shared check: use it for any client setup work that writes a registry which throws on repeats. Tested by forcing one failure in `ModelEvent.RegisterAdditional`: 3 of 3 boots recover to the title screen (0 of 3 before). The trigger seen in testing was Beautiful Enchanted Books 6.0.0, whose service load fails at random.
- Pins live in `gradle.properties` (`exposure_version` / `exposurepolaroid_version` = Modrinth version ids, plus `_min_version` floors). Deptest case **Q** covers both missing.

## Vista + FFmpeg: TVs need FFmpeg, and DT can install it (v0.1536.0)

[PR #2327](https://github.com/bh679/dungeon-train-mc/pull/2327). Vista's TVs and DT's Live Feed decode video with **FFmpeg**, and the Live Eye encodes with it. Vista doesn't ship FFmpeg. Its welcome screen asks each client to download it once.

- **Where Vista looks:** at startup Vista checks for its own copy in `<game dir>/vista_ffmpeg_bin/` (`ffmpeg` + `ffprobe`), then for a system FFmpeg. If it finds neither, the welcome screen comes back on every launch.
  - The system check also looks in standard install folders, not only `PATH`. On a Mac, Homebrew's `/opt/homebrew/bin/ffmpeg` is found even with it off `PATH`.
- **Where Vista downloads from:** `vista_ffmpeg_sources.json`. Windows uses `gyan.dev`, macOS uses evermeet.cx / martin-riedl.de, Linux uses johnvansickle.com.
  - Some networks can't reach `gyan.dev` (a player in China, 2026-10). The download then fails every launch.
  - "Don't install" sets `ffmpeg_enabled = false` in `config/vista-client.toml` for good. That also skips the startup check.
- **What players saw before:** plain snow on every TV, even while someone was live, the same as "nobody is live".
- **What DT does now:**
  - **TV card.** With a stream or replay to play but no FFmpeg (off or failed), TVs and the head viewer show a "download FFMPEG" card (`LiveFeedSource.Kind.NO_FFMPEG`, drawn with Vista's `getErrorVc` from `assets/dungeontrain/textures/cassette_tape/no_ffmpeg.png`). Snow still means nobody is live.
  - **Chat hint.** Once per launch, a card within 16 blocks (or a TV in hand) posts "This TV needs FFmpeg to play the live stream. [Set up FFmpeg]" (`client/live/FfmpegHint`). The button is a `ChatClick` action, not a command.
  - **Live Eye line.** A Live Eye that can't broadcast for want of FFmpeg says "No broadcast: streaming needs FFmpeg. [Set up FFmpeg]", the same button ([PR #2621](https://github.com/bh679/dungeon-train-mc/pull/2621), `LiveStreamController#sayNoFfmpeg`). Before, it blamed "Vista's video playback" and offered nothing, which stranded streamers who had declined Vista's welcome screen.
  - **Stream settings.** Options → Stream has an FFmpeg row (`client/live/FfmpegSetupButton`, label logic in `FfmpegButtonLabel`). Missing: a green **Download FFmpeg** button as the tab's first row, above Broadcast (`ClientOptionsTab#ffmpegFirst`). Downloading: "Downloading FFmpeg: N%", greyed. Installed: faded **FFmpeg installed** as the tab's last row. The order is fixed when the screen opens.
  - **Backup download** (`client/live/FfmpegInstaller` + `FfmpegMirror`):
    - The button switches `ffmpeg_enabled` back on.
    - On Windows x64 it downloads DT's own copy from `https://brennan.games/dungeontrain/tools/ffmpeg/windows-x64.zip` (Gyan's FFmpeg 9.0.2 essentials build, 77 MB). Only the size and SHA-256 pinned in the mod are accepted.
    - It unpacks only `ffmpeg.exe` and `ffprobe.exe` into `vista_ffmpeg_bin/`, then hands the result to Vista through `FFmpegManager.getOrDownload(null)`.
    - On other platforms the button reruns Vista's own download instead.
    - When Vista's own download fails, DT tries its copy once on its own.
  - **After that,** Vista finds the binaries itself at launch, so its prompt stops coming back.
- **Vista internals DT touches:** `mixin/vista/VistaModClientAccessor` both reads and sets Vista's private `VistaModClient.ffmpegFuture`. `ClientConfigs.SPEC.manuallySetValue(ENABLE_FFMPEG, true)` is public. A Vista update that renames either shows up at mixin apply or compile, not silently.
- **Vista 5.6.6+ (v0.2110.0, [PR #2983](https://github.com/bh679/dungeon-train-mc/pull/2983)):** Vista 5.6.6 removed the public `getFFmpegFuture()` / `getFFmpeg()`, which crashed every client about 6 s after launch (`NoSuchMethodError` in `FfmpegSupport.watch`). The Modrinth app installs the newest Vista, because DT's floor is open-ended. `FfmpegSupport` now reads the future through the accessor and never blocks (Vista's new `awaitFFmpeg()` `join()`s it). If any Vista seam fails to link, the Live Feed turns off with one log warning instead of crashing.
  - DT compiles against the 5.5.7 floor. Building against a newer Vista (`-Pvista_version=<modrinth id>`, plus `-Pmoonlight_version=` ≥ 3.7.2 for 5.6.x) and diffing the `net/mehvahdjukaar` constant-pool refs (`javap -v`) shows whether the shipped jar still links.
  - Non-dev clients on Vista 5.6.x also get a one-time, dismissable "Veil detected" screen, because Sable bundles Veil. Vista's `NO_VEIL_WARN` client config turns it off.
- **Why a GPL build:** the Live Eye encodes with `libx264`, which only GPL builds include. LGPL builds would break streaming.
- **The mirror:** `scripts/live/ffmpeg-mirror/build.sh` builds the zip reproducibly from a pinned upstream hash. Its README covers deploying it to the box and moving to a new FFmpeg version. Deploy a new zip **before** the release that pins it.
- **Testing on any platform:** dev builds accept `-Ddungeontrain.ffmpegMirror=<url>,<sha256>,<size>`. Release builds ignore it.
- **Poor connections (v0.1657.0, [PR #2479](https://github.com/bh679/dungeon-train-mc/pull/2479)):** `client/live/FfmpegDownload` keeps `dungeontrain-ffmpeg.zip.part` after a dropped connection and carries on with a `Range` request, by itself and on the next try. 60 s without data closes a connection, and it gives up after 5 attempts in a row with no new bytes. A partial file that fails the pinned size or SHA-256 is deleted.
- **Installing by hand:** put `ffmpeg.exe` and `ffprobe.exe` directly in `<game dir>/vista_ffmpeg_bin/`, not in `mods/`, then press the chat button. With both files there, it hands them to Vista with no download or restart. When a download fails on 64-bit Windows, chat offers [Download zip] and [Open folder].
- **Two failure messages:** "couldn't be downloaded" means the files never arrived. "Won't run" means Vista's `-version` check failed, for example because antivirus blocked the files.
- **Proxies:** Java's HTTP client ignores the Windows system proxy by default, so a browser may reach the mirror when the game can't. DT leaves this alone because `java.net.useSystemProxies` is JVM-wide. [Download zip] opens in the browser instead.
- **FFmpeg 9 and stream sound (v0.2060.0, [PR #2930](https://github.com/bh679/dungeon-train-mc/pull/2930)):** FFmpeg 9 made `-thread_queue_size` an output-only option. The Live Eye and death-recording encoders had passed it on each input, so on 9.x FFmpeg exited at once and the stream restarted without sound. gyan.dev's "latest release" became 9.1 on 2026-11-20, and DT's own mirror is 9.0.2, so most streams after that date were silent.
  - `FfmpegSupport#inputQueueOption` now runs a 0.05 s test once per launch, inside the AAC probe, and the encoders add the option only where FFmpeg accepts it. FFmpeg up to 8 keeps the old arguments.
  - The silent fallback (`LiveStreamController#restartWithoutSound`) now posts "Stream sound is off: FFmpeg couldn't add the game's sound to your stream."
  - **To check a stream's sound:** `ffprobe` a `live.dungeon.training/main/<session>/segNNNNN.ts` for an `aac` stream. In a bug log, look for `carrying on without sound` and the `encoder:` line before it.
- **Still open:** live video is served from `r2.dev`, which is often blocked in mainland China. A player there may install FFmpeg and still not receive streams.

## Luminous Monsters — dead mobs stay dead (v0.2324.0, PR #3235)

The Revenant Skeleton's life steal (`SpecialEffectsProcedure`, tag `luminous_monsters:steals_life`) heals the attacker whenever its damage lands, with no alive check. An arrow still in flight when the Revenant died brought it back at a few hearts, frozen mid-fall and red-tinted (vanilla never resets `deathTime`). `mixin/LivingEntityDeadHealthGuardMixin` + `combat/DeadMobHealthGuard` ignore any `setHealth` above 0 on a non-player whose `dead` flag is set. Totems and Save Ally are unaffected: they cancel the death before `dead` is set. A refused heal logs `Kept a dead mob dead` (first at INFO). Fingerprint of the old bug in logs: the Ragdoll blocker's DEBUG line repeating for one Revenant id.

## Effortless Building — editor mirroring (v0.996.0)

Effortless Building writes blocks with raw `setBlock` / `destroyBlock` from its own packet handlers
and `UndoManager`, so it fires no NeoForge block events and the editor's live mirror
(`EditorMirrorLiveHandler`) never saw its builds. DT now wraps those writes
(`EffortlessBuildingPacketHandlerMixin`, `EffortlessBuildingUndoManagerMixin`), records each cell
(`compat/EffortlessBuildingMirror`) and mirrors them through the hand-edit path when the action ends —
before `EffortlessBuildingHistory` closes its undo capture, so one Ctrl+Z reverts both halves.

The **preview** is mirrored client-side: `EditorMirrorPlotPacket` syncs the mirror plot (the one the
player stands in, else the one they aim at, else the last one) and a mixin on EB's client
`ModifierSystem.processBlocks` appends the images, built like EB's own `MirrorModifier` copies. It adds
nothing while EB's build mode is `DISABLED`. The mixins are `required: false` and gated on EB being
loaded; a renamed EB seam degrades to "no mirroring", never a crash.

## YDM's Weapon Master — settings key held back in Creative (PR #2449)

[YDM's Weapon Master](https://www.curseforge.com/minecraft/mc-mods/ydms-weapon-master) (`weaponmaster_ydm`) draws a
player's hotbar items on their body. It is approved for fair play (`community_approved`, #2447) and is cosmetic only:
it hooks the player renderers, so it never draws on PlayerMobs (PlayerMob has its own carried-gear layer, below).

Its settings key defaults to **V**, which is also the editor's template-blocks key in Creative
(`client/TemplateBlocksHotkeyClient`). `client/WeaponMasterCreativeKeyGate` finds Weapon Master's mapping by name
(`key.weaponmaster_ydm.opengui`, no compile dependency) and, in Creative only, releases it on `InputEvent.Key` at
`HIGHEST` priority and on client tick, before Weapon Master's own `InputEvent.Key` handler checks `isDown()` and opens
its screen. Survival and Adventure are untouched; with the mod absent the gate does nothing.

## PlayerMob carried gear — 1 in 8 wear it (PR #2449, PlayerMob 0.119.0)

PlayerMob 0.118.0+ draws backpack gear on a mob's body; 0.119.0 adds a per-mob `CarriedGearLimit`.
`compat/PlayerMobCarriedGearEvents` rolls it once per PlayerMob on `EntityJoinLevelEvent` (`compat/CarriedGearRoll`):
7 in 8 get 0, the rest 1 item plus one per further coin flip, up to 8. PlayerMob saves the limit, so a mob keeps its
look across reloads, and picks which items show with a UUID-seeded shuffle. This is why `playermob_min_version` is
0.119.0.

## Discord Presence and secure chat — the Live Eye text filter (v0.1286.0)

The Live Eye text filter's server pass (`event/LiveChatCensorEvents`) rewrites chat with `ServerChatEvent.setMessage` at **LOWEST** priority: the bundled Discord Presence listener (NORMAL) rebuilds `@dev` lines from the raw text, so the censor must run last. Discord Presence's own copy of a line to Discord still carries the raw text (Discord never reaches Twitch). A server-rewritten line shows vanilla's "Modified" marker on secure-chat clients — the streamer's own lines never do, because their client censors before signing. See Features → Live Eye text filter.

## Smaller saves and dimensional carriages (PR #2676)

"Smaller saves" (`dropUntouchedWorldGen`, [PR #2634](https://github.com/bh679/dungeon-train-mc/pull/2634)) skips writing overworld chunks no player has changed. A dimensional carriage's room is re-stamped into new basement chunks every 24 blocks of drift, and DT's stamp is not a player change, so those chunks were dropped once the train left them and came back as empty basement. The next relocation copied the empty room on: bedrock skin and corridors only, contents gone, and the room's remembered copy overwritten too. Tell in the log: `[portal.stamp] … roomMs=` near 0 on a relocation (normal is several ms).

**Fix ([PR #2676](https://github.com/bh679/dungeon-train-mc/pull/2676)):** [`PortalRoomSaveHold`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalRoomSaveHold.java) holds the chunks under every standing structure (kept in step with `PortalCarriageEvents.STRUCTURES`), and `UntouchedChunkSaves` answers `PORTAL_ROOM` for them, so they and their entities are always written. An erased old site is released and drops as before. Backstop: if a room's chunks were dropped after its stamp anyway (`UntouchedChunkSaves.droppedSince`), the relocation skips the capture, keeps the remembered copy and lays it, logging `was regenerated since it was stamped`. `/dungeontrain debug chunk-saves` prints `roomChunks=N held`.

## Java runtime: Java4Shell (CVE-2026-114938) (v0.1904.0, #2754)

Java 17.0.6+ and 21, 25 and 27 builds before the November 2026 fixes (17.0.21.1, 21.0.13.1, 25.0.5.1, 27.0.1.1) have a heap overflow in the C2 Base64 decode intrinsic. It only affects x86-64 CPUs with AVX-512 VBMI. ARM and Apple silicon are not affected.

- **What DT does:** DT decodes all relayed Base64 itself (`StrictBase64`, #2726). For the rest of the JVM it warns at-risk players at the title screen and logs a WARN on server start. See [Features](Features#java-safety-check-java4shell). Since v0.1912.0 (#2763) the warning and log line live in the jarJar'd sibling [MC Java Safety Check](https://github.com/bh679/mcjavasafetycheck-mc) (optional dependency, side BOTH; CurseForge 1817670, no Modrinth listing yet). Since #2772 it is a hybrid sibling: CurseForge approved the project, so DT declares `mc-java-safety-check(required)` there and the CurseForge modpack ships it as a `curseforge_only` Include (file 9708501). Deptest key `jsc`.
- **Workaround:** the JVM argument `-XX:-UseBASE64Intrinsics`. It is a plain `{product}` flag on Java 17, 21 and 25, verified: the JVM starts with it alone. CERT-EU's `-XX:+UnlockDiagnosticVMOptions` prefix is not needed.
- **Version strings aren't proof:** fixed and vulnerable vendor builds can share a version string. DT trusts a version at or above the fix, so it errs quiet only for builds that claim the fix.
- **Can't see VBMI:** Java can't detect VBMI directly, so `UseAVX` 3 stands in for it. AVX-512 CPUs without VBMI (Skylake-X, Cascade Lake) are still warned; the workaround costs nothing.
- **Mojang's bundled runtime:** Microsoft shipped fixed 17/21 builds on 17-18 Nov 2026. Until Mojang updates the Minecraft Launcher's bundled runtime (`java-runtime-delta`), launcher-managed players should use the argument.

## Joining friends on another version ([PR #3727](https://github.com/bh679/dungeon-train-mc/pull/3727))

Two builds can play together only when their packet code is identical. A player who is refused now sees both Dungeon Train versions and who should update.

- **What decides it:** `DungeonTrainNet.PROTOCOL_VERSION`, a hash the build computes from every packet file. Same hash joins, any difference is refused.
- **Who checks:** Dungeon Train itself, at login (`net/handshake/VersionHandshake`). NeoForge's own channel version is fixed (`WIRE_VERSION`), so NeoForge no longer refuses first with its channel table.
- **What the joiner sees:** `client/version/VersionMismatchScreen`: "You have X. The host has Y.", one instruction, and a button to the host's version on their launcher's store.
- **What the host sees:** a chat line naming the player and both versions (world owner and operators, once per 30 s per player). The server log has `[DungeonTrain] Refused ...` with the packet files that differ.
- **How often joins still break:** as often as before. Over 18 to 24 Dec 2026 the packet code changed about 2.4 times a day across about 11 releases a day: builds one release apart joined 78% of the time, five apart 29%, twenty apart never.
- **Builds from before this change:** a build without the handshake and a build with it still refuse each other with NeoForge's own screen.
- **Never change:** the two hello packets' layout (`HelloPacketTest` pins the bytes; new data goes in the spare block) and `WIRE_VERSION`.
- **Testing it:** the two-build join test in `scripts/net/README.md`.

## NeoForge 1.21.1

### Two NeoForge versions: the modpacks ship 21.1.268, the mod accepts 21.1.230+

**Since [PR #3499](https://github.com/bh679/dungeon-train-mc/pull/3499).** Two settings in `gradle.properties`:

| Setting | Value | Meaning |
|---|---|---|
| `neo_version` | 21.1.230 | What DT compiles against, and the oldest NeoForge it accepts (`[21.1.230,)`) |
| `modpack_neo_version` | 21.1.268 | What both modpacks install, and what `scripts/deptest` runs on |

Raising `neo_version` makes everyone who installs the mod by itself update NeoForge, so move the packs on their own. `check-pins.py` fails if the packs fall below the minimum.

- **Why 21.1.268:** bumped while chasing a Yes Steve Model crash at the loading screen (a mod players add themselves). The bump did not fix it: the player also crashed on 21.1.268, and the game loaded once `-Xcheck:jni` was removed from their Java arguments. For a silent crash while loading, check "Minecraft JVM args" in `crash_assistant_app.log` for that option first.
- **Checked on 21.1.268:** all 25 deptest cases; the real Modrinth pack on a moving train, opening a world last saved on 21.1.230; and singleplayer save and reopen. Nothing differed from 21.1.230.
- **Not checked:** Windows, several players at once, long sessions.

### `RegisterGuiOverlaysEvent` → `RegisterGuiLayersEvent`

The 1.20.1 client-overlay event was renamed and slightly reshaped. `registerAboveAll` / `registerBelowAll` replace the per-id register call. Affects `VersionHudOverlay`. ([commit `288500f`](https://github.com/bh679/dungeon-train-mc/commit/288500f))

### `TickEvent.LevelTickEvent` / `TickEvent.ClientTickEvent` → split events

`TickEvent` is gone. NeoForge 1.21.1 uses separate per-phase events (`LevelTickEvent.Pre` / `LevelTickEvent.Post`, `ClientTickEvent.Pre` / `Post`). Subscribers must declare which phase they want; there's no `event.phase` field anymore. ([commit `c2ee329`](https://github.com/bh679/dungeon-train-mc/commit/c2ee329))

### `SimpleChannel` → `CustomPacketPayload`

NeoForge dropped Forge's `SimpleChannel` net registration. All packets must implement `CustomPacketPayload`, register via `RegisterPayloadHandlersEvent`, and serialize via `StreamCodec`. ([commit `8fb0550`](https://github.com/bh679/dungeon-train-mc/commit/8fb0550))

### `@Mod.EventBusSubscriber` → `@EventBusSubscriber`

NeoForge cleaned up the event-bus subscriber annotation. Drop the `Mod.` prefix. Only matters when reading older code — the new annotation is in `net.neoforged.fml.common.EventBusSubscriber`.

### `NbtIo` File → Path

`NbtIo.read(File)` / `write(File, ...)` are gone in 1.21.1 — replaced by `Path` overloads. Callers that built `File` objects from world data folders must switch to `Path`. ([commit `504ef03`](https://github.com/bh679/dungeon-train-mc/commit/504ef03))

### Vertex / color builder API rewrite

`vertex(...)` / `color(...)` / `endVertex()` chain on `BufferBuilder` was replaced by `addVertex(...)` / `setColor(...)`. Affects every custom render. ([commit `504ef03`](https://github.com/bh679/dungeon-train-mc/commit/504ef03))

### `FluidInteractionRegistry.canInteract` sync-loads neighbour chunks — defer, don't skip (v0.1019.0)

**Symptom:** the third and last member of the fluid-tick freeze family (#1450): with both Sable seams
above already closed, player logs at DT 0.999.0–0.1001.0 still showed 5–60 s server-thread stalls,
every stack ending in `FluidInteractionRegistry.canInteract:62 → InteractionInformation.lambda$new$2:121
→ Level.getFluidState → ServerChunkCache.getChunk (managedBlock)`, from a fluid tick in
`LevelChunk.postProcessGeneration` at a chunk border.

**Root cause:** `canInteract(level, pos)` — called from `LiquidBlock.onPlace` and
`LiquidBlock.neighborChanged` — asks every registered interaction predicate about the six face
neighbours of the liquid block, and NeoForge's built-in predicates read them with
`level.getFluidState(relativePos)` / `level.getBlockState(relativePos)`. On a `ServerLevel` that is
`getChunk(FULL, true)`: a synchronous generation when the neighbour's chunk is not loaded, and each
generated chunk's own post-processing can repeat it into the next. Bytecode of `forge-universal 21.1.228`:
`canInteract` itself reads only `pos` (offset 2); the neighbour reads live inside the predicates, which is
why the guard sits at the method head rather than around one call.

**DT's fix** ([#1651](https://github.com/bh679/dungeon-train-mc/pull/1651)) — **defer, don't skip.**
[`FluidInteractionNoLoadMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/FluidInteractionNoLoadMixin.java)
injects at the head of `canInteract`. Interior blocks (both local coordinates in 1..14) take a zero-lookup
fast path. For a border block, if a chunk across that border is not loaded (`getChunkNow == null`) the call
returns `false` ("no interaction") and the position goes into a per-level
[`FluidInteractionDeferral`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/world/FluidInteractionDeferral.java)
store. [`FluidInteractionDeferralEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/FluidInteractionDeferralEvents.java)
drains the store on `LevelTickEvent.Post` and re-runs `canInteract` once every missing chunk is loaded — so
obsidian / cobblestone / basalt still form, a moment later, and the server thread never waits for terrain.
Unlike the two Sable seams (which read air), the outcome here is preserved rather than dropped, so no
opt-in setting was needed.

**Bounds and the one visible cost:** at most 4096 pending positions per level; an entry older than 5 minutes
is dropped unreplayed (the train has left; that chunk is not coming). A dropped entry is a lava/water pair
at a chunk border that never turned to stone. `debug.log` carries a `[fluid.defer] dim=… deferred= replayed=
expired= dropped= pending=` line every 10 s per level; a large `expired` share in a lag report is a finding
(#1653). Dev baselines: 66/336 expired headless with no rider, 24/1012 with a rider, 0/332 in a short
singleplayer session; `dropped` always 0.

**Not covered:** third-party interaction predicates that read positions other than the six neighbours.
**Maintenance:** `canInteract` is public NeoForge API and identical on 21.1.228, 21.1.230 and the
21.1.268 build the modpacks ship; still re-verify the target on any NeoForge bump.

## Adventure Item Names (AIN)

DT requires the sibling mod [Adventure Item Names](https://github.com/bh679/adventureitemnames-mc) (AIN) as an external download — **not** bundled via jarJar (`adventureitemnames_min_version` floor in `gradle.properties`, currently **0.48.0** — note DT itself compiles and dev-runs against a *newer* AIN than the floor requires: as of DT v0.593.0 `adventureitemnames_version` is 0.49.0 while the floor stays 0.48.0, so a player on 0.48.0 still loads and simply never rolls names added since. The modpack pins the newer build; see [AIS](#adventure-item-stats-ais) below for the same contract). AIN names loot items and, standalone, also names **mobs** — every villager (100%) and passive animal (5%) at spawn, everywhere in the world, via a blanket `Mob.finalizeSpawn` mixin.

### Mob naming is gated to the train

**Since:** DT 0.272.0 ([PR #337](https://github.com/bh679/dungeon-train-mc/pull/337)) — requires AIN ≥ 0.39.0.

With DT installed, AIN's ambient mob naming is restricted to entities **on the train**: off-train / vanilla-world villagers and passive animals are no longer auto-named. On-train mobs (carriage villagers, on-train mob-group passives) are named as before. **PlayerMob naming is unaffected** — it bypasses the gate inside AIN.

**How it works:** AIN 0.39.0 exposes a generic veto hook — `NamingConfig.registerMobNameGate(Predicate<Mob>)`, consulted by `NameComposer.applyMobName` for villagers + passive animals only. DT registers [`TrainMembership::isOnTrain`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainMembership.java) in `DungeonTrain.commonSetup`. The predicate is a cheap tag-prefix check (`dungeontrain_contents_pidx_*` — the same tag carriage contents and on-train mob-group spawns already carry), so it runs allocation-free on every mob spawn. AIN stays train-agnostic: with no DT present it registers no gate and names everything as before.

It is a **pure veto** — it can only suppress off-train naming, never break on-train naming. Loot/item naming is unaffected; only ambient mob naming is gated. `TrainMembership` is also the single source of truth that `VillagerTrainSpawnEvents` and `MobDifficultyEvents` use for their own on-train checks.

### Required version floor

**Since:** DT 0.581.0 ([PR #1002](https://github.com/bh679/dungeon-train-mc/pull/1002)) — floor raised 0.45.0 → **0.48.0**.

Rendered into `neoforge.mods.toml` as `versionRange="[0.48.0,)"`. Unlike the AIS 0.7.0 raise, this one is **not** a seam requirement — DT calls nothing in AIN that 0.45.0 lacks. It moved for content currency: 0.47.2 and 0.48.0 add twelve Discord supporters to the name pool plus the Archivist Society place and Archivist/Detective title prefixes, and a player on 0.45.0 never rolls any of them.

Because the platform apps only resolve newest-satisfying-range on a **fresh** install, existing direct-install players on AIN 0.45.0–0.47.2 are hard-blocked until they update AIN manually. Modpack players are unaffected — both packs pin 0.48.0.

## Adventure Item Stats (AIS)

DT requires the sibling mod [Adventure Item Stats](https://github.com/bh679/adventureitemstats-mc) (AIS) as an external dependency (`adventureitemstats_min_version` floor in `gradle.properties`, currently 0.7.0). DT's loot and difficulty pipelines call AIS's `StatsModifier.applyStats` for deterministic Gaussian stat rolls, and `ItemStatLevelScaling` layers DT's per-tier progression bonus on top.

### Config expectation → session Free Play

**Since:** DT 0.501.0 ([PR #829](https://github.com/bh679/dungeon-train-mc/pull/829))

DT expects AIS's runtime config (`config/adventureitemstats.properties`) to match AIS's defaults — DT's balance is tuned against them. At server start DT compares the file against the **installed AIS build's own** `AisConfig.defaults()` (never a stale hardcoded table, so an official AIS defaults change in a newer build is not mistaken for tampering; a built-in AIS 0.7.0 table is kept only as a guarded fallback should a future AIS relocate `AisConfig`). Parse semantics mirror AIS exactly — per-key fallback on malformed values, unknown keys ignored — so a config AIS would treat as defaults is never flagged.

On deviation the session runs in [Free Play](Features#ais-data-integrity--session-free-play-on-changed-settings) (session-only), and the join notice offers one-click **`/fixaisconfig`**: timestamped backup, then defaults restored. AIS reads its config once at game launch, so the fix takes effect on the next game/server restart.

### Other sibling configs held to defaults (v0.983.0)

PlayerMob's combat/scavenging settings and Edible Backpacks' `resetOnDeath`/`maxSlots` are held to their defaults by the DT config check. Edible Backpacks' settings are a NeoForge config that in-game editors (Configured) can change live; PlayerMob's apply from the next launch. See [DT config integrity](Features#dt-config-integrity--free-play-on-changed-balance-settings).

## Edible Backpacks — effect card spacing

**Since:** DT 0.2637.0 ([PR #3563](https://github.com/bh679/dungeon-train-mc/pull/3563), Edible Backpacks 0.34.0 / [EB #31](https://github.com/bh679/ediblebackpacks-mc/pull/31), Dungeon Perks 0.16.0 / [DP #20](https://github.com/bh679/dungeonperks-mc/pull/20))

Vanilla squeezes the inventory's effect cards together once more than five effects are active, counting hidden ones and ignoring the screen height. Edible Backpacks now counts only the cards that are shown, and overlaps them only when they no longer fit the height of the screen.

Dungeon Perks (drawing and hover) and DT's Live box (`StreamerBoxOcclusion`) both ask `BackpackEffectPlacement.list(screen)` where the cards are, so never work the position out separately. That call is why Edible Backpacks' floor is 0.34.0.

## Edible Backpacks — ground pickups

**Since:** DT 0.1275.0 ([PR #1988](https://github.com/bh679/dungeon-train-mc/pull/1988), Edible Backpacks 0.20.0 / [EB #14](https://github.com/bh679/ediblebackpacks-mc/pull/14))

Items picked up off the ground use the backpack panels. Backpack stacks of the same item are topped up first, even while the inventory has room. Next comes the vanilla inventory, and whatever is left fills empty unlocked backpack slots. When it collects is each player's choice: **Options → Dungeon Train → General → Backpack Auto-Collect** — *Off*, *While Open* (default: nothing is collected while the panels are closed) or *Always* (collects into the backpack even while the panels are closed). Since DT 0.1282.0 ([PR #1992](https://github.com/bh679/dungeon-train-mc/pull/1992), Edible Backpacks 0.21.0 / [EB #15](https://github.com/bh679/ediblebackpacks-mc/pull/15)); the row writes EB's CLIENT config `autoCollect` (`ediblebackpacks-client.toml`), which `ClientAutoCollect` sends to the server on login and on change (`AutoCollectPayload`, guarded by `hasChannel`, so an older-EB server just keeps While Open) and EB stores on the player's backpack data (saved, kept through death). EB wraps only the `Inventory.add` call inside `ItemEntity.playerTouch` (`mixin/ItemEntityMixin`), so pickup events, the take animation, stats and the pickup delay are all vanilla. Another pickup mod wrapping the same call chains with it. EB's SERVER config `autoCollect` (default on) switches it off for everyone, overriding the per-player choice. It is a convenience, not balance, so the DT config check does **not** hold it to its default.

## Trade Everything

DT requires the sibling mod [Trade Everything](https://github.com/bh679/tradeeverything-mc) as an external download (`tradeeverything_min_version` floor in `gradle.properties`; un-bundled from jarJar in PR #1029 once its Modrinth/CurseForge listings went live) — the villager **Trade Anything** slot ([feature page](Feature-Villager-Trading)). Fully mixin-driven on vanilla merchant classes (`MerchantContainer.updateSellItem`, `AbstractVillager.setTradingPlayer`/save path, `MerchantMenu.tryMoveItems`); all injects are exception-guarded so third-party trade hooks degrade to vanilla trading instead of wedging villagers. Third-party mods listening to `TradeWithVillagerEvent` will observe synthetic trades.

## Keep Trim

DT requires the sibling mod [Keep Trim](https://github.com/bh679/keeptrim-mc) (`keeptrim_min_version` floor in `gradle.properties`, currently 0.2.0) on the **hybrid** contract shared with Dungeon Backup and Sable Fence & Trapdoor Fix: jarJar'd inside the DT jar for Modrinth and manual installs, *and* declared `keep-trim(required)` on CurseForge (listing 1691315) so the CurseForge app installs it as its own mod — NeoForge's JarSelector drops the nested copy when a top-level one is present. History: bundled since v0.839.0 / PR #1359 (no listing existed) → fully external in PR #1388 / DT 0.863.0 once CurseForge approved → hybrid in PR #1452 / DT 0.909.0 (see below). crafting-grid repair keeps the left-most (then top-most) input's armor trim ([feature note](Features#repairing-armor-keeps-its-trim-keep-trim)). A single `@Inject` at `RETURN` of `RepairItemRecipe.assemble` that sets `DataComponents.TRIM` on the result — the same injection point [AIS](#adventure-item-stats-ais) uses to carry rolled `ATTRIBUTE_MODIFIERS` through a repair; the two write disjoint components and co-exist (verified in the dev client with AIS 0.7.0). No config, registries or networking; no Sable surface.

**Why hybrid: Modrinth is behind CurseForge for this one.** Keep Trim's Modrinth listing (`keep-trim`, HE6l2LC9) has been in review since 2026-09-11. While DT 0.863.0–0.908.x treated it as fully external, `release.yml` could only declare the relation on CurseForge (mc-publish cannot resolve a non-public slug), the Modrinth modpack pinned the GitHub release asset through a `modrinth_pending_url` stopgap in `modpack.config.json`, and anyone installing the DT *mod* standalone from Modrinth or by hand hit `Mod dungeontrain requires keeptrim 0.2.0 or above — not installed` with nothing findable to install (a Legacy Launcher player reported exactly this). PR #1452 / 0.909.0 therefore re-bundled it: the modpack entry is `curseforge_only: true` (kept out of the `.mrpack`, shipped as a CurseForge Include), and the pending-URL stopgap is unused. Deptest Case G (nested only — the Modrinth/manual layout) and Case A (top-level copy present — the CurseForge-app layout) cover both paths. The board item "Keep Trim on Modrinth approved → finish the sibling wiring" now records the decision to make once the listing is public: stay hybrid (the DB/SFF default) or go fully external on both platforms.

## Pigman Villagers

DT requires the sibling mod [Pigman Villagers](https://github.com/bh679/pigmanvillagers-mc) (`pigmanvillagers`, floor `pigmanvillagers_min_version` 0.1.2) and **jarJars** it inside the DT jar on every platform (since PR #1579, DT 0.973.0) — it has no CurseForge or Modrinth listing yet (v0.1.2 is a GitHub release). Once the listings exist, the choice is hybrid (like [Keep Trim](#keep-trim)) or fully external. Declared `required`, **side BOTH**: the pigman flag is synced entity data added to `Villager`, so client and server must both have it (automatic while it is jarJar'd). Mixins: `Villager` (synced flag + NBT `PigmanVillager`/`PigmanRolled` + first-tick roll), `Entity.playSound` (pig voice), `EntityRenderDispatcher.getRenderer` + `VillagerRenderer` (player-model renderer), and `StructureTemplate`'s entity pass (`placeEntities` in vanilla/Fabric, `addEntitiesToWorld` on NeoForge/Forge) clearing a template's captured roll. DT's own template placers call `compat/PigmanVillagersBridge.freshRoll` (→ `PigmanVillagersApi.clearRoll`); `ContentsEntitySnapshot` deliberately does not, since it restores the same villagers. A mod that registers its own villager renderer keeps working, just without pigmen. No physics or collision surface — verified riding a moving Sable train.

## Ender Chest Persistence (ECP)

DT requires the sibling mod [Ender Chest Persistence](https://github.com/bh679/enderchestpersistence-mc) as an external download (`enderchestpersistence_min_version` floor in `gradle.properties`). ECP keeps one Ender Chest per player per game mode, outside any world save. DT registers a `SlotKeyProvider` (`EnderChestLockBridge`) that pins a Free Play run onto the `creative` slot and scopes legit chests by difficulty profile.

### Crash safety — the chest is checkpointed on every player save (ECP 0.5.0, DT v0.893.0)

Up to ECP 0.4.0 the store file was written only at logout and server stop. A crash skipped both, and on the next login `restore()` put the *previous logout's* chest over vanilla's fresher autosaved `EnderItems` — players saw their Ender Chest rolled back to before the session they crashed in. Since 0.5.0 `EnderChestStore.checkpoint` runs from `PlayerEvent.SaveToFile` (autosave, `/save-all`, logout) and after every slot swap (`swapGameMode`, `refreshSlot` — i.e. `/gamemode` and DT's Free Play lock), writing only when the slot actually changed so an idle autosave neither touches the file nor rotates `.bak`. The residual loss window is the last autosave interval, the same one vanilla already has for the rest of the player's inventory. DT's floor (`enderchestpersistence_min_version`) moved to 0.5.0 with it — the floor is the only lever that upgrades existing installs.

### Free Play chest expansion rides ECP's file format unchanged (v0.883.0)

The [114-slot Free Play chest](Features#free-play-ender-chest--expand-to-114-slots) needs no ECP change: ECP serialises whatever container is live through vanilla's `createTag`/`fromTag` (`Slot` byte per entry, bounded by `getContainerSize()`), so a bigger live container round-trips as-is, and slots 0–26 stay the vanilla 27 so a legit slot never receives an index ≥ 27.

**Ordering matters at login.** ECP restores the stored chest into the live container at `PlayerLoggedInEvent` NORMAL priority. If the live container is still 27 slots at that moment, `fromTag` silently drops every stack past slot 27 — and the next logout saves the truncated chest back over the full one. `EnderChestExpansionEvents` therefore restores capacity at **HIGHEST**, before ECP, and decides purely from the player's own record (the flag file, or — self-healing fallback if the flag went with a reinstall, since ECP's store lives in OS app-data and DT's flag in the instance — `EnderChestLockBridge.freePlaySlotReachesBeyond` reading ECP's `<uuid>.dat` directly for any `creative` entry with `Slot ≥ 27`). It deliberately does **not** consult the Free Play verdict, which isn't settled that early: a legit run with the flag on file gets a silently oversized container behind the vanilla 27-slot menu, which nothing legit can address.

## Hybrid siblings: Dungeon Backup + Sable Fence & Trapdoor Fix (+ Keep Trim)

**Since DT v0.891.0 ([PR #1421](https://github.com/bh679/dungeon-train-mc/pull/1421)); [Keep Trim](#keep-trim) joined the contract in v0.909.0 ([PR #1452](https://github.com/bh679/dungeon-train-mc/pull/1452)) while its Modrinth listing is in review — everything below applies to it too (`keep-trim(required)` on CurseForge, `curseforge_only: true` in the modpack config).** [Dungeon Backup](https://github.com/bh679/dungeonbackup-mc) (`dungeonbackup`, floor `dungeonbackup_min_version` 0.2.0 — DT's player-data backup/recovery system extracted in v0.862.0) and [Sable Fence & Trapdoor Fix](https://github.com/bh679/sable-fence-trapdoor-fix-mc) (`sable_fence_trapdoor_fix`, floor `sablefencetrapdoorfix_min_version` 0.1.2) follow a **third contract**, neither fully bundled like Discord Presence nor fully external like AIN/AIS/PMOB/ECP/TE/KT:

- **Jar-in-jar inside the DT jar** (`jarJar` in `build.gradle`) — so the Modrinth listing, the Modrinth modpack, and anyone installing by hand have both built in with nothing extra to download. The Modrinth side has no relation, no modpack entry and no `SiblingMod` entry for them by design.
- **Required external mods on CurseForge only** — `release.yml` declares `dungeon-train-backup(required)` + `sable-fence-trapdoor-fix(required)` in the CurseForge list, and the CurseForge modpack ships them as Includes (`curseforge_only: true` on their `modpack.config.json` entries keeps them out of the `.mrpack`). The CurseForge app therefore installs both from their own pages, which get the download credit.
- **Both copies present is fine:** NeoForge's `JarSelector` strips a nested jar whose mod id is already provided by a top-level file in `mods/` (`Attempted to select a dependency jar for JarJar which was passed in as source: <id>` — the `mods/` copy wins). `neoforge.mods.toml` declares both `required` with `[<floor>,)`, so a top-level copy older than the floor is rejected at load rather than silently used. The dependency-contract harness covers both layouts: Case A (top-level jars present → dedupe warnings, clean boot) and Case G (nested only → clean boot, sibling mixin applied).

## Hybrid add-ons: Stream Detect + DPI Bypass Detect (DT v0.961.0 / v0.962.0)

**Since [PR #1554](https://github.com/bh679/dungeon-train-mc/pull/1554), bundled since [PR #1556](https://github.com/bh679/dungeon-train-mc/pull/1556).** DT used to read the running-process list itself (OSHI, names only) for two title-screen prompts. That code now lives in two small client-side sibling mods (Fabric/Forge/NeoForge):
- [Stream Detect](https://github.com/bh679/streamdetect-mc) (`streamdetect`, CurseForge 1711267): is OBS or Streamlabs open? This drives the Videos icon's **Share stream!** tab and the Videos page's Submit pulse.
- [DPI Bypass Detect](https://github.com/bh679/dpibypassdetect-mc) (`dpibypassdetect`, CurseForge 1711272): is zapret or GoodbyeDPI running? This drives the **Connection Blocker Detected** card.

**Why split out.** Reading the process table is the kind of thing that can send a mod into CurseForge's manual review, and DT releases many times a week. Moving it into its own small mods means that review eventually lands on them, not on DT.

**Contract: hybrid, like [Keep Trim](#keep-trim).**
- Both are **jarJar'd inside the DT jar** on every platform, pinned to 0.1.1 (the build uploaded to CurseForge), while their CurseForge listings are in review.
- Once CurseForge approves them, CurseForge switches to installing them as sibling mods: CurseForge-only `(optional)` relations, `curseforge_only: true` modpack entries. NeoForge's JarSelector then drops the nested copy.
- Modrinth stays jar-in-jar; there's no Modrinth listing yet.
- Until the switch-over, DT's CurseForge upload still contains the detection code inside `META-INF/jarjar/`.
- `neoforge.mods.toml` declares both `optional`, `[0.1.0,)`, `side=CLIENT`.
- All UI and wording stays in DT. `compat/StreamDetectBridge` and `compat/DpiBypassDetectBridge` call the add-on APIs behind a `ModList` check, from a nested holder class. A missing add-on, or one whose API fails to link, reads as "nothing found".
- Dev seams: `-PstreamingTest=obs64.exe` and `-PdpiBypassTest=winws.exe` set the add-ons' `streamdetect.test` / `dpibypassdetect.test` properties.
- Deptest: Case A (top-level copies → nested skipped) and Case G (DT jar only → loaded from the nested copies).

## Lost City Terrain Fit (hybrid sibling, DT v0.1068.0)

DT requires the sibling mod [Lost City Terrain Fit](https://github.com/bh679/lostcityterrainfit-mc) (`lostcityterrainfit`, floor `lostcityterrainfit_min_version` 0.4.0, pinned build `lostcityterrainfit_version` 0.5.0). It is how Big Lost City's buildings sit in the ground — footprint-floor seating, the no-carve + fill-only beard, terrain and water climbing over the ruins — extracted from DT in 0.1031.0; DT still decides *where* the cities start (`worldgen/LostCityStructures`) and vetoes the sibling's own `lostcityterrainfit:all_biome/*` copies. Requires Big Lost City; WWOO optional. Declared `required`, side BOTH.

**Contract: hybrid, like [Keep Trim](#keep-trim), since [PR #1704](https://github.com/bh679/dungeon-train-mc/pull/1704).** jarJar'd inside the DT jar for Modrinth and manual installs, *and* declared `lost-city-terrain-fit-wwoo-and-vanilla(required)` on CurseForge (listing 1717775, approved 2026-09-29) with a `curseforge_only: true` modpack entry (file 9474603) so the CurseForge app installs it as its own mod — NeoForge's JarSelector drops the nested copy when a top-level one is present. No Modrinth listing yet. `_version` is pinned to the exact CurseForge upload so the nested and top-level jars are byte-identical; `_min_version` is the API floor DT calls and is what `neoforge.mods.toml` renders. Deptest key `lctf` rides Case A (CurseForge layout — nested copy skipped) and is absent from Case G (Modrinth layout — nested copy loads); both boot cleanly. No physics or collision surface.

**From sibling 0.4.0 (DT v0.1691.0, floor raised to 0.4.0, [PR #2522](https://github.com/bh679/dungeon-train-mc/pull/2522)):**

- **DT's own buildings are seated too.** `appliesTo` now also accepts `dungeontrain:lost_city/*` and `dungeontrain:building_slot`. Before this they used vanilla `WORLD_SURFACE_WG` placement, so in water their pad sat on the surface as a floating platform. They now sit on the sea floor and flood, and on land the hill leans into them, as with Big Lost City's buildings.
- **Footings reach the ground.** There is no depth cap any more. They hang from the pad, or a padless template's lowest layer, never from higher blocks: leaning and ruined towers overhang past their pads, and footing those builds huge walls.
- **Overlap covers the columns under a piece**, so a later building's air can't cut another building's footing.
- **Left alone on purpose:** natural caves under seabed. A gap below a pad block that is the world's own ground is a cave, not a hanging pad.
- **Existing worlds:** new chunks only. A building already started in a saved world keeps its height.

**From sibling 0.5.0 (DT v0.1879.0, floor unchanged at 0.4.0, [PR #2729](https://github.com/bh679/dungeon-train-mc/pull/2729), [sibling #5](https://github.com/bh679/lostcityterrainfit-mc/pull/5)):**

- **Flooded buildings no longer spill items.** A decoration that flowing water washes away (vanilla's `FlowingFluid#canHoldFluid` for water: cobwebs, cave vines, buttons, flower pots, carpets, end rods) now yields to the world when still water stands in its cell, above it or beside it (`LostCityGroundProcessor#washesAway` / `#yieldsToWater`). Before, the sea broke them as soon as it flowed in. Each black skyscraper holds about 2,000 cobwebs and 3,000 cave vines, so a lag report (AshSeven, 0.1875.0, x ≈ 37,700) showed overworld entities climbing from 608 to 1,652. Headless A/B, same seed and 670-block strip: dropped items 1,342 → 154, average tick 12.6 → 6.3 ms.
- **Still open:** about 250 falling blocks per strip at generation, unchanged by this fix.
- **Modpack pin:** the CurseForge modpack entry still pins the 0.4.0 file (9474603) until the 0.5.0 file clears CurseForge review. Refresh `file_id`, `version` and `sha1` together so the nested and top-level jars stay byte-identical.
- **Existing worlds:** new chunks only.

## Discord Presence + Mod Verification (hybrid since DT v0.1280.0)

**Contract: hybrid, like [Keep Trim](#keep-trim), since [PR #1994](https://github.com/bh679/dungeon-train-mc/pull/1994).** Both stay jarJar'd inside the DT jar for Modrinth and manual installs, *and* are declared `<slug>(required)` on CurseForge with `curseforge_only: true` modpack entries, so the CurseForge app installs each as its own mod and NeoForge's JarSelector drops the nested copy:
- **Dungeon Train Mod Verification** (`dtmodverify`, the Free Play file-verification engine): CurseForge 1738856, file 9128034 (0.1.1, approved 2026-10-13). `dungeon-train-mod-verification(required)` since PR #1940; still `optional` in `neoforge.mods.toml` (DT falls back to the id-only whitelist without it).
- **Discord Presence** (`discordpresence`): CurseForge 1573749, file 9146819 (0.68.0). Its Modrinth listing (KRNiOrqL) isn't public and the `discordpresence` Modrinth slug belongs to an unrelated mod, so it can't go fully external yet. `neoforge.mods.toml` now renders the floor `discordpresence_min_version` (0.68.0), not the pin, so routine DP bumps don't raise the bar for players or stale the modpack pin.

Deptest keys `dp`/`dmv` ride Case A (CurseForge layout: the top-level copy wins) and are absent from Case G (Modrinth layout: the nested copy loads); both boot cleanly. joml-primitives is the only other nested jar and stays nested (third-party library, no CurseForge listing).

## Fast Paintings + Moonlight (required, DT v0.892.0)

**Third-party hard dependencies** since [PR #1425](https://github.com/bh679/dungeon-train-mc/pull/1425):
[Fast Paintings](https://www.curseforge.com/minecraft/mc-mods/fast-paintings) `1.21-1.3.0` (MehVahdJukaar) and its
library [Moonlight](https://www.curseforge.com/minecraft/mc-mods/selene) `1.21.1-3.6.4`. Declared `required` in
`neoforge.mods.toml` as floors (`[1.21-1.3.0,)` / `[1.21.1-3.6.4,)`), pinned in both modpacks as required downloads
(`fast-paintings(required)`, `selene(required)` — Moonlight's CurseForge slug is `selene`), and put on the dev
classpath from the Modrinth maven **by version id** (`PQ155hbf` / `BnjVBHVl` — version *numbers* are shared across
loaders and re-uploads there, so they are ambiguous coordinates).

**Mod-page relations differ by platform slug.** In `release.yml`, CurseForge `curseforge-dependencies` has
`fast-paintings(required)` + `selene(required)`; the Modrinth `dependencies` list has `fast-paintings(required)` +
`moonlight(required)` (Moonlight's Modrinth slug is `moonlight`). PR #1425 only added the CurseForge pair, so Modrinth
versions up to v0.934.0 didn't declare either and the Modrinth app didn't auto-install them — fixed in
[PR #1500](https://github.com/bh679/dungeon-train-mc/pull/1500). `scripts/modpack/check-relations.py` now fails CI if
any `dependency_type: required` modpack entry with a `modrinth_project` (and not `curseforge_only`) is missing from
the Modrinth list.

### Why paintings are blocks now

Fast Paintings' `HangingEntity.tick` mixin converts every painting entity into `fastpaintings:painting` blocks on its
first tick: one **master** cell holding a `PaintingBlockEntity` (`variant`), plus **slave** cells for anything larger
than 1×1, related by `master = cell.above(y_offset).relative(facing.getClockWise(), x_offset)`. Blocks are what Sable
moves natively and what structure templates capture, so paintings stop being the one decoration that drifted, vanished
or fell off a carriage: editor saves carry them as palette + BE NBT (0 entities), shared carriages round-trip them through
the relay delta upload, and `setblock` on a live moving carriage survives. DT's decor-entity path
(`TemplateDecor.DECOR_TYPES`, `TrainStaticContentsCarrier`) keeps `minecraft:painting` for legacy templates and still
carries **item frames**, which FP does not touch.

A template holding those blocks is air for anyone without the mod — that is why FP is a hard dependency rather than a
companion.

### Flipped stamps re-hang paintings (`compat/PaintingTransformProcessor`)

`PaintingBlock` overrides neither `mirror()` nor `rotate()`. The default contents-flip roll (`FlipOptions.DEFAULT` = Z,
50 % per carriage, `Mirror.LEFT_RIGHT`) therefore left every painting beside the far wall still facing the near one; no
support ⇒ `canSurvive` fails ⇒ every cell pops as a loose painting item. Even with the facing fixed, a mirror reverses the
run, so the master would sit at the wrong end and every slave would point at air.

`PaintingTransformProcessor` (a `StructureProcessor` on every flipped contents stamp and on `TrackGenerator`'s mirrored
pillar stamps) runs at `finalizeProcessing` over the moved block list and hands the painting cells to
`PaintingBlockLayout.relayout`: facing ← `rotation.rotate(mirror.mirror(facing))`, the master ← the cell at the start of
the new run (least along `facing.getCounterClockWise()`, top row), offsets re-derived, block-entity tag moved to the new
master. Handles X/Z mirror, 90°/180° rotation and DT's vertical flip. **The image is not mirrored** — the painting re-hangs
on the wall it now stands beside. Finds the block by registry id and its properties by name, so DT compiles without FP.
If FP ever adds its own `mirror()`, this double-applies — re-check on FP bumps.

Verified headless (18 carriages, 8 Z-flipped → 8/8 kept every cell, facing the new wall, master on the correct end,
variant intact; 0/N before).

### Two paintings sharing a cell pop both

FP's group-destroy cascade: overwriting one cell of a painting destroys the whole painting, including cells another
painting just claimed. A contents template painting that lands on a shell template painting kills both — a
template-authoring rule, not a code bug (it masqueraded as a flip failure during testing).

### Template stamps never use flag 3 (`CarriageStampGuard.STAMP_FLAGS`, DT v0.916.0)

**Since:** DT 0.908.0 ([PR #1451](https://github.com/bh679/dungeon-train-mc/pull/1451)) for the fix, DT 0.916.0
([PR #1461](https://github.com/bh679/dungeon-train-mc/pull/1461)) for the single owner + guard.

`StructureTemplate.placeInWorld(…, 3)` — `Block.UPDATE_ALL`, the flag vanilla structure blocks and `/place` use —
fires `neighborChanged` on every cell already down each time the next one lands. FP answers that with `canSurvive`,
which wants the picture's master block entity **and** every one of its cells present already; half-way through a 3×2
that is false, so FP removes the whole group and drops the item. Every picture in a relay build popped on load.
`Block.UPDATE_CLIENTS` (2) still runs the neighbour cascade, once, in `placeInWorld`'s own final pass after every cell
and its NBT are in — the play-side stamps had always used it, which is why they kept their pictures.

That choice now has one owner: **`CarriageStampGuard.STAMP_FLAGS`** (`= Block.UPDATE_CLIENTS`, rationale in its
javadoc). `template/TemplateStamp` wraps the common guard + `placeInWorld` + `TemplateDecor.replace` shape for the
editor plot loaders, builder and persistence restores; the stamps that erase inside the guard or use a non-default
decor rule reference the constant directly. **`StampFlagsSourceScanTest`** scans `src/main/java` and fails the
build on any `placeInWorld(` whose last argument is not `STAMP_FLAGS`, so a future loader cannot quietly bring
flag 3 back. Out of scope, on purpose: cage/outline `setBlock(…, 3)` writes, `PortalBuilder`'s procedural
`UPDATE_ALL` fills, and `BuilderStructureStamp`.

## Discord Presence

DT bundles the sibling mod [Discord Presence](https://github.com/bh679/discordpresence-mc) via jarJar (`discordpresence_version` in `gradle.properties`). It posts player presence (join / online / death) to a Discord channel and is **off by default** — a server owner opts in by setting a webhook URL + bot token in `config/discordpresence-server.toml`. For join / online / advancement presence the bundled mod hooks vanilla events itself; for player **death** DT compiles against its public `DiscordService` API to post a custom run recap (see [Death screen → Discord mirror](Feature-Death-Screen-Buttons#discord-mirror)) and suppresses the mod's generic auto-death message.

### v0.2.0 — per-player threads + advancement embeds

**Since:** DT 0.284.0 ([PR #351](https://github.com/bh679/dungeon-train-mc/pull/351)) — bundles discordpresence 0.2.0.

v0.2.0 adds **persistent per-player Discord threads** (one thread per player, anchored to their first-join message; later joins, deaths and advancements route into it) and **colour-coded advancement embeds** (green = task/goal, purple = challenge, matching the in-game frame colour).

**New bot permissions required**, on top of v0.1.0's Add Reactions / Read Message History / View Channel: **Create Public Threads**, **Send Messages in Threads**, **Embed Links**. Without *Embed Links* the thread + messages still post but advancement embeds won't render; without the thread permissions the per-player thread is never created.

**Advancement embeds need the bot token, not just the webhook** — they post *into* the per-player thread, and webhooks cannot create or post in threads. With a webhook but no bot token you get join/death messages only, no advancements.

**Config keys** (`config/discordpresence-server.toml`, server-deploy only — DT ships no bundled config):

- `advancementNamespaces` — which advancement namespaces to announce. Default `[]` = **all** namespaces; set `["dungeontrain"]` to announce only DT's advancements.
- `createThreadOnJoin` (default `true`), `threadNameTemplate`, `threadAutoArchiveMinutes`, `firstJoinMessageTemplate`, `onlyDisplayAdvancements`, `advancementMessageTemplate`.

**Gotcha — silent when unconfigured:** with blank `webhookUrl`/`botToken` the mod is **disabled entirely**. A player earning an advancement in-game then posts nothing to Discord — that's expected, not a bug. The per-player thread mapping (UUID → thread id) persists to `config/discordpresence-threads.json`; its appearance after a join is the sign the bot authenticated and created the thread.

## FerriteCore

**Since:** DT 0.318.0 ([PR #445](https://github.com/bh679/dungeon-train-mc/pull/445)).

The Dungeon Train **modpack** ships [FerriteCore](https://www.curseforge.com/minecraft/mc-mods/ferritecore) (CurseForge project `429235`) as an on-by-default **Include** — a memory-usage reducer that deduplicates in-memory data structures (block-state neighbour/shape caches, property→value maps, data-component maps, and on the client baked models / quads). It is referenced as the pack's own CurseForge file, never bundled into DT's jar. Players can untick it at install; the standalone mod is unaffected.

### Why it is safe with Sable

FerriteCore touches **no rendering, physics, collision, or chunk logic** — it only deduplicates data structures at registry/model load. It therefore never crosses the surfaces Sable rewrites (sub-level collision, the kinematic driver, chunk-map plot handling), so there is no interaction to break. Verified in a dev `runClient`: FerriteCore co-loads with Sable + DT, all ten of its mixin configs (`blockstatecache`, `fastmap`, `dedupmultipart`, `datacomponents`, `dedupbakedquad`, …) apply cleanly, and the client reaches the title screen with zero crashes.

### Memory benchmark

DT is content-heavy — it jarJars AIN/AIS/PlayerMob/Discord Presence/Ender Chest Persistence into its own jar — so a running instance holds a lot of block-state/registry/model data. That is exactly the profile FerriteCore helps. The table below is an A/B of **retained heap** (used memory after a forced full GC — the live set, with garbage filtered out), measured with FerriteCore as the only variable.

| Where | Without FerriteCore | With FerriteCore | Saved |
|---|---|---|---|
| Client — title screen (post model-bake) | 339.7 MB | 279.4 MB | **−60.3 MB (17.8%)** |
| Dedicated server — vanilla world (spawn) | 299.8 MB | 274.4 MB | **−25.4 MB (8.5%)** |
| Dedicated server — DT world preset (spawn) | 284.7 MB | 230.5 MB | **−54.2 MB (19.0%)** |

The **DT world preset** shows the strongest saving — DT's repeated dungeon block-states are prime dedup targets. The client title screen additionally benefits from FerriteCore's model / baked-quad dedup on top of the block-state dedup, which the server (no models) does not get. The cost is ~+0.6 MB of metaspace (FerriteCore's own classes); there is no FPS or CPU effect — it is a memory-only optimization.

**Method:** for each arm the FerriteCore jar is toggled in `run/mods/`, the JVM is launched headless, and retained heap is read with `jcmd <pid> GC.run` then `jcmd <pid> GC.heap_info`, taking the median of three steady-state readings (confirmed by flat metaspace). Numbers come from a dev (deobfuscated) build, which runs heavier than a production install, so the **percentage is the portable figure**, not the absolute megabytes.

## ModernFix

**Added:** [PR #451](https://github.com/bh679/dungeon-train-mc/pull/451) — modpack only; lands in the next DT release.

The Dungeon Train **modpack** ships [ModernFix](https://www.curseforge.com/minecraft/mc-mods/modernfix) (CurseForge project `790626`, pinned to `modernfix-neoforge-5.27.14+mc1.21.1`) as an on-by-default **Include** — a launch-time, world-load, and memory optimiser (lazy registry/resource loading, deferred model baking, optional dynamic resources). It is referenced as the pack's own CurseForge file, never bundled into DT's jar. Players can untick it at install; the standalone mod is unaffected.

### Why it is (mostly) safe with Sable

Unlike FerriteCore (pure data-structure dedup), ModernFix applies a **large mixin set** and has an optional *dynamic resources* feature, so it touches more surfaces — a higher (though still low) chance of interacting with Sable's sub-level / render rewrites or DT's own mixins than a pure memory mod. In practice it co-loads cleanly: across many dev-client runs and a dedicated-server run, ModernFix's mixins applied with **zero apply failures and zero crashes** alongside the full DT + Sable stack (Sable, Sable Companion, Veil, AIN/AIS/PlayerMob/Discord Presence). A DT world loaded and the train assembled with the player riding the moving flatbed, ModernFix active, no crash. Its `dynamic_resources` feature is **off by default**, and every feature is individually togglable in ModernFix's config if anything ever conflicts with Sable or DT's mixins.

### Performance A/B

ModernFix's headline wins (launch-time JAR scanning, client render / model / resource memory) show most on a **production install with many mods**. Measured here in two constrained environments, with ModernFix as the only variable:

| Environment | Metric | Without ModernFix | With ModernFix | Δ |
|---|---|---|---|---|
| Dev client (exploded classpath) | launch → main menu | ~9.7 s | ~9.7 s | ~0 (see note) |
| Dedicated server (real JARs) | startup `Done()` | 3.95 s | 3.81 s | **−3.5%** |
| Dedicated server (real JARs) | steady-state RSS | 1360 MB | 1313 MB | **−47 MB (−3.5%)** |

The **dev client shows no launch difference** — expected: a dev `runClient` loads mods from an exploded classpath (no JARs to scan/dedup, ModernFix's main launch lever) and runs only ~12 mods. The **dedicated server** (real JARs) shows a small, consistent win on both startup and memory (both ModernFix runs beat both baseline runs). The larger client-side gains (rendering / model / resource memory, large-pack launch) are not exercised here — they need a production *client* install (the real modpack), where ModernFix is designed to shine.

**Method:** ModernFix toggled in `run/mods/`. Dev-client launch from the `Game took Xs to start` / Veil `Finished uploading vanilla shaders` log markers (paired runs). Server startup from NeoForge's `Done (Xs)!` line; RSS via `ps -o rss` at steady state, 2 runs per arm, full DT + Sable stack on a vanilla world (no crashes, no mixin-apply failures in any run). Dev (deobfuscated) numbers run heavier than production, so treat the **percentages as the portable figures**, not the absolute megabytes.

### Sable auto-splits a disconnected sub-level → DT suppresses it (v0.473.0)

Every server tick, `ServerSubLevel.tick()` runs a per-sub-level connectivity splitter, `SubLevelHeatMapManager.tick()` (gated only by the global `SableConfig.SUB_LEVEL_SPLITTING` boolean). It flood-fills the sub-level's solid blocks and, when a player mines blocks so an island becomes disconnected and free-floating, `split()` carves that island into a **brand-new `ServerSubLevel`** (inheriting the origin via `setSplitFrom`). On a carriage that meant mining part of the structure spawned the loose blocks as **their own drifting mini-ship**.

DT trains are **kinematic** — `SableManagedShip.applyTickOutput` teleports the whole body every tick, they are not force-simulated — so internal block connectivity is irrelevant to how a train moves. Splitting therefore only ever produces the visible bug.

**DT's fix** ([#786](https://github.com/bh679/dungeon-train-mc/pull/786)): [`SubLevelHeatMapSplitMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/SubLevelHeatMapSplitMixin.java) (`remap = false`) cancels `SubLevelHeatMapManager.tick()` at HEAD for DT-managed sub-levels, gated by [`SableManagedShip.isDungeonTrainManaged`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableManagedShip.java) — an O(1) probe over the existing `DRIVERS_BY_UUID` map (+ a `getSplitFromSubLevel()` origin walk). Disconnected blocks now stay welded in the group's block grid and keep travelling with the train; **non-DT Sable ships still split normally**. Cancelling `tick()` is safe: `onSolidAdded`/`onSolidRemoved` still run to keep the heat map current (they're just never consumed), and mass/collision are handled separately by `MassTracker`/`SubLevelPhysicsSystem`. It is also **net-cheaper** on the tick loop — a per-tick flood-fill is replaced by one map lookup. Follows the same gating pattern as `ServerSubLevelFreezeMixin`/`SubLevelPhysicsSystemFreezeMixin`; **re-verify the `tick` method + `subLevel` field names on any `sable_version` bump**.

### Sable's entity-collision sweep sync-loads chunks → DT makes it non-loading (v0.503.0)

Sable redirects `Entity.move` into `SubLevelEntityCollision.collide`, which sweeps the entity's bounds against every intersecting sub-level using a throwaway `LevelAccelerator`. That accelerator's `grabChunkFast` first tries the non-blocking visible-chunk-holder path, but falls back to `Level.getChunk(x, z)` — a **synchronous main-thread chunk load + generate**. When an item or mob collided against a train plot chunk whose (expensive) DT worldgen hadn't run yet, the whole server thread froze — multi-second to multi-minute stalls (frozen trading, dead menus, hanging quit), captured by the server stall watchdog as `ItemEntity.tick → … → ServerChunkCache.getChunkFutureMainThread`.

**DT's fix** ([#831](https://github.com/bh679/dungeon-train-mc/pull/831)): two `remap = false` mixins. [`SubLevelEntityCollisionNoLoadMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/SubLevelEntityCollisionNoLoadMixin.java) flags the per-sweep accelerator through the `NoSyncLoadChunkAccess` duck interface; [`LevelAcceleratorNoSyncLoadMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/LevelAcceleratorNoSyncLoadMixin.java) then swaps the flagged instance's fallback to non-blocking `ServerChunkCache.getChunkNow`, treating a missing chunk as an `EmptyLevelChunk` (pure air). The flag is **instance-scoped**: every other `LevelAccelerator` user in Sable — including `setBlockFast` block *writes* — keeps the loading behaviour, so nothing can silently write into an empty chunk. Real players never enter this sweep (`collide()` short-circuits `ServerPlayer` at the top). Zero hot-path cost: the wrap only executes on the already-exceptional fallback branch. **Accepted tradeoff:** an item/mob colliding against a not-yet-generated plot chunk sees air and may fall through geometry that doesn't exist server-side yet. Complementary to the trailing-carriage force-load work ([#519](https://github.com/bh679/dungeon-train-mc/issues/519)) — that prevents one specific unload case; this makes *any* unloaded-chunk collision non-blocking. **Re-verify `grabChunkFast` + the single `new LevelAccelerator` site in `collide` on any `sable_version` bump.**

### Stronghold ring cache — mixin ordering (DT v0.983.0)

ModernFix's `perf.cache_strongholds` wraps the `ServerLevel` constructor's `ensureStructuresGenerated()`
call to record where its ring cache lives, and redirects the ring search's background executor to a pool it
creates only once that path is known. DT's `ServerLevelDeferRingGenMixin` skips that same call for the
overworld (the ring search runs later, once DT's biome context is published — v0.967.0). In v0.982.0 DT's
skip nested *outside* ModernFix's wrap, so the path was never recorded and every new world died with
`NullPointerException: Exception generating new chunk` (or sat at 33% on the loading screen).

Fixed in v0.983.0 (PR #1603): the DT mixin runs at priority 900 so it nests *inside* ModernFix's wrap, and
`compat/ModernFixStrongholdCache` records the path through ModernFix's `IChunkGenerator` duck as a
backstop that does not depend on mixin order. ModernFix's cache is written on the first boot and read on
the next (`Using cached stronghold positions`), and stronghold positions match with or without ModernFix.
**Any change to that constructor hook must be re-tested with the ModernFix jar in `run/mods`** — the dev
client does not load ModernFix by default, so the crash is invisible there.

## Vivecraft (VR)

[Vivecraft](https://modrinth.com/mod/vivecraft) is an **optional, player-installed** VR mod — it is **not bundled and not in the DT modpack**. DT ships a small, gated compat layer so VR works on the train (added in **v0.382.0**, [#629](https://github.com/bh679/dungeon-train-mc/pull/629)).

### VR swing hit-detection builds a ~20M-block AABB on a sub-level → Sable aborts + log-spams

When a VR player stands on a carriage (a Sable sub-level, world pivot ≈ `2.048e7`), Vivecraft's `SwingTracker.activeProcess` broad-phases melee candidates with `mc.level.getEntities(mc.player, swingAABB)`. The swing box is built from a mix of the player's **render** position and the player entity's stored **sub-level (tick)** position, so it spans from real coords to the shipyard pivot — ~20 **million** blocks across. Sable's `SubLevelInclusiveLevelEntityGetter.get(AABB, …)` rejects any query with `AABB.getSize() > 100000` (`MAX_GET_SIDE_LENGTH`): it **returns nothing** *and* logs at ERROR on logger `dev.ryanhcode.sable.Sable` with a freshly-captured `new Throwable("Stack Trace")` **every call**. On the train that fires ~15×/sec **on the render thread** → frame hitching (the reported "lag"; FPS + heap are fine — it's I/O stutter), and the swing finds no targets so **VR melee silently fails on the train**.

**DT's fix (two parts):**
- **Log-spam:** [`SableAabbLogFilter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/logging/SableAabbLogFilter.java) — a message-specific Log4j2 filter installed at mod construction that DENYs **only** the `"abnormally large AABB"` line on the `dev.ryanhcode.sable.Sable` logger (NEUTRAL for everything else — Sable's log level is **not** raised). Always-on; independent of Vivecraft.
- **VR melee:** [`SwingTrackerSubLevelAabbMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/vivecraft/SwingTrackerSubLevelAabbMixin.java) — an **optional** client mixin (separate config `dungeontrain.vivecraft.mixins.json`, gated by `VivecraftMixinPlugin` → `LoadingModList.get().getModFileById("vivecraft") != null`; **string-targeted**, so **no Vivecraft compile dependency**). A MixinExtras `@WrapOperation` on both `ClientLevel.getEntities(Entity, AABB)` calls in `activeProcess` rebuilds an oversized swing box into `player.getBoundingBox().inflate(4.0)` (pure, unit-tested helper `client.vivecraft.SwingAabbClamp`), so Sable resolves it against the sub-level and returns the on-carriage mobs instead of aborting.

**Scope:** VR melee-on-train + the log-spam only — **not** locomotion, controller ray-casts, VR GUI, or seated play (flagged as follow-up).

**Gate:** because Vivecraft is absent from most installs, the mixin config is gated by an `IMixinConfigPlugin` rather than listed in the always-on config — this avoids a "target class not found" error when Vivecraft isn't present. Use this pattern for any future optional-mod mixin. The plugin's presence check must use `LoadingModList` (early class-transform phase), **not** `ModList.get()` (not yet populated then).

**Testing caveat:** the live VR swing **can't be exercised on macOS** — there's no OpenVR/SteamVR runtime (Vivecraft's own `MCOpenVR.initializeOpenVR` throws `UnsatisfiedLinkError: libopenvr_api.dylib` when toggling VR, then falls back to flat mode; that error is Vivecraft's, not DT's). Verified in dev instead: the mixin **applies to the real `SwingTracker`** with a real Vivecraft 1.21.1-1.3.13 jar (`Mixing …SwingTrackerSubLevelAabbMixin into …SwingTracker`, no `InvalidInjectionException`), and the clamp is unit-tested against the exact log AABB. Live swing→hit needs a **Windows/Linux + SteamVR + headset**.

**Upstream (already reported — no duplicates filed):** Sable log-spam — [#823](https://github.com/ryanhcode/sable/issues/823), #893, #527, #1317 (and [#180](https://github.com/ryanhcode/sable/issues/180), maintainer marked *won't fix*). Vivecraft sub-level/moving-contraption compat — [#438](https://github.com/Vivecraft/VivecraftMod/issues/438), #304.

### Sodium + Iris ship in the modpack — Sable mandates the *modern* Sodium line (v0.509.0)

The DT **modpack** (not the standalone mod jar) bundles **Sodium** and **Iris**, both enabled by default. Iris ships with **no shaderpack selected**, so it's perf-neutral until a player drops a pack into `shaderpacks/` — the modpack simply makes shaders a one-flip option. DT-the-mod never bundles or requires either; they're declared as compatible/optional dependencies on the CurseForge/Modrinth pages only.

**The pins are not free choices — Sable dictates them.** Sable 2.0.2's `neoforge.mods.toml` declares Sodium **`incompatible` below `0.8.12-alpha.2+mc1.21.1`** (Sable renders its sub-levels through Sodium's *modern* pipeline — `mixin/sublevel_render/impl/sodium/*` + `compatibility/sodiumextras/*`). So:

- **Sodium** must be the modern **0.8.x** line — mainline **0.6.x is rejected by Sable**. Pinned to **`0.8.12`** (stable, 2026-07-06).
- **Iris** must be a build that supports Sodium 0.8.x on 1.21.1. As of 2026-07 the **only** such build is a **beta**, **`1.8.14-beta.1`** — every *stable* Iris (≤1.8.12) still targets Sodium 0.6.x. Shipped by explicit decision despite the beta status.

Sable carries **first-class Iris compat** too (`compatibility/iris/SableIrisCompat` + `ExtendedShaderMixin`), so shaders-on-sub-levels is supported by design, not a hack.

**Verified (DT v0.509.0, dev client, full stack Sable 2.0.2 + Sodium 0.8.12 + Iris 1.8.14-beta.1 + DT + siblings):** all mods load (`{sodium} 0.8.12`, `{iris} 1.8.14-beta.1`); **zero mixin-apply failures**; Sable's `SodiumWorldRendererMixin` binds into `net.caffeinemc.mods.sodium.client.render.SodiumWorldRenderer`; Iris's `mixins.iris.compat.sodium.json` (19 mixins) engages and Sodium force-disables its own sky/fog mixins in favour of Iris (normal handoff); the client loads into a world with Sable sub-levels active and shuts down cleanly (no crash report). One Iris mixin, `MixinGameRenderer_NightVisionCompat`, is skipped in dev (class-version 65 > the config's declared `JAVA_8`) — a night-vision-under-shaders detail, non-fatal.

**Not yet eyeballed:** the *visual* moving-train paths — train render under Sodium while riding a moving ship, a shaderpack enabled on the train (Sable's `compatibility.iris.*`), and ride-photo capture staying non-black now that Veil **and** Sodium both cache the main framebuffer (see [Ride photos](Feature-Ride-Photos) / the in-context double-render). Do this before a public release.

**Version coupling:** the Sodium floor + Iris pin are documented in `gradle.properties` (Sable-bump checklist item #6) and `modpack/modpack.config.json`. **A future Sable bump can raise the Sodium floor and strand Iris** — re-check both when bumping `sable_version`. Iris↔Sodium are also version-locked to each other.

### Sodium replaces chunk meshing — a render mixin on the vanilla path is dead code under it (v0.719.0)

**Any DT mixin that changes how a *block* is meshed must exist twice**, once for vanilla and once for Sodium. Sodium does not delegate to vanilla chunk meshing; it reimplements it. Its `ChunkBuilderMeshingTask` goes straight from `BlockModelShaper.getBlockModel(state)` to its own `BlockRenderer.renderModel(BakedModel, BlockState, BlockPos, BlockPos)`, which emits quads through FRAPI (`emitBlockQuads` → `bufferDefaultModel` → `BakedModel.getQuads`). **`ModelBlockRenderer.tesselateBlock` — the NeoForge 12-arg overload `SectionCompiler` calls — is never invoked.**

This bit the upside-down band: its per-block visual flip wrapped `tesselateBlock`, so from the band's debut until **v0.719.0** ([PR #1181](https://github.com/bh679/dungeon-train-mc/pull/1181)) in-band terrain rendered **upright** for anyone running Sodium — which is every Iris user and every modpack player, shaders on or off. It looked correct only in a plain dev client. This is also the most likely explanation for the older "terrain near the tracks renders upright" report.

**The shape of the fix, worth copying for any future meshing mixin:**

- Hoist the decision into a plain client helper (`client/UpsideDownRenderFlip`) so the two pipelines can never drift apart.
- Add a second mixin on Sodium's entry point (`mixin/client/sodium/BlockRendererUpsideDownMixin`). Target it **by class name** with `@Mixin(targets = "…")` — every parameter of `renderModel` is a vanilla type, so **Sodium stays off the compile classpath**. Its third argument is the world position; the fourth is the section-local origin.
- Gate the config on the mod being loaded (`SodiumMixinPlugin`, a copy of `VivecraftMixinPlugin`), and set `"injectors": {"defaultRequire": 0}` in `dungeontrain.sodium.mixins.json` so a future Sodium refactor degrades to the old behaviour instead of failing to launch.

**Model-level changes carry over for free.** Sodium ultimately calls `getQuads` on whatever `BakedModel` it is handed, so the existing `UpsideDownBakedModel` wrapper worked verbatim — it only had to be handed over. A change made by *rewriting vertices during meshing* would not port so cheaply.

**The exit crossfade flips only mirrored blocks ([PR #3615](https://github.com/bh679/dungeon-train-mc/pull/3615), bug report 5DB5KGCV).** The exit used to flip every block at or above the mirror plane, so the returning upright hills above y 78 drew upside down: their grass was inverted and snow layers floated under the next block. Now `UpsideDownMirror` gives each exit cell to one layer: both gates read one island noise (`UpsideDownBand.exitIslandNoise`), and the overworld owns a cell whenever its gate passes. `ClientUpsideDownBand.isExitMirrorBlock` repeats that test from the synced seed, train height and carriage width, so only the mirror's blocks flip, at any height. The track's bed and rail rows stay upright. Exit chunks generated before v0.2688.0 used two independent noises, so some of their blocks may flip wrongly.

**What does *not* need duplicating:** `Level.getShade`-based work. Sodium's light pipelines call `BlockAndTintGetter.getShade`, and its `LevelSlice.getShade` delegates straight to `ClientLevel.getShade`, so `LevelGetShadeMixin`'s in-band side-lighting already applies under Sodium.

**To verify a meshing mixin actually applied under Sodium**, launch the dev client with `JAVA_TOOL_OPTIONS=-Dmixin.debug.export=true`, join a world, then disassemble the dumped class: `javap -c run/.mixin.out/class/net/caffeinemc/.../BlockRenderer.class | grep dungeontrain`. A `defaultRequire: 0` config fails **silently**, so "no errors in the log" proves nothing on its own.

### Shader packs: Nether and End pipelines re-warm whenever Iris drops them (v0.2189.0)

[PR #3084](https://github.com/bh679/dungeon-train-mc/pull/3084). Under a pack, DT renders the Nether and End bands with the pack's own Nether and End programs (`ShaderWorld` reports those dimensions to Iris, and `ShaderWorldCrossfade` renders both worlds during a fade). Iris builds one pipeline per dimension and caches it, but `PipelineManager.destroyPipeline()` throws the whole cache away on every pack change, pack option change and world join. A world join always counts, because Iris' `iris$resetPipeline` compares dimension ids by reference and `getCurrentDimension()` builds a new id each call, which is the `overworld => overworld` log line. DT used to warm the two pipelines only at login. The next band fade after any of those events then compiled one mid-ride: the most common client freeze in the Nov 2026 lag reports.

DT now reads Iris' destroy counter (`getVersionCounterForSodiumShaderReload`). On the first frame after it changes, DT builds the Nether, End and Overworld pipelines, then renders once with every one of them except the world that frame draws first. That pays each pipeline's first-frame chunk rebuild up front: Iris runs `LevelRenderer.allChanged()` in `beginLevelRendering` on a pipeline's first frame, not when it is built, so a drop while settled inside a band used to leave the Overworld for the band-exit fade (fixed in [PR #3104](https://github.com/bh679/dungeon-train-mc/pull/3104), measured small: about 0.3 s at most). Outside the real Overworld no warm runs; the crossfade never does there. Most drops put the warm behind a screen the player is already waiting on (the loading screen, the DT shader menu, Iris' options screen), but **Iris' reload and toggle keybinds drop the cache in live play**: the warm then adds about 3 to 5 s straight after Iris' own ~3 s reload. Measured on Complementary Unbound: a fade after a pack change went from a 2,186 ms frame to 141 ms, and after an option change from 1,581 ms to 164 ms. A same-dimension respawn keeps the level, so it never dropped the pipelines. Without Iris or without a pack nothing runs. Each warm logs `Re-warmed shader pipelines … (gen N, screen=X, rendered [..]) in M ms`; `screen=none` in a lag report usually means the player pressed Iris' reload or toggle key mid-ride. If the generation method is missing (an older Iris), DT warns once and warms only at login.

### Renderer mixins are gated both ways; the dimensional-carriage prewarm rides Sodium's own build queue (v0.823.0)

**A DT mixin on a vanilla renderer method that Sodium *merges* is a fatal crash on every Sodium/Iris client, and `require = 0` does not save it.** v0.818.0's arrival fix injected into `LevelRenderer.setupRender`; Sodium's `LevelRendererMixin` merges that method, and Mixin refuses to inject into a merged method with an `InvalidInjectionException` at INJECT_PREPARE — fatal, before the title screen. `require = 0` only suppresses "no injection point matched". Every modpack install crashed at launch until v0.822.0 (#1334). The rule now: vanilla-only renderer hooks live in `dungeontrain.vanillarenderer.mixins.json`, gated by `VanillaRendererMixinPlugin` to apply **only when Sodium is absent** (the inverse of `SodiumMixinPlugin`), and any new mixin under `mixin/client/` is booted against the Sodium + Iris stack before it merges.

**What the arrival needs exists twice, like block meshing.** The seal cut that hides the world beyond a twin's bedrock is recomputed from the *current* camera at the head of vanilla's `setupRender`; under Sodium the same recompute sits at the head of `SodiumWorldRenderer.setupTerrain` (`SodiumWorldRendererPortalSealMixin`), because Sodium culls through its own `Viewport` (hooked by `ViewportPortalSealMixin`) and would otherwise read a cut one frame stale on the swap frame — the flash.

**Building the destination ahead of the swap has no public Sodium API.** `RenderSectionManager.scheduleRebuild` returns early unless the section is already built, and Sodium builds only what its occlusion walk reaches — for a sealed room far below bedrock, the frame you arrive. DT's `RenderSectionManagerPrewarmMixin` pushes the room's pending sections, eight a frame, into Sodium's **`ZERO_FRAME_DEFER`** queue at the head of `updateChunks`; that queue is drained first, on an unbudgeted collector, and awaited before the frame draws, so each section is built and its pending update cleared the same frame. Three things that do *not* work, each measured: the `INITIAL_BUILD` queue (drained last, budgeted, never cleared — it grew to 6,000 duplicates); gating on `!isBuilt()` (the room lands in chunks the client already holds, so its sections are built-*empty* with a *rebuild* pending — test `getPendingUpdate() != 0`); and caching the deque (Sodium refills `taskLists` from its collector after every walk — cache the enum key, look the deque up per frame). The vanilla `PortalPrewarmTicker` stands down when Sodium is loaded: Sodium 0.8 leaves vanilla's `viewArea` in place, so it was meshing sections Sodium never draws, on the main thread.

**Version coupling:** the two mixins that `@Shadow` Sodium internals (`RenderSection.getPendingUpdate`, `RenderSectionManager.sectionByPosition` / `taskLists`) apply only on Sodium **`0.8.*`** — a missing shadow is fatal under `required: true`, unlike a missing injection point under `defaultRequire: 0`. On any other Sodium line the prewarm stands down (first-visit pop-in returns) and the game launches. Re-check when the Sable bump moves the Sodium pin.

## Scribble

**Since:** DT 0.642.0 ([PR #1079](https://github.com/bh679/dungeon-train-mc/pull/1079)) — bundled in the **modpack** (CurseForge project `1051344`, Modrinth `scribble`), pinned to **1.5.1+mc1.21-neoforge**. Never bundled into DT's jar, and DT does not compile against it.

[Scribble](https://github.com/chrrs/scribble) makes writing a book in-game bearable: page insert/delete, undo/redo, and save/load a book to a file. Books written with it look identical to everyone else, with or without the mod.

### Never `allChanged()` as a side effect — one-worker Sodium clients freeze on a full reload (v0.921.0)

A player on an Intel UHD 610 (Sodium started **one** chunk-build worker) hard-froze on **< Back** from
Test the Carriage. Their log shows the render thread stopped ticking the instant the test-session packet
called `LevelRenderer.allChanged()`, while the integrated server kept going; the same call on test *entry*
had already cost 3 s + 21 s of client stall. On the way out it landed in the same tick as the teleport home
and a 1 M-block sweep of the test window, on a renderer that had just thrown away every mesh.

`allChanged()` was there because Skybox Blocks flip between "there" (collide + occlude) and "not there"
when a test starts or ends, and standing meshes were built against the other answer. But only sections
that *contain* a Skybox Block — plus their six neighbours, whose faces the occlusion shape culls — can
mesh differently. `SkyboxSectionRebuild` now palette-tests the sections in render distance
(`LevelChunkSection.maybeHas`) and marks just those through `LevelRenderer.setSectionDirty(int,int,int)`,
the vanilla entry point Sodium overrides with its own scheduler, so one call serves both renderers.

Rules of thumb from this one:

- A full renderer reload is a deliberate *user* action (the Skybox Blocks toggle in Settings keeps its
  `allChanged()`); it is never an acceptable side effect of a packet, a teleport, or a state flip.
- Under Sodium the build-worker count follows the CPU; on a 2-core machine it is **one**, and the render
  thread waits on it for the sections it must have this frame. Budget rebuilds for that machine.
- `ResumeRenderDiagnostics` is the tell in a player log: it dumps 30 ticks after any 2 s gap — a single
  dump line followed by silence while the server thread keeps logging is a hung render thread, not a crash.

Not covered: Skybox Blocks aboard a Sable carriage are meshed by Sable's plot-space renderer, which the
dirty pass does not reach — a carriage-resident wall keeps its previous mesh until its next rebuild.
The still-synchronous `PortalClear.clearBox` on Back is tracked in #1469.

### The colour picker is removed, not hidden

DT wants the written page close to vanilla, so `ClientDisplayConfig.isScribbleColorPickerVisible()` (default `false`) strips Scribble's 16 swatches from the book-editing screen. **Setting `visible = false` does not work** — Scribble's `invalidateControlButtons` re-asserts visibility on page insert/delete, page change, undo/redo and entering signing mode, and it re-asserts only `visible`, not `active`, so the swatches came back looking live but doing nothing. DT instead *unregisters* the widgets on `ScreenEvent.Init.Post`; Scribble's own `colorSwatches` list keeps live references, so nothing NPEs. See `ScribbleColorPickerToggle` for the full reasoning (including why this is an event, not a mixin — DT's mixin config is `required: true`, so targeting a soft-dependency mod would need an `IMixinConfigPlugin` purely to stay inert when Scribble is absent).

### `centerBookGui` moves the whole book — anything drawn from `Render.Post` must follow it

**Scribble ships `centerBookGui = true` BY DEFAULT.** Its `BookScreenMixin` slides the entire book-view GUI down by `(screenHeight - 192) / 3`:

| Injection | What moves |
|---|---|
| `shiftBackgroundY` (`@ModifyArg` on `renderBackground`) | the `book.png` texture |
| `shiftCloseButtonY` / `shiftPageButtonY` (`@Redirect`) | the close + page-turn widgets |
| `translateRender` / `popRender` | a matrix translate around **everything `BookViewScreen.render` draws** — page text *and* the "Page N of N" indicator |
| `shiftTextStyleY` / `shiftHoverTooltipY` | the matching hit-tests |

The trap: **`popRender` is at `RETURN` of `render()`, and NeoForge fires `ScreenEvent.Render.Post` after that.** Anything DT draws from `Render.Post` therefore lands *outside* Scribble's matrix and does not move with the book. Vanilla's own geometry (book at y=2, page indicator y=18, page text y=32, page buttons y=159) stops being where the book actually is.

This bit the [community-book vote page](Feature-Book-Voting) — fixed in **DT 0.649.0** ([PR #1085](https://github.com/bh679/dungeon-train-mc/pull/1085)). Its rows came off a hardcoded `BOOK_TOP = 2`, so at a ~22px offset the train's question was drawn straight through the "Page 2 of 2" line, and at larger offsets (1080p @ GUI scale 3 → ~56px) the thumbs and report icon rendered over empty screen **while their hitboxes stayed behind** — the controls did not click where they appeared.

**The pattern to copy for any future book-screen overlay:** do not read the offset from Scribble (DT never links against it). Read it off vanilla — the back page-turn button, which `createPageControlButtons()` fixes at `y = 159` and which any re-centring mod must move by the same amount:

```java
private static int bookTop() {
    PageButton back = ((BookViewScreenAccessor) (Object) screen).dungeontrain$getBackButton();
    return back == null ? BOOK_TOP : BOOK_TOP + back.getY() - VANILLA_PAGE_BUTTON_Y;
}
```

That is correct for re-centring mods generally and an exact no-op when none is installed. Hitboxes must use it too, not just the draw calls.

### Version note

DT's toggle targets **1.5.1**, which has no config option for the colour picker (the swatches are built unconditionally in its `BookEditScreenMixin.initButtons()`). Scribble 2.x added `showFormattingButtons`, but it needs MC 1.21.4+ and also hides the bold/italic column, which DT keeps. Scribble 2.x additionally replaces the screens outright (`ScribbleBookViewScreen`) rather than mixing into them — **re-verify the `bookTop()` probe if the pin is ever moved to 2.x**.

## Particle Effects

**Enabled companion (v0.889.0)** — [Particle Effects](https://www.curseforge.com/minecraft/mc-mods/particle-effects)
(LopyMine / KlashRaick) ships **on by default** in both the CurseForge and Modrinth modpacks. It replaces
the flat vanilla colour swirl of every status effect with a unique textured particle per effect, so a
glance tells you what a player or mob is under. DT-the-mod neither bundles nor depends on it; it is a
`particle-effects(optional)` platform relation only.

**Client-only, no server side.** `side="CLIENT"` in its `neoforge.mods.toml` — auto-skipped on dedicated
servers, nothing networked, nothing in saves. Declares NeoForge `[1,)` and MC `1.21.1` exactly, so it
does not constrain `neo_version`. It carries two client mixin configs (`particle_effects.mixins.json` and
an `inventory_particles` compat set) and marks `inventory_particles < 2.0.1` incompatible — not in the pack.

**Verified with the shipped render stack:** loaded alongside the pack's pinned Sodium 0.8.12 + Iris
1.8.14-beta.1 with Sable choosing its Sodium renderer mixins — clean boot, world join and shutdown, zero
mixin apply failures. Licence CC-BY-ND 4.0: bundled by reference (platform file id), never modified.
**Pinned** 1.5.0 (CF file `8325471`, Modrinth `AH6BZ7jO`).

## Advanced Shulkerboxes

**Enabled companion (v0.973.0)**: [Advanced Shulkerboxes](https://www.curseforge.com/minecraft/mc-mods/advanced-shulkerboxes)
by henkelmax ships **on by default** in both the CurseForge and Modrinth modpacks. Right-clicking a Shulker
Box in the main hand opens its inventory without placing it. DT-the-mod neither bundles nor depends on it;
it is an `advanced-shulkerboxes(optional)` platform relation only.

**Server-side logic.** modId `shulkerbox`, `side="BOTH"` dependencies on NeoForge `[21.0.0-beta,)` and MC
`[1.21,1.21.1]`, with no other dependencies. Modrinth lists the client as unsupported, so a multiplayer
server needs the mod installed as well. It carries a small `shulkerbox.mixins.json` item-use set. In the dev
client its refmap warning is harmless, because NeoForge 1.21.1 runs Mojang mappings.

**Verified:** loads in the DT dev client alongside Sable and the sibling mods with no mixin failures (PR #1578).
It is licensed All Rights Reserved, so the modpacks bundle it by reference (platform file id) and never modify it.
**Pinned** 1.21.1-2.0.5 (CF project `253861`, file `5610975`; Modrinth `TFonUZnY`). This is the only NeoForge
1.21.1 build, and it is on the beta channel.

## Cubes Without Borders: borderless fullscreen (modpack companion, [PR #2827](https://github.com/bh679/dungeon-train-mc/pull/2827))

Kira-NT's [Cubes Without Borders](https://modrinth.com/mod/cubes-without-borders) (MIT, modId `cwb`) ships **on** in the **Modrinth pack only** ([PR #2828](https://github.com/bh679/dungeon-train-mc/pull/2828)), until upstream fixes the server crash below ([Kira-NT/cubes-without-borders#155](https://github.com/Kira-NT/cubes-without-borders/issues/155)). It was briefly in both packs (#2827), but no release shipped it to CurseForge. It replaces the fullscreen on/off toggle with **Fullscreen Mode**: Off, Exclusive, Borderless or Windowed. Fullscreen stays off by default; turning it on goes borderless rather than exclusive. With Sodium 0.8.12 the row sits on Sodium's video page: CWB registers through Sodium's config API (`@ConfigEntryPointForge`) and replaces `sodium:general.fullscreen`. The mod adds no gameplay content and was already approved for fair play (`community_approved`).

- **Client only. It crashes a dedicated server.** Its `@Mod` class has no `dist` and is `@OnlyIn(CLIENT)`, so a NeoForge server with the jar stops at `Attempted to load class dev/kirant/cwb/CWB$NeoForge for invalid dist DEDICATED_SERVER`. The Modrinth pack skips it on servers (`server_side: unsupported`). Its CurseForge file is tagged Client **and** Server, so a server pack built from CurseForge's side tags would include it. A server made by copying a client's `mods/` is already broken by Sodium, which fails its own LWJGL pre-launch check there.
- **No overlap** with DT's mixins, or with Sodium's, Iris's or ModernFix's (`Window`, `Main`, `Minecraft.pauseGame`/`setOverlay`, vanilla `VideoSettingsScreen`).
- **Config button:** needs YACL or Cloth Config, so it appears in the Modrinth pack only (YACL is `modrinth_only`).
- Its option **Pause on Lost Focus (Multiplayer)** is on by default. Turned off, DT's AFK auto-pause in multiplayer, with the window unfocused, reports a pause without showing the pause screen.

Audit: [`modpack/audits/cubes-without-borders.md`](https://github.com/bh679/dungeon-train-mc/blob/main/modpack/audits/cubes-without-borders.md).

## What Are They Up To + CoroUtil (modpack companions, DT v0.1099.0)

Both modpacks ship **What Are They Up To** (modId `watut`) with its required library **CoroUtil**
(`coroutil`), on by default. It shows what other players are doing — typing, in a menu, idle — on
their model. Dungeon Train itself does not depend on it and never touches its classes; it is a
modpack roster entry only, whitelisted for fair play. It only animates real players.

**It has to match on both sides.** WATUT registers its two payloads (`watut:nbt_server`,
`watut:nbt_client`) as non-optional, so NeoForge refuses the connection when only one side has it.
Tested on a real NeoForge 21.1.230 server (2026-10-02, WATUT 1.21.0-1.2.7):

| Server | Client | Result |
|---|---|---|
| with WATUT | with WATUT | Joins |
| **without** WATUT | with WATUT (a modpack player) | **Refused** — both channels "missing on the server side, but required on the client" |
| with WATUT | **without** WATUT | **Refused** — both channels "missing on the client side, but required on the server" |
| without WATUT | without WATUT | Joins |

So:

- **Running a server for modpack players?** Install WATUT **and** CoroUtil on it. A server set up
  from the Modrinth pack gets both (they are marked server-required there).
- **Players who installed Dungeon Train without the modpack** need both jars too before they can
  join a server that has them.
- The disconnect message is "Incompatible client! Please use NeoForge …", which does not name the
  mod. The mod-mismatch screen behind it lists the `watut` channels.

WATUT without CoroUtil fails at mod loading with a clean "`coroutil` … `[1.21.0-1.3.7,)` …
MISSING" error (deptest Case P). Both are All Rights Reserved, so the packs bundle them by
reference and never modify them. **Pinned** WATUT 1.21.0-1.2.7 (CF project `945479`, file
`6418577`; Modrinth `uWr2aTW9`) and CoroUtil 1.21.0-1.3.8 (CF project `237749`, file `5622966`;
Modrinth `H2YXCYUY`) — 1.3.8 because it is the newest build on both platforms.

Not yet verified: how the indicators look on a moving carriage (needs two players).
`scripts/deptest/README.md` §"Client-join test" has the reproduction.

## Effortless Building

**Optional companion** — shipped **off** (opt-in) in the modpack, `optional` in `neoforge.mods.toml`, never a
compile dependency. DT ships two compat mixins for it (`dungeontrain.effortlessbuilding.mixins.json`,
`required:false`, gated on the mod's presence by `EffortlessBuildingMixinPlugin`; both reach its classes by
`targets` string + reflection, so a renamed seam degrades to "no effect", never a crash — the seams are those of
`effortlessbuilding-4.2+1.21.1`, whose classes sit under a relocated `neoforge.` package prefix):

- **Creative only (v0.1467.0).** Outside Creative (Survival, Adventure, Spectator) none of EB works.
  Server: `EffortlessBuildingPacketHandlerMixin` drops every place/break build-mode, undo/redo and
  modifier packet from a non-Creative player (`EffortlessBuildingGate#blockedOutsideCreative`) before the
  Free Play gate, so there is no prompt. Client: `EffortlessBuildingClientTickMixin` skips EB's
  `GameEvents.onClientTick` (Alt radial menu, modifier screen, undo/redo keys) plus `onRenderGui` /
  `onRenderLevel` (previews), and `EffortlessBuildingClientInterceptMixin` makes
  `BuildPipelineClient.shouldInterceptPlacing/Breaking` return false so clicks are vanilla
  (`client/EffortlessBuildingClientGate` drains queued key presses, closes an open EB screen and cancels a
  half-drawn shape). The editor is unaffected: it puts players in Creative.
- **Free Play gate (server, Creative).** `EffortlessBuildingPacketHandlerMixin` hooks its server packet handlers — a
  multi-block place/break, undo/redo, or switching a mirror / array / radial modifier **on** — and puts the run
  into Free Play behind the same confirmation as `/gamemode`. Merely installing it, or ordinary single-block
  placement, changes nothing. The same hooks wrap each build in an editor undo capture, since EB writes with raw
  `setBlock` and fires no block events the editor's recorder could see.
- **Variant clipboard shape paste (v0.893.0).** `EffortlessBuildingTriggerItemMixin` makes
  `BuildPipeline.isBuildTriggerItem` accept the editor's variant clipboard, so Floor / Wall / Cube (and the
  modifiers) open their shape UI with it in hand — the clipboard is a plain `Item`, and EB otherwise only arms a
  sequence for block items, its randomizer, buckets and digging tools. The resulting `PlaceBuildModePacket`
  is consumed server-side by `compat.EffortlessBuildingVariants`, which asks EB's own `BuildPipeline.SERVER`
  for the cell list and calls `VariantClipboardItem.pasteAt` on every cell inside the author's plot (pool, lock
  group, copy settings, mirror and container pool all come along), saving the plot and contents store once
  under one Ctrl+Z step. Cells outside the plot are skipped and counted; no item is consumed. With EB set to
  Disabled the clipboard's plain right-click paste still runs as before.
- **Shape breaks clear variant pools (v0.966.0).** EB's shape break fires no `BlockEvent.BreakEvent`, so the
  hand-break cleanup (`VariantBlockBreakHandler`) never ran and broken cells kept their variant pools.
  `compat.EffortlessBuildingVariantBreaks` now brackets `handleBreakBuildMode`: it notes the plot's occupied
  flagged cells before the break and drops the pool of each one left as air afterwards (diff-based, so EB's
  shape / mirror / array maths never need reproducing). The undo capture includes the plot's sidecar, so one
  Ctrl+Z restores blocks and pools. EB's own plain-`Z` undo restores blocks only; DT's "V" variant-mirror
  toggle is not applied to EB breaks.

## Distant Horizons

**Optional companion** — DH is an opt-in (off by default) entry in the Dungeon Train modpack and an
`optional` dependency in `neoforge.mods.toml`; it is never bundled and never required. Only the API is a
compile-time dependency (`maven.modrinth:distanthorizonsapi`), and DH ships those classes inside its own
jar, so nothing extra is downloaded or added to any run classpath.

**The modpack pins DH 3.3.3** (since DT 0.1255.0, [PR #1961](https://github.com/bh679/dungeon-train-mc/pull/1961)).
**Vista** (the TVs) declares `distanthorizons` `[3.3.1,)`, so any older DH stops the game at NeoForge's
"Mod vista only supports distanthorizons 3.3.1 or above" screen. The pack pinned 2.4.3-b until then, so
every pack player who switched DH on hit that screen once the Live Feed TVs shipped (#1900). Never pin DH
below Vista's floor: check Vista's `neoforge.mods.toml` whenever either is bumped.

History: DH 3.0.3-b crashed the JVM on DT world entry under both G1 and generational ZGC, which is why the
pack stayed on 2.4.3-b. 3.3.x enters a DT world cleanly.

### macOS native crashes: DH's GL_POLYGON_MODE read overflowed the heap (v0.970.0)

**Since:** DT 0.970.0 ([PR #1571](https://github.com/bh679/dungeon-train-mc/pull/1571)).

DH's `GLState.saveState()` (2.x `core.render.glObject.GLState`, 3.x `common.render.openGl.glObject.GLState`)
reads `GL_POLYGON_MODE` with a one-int `glGetInteger` (LWJGL's `GL32`/`GL33` before 3.3, DH's own
`com.seibel.distanthorizons.lwjgl.ILWJGLService` from 3.3 on). Apple's GL-over-Metal driver writes **two**
ints, so the second one landed 4 bytes past the end of the render thread's 64 KB `MemoryStack` buffer,
every frame, overwriting the low half of the next malloc block's first word. On macOS with DH that
surfaced as random JVM crashes with no DT frames: C2 `Chunk::chop()` SIGBUS or Metal `objc_msgSend`
SIGSEGV, with the fault address ending in **`00001b02`** (`GL_FILL`). JVM flags, GC choice and newer JDKs
don't help.

`mixin/client/distanthorizons/DhGlStateSaveMixin` (`@Pseudo`, config `dungeontrain.distanthorizons.mixins.json`,
gated by `DistantHorizonsMixinPlugin`) redirects those reads to `client/gl/SafeGlGet`, which gives the
driver a 4-slot buffer. Log line when it applies: `Distant Horizons GL_POLYGON_MODE overflow guard applied
to …GLState`. **If a DH update moves `GLState` or renames `saveState`, that line disappears and the guard
silently stops applying**, so check it after re-pinning DH.

**DH 3.3 changed the call, not the class.** In 3.3.x `saveState` reads through `ILWJGLService.glGetInteger`,
so the GL32/GL33 redirects matched nothing (`require = 0`) and the crash came back: a dev client on DH 3.3.3
died with the `Chunk::chop()` SIGBUS two seconds after joining. A third redirect targets the interface call;
its receiver is `@Coerce Object` because DH's internal types aren't on DT's compile classpath. The plugin's
log line still appears when no redirect matches, so verify a re-pin in the bytecode: run the client with
`JAVA_TOOL_OPTIONS="-Dmixin.debug.export=true"` and `javap -c` the exported
`run/.mixin.out/class/.../GLState.class`. Every `glGetInteger` in `saveState` should call
`dungeontrain$safeGetInteger…`. Note that `sipush 2880` (not `ldc`) loads the constant, so grep for that.

### DH's own "update available" screen is silenced on the pinned build (v0.858.0)

**Since:** DT 0.858.0 ([PR #1381](https://github.com/bh679/dungeon-train-mc/pull/1381)).

DH's `MixinMinecraft` opens `UpdateModScreen` at startup whenever its self-updater finds a newer build on
Modrinth — and since the pack pins one build while Modrinth lists newer ones, every pack player saw it at every
launch. `client/DistantHorizonsUpdatePromptSuppression`
watches NeoForge's `ScreenEvent.Opening`, matches that screen **by class name** (no DH import, so the
class loads with or without DH), and — only when the loaded DH version starts with the pack's pin
(`distant_horizons_version` from `gradle.properties`, now baked into `dungeontrain_version.properties` as
`VersionInfo.MODPACK_DISTANT_HORIZONS_VERSION`) — cancels it and runs what vanilla was about to run
instead (below). A player on any other DH build gets DH's prompt as before. Nothing of DH's
config or updater state is written. Log line: `Distant Horizons update prompt suppressed: loaded 2.4.3-b
matches the modpack pin (RUN_INITIAL_SCREENS; current screen …GenericMessageScreen)`.

**What the prompt replaces, and why the fix is a capture (v0.1021.0,
[PR #1656](https://github.com/bh679/dungeon-train-mc/pull/1656)).** DH's hook is a `@Redirect` of the
`Runnable.run()` in `Minecraft#onGameLoadFinished`: when it has an update to offer it runs its prompt *in
place of* vanilla's initial-screen task — the one that opens the title screen, or with `--quickPlayMultiplayer`
/ `--quickPlaySingleplayer` joins straight in, behind NeoForge's loading-warnings screen. At that moment
the current screen is the `Minecraft` constructor's "Loading Minecraft" `GenericMessageScreen`, not a
`ConnectScreen`. Until 0.1021.0 DT opened a fresh `TitleScreen` there, which silently cancelled quick-play
joins (`./gradlew runClient -PquickJoin=…`, used by `scripts/perf/run-arm.sh`); cancelling the event
alone would have parked the player on the loading placeholder. `mixin/client/MinecraftInitialScreensMixin`
now stashes vanilla's task in `client/InitialScreensCapture` at the end of `buildInitialScreens` and
forgets it at the end of `onGameLoadFinished`; the suppression cancels the prompt and runs the captured
task, so QuickPlay, the warnings screen and the title screen all come back exactly as vanilla intended.
The decision is the pure `DistantHorizonsUpdatePromptSuppression.decide(...)` (unit-tested): task
captured → run it; otherwise keep whatever screen is showing; otherwise a fresh title screen.

When you re-pin DH in the modpack, `distant_horizons_version` must move with it or the suppression
silently stops applying. If a DH update changes where its prompt opens from, the log line's
`current screen` tells you what it interrupted.

### DH's LOD generator is capped, and DT decorates its LOD chunks lightly (v0.1027.0)

**Since:** DT 0.1027.0 ([PR #1662](https://github.com/bh679/dungeon-train-mc/pull/1662)).

DH's distant generator (`distantGeneratorMode = FEATURES`, its default) runs the vanilla chunk pipeline
up to FEATURES on its own `DH-World Gen Thread[N]` workers — so it also runs DT's density functions, the
Nether-core stamp and the Nether-core feature pass, at up to ~24 chunks/s. Lag reports showed that
starving the server and Sable physics threads on 4-core machines (91 ms ticks with nothing nearby).
Two independent halves:

- **Modpack override** `overrides/config/DistantHorizons.toml` (partial file; DH fills the rest): 1
  generator thread at 50 % duty — the absolute values behind DH's MINIMAL_IMPACT preset, which is GUI-only
  and never written to the file — `threadPriority = 3`, and a 128-chunk LOD radius (DH default 256). DH is
  still off by default in the pack, so the file is inert until a player enables it. **Trade-off:** launchers
  replace `config/` on every pack update and DH re-saves its whole file, so a player's own DH settings reset
  on each update. `rendererMode` and `distantGeneratorMode` are deliberately untouched.
- **LOD-lite decoration** (`worldgen/LodGeneration`, common config `distantLodLiteDecoration`, default
  true): on a `DH-World Gen` thread the Nether-core feature pass places only the silhouette steps
  (`LOCAL_MODIFICATIONS`, `SURFACE_STRUCTURES`, `VEGETAL_DECORATION`, `TOP_LAYER_MODIFICATION`) and skips
  ores, glowstone, fire, mushrooms and springs, which are below LOD resolution. Skipped features still
  consume their seed index, so the kept fungi and pillars stand where the real chunk's will. DH never saves
  LOD chunks, so real terrain is unaffected. Headless A/B: 1.39 → 0.63 ms per decorated chunk. Detection is
  **by thread name** (DH API 5.0.0 has no hook): a DH release that renames its `World Gen` pool silently
  falls back to full decoration — check `lodLite=true` on the `Decorated … Nether core chunk` debug line
  after re-pinning DH. `/dungeontrain debug lod-lite auto|force|off|status` is the A/B seam.

Measuring it: DH FEATURES generation never runs SPAWN and never fires `ChunkEvent.Load`, so `[gen.timing]`
`chunksFulled` does not count LOD chunks; read the `deco=` bucket totals and count the decorated-chunk
lines instead. Under DH the largest DT bucket is biome forcing (`biome=`), not decoration.

### DH's LOD generation is held while singleplayer is paused (v0.1154.0)

**Since:** DT 0.1154.0 ([PR #1822](https://github.com/bh679/dungeon-train-mc/pull/1822)).

Pausing does not stop DH. Its `DH-World Gen` workers keep requesting chunks, and the paused integrated
server keeps servicing them from `waitUntilNextTick` (`ServerStallWatchdog`: "main thread is servicing
off-thread chunk loads requested by … DH-World Gen Thread[0]"). One player log showed 2 h 16 min on the ESC
menu spent generating ~20 LOD chunks/s. On resume, tick time climbed 25 → 200 ms (Sable 5 → 125 ms) and
there was a 15.9 s stall.

`client/DistantHorizonsPauseHold` sets DH's API override `enableDistantWorldGeneration = false` once the
game has been paused (`hasSingleplayerServer() && isPaused()`, so `pauseOnLostFocus` counts too) for 10 s.
It clears the override on resume or `LoggingOut`. API values live in memory only, so DH's config file is
never written and a crash mid-hold leaves DH's setting as the player had it. DT only clears an override it
set itself. It does nothing when another mod already holds the override, or when the player has distant
generation switched off. DH drains and restarts its own queue on the change, so it caches no
half-decorated LOD chunks.

LAN-opened worlds never pause and dedicated servers have no client, so the hold is inert there. State lives
in the DH-free common class `worldgen/LodGenerationHold`. `/dungeontrain debug lod-lite status` appends
`DH pause-hold: HOLDING for Ns | idle | unavailable`.

Log lines: `Game paused for 10s — holding Distant Horizons LOD generation until it resumes` and
`Game resumed — released Distant Horizons LOD generation after Ns held`. If DH refuses the override, DT
logs `Could not hold Distant Horizons LOD generation while paused` and DH generates as before.

Gate 2 (DH 2.4.3-b, dev client) measured DH world-gen thread CPU per 10 s: 13–33 s unpaused, then 0 ms
while held, then back to 6–24 s after resume.

### DH's chunk-update queue thread no longer busy-spins (v0.1354.0)

**Since:** DT 0.1354.0 ([PR #2114](https://github.com/bh679/dungeon-train-mc/pull/2114)).

DH 3.3.3's `ChunkUpdateQueueManager.runQueueingLoop` (thread `DH-Chunk Update Queue [<dimension>]`) only
sleeps when both of its queues are empty. Every queued chunk waits a 250 ms debounce, and while it waits
`tryDispatchReadyChunkUpdate` pops it, finds it too young (or finds no LOD executor to take it), re-adds it
and goes straight round. On the ~17 chunk updates a second a train ride produces, that loop ran about
3 million times a second: roughly a third of a core, and `ChunkPosQueue.addItem` plus
`MinecraftClientWrapper.getPlayerChunkPos` at 16 to 26% of all allocation in JFR. It is DH's own behaviour,
on every DH setting; the train does not cause it.

`mixin/client/distanthorizons/DhChunkUpdateQueueSpinMixin` (`@Pseudo`, same config and plugin as the GL
guard) flags any re-queue in `tryDispatchReadyChunkUpdate` and, after `processQueue` returns in
`runQueueingLoop`, pauses the queue thread 1 ms (`client/DistantHorizonsQueuePause`). The pause sits in
`runQueueingLoop` because only DH's own queue thread runs it, so no game thread can be made to wait. An
interrupt ends the pause and is passed back, so `shutdownNow()` still stops the loop. Both injectors are
`require = 0`: if DH renames either site, DH just runs as shipped. Log line when it applies:
`Distant Horizons chunk-update queue spin pause applied to …ChunkUpdateQueueManager`.

Dev seam: `./gradlew runClient -PdhQueuePause=false` (system property `dungeontrain.dh_queue_pause`)
keeps DH's stock loop for an A/B on one build.

Gate 2 (DH 3.3.3, 150 s train ride, JFR): with the pause the queue thread dropped off the top-CPU list and
its two allocation sites below the report cutoff; DH's queue depth stayed at 0 and LODs kept filling in.
An earlier same-world A/B showed no reliable change in total allocation or GC, so the win is CPU.
The mixin sits in the config's `client` list, so dedicated servers running DH still spin; moving it to
the common list needs a dedicated-server test first.

**Not the cause: Sable plot chunks.** Measured during the investigation: plot chunks reach DH's queue only
in the spawn burst, then never, while the train changes hundreds of blocks per perf window. Sable
sub-level chunks are not saved through `ChunkMap.save` (they live in `sublevels/*.slvls`), and in
singleplayer DH learns about chunks only from `ChunkEvent.Load` and its own `ChunkMap.save` mixin. World
chunks along the track do get re-saved repeatedly, because vanilla light updates
(`ChunkHolder.sectionLightChanged`) mark them unsaved again; no DT code writes to them.

### DH's world-gen threads no longer load chunks on the server thread (v0.1576.0)

**Since:** DT 0.1576.0 ([PR #2387](https://github.com/bh679/dungeon-train-mc/pull/2387)).

The 2026-10-28 lag sweep found one stall class still growing on 0.1550 to 0.1569: the server thread
serving a synchronous `ServerChunkCache.getChunk` requested from another thread, about 1.5 s each (55 dumps,
13 players). The watchdog's requester dump named the caller every time: a `DH-World Gen Thread` blocked in
`StructureManager.startsForStructure`. DH generates LOD chunks on its own threads against the real
`ServerLevel` and correctly hands vanilla's `applyBiomeDecoration` a region-wrapped structure manager, but
two callers reach past it for the level's own: vanilla `Cat.finalizeSpawn` (a cat in a stamped template asking
whether it stands in a swamp hut, 51 of 62 dumps) and Piglin Proliferation's huge-fungus mixin (11). The
level's manager calls `ServerChunkCache.getChunk`, which off-thread hands the load to the server thread
and waits; DH's chunks are far outside the loaded area, so each one was a full Dungeon Train chunk generation
on the server thread.

`mixin/StructureManagerNoSyncLoadMixin` wraps every `getChunk` in vanilla `StructureManager` (common list,
no DH guard plugin needed). On the server thread, or for a region-wrapped manager, the original runs. Off
the server thread with a `ServerLevel`, the chunk is read straight from the chunk map's visible holders
(`ChunkMap.getVisibleChunkIfPresent` plus `GenerationChunkHolder.getChunkIfPresent`, no main-thread hop even
when loaded); when it is not loaded that far the lookup gets a cached `EmptyLevelChunk`, so the caller sees
"no structure here" (`worldgen/OffThreadStructureChunks`). The only visible effects are in LOD chunks nobody
can stand in: a cat placed by DH's pass may miss the black swamp-hut variant and the fungus mixin sees no
structure. Log line, at most one per level per minute:
`Off-thread structure lookup on an unloaded chunk answered empty instead of loading it on the server thread`.
A `requested by … DH-World Gen Thread` watchdog dump on 0.1576.0 or later means a new caller; the requester
stack names it.

Gate 2 (DH 3.3.3, fresh creative dev world, 15 min of LOD generation over a 15-carriage train): the guard
fired from `DH-World Gen Thread[1]`, zero requester dumps, 15 to 17 ms ticks. Rejected alternatives: a DH
config override in the modpack (`distantGeneratorMode` below FEATURES removes all LOD decoration and players
who already have the file keep their own value) and a documented recommendation.

### DH stops drawing in the upside-down band

**Since:** DT 0.792.0 ([PR #1292](https://github.com/bh679/dungeon-train-mc/pull/1292)).

The upside-down band does not flip world data — the blocks generate normally and DT inverts them at
**mesh time**, in both chunk-meshing pipelines (`ModelBlockRendererUpsideDownMixin` for vanilla,
`mixin.client.sodium.BlockRendererUpsideDownMixin` for Sodium), through `client/UpsideDownRenderFlip`.
DH renders neither: it draws its own LODs from its own database. In-band that produced two contradictory
views of the same world — an upright DH horizon under an inverted sky and inverted near terrain.

`client/DistantHorizonsUpsideDown` now cancels DH's own `DhApiBeforeRenderEvent` while the camera is in
the flipped zone (band core, entry lead-in, exit crossfade) or within an approach margin of it — the band
enters DH's draw distance long before the camera does, so without the margin you would watch an upright DH
copy of the band on the way in.

Only DH's **rendering** is cancelled, per frame. DH's config file is never written, its LOD generation and
stored data are untouched, and nothing persists past the frame — unlike flipping DH's own "enable
rendering" setting, a crash mid-band cannot leave a player's DH switched off. Two client config values:
`distantHorizons.hideInUpsideDown` (default true) and `distantHorizons.hideMarginBlocks` (default 1024).

An earlier attempt went the other way — mirroring DH's LOD chunks and asking DH to re-read them — and ran
into LOD-rebuild storms that flashed the sky at band altitude. That work is parked on the unmerged
`dev/distant-horizons-upside-down` branch and is not what shipped.

### DH stops drawing in the void bands: chuncks, spheres, stacks (v0.1358.0)

**Since:** DT 0.1358.0 ([PR #2119](https://github.com/bh679/dungeon-train-mc/pull/2119)).

The chuncks, spheres and stacks bands are carved out of normal overworld chunks into void, and DH's
horizon there did not match the world around the train. `client/DistantHorizonsSuppression` now also
cancels DH's frame while the camera is within a margin of any of them, using the same per-frame contract
and frame-texture clear as the upside-down band and portal rooms. Each band's window comes from
`client/ClientVoidBand`, which runs one shared 64-block sampler over a pure ramp:

| Band | Hidden where | Covers |
|---|---|---|
| chuncks | `chuncksKeepDensityAt(x) < 1` | entry fade, core, chuncks→stacks crossfade, stacks exit fade |
| spheres | `spheresVoidRamp(x) > 0` | entry fade, core |
| stacks | `stacksVoidRampAt(x) > 0` | entry fade, core, exit fade |

Client config: `distantHorizons.hideInChuncks`, `hideInSpheres`, `hideInStacks` (each default true), plus a
shared `distantHorizons.strangeBandsHideMarginBlocks` (default 1024, range 0 to 16384). The bands follow one another in
the cycle, so with the defaults DH is off for one continuous stretch, from about 1 km before the chuncks
fade to about 1 km past the stacks core. Client-side the base cycle is used, so a mix-zone patch of
these bands is not detected. The spheres End sky behaves the same way there.

### DH stops drawing inside dimensional carriages — and under a shader pack its frame textures are cleared too (v0.1194.0)

**Since:** DT 0.792.0 for the cancel ([PR #1310](https://github.com/bh679/dungeon-train-mc/pull/1310));
the texture clear since 0.1194.0 ([PR #1884](https://github.com/bh679/dungeon-train-mc/pull/1884)).

A portal room is stamped into twin space at the coordinates of the carriage it stands in for, and DH draws
the overworld's LODs at exactly those coordinates, so the room's sky arrived with the surface horizon behind
it. `client/DistantHorizonsSuppression` cancels `DhApiBeforeRenderEvent` while the camera is inside the
structure box the server names (`ClientPortalRoomDepth`), same per-frame contract as the band above;
client config `distantHorizons.hideInPortalRooms` (default true).

**Cancelling alone is not enough under Iris.** DH clears its colour and depth textures only inside the
render the cancel skips, and Iris's own DH hooks (`LodRendererEvents` — re-attach the depth texture, clear
it, copy it into its no-translucent twin) sit on that same setup step. Iris still samples those textures
every frame as `dhDepthTex0` / `dhDepthTex1`, so the pack's sky-and-fog composite read the **last-drawn**
horizon and painted it as dark, frozen terrain silhouettes across the room's fog. Without a pack nothing
reads them, which is why the cancel looked complete for a year. `client/DistantHorizonsFrameClear` now
clears DH's two textures through the public render proxy (`getDhDepthTextureId` / `getDhColorTextureId`)
and Iris's private copy by cached reflection (best effort, logged at DEBUG if a future Iris renames it),
via `client/gl/DhFrameTextureClear`, which saves and restores every piece of GL state it touches. The log
carries one `Cleared Distant Horizons' frame textures on a suppressed frame` line per session when the
path first runs. The deferred transparent pass (`DhApiBeforeDeferredRenderEvent`, a subclass DH dispatches
by its own class) is bound separately, so water and glass LODs obey the room rule as well.

Dev A/B seam: `./gradlew runClient -PdhFrameClear=false` reproduces the pre-fix behaviour on the same
build. Known dev-client traps: Complementary Unbound r5.6.1 + DH exceeds this Mac's texture-unit count
(`shadowcolor1`) and silently disables shaders — BSL loads; and the shader sweep's `backrooms` room is
fully enclosed, so the ghost cannot appear in sites 05–07 — it needs an open Void-mode room.
### DH leaves the sunk zone's attic out of its LODs (v0.1527.0)

**Since:** [PR #2313](https://github.com/bh679/dungeon-train-mc/pull/2313).

In the `SunkZone` (the `ow:sunk` approach after the spheres, and Amplified) the twins live in an attic over a
**barrier** lid, not under bedrock. Barriers are invisible and on DH's default ignored-block list, so DH drew the
twin rooms floating in its horizon. `SunkLidSkyPlane` only reaches vanilla render distance, and without a shader
pack DH composites over it even inside that range. Under Iris the sheet does cover DH up close, but not past it.

`compat/DistantHorizonsAtticFilter` listens to DH's `DhApiChunkProcessingEvent` (DH's X-ray-prevention hook) and
stores every attic block as air. `compat/DistantHorizonsSunkAttic` decides which blocks: a server level reads a
snapshot the server thread refreshes every second (`PortalTwinSpace.amplifiedAttic`); a client level (DH client on
a server without DH) asks `ClientUpsideDownBand.sunkAtticFor`. A chunk is filtered when either edge column is in
the zone. Registered in common setup, so a DH server filters too. Cost: DH worker threads only, one lookup per
chunk. Client config `distantHorizons.hideSunkAttic` (default true).

DH skips chunks it already stored, so an existing world keeps its old attic LODs until they are re-processed;
deleting the world's `Distant_Horizons.sqlite` rebuilds them clean. Verified in a dev client with DH 3.3.3 +
Sodium, with and without Iris 1.8.14 + Complementary Unbound.


### The lag tip reads DH's own settings ([PR #3114](https://github.com/bh679/dungeon-train-mc/pull/3114))

The Distant Horizons line in the lag tips (the bug-report card and Options ▸ Dungeon Train ▸ Performance) used to say
"Turn off DH" whenever DH was installed, even with its rendering already off. [`DistantHorizonsRendering`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DistantHorizonsRendering.java)
now reads **Enable Rendering** and **Distant Generator Plan** through DH's API (reached only when DH is installed),
and `LagTips.dhState` picks one of three tips:

| DH state | Tip | Right side |
|---|---|---|
| Rendering on | DH is on, and it's the biggest cost | **Turn off DH** |
| Rendering off, generation on | still building distant terrain, set Distant Generator Plan to Disabled | **DH Settings** |
| Rendering off, generation disabled | still costs CPU even with rendering off | "Remove it in your launcher" |

Every installed state still counts as a tip worth showing, because DH keeps working with rendering off. Measured
(Dec 2026, DH 3.3.3, one 2-minute train ride on the same copied world, JFR thread CPU): DH's own threads took about
**19%** of the machine with rendering off and generation on, about **9%** with generation disabled too (its Render
Loader thread runs whatever the settings say), and 0 without DH. Settings DT cannot read count as DH's defaults.
DH ships its UI in English only, so the translated tips keep "Distant Generator Plan" and "Disabled" in English.


### Leaving a world froze for 5 s in DH's pool shutdown ([PR #3167](https://github.com/bh679/dungeon-train-mc/pull/3167))

Leaving a run froze the death screen for about 7 s with DH installed, about 1 s without. Six of the seven
seconds were DH's. On disconnect (`ClientPacketListener.close`, before any "Saving world" screen is set) DH's
`PriorityTaskPicker.shutdownNow` calls `awaitTermination(5 s)` on each pool **on the render thread**, while a
"DH-Render Loader" worker sits in `LodRenderSection.uploadRenderDataToGpuAsync().join()`, waiting for a GPU
upload only the render thread can run. Neither side moves until the 5 s runs out. Reproduced 5 of 5 on DH 3.3.3.

`mixin/client/distanthorizons/DhPoolShutdownWaitMixin` (`@Pseudo`, `require = 0`, same config and plugin as
the GL guard) redirects that one `awaitTermination` to `client/DistantHorizonsShutdownWait`. On the render
thread it waits in 50 ms slices and gives up once, after 150 ms, every busy DH worker has been parked on two
looks in a row. Workers that are really working keep DH's full wait (seen once: 1.8 s). Off the render thread
it is DH's own call. Log lines: `Distant Horizons pool shutdown wait applied to …PriorityTaskPicker` and
`Distant Horizons pool shutdown: the workers of <pool> are waiting on the render thread; not waiting the
remaining N ms for them`. Off switch: `-Ddungeontrain.dh_shutdown_wait=false`.

DT's own second went too: the leaving message opens on the click (`client/LeavingRunScreen`) and polls the
server's part, and the Sable train drain (`ship/TrainSubLevelDrain`, shared with `ShipShutdownEvents`) ends
when Sable has dropped the sub-levels instead of pumping a fixed second per dimension.

Gate 2 (DH 3.3.3, headless frame-gap probe, 32 leaves): longest freeze 6.3 to 7.3 s before, 0.7 to 1.4 s
after in 30 of 32. What is left is DH closing its SQLite databases (`AbstractDhRepo`, "Closing all [4]
databases..."), which is not patched; right after a world is created it took 3.6 s once.

DH 2.x can no longer load beside DT: Vista requires `distanthorizons` 3.3.1 or newer.

### A handle to a culled carriage kept all of its chunks (v0.813.0)

**Symptom:** Server memory climbs for the whole session on a long ride — roughly 400 MB an hour — and after five or six hours the server thread stalls for seconds at a time and logs `Can't keep up! … N ticks behind`. Restarting clears it; nothing in the world looks wrong.

**Cause, and the general rule worth remembering:** `LevelPlot.onRemove()` clears its `loadedChunks` list and nulls `localBounds`, but it never nulls the `PlotChunkHolder[] chunks` array, and each holder still holds its `LevelChunk`. **A removed `ServerSubLevel` therefore still pins every block of its carriage — about half a megabyte.** Anything in DT that keeps a reference to a sub-level past its cull keeps the carriage.

DT kept several, and the most surprising one was a cache that looked safe:

- `SableShipyard.wrappers` is a `WeakHashMap<ServerSubLevel, SableManagedShip>` — but the *value* held a strong `final ServerSubLevel` back to its own key. **A weak map whose value references its key never expires an entry.** Since `findAll()` wraps every sub-level in the level, this alone retained every carriage of the session.
- `Shipyards.CACHE` had the same shape, keeping old `ServerLevel`s alive across single-player world switches (and one death starts a new world).
- The registries that keep handles *on purpose* — `Trains.SPAWNED_GROUPS`, `PortalPairResidency.GROUPS` — inherited the pin. They have to outlive the cull: a group culled to holding is found again through its stale handle's `subLevelId()`.
- `PortalPairIndex.ENTRIES` additionally held each carriage's `LevelPlot`, and its `forget`/`clear` methods had no callers at all.

**Fix:** [`SableManagedShip`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/SableManagedShip.java) now holds its sub-level through a `WeakReference` and caches the two things a stale handle is actually asked for: the sub-level id, and a last-known pose ([`LastKnownPose`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/ship/sable/LastKnownPose.java), refreshed for free inside `applyTickOutput`). A dead handle answers `subLevelId()`, reports `isResident()` false, returns its frozen cull-time AABB, and no-ops every mutating call. Because the value no longer references the key, the wrapper cache is finally a real weak map and every registry that keeps a handle stops pinning chunks without changing its own design.

`subLevel()` is now `@Nullable` — guard it. `PortalPairIndex` also drops pairings the per-tick portal walk stops republishing, and the shipyard cache plus the kinematic-driver map are cleared on server stop.

**Measured** (headless dedicated server, rider walked one carriage group forward every 15 s for 28 minutes, `jcmd GC.run` then `GC.class_histogram`): live `ServerSubLevel` objects went from 21 → 637 against 19–21 resident carriages, and now stay at 19–22; plot chunk holders went 63 → 1911 and now stay ~60; post-GC heap growth fell from ~12.7 MB/min to ~4.4 MB/min. That recipe is written up in [Development ▸ Measuring memory](Development#measuring-memory-over-a-long-ride).

**If memory climbs again,** the first check is that histogram: if `ServerSubLevel` tracks the *resident* carriage count, the leak is elsewhere (Sable's own physics-body maps are the next suspects, and belong upstream). If it tracks the number of carriages ever *spawned*, something in DT is holding a handle strongly again.

## JourneyMap: the minimap respects dimensional carriages (DT v0.1518.0)

JourneyMap (optional, not in the modpack, All Rights Reserved) scans chunks on its own thread, so none
of DT's portal-seal render hooks reach it. A player standing in a dimensional carriage saw the sealed
world (deep lava, ocean) fill the minimap around the room ([PR #2315](https://github.com/bh679/dungeon-train-mc/pull/2315)).

- `client/portal/MapSealFilter` decides per frame (from `PortalSealEvents`, next to `ClientPortalSeal.beginFrame`):
  - **inside a carriage** (camera in the `ClientPortalRoomDepth` structure box), everything outside that box maps as air, which JourneyMap draws black;
  - **anywhere else**, the rows `ClientPortalSeal` hides (twins under the terrain floor / over the lid) are hidden from the map too.
- Two `@Pseudo` mixins in `dungeontrain.journeymap.mixins.json`, gated by `JourneyMapMixinPlugin` (inert without JourneyMap, `require = 0`):
  `BlockMD.getBlockMD(ChunkMD, BlockPos)` (the one lookup every JourneyMap renderer uses) returns `AIRBLOCK`, and
  `getPrecipitationHeight(BlockPos)` on `ChunkMD` + `SnapshotChunkMD` is clamped so the surface scan starts on the first visible row.
- JourneyMap is `compileOnly` (`journeymap_version`); `./gradlew runClient -PjourneyMap` adds it and Common Networking to the dev client.
- A JourneyMap update that renames those methods leaves its map as shipped: look for the
  `JourneyMap portal-seal map filter applied to …` log lines. Tiles JourneyMap drew earlier stay until it remaps those chunks.

## Bobby (ReNeoForged): approved for fair play (DT v0.1376.0)

[Bobby](https://modrinth.com/mod/bobby) keeps chunks the client has already received on screen past the server's
view distance. johni0702's Bobby is Fabric only; on NeoForge 1.21.1 the build is the unofficial
**[Bobby ReNeoForged](https://modrinth.com/mod/bobby-reneoforged)** port (modId `bobby`, Cloth Config optional).
DT does not ship or require it.

- **Fair play** ([PR #2147](https://github.com/bh679/dungeon-train-mc/pull/2147)): `bobby` sits in the `visual`
  group of `src/main/whitelist/approved_mods.curated.json`, with a borderline-call note. The player saw that
  terrain legitimately, and Distant Horizons (approved via the modpack) shows more. All four published port files
  are baked into `approved_hashes.json` (slug hint `bobby -> bobby-reneoforged`, since the official project has no
  NeoForge build). Before this, a Bobby install made every session Free Play ("Not approved: bobby").
  Revoke it from the relay if that call changes.
- **What it does on DT:** only helps in multiplayer, and only for land already ridden past (looking back, or
  revisiting). The train always moves into new land, so Bobby has nothing cached ahead. It is inert in
  singleplayer. Benchmark 2026-10-19 on a dedicated server: about free (441 vs 362 FPS, server MSPT 27 vs 40),
  roughly 15 MB of cache per km.
- **Compatibility test** (dedicated server at view distance 6, client 32, 7 bands/cases plus a block-by-block diff of
  Bobby's cache against the saved world): 106 of 7,747 cached chunks differed, mostly ordinary world changes
  (fluids, fire, leaves) any Bobby user sees. **No** ghost portal rooms, **no** Sable plot-chunk conflicts (Bobby
  caches no plot-space regions; no "Cannot drop chunks in plot"), and no Bobby errors.
- **Known cosmetic quirks** ([#2148](https://github.com/bh679/dungeon-train-mc/issues/2148)): chunks cached
  before a late DT write stay stale until revisited. An upside-down band edge chunk cached before the delayed mirror
  ran shows right-way-up terrain; a foreign-dimension sphere filled in after caching shows missing or partial.

## Essential Tweaks: approved for fair play (DT v0.1631.0)

[Essential Tweaks](https://www.curseforge.com/minecraft/mc-mods/essentials-tweaks) (EpicSkydex, modId
`essentialtweaks`) is a client-only companion to Essential, which is already approved. It only changes Essential's
defaults: unbound keybinds, no Discord RPC, and no update popups, banners or "new cosmetic" badges. DT does not ship
or require it.

- **Fair play** ([PR #2447](https://github.com/bh679/dungeon-train-mc/pull/2447)): `essentialtweaks` sits in the
  `multiplayer` group of `approved_mods.curated.json`, next to `essential`. 1.3.0 was decompiled and audited on
  2026-11-03: every mixin is client-side, and it sends no packets and touches no commands, game mode or player
  state. Before this, 17 relay-reported installs made each session Free Play ("Not approved: essentialtweaks").
- **Tested** in the dev client with Essential 1.5.2: all 9 of its tweaks self-check `ok`, DtModVerify finds no
  suspect file, and no Unsupported Mods popup or `Unapproved mod(s)` line appears.
- **Hashes:** it is CurseForge-only, so it stays approved by id until `pull-approved-hashes.py` is rerun with
  `CURSEFORGE_API_KEY` set. Essential itself can never get published hashes: the jar it loads is one it downloads
  itself, so it needs an operator approval on the relay before hash enforcement is turned on.

### Recent relay approvals baked into the whitelist

The same PR baked the relay's 28 Oct – 3 Nov approvals into `community_approved` with their published-file hashes:
`legendarytooltips`, `weaponmaster_ydm`, `jecharacters`, `explosiveenhancement`, `armor_hud`, `shouldersurfing`,
`cwb`, `cinematic`. The relay had approved Armor Visibility under its store slug `armor-visibility`, which no game
reports. The real modId is `armor_visibility`, and it needs `ash_api` (now in `libraries`). The build's
`Not modIds (store slug pasted in?)` check caught it.

## Ambient Environment and Better FPS - Render Distance: approved for fair play (DT v0.1642.0)

[PR #2459](https://github.com/bh679/dungeon-train-mc/pull/2459). These are client-only render mods; DT does not ship
or require either one.

- **[Ambient Environment](https://modrinth.com/mod/ambient-environment)** (`ambientenvironment`, `visual` group)
  adds subtle grass and water colour variation. It wraps the same `BiomeColors` resolvers that
  `client.BiomeColorsTwinMixin` wraps, and the vanilla-twin swap still runs underneath it, so the WWOO-stretch tint
  stays correct. Its Modrinth files are baked into `approved_hashes.json` via the slug hint
  `ambientenvironment -> ambient-environment`, because the id search did not find it.
- **Better FPS - Render Distance** (`betterfpsdist`, `performance` group; needs Cupboard, which was already
  approved) draws terrain to a shorter, rounder distance. Its Sodium `OcclusionCuller` hook uses the player's world
  position, but carriages are unaffected because Sable draws them through its own path. The visible cost is a hard
  terrain edge before the fog. It is CurseForge-only, so it stays approved by id (`unmatched`). With the relay's
  `enforceHashes` off it plays normally; it needs its CurseForge hashes placed before that switch is turned on.
- **Tested** 2026-11-03 in singleplayer with Sodium 0.8.12 and Iris 1.8.14 at render distance 12: neither gave an
  FPS change beyond run-to-run noise (about 15%) on an Apple Silicon Mac. A dev client with both installed showed no
  `Unapproved mod(s)` line.

### Chloride: tested, not approved

Chloride (`chloride`, All Rights Reserved, needs Sodium) was tested in the same harness and left off the list:

- **It hides passive mobs by default.** Villagers, animals and pets more than 64 blocks away sideways, or 32 above
  or below, are not drawn. Hostile mobs and PlayerMobs are drawn as normal. Its never-cull list works by entity
  type, so DT cannot exempt carriage mobs alone.
- **Its zoom key defaults to C**, the same key as DT's container-contents and cinematographer keys.
- **Its darkness option** (off by default) also darkens the Nether band, because that band is in the overworld
  dimension.
- **Not an issue:** its block-entity culling matches vanilla's 64-block limit, and carriage block entities are
  unaffected. With its fog switched off, DT's fog still shows, because `PortalRoomFogEvents` cancels
  `ViewportEvent.RenderFog` after Chloride has set its values. No FPS gain was measured.

## Farmer's Delight + Cutting Delight (DT v0.988.0)

Not officially supported, but both are on the approved-mod whitelist (`farmersdelight`, `cuttingdelight`),
so installing them doesn't put a run in Free Play. No compile dependency: DT only knows Farmers' Delight's
modId, config file and one key. Code: `cheat/FarmersDelightSoupStacking`.

**Stackable soups are held off.** Farmers' Delight's `farmersdelight-common.toml` →
`[overrides.stack_size] enableStackableSoupItems` (default `true`) lets vanilla soups and stews stack to 16.
DT is balanced around unstackable soups, so:

| How it gets turned on | What DT does |
|---|---|
| First launch with Farmers' Delight | DT switches it off once (marker `config/dungeontrain/farmersdelight_soup_stacking_off.marker`). |
| From a config menu (Configured, NeoForge's config screen) | The change is undone and a confirm screen asks first. Accepting turns it on and the run is Free Play. |
| Editing the file by hand | No prompt. `DtConfigIntegrity` governs the key: session Free Play at launch, permanent Free Play if changed mid-run. |

`/fixconfig` and the launch "Settings Changed" reset back the file up and set only this key back to off.

**Gotchas worth knowing for any other mod's config:**
- **Menu save vs hand edit is told apart by thread.** `ILoadedConfig.save()` (used by Configured and
  NeoForge's screen) writes the file and posts `ModConfigEvent.Reloading` on the client thread. A hand
  edit only reaches the game through NeoForge's file watcher, which posts on its own thread.
- **Another mod's `Reloading` fires on that mod's bus:** register via
  `ModList.get().getModContainerById(id).get().getEventBus()`.
- **Don't pre-create a partial toml.** NeoForge "corrects" it and leaves `<name>-1.toml.bak` behind.
  For a missing file, set the value on its first `ModConfigEvent.Loading` instead. COMMON configs
  load before registry events, so that is still before the mod reads the key.
- night-config 3.8 file builders write asynchronously by default; add `.sync()`.

## Advancement Plaques: the Night Crest plaque ([PR #2458](https://github.com/bh679/dungeon-train-mc/pull/2458))

Advancement Plaques (bundled companion, optional) replaces vanilla's advancement toasts with plaques at the top of
the screen. With it installed, every advancement that wears DT's pointed star frame (each tab's tab-complete and its
in-tab copy, plus the two hidden capstones) gets the **Night Crest** instead of the stock challenge plaque: a starry
navy bar with a gold rim, the star frame as the icon box, star points, a pulsing gold halo, sparkles and a light sweep.
It opens with a gold flash, stays up 1.5x as long, plays an extra chime, and its heading reads "Tab Complete!" or
"Everything Complete!".

- `mixin/advancementplaques/AdvancementPlaqueNightCrestMixin` hooks Plaques 1.6.8's `AdvancementPlaque` by string
  target (no compile dependency). The config is gated by `AdvancementPlaquesMixinPlugin`, and `defaultRequire 0` leaves a
  Plaques build that moved its draw calls on the stock plaque instead of failing. The drawing lives in
  `client/NightCrestPlaque`; the set is `AdvancementTileDecor.hasStarFrame`, pinned by `TabCompleteTileTest`.
- Advancement Plaques is **CC BY-NC-ND**, so none of its art is copied or recoloured. DT's textures in
  `textures/gui/plaque/` come from `scripts/advancement-plaques/build-night-crest.py` (`--check` verifies them).
- Plaques + Iceberg are `localRuntime` in `build.gradle` (dev client only), pinned to the modpack's builds via
  `advancement_plaques_version` / `iceberg_version`.

## Mixins

Dungeon Train uses [SpongePowered Mixins](https://github.com/SpongePowered/Mixin) (provided by NeoForge). Active mixins are listed in `src/main/resources/dungeontrain.mixins.json`:

- **Server-side:**
  - `PlayerFudgeSpawnMixin` — overrides `ServerPlayer.adjustSpawnLocation` for first-time login cached-placement (see Sable section above).
  - `PlayerEnderChestAccessor`, `PlayerEnderChestContainerAccessor`, `PlayerEnderChestContainerSizeMixin` — swap a player's live Ender Chest container for a bigger one (Free Play expansion, v0.883.0); the size mixin is a `@ModifyConstant` on `PlayerEnderChestContainer`'s `super(27)` reading a thread-local that is 27 everywhere except inside `EnderChestExpansion`'s own construction.
  - `DecoratedPotBlockEntityPotLootMixin` — round-trips the `dt_pot_loot` NBT field that the rolled-content writer adds to vases.
  - `ServerGamePacketListenerFloatAccessor` — lets sphere gravity clear vanilla's floating-tick count while a sphere is pulling a player (a player held over the void would otherwise be kicked for flying). Sphere gravity's on-train shelter reads carriage blocks in Sable's plot frame through the wind's `TrainExposure`, never the host level, so it works on a moving carriage (v0.1414.0, [PR #2193](https://github.com/bh679/dungeon-train-mc/pull/2193)).
- **Client-side:** several `CreateWorldScreen*Mixin`s that wire the "Dungeon Train Options…" button into the World tab and inject the dimension picker, plus `CreativeModeInventoryScreenPrefabMixin` for the prefab side-tabs and `AbstractContainerScreenPrefabTintMixin` for the uncommitted-prefab yellow tint. `client.CameraCinematicMixin` overrides `Camera.setup` to drive the spawn-intro cinematic camera (see [Spawn cinematic](Feature-Spawn-Cinematic)).

**Vanilla worldgen structures (v0.577.0).** DT re-sites the vanilla Nether structures inside its [Nether band](Feature-Nether-Structures) rather than shipping copies, via head-cancellable mixins on `NetherFortressStructure`, `JigsawStructure`, `NetherFossilStructure` and `RuinedPortalStructure` (plus `Structure.findValidGenerationPoint`). Each returns immediately, leaving vanilla untouched, unless the position is inside the band core — so **the real Nether is unaffected**. Two of those classes are shared with unrelated structures (villages / trial chambers; the six overworld ruined-portal variants), so they are identified by their start pool and their setups' vertical placement rather than by class. `ChunkGeneratorStructureStateMixin` keeps DT's structure sets alive on the **overworld generator only** — a load-bearing gate, since the Nether structures' biomes *are* listed by the real Nether's biome source and DT's sets would otherwise add a second helping of fortresses there. Another worldgen mod that also mixes into these classes, or that replaces the overworld biome source, is the most likely source of interaction.

**Mixins into BetterEnd / BCLib / WorldWeaver / TerraBlender internals degrade instead of crashing (v0.1118.0, [PR #1775](https://github.com/bh679/dungeon-train-mc/pull/1775)).** About eighteen DT mixins (`dungeontrain.betterend.mixins.json`, `dungeontrain.terrablender.mixins.json`) hook private members of those libraries by name, and the libraries are declared `[floor,)`, so a newer build on a player's machine can rename one. Those two configs run `ThirdPartyMixinPlugin` with `defaultRequire: 0`:

- Before each mixin applies, the plugin reads the target classes' bytecode and checks every member and call site listed in `compat/mixinguard/ThirdPartyMixinTargets`. If anything is missing, the mixin is skipped with one WARN in the log, in the form `[DungeonTrain] Skipping <Mixin>: <library> <version> no longer has <what>. Instead: <fallback>.` The library named is the one that owns the class, so BCLib's `StructureErode` / `MHelper` read as BCLib even though BetterEnd mixins hook them.
- After a mixin applies, `postApply` checks that each `@Inject` / `@Redirect` handler is actually called from the target. One that is not (the injection point moved, but the names still match) gets the same treatment, with the WARN `<Mixin> applied, but its hook … did not take hold`.
- Fallbacks are recorded in `MixinGuardReport`. Any skipped End-layout mixin makes the BetterEnd End bands stamp vanilla End. A skipped `SurfaceRuleManagerMixin` leaves TerraBlender's default rule: bedrock specks up to 4 blocks above DT's floor, so a seam at the floor in existing worlds. Cosmetic ones (chorus models, WorldWeaver screens, the BCLib backup prompt) just stop applying.
- `/dungeontrain debug mixin-guards` prints what is off this boot. When a support log shows one of these WARNs, the player is on a library build newer than DT knows.
- After a library bump, run `ThirdPartyMixinTargetsTest`; it checks the table against the pinned jars. A new mixin in either config must get a table entry, or the test fails. TerraBlender has its own floor (`terrablender_min_version`, deptest case R).

**Lightmap mixins share one method (v0.625.0).** Four DT mixins target
`LightTexture.updateLightTexture(F)V` — `LightTextureUpsideDownBandMixin`,
`LightTextureEndBandMixin`, `LightTextureNetherBandMixin` and
`LightTexturePortalRoomMixin` — each hooking `ClientLevel.getSkyDarken` and the
tail of `DimensionSpecialEffects.adjustLightmapColors`. They compose by design:
every one scales its lift by an intensity that is `0` outside its own band or
room, so at most one is normally live, and where two would overlap their lifts
simply add. All four are **client-side only** — they retint the lightmap and
change nothing about the light the server stores, so mob spawning and the clock
are unaffected.

**Another mod that mixes into `LightTexture` is the first thing to suspect** if
world lighting looks wrong — most likely a shader pipeline or a lighting-engine
replacement that rewrites or bypasses `updateLightTexture`. The portal-room lift
alone can be switched off server-side with `portalRoomDaylight` (see
[Editor ▸ Sky](Editor-Templates#sky)), which is the quickest way to tell whether
it is implicated.

If a mixin fails to apply at startup (`InvalidInjectionException` in the FATAL log), the mod won't load — most often the cause is a method rename in a Minecraft / NeoForge minor version, since SpongePowered Mixins target methods by name. Fix by retargeting to the new name; see [`fix(login): retarget fudge mixin to ServerPlayer`](https://github.com/bh679/dungeon-train-mc/commit/e46b826) for the canonical example.

### Sable updates its voxel collider one block at a time — batch it over a carriage stamp (v0.1018.0)

Every `LevelChunk.setBlockState` inside a sub-level (and in any world section the physics scene
tracks) runs `SableCommonEvents.handleBlockChange → SubLevelPhysicsSystem.handleBlockChange →
RapierPhysicsPipeline.handleBlockChange`, which re-derives the neighbourhood state of the changed
cell and its six neighbours and pushes seven native `Rapier3D.changeBlock` calls, then
`wakeUpObjectsAt` queries every body around the cell. One `TrainAssembler.spawnGroup` hit that
three to four times per block — the source-world stamp, Sable's lift into the plot, the airing of
the source cells and the contents pass — about 2,100 per group, which was the 2,000–7,000
`blockChanges=` per `[mspt]` window in player lag logs and a 1.3–2.7× tick after every append.

Sable itself never goes per block when it *loads* a sub-level: `ServerLevelPlot.load` writes the
chunks and then calls `PhysicsChunkTicketManager.addTicketForSection` +
`PhysicsPipeline.handleChunkSectionAddition(section, x, y, z, true)` once per non-air section — one
native `addChunk` per 16³. `ColliderBatch` (`ship/sable`) uses that seam: a scope opened around
`spawnGroup` makes `SubLevelPhysicsBlockChangeBatchMixin` (two `@WrapOperation`s on
`SubLevelPhysicsSystem.handleBlockChange`) skip the pipeline call and the wake-up while the scope is
open, and on the outermost exit — in a `finally` — every touched section is re-uploaded once
(`handleChunkSectionRemoval` + `handleChunkSectionAddition` when the ticket manager already tracks
it, `addSectionIfNotTracked` when not; `PhysicsChunkTicketManagerAccessor` reads the private
`physicsChunks` map), then woken once per section. Sable's ticket, mass-tracker and DT's pivot-pin
paths still run per block, so centre-of-mass behaviour is unchanged.

Measured on the headless bootstrap (11 groups, 23,268 block changes): Sable's per-block handling
fell from ~700 ms per boot to ~110–190 ms plus 40–80 ms of section rebuilds, i.e. 63–68 ms per
group → 14–24 ms. `[mspt]` now carries `colliderRebuilds=`, `batchedBlockChanges=` and
`blockChangeMs=` (wall time of the per-block handler); `blockChanges=` still counts un-batched
edits. Toggle with `/dungeontrain debug colliderbatch <on|off|status>` or boot with
`./gradlew runServer -PcolliderBatch=false`.

**Re-verify on any `sable_version` bump:** `SubLevelPhysicsSystem.handleBlockChange` must contain
exactly one `invokeinterface PhysicsPipeline.handleBlockChange` and one `invokevirtual
wakeUpObjectsAt(III)V`; `PhysicsChunkTicketManager.physicsChunks` must still be a
`Map<SectionPos, PhysicsChunkTicket>`; and `handleChunkSectionAddition`'s native `addChunk` is
assumed safe to call after `handleChunkSectionRemoval` on the same section (the load path only
ever adds fresh sections). Verified against `sable-2.0.5+mc1.21.1` with `javap -c -p`.

### `findAll()` is empty while a player is in another dimension — never spawn a seed on "nothing loaded" (v0.1026.0)

**Symptom:** a player beat the dragon, dropped through the End's exit portal, and came back to two trains overlapping at the origin ([PR #1660](https://github.com/bh679/dungeon-train-mc/pull/1660)).

**Cause:** with nobody in the Overworld for the length of a dragon fight, Sable culls every carriage to holding, so `Shipyards.findAll()` lists nothing. `TrainBootstrapEvents.ensureTrainSpawned` used that as "no train" and laid a fresh seed — and `spawnTrain → deleteExistingTrains` wiped the registry, `SableHoldingIndex` and the carriage/contents stores for the sleeping train on the way, so its groups came back as untracked orphans under the new one.

**Rule:** a train is *known* in a dimension when a carriage is loaded **or** the grow-only `Trains.knownGroups` registry names a group that `Shipyard.isHeld` still answers for (`TrainBootstrapEvents.trainKnownIn`). `ensureTrainSpawned` refuses to spawn over a held train. Callers that need a deck — the End return and the rolled-dimension respawn in `RespawnDimensionEvents.placeOrWake` — wake one held group via `TrainCarriageAppender.wakeHeldGroup` (reload + adopt, same as the remote-player wake pass and `PortalRoomRescue`), park the player invulnerable at the ground pose, and let `DtpPlacementService` land them once the reloaded deck settles.

**Dedicated-server caveat:** the appender's tick returns early with no players in the level, so its near-player force-loads are never released and the train stays resident while the player is away. The bug is only reachable there after a walk-away; singleplayer culls readily.

**Not covered:** a relaunch while in the End starts with an empty registry, so that path still spawns a seed as before.

## BetterEnd / WorldWeaver: End-band terrain is generated in worldgen (v0.1077.0)

The sampled End-band passes (BetterEnd, and BoP from cycle 2) used to generate each display chunk empty and copy the real End terrain in later from a background sample, which showed as chunk-shaped void squares on `/dtp` arrival or fast flight until the sample landed. Since v0.1077.0 the sample runs **inside the display chunk's own generation** (`event/EndBandInlineTerrain`, called at the tail of `applyBiomeDecoration`), so a chunk never exists without its islands. The COMMON key `endBandTerrain` (`WORLDGEN` default, `BACKGROUND` = the old path) switches it; the background path still repairs old saves' `end_band_pending` chunks via the sweep.

**The inline End sample and the void erosion (v0.1117.0, [PR #1777](https://github.com/bh679/dungeon-train-mc/pull/1777)).** From v0.1077.0 to v0.1116.0 the default mode's BetterEnd (and BoP End) band generated as bare end stone + chorus, with and without a player: `EndBandInlineTerrain` wrote the sampled blocks into the proto chunk at decoration time, and `WorldDisintegrationEvents.onChunkLoad` (the band's void erosion, which runs once when a new chunk goes live) then dissolved every block that is not vanilla End — `isPreservedEndBlock` knows only end stone, chorus and the core's End-city palette, and the fade keeps a sampled block on exactly the `Disintegration.coherentNoise` values the erosion removes one (`keepSampledBlock`: `noise < ramp`; erosion: `noise < p`, `p ≥ ramp`, `p = 1` in the core). `BACKGROUND` mode never had the problem because it writes its sample on a tick after the chunk loaded, i.e. after the erosion. The fix restores that order inside worldgen: the inline path runs `WorldDisintegrationEvents.erode` on the proto chunk first (so the sample lands in cleared air rather than only in the gaps between overworld blocks about to be removed), writes the sample through `EndBandTerrainWriter.recordingSink`, and stores the written cells in the transient chunk attachment `dungeontrain:end_band_sampled_cells` (`worldgen/SampledCells`, a bitset; NeoForge copies an attachment from the proto chunk to the live chunk only if it has a copy handler, and the builder insists on `serialize()` being set first). The load-time erosion skips those cells — it still cleans what neighbouring chunks' decoration spilled in, the reason it runs at load — and then drops the record. A chunk saved mid-generation and promoted on a later boot reads the record back as `ALL` and skips its erosion rather than erasing its islands. Proof (seed 7741953, 64-chunk slab at X 38400 Z 32..95, region-file counts): unfixed WORLDGEN 0 `betterend:*` cells, BACKGROUND 72,809, fixed WORLDGEN 72,812; end stone identical; overworld, upside-down and fade-in control slabs byte-identical. Only chunks generated after the fix change — bare band chunks in older saves stay bare.

Two things bite when an End sample runs on a vanilla worldgen worker:

- **The sample must never wait on the worldgen pool.** `NoiseBasedChunkGenerator.fillFromNoise` schedules on `Util.backgroundExecutor()` and returns a future; joining it from a worker deadlocks (the portal-room lesson). `OfflineChunkSampler.fillGroundInline` calls the private `doFill` directly (`NoiseBasedChunkGeneratorInvoker`).
- **WorldWeaver's `WoverBiomePicker.getBiomeAt` loads live chunks.** BetterEnd's `SpireFeature` → `EndBiome.findUnderMaterial` asks it for the biome under a spire, and it answers with `level.getChunkSource().getChunk(x, z, status, true)` — on a `WorldGenRegion` that is the live End's chunk cache. On the old sampler thread every spire loaded and generated a real End chunk 16 000+ blocks out; from a worker it waited on the pool it occupied (a 10-minute server stall in testing). `WoverBiomePickerSampleMixin` answers from the sample while `OfflineChunkSampler.isSampling()`, and `OfflineChunkSampler.SampleRegion` hands every sample a chunk source that never loads (logs once, the asking feature fails alone).

Also: vanilla's `end_islands` erosion (`EndIslandDensityFunction`) is pure (x, z) but is asked once per quart by every End biome source and per cell corner by the terrain interpolator (625 simplex evaluations each; `RandomState` strips `cache_2d`). `EndIslandDensityFunctionMixin` memoises it by column for every caller, live End included — about 70 % of an End-band sample.

## Low-VRAM GPUs: a failed chunk-section upload no longer crashes (v0.1122.0)

Reported on 0.1093.0 in the Far Lands on a 512 MB AMD iGPU: `Cannot read field "asGLMode" because "this.mode" is null` at `VertexBuffer.draw`, reached through `ShaderWorldCrossfade.render` only because that wraps every `renderLevel` ([PR #1784](https://github.com/bh679/dungeon-train-mc/pull/1784)).

**Vanilla 1.21.1 behaviour.** When a section's `VertexBuffer.upload` throws, `SectionRenderDispatcher$RenderSection$RebuildTask.lambda$doTask$1` calls `Minecraft.delayCrash("Rendering section")` and then *still* `setCompiled`s the section with that layer marked non-empty. The same frame's `renderSectionLayer` draws the never-uploaded buffer (`mode` is set only by a successful upload) and NPEs, so the report hides the real error. Even without the NPE, `Minecraft.run()` raises the delayed crash on its next loop.

**What DT does.**
- `VertexBufferUnuploadedDrawGuardMixin` skips `draw`/`drawWithShader` on a buffer whose `mode` is null, and records (and logs, rate-limited) any error `upload` throws before rethrowing it.
- `SectionRebuildUploadFailureMixin` wraps that `delayCrash` call: a recorded upload failure is forgiven (budget `client/gl/SectionUploadFailures`: 5 per 60 s), and the section is marked dirty so it rebuilds. Past the budget, vanilla's crash goes through with the real error.

**Costs, measured with a forced failure.** Vanilla builds the full `CrashReport` (system report + oshi probe, ≈0.5 s) *before* `delayCrash`, so even a forgiven failure is a brief hitch. A failure that keeps recurring freezes the game for one long frame while `uploadAllPendingUploads` drains every queued failure, then crashes. Both are vanilla behaviour.

## System locale: Turkish / Azerbaijani (v0.1168.0)

**Symptom:** on a PC set to Turkish (or Azerbaijani), "New Game" shows *Loading the World* and drops straight back to the title screen. There's no crash. The log shows `Unknown element name:spikes_down` / `Unknown element name:nether_ceil` while parsing BetterNether's `patch_bone_stalagmite_on_ground` and `ghast_hive`, then "Failed to load datapacks". A dedicated server refuses to start the same way.

**Cause:** WorldWeaver (21.0.25) builds codec names with a bare `name().toLowerCase()`. Java lowercases `I` to a dotless `ı` in those locales, so `SPIKES_DOWN` becomes `spıkes_down`. Other mods have the same habit (Exposure fetched `…/ıron.json`).

**Fix (#1842):** `CoreMixinPlugin` (the plugin on `dungeontrain.mixins.json`) runs `locale/CaseLocaleGuard` in `onLoad`, before any mod class initialises. For `tr`/`az` it sets the JVM's base default locale to `Locale.ROOT` and keeps the player's FORMAT/DISPLAY locales. In-game language, translations, notes and Death Notes are unaffected. The one visible side effect is that log4j timestamps in log files read `Oct` instead of `Eki`. The startup log line `System locale tr-TR lowercases 'I' to a dotless 'ı'…` confirms the guard ran.

**Reproduce:** `JAVA_TOOL_OPTIONS="-Duser.language=tr -Duser.country=TR" ./gradlew --no-daemon runServer -PserverDir=<fresh dir>`. Removing the `"plugin"` line from `dungeontrain.mixins.json` brings the failure back.

**Older builds:** the workaround is the launcher JVM arguments `-Duser.language=en -Duser.country=US`.

## Replay Mod (ReForgedPlay)

[ReForgedPlay](https://www.curseforge.com/minecraft/mc-mods/reforgedplay-mod) (Replay Mod for NeoForge, modIds `reforgedplaymod` + `replaymod`) is an **optional, player-installed, client-only** mod for filming — not bundled, not in the modpack. DT carries a small compat layer for it (added in **v0.1197.0**, [#1887](https://github.com/bh679/dungeon-train-mc/pull/1887)).

### Recordings had a frozen train and a rider drifting backwards — RESOLVED (v0.1197.0)

**Symptom (videographer report):** play a recording back and the train stands still at the pose it had when the recording started, while the recorded player walks away from it.

**Root cause:** Replay Mod records only what passes through the vanilla `Connection`. Sable sends its per-tick sub-level pose snapshots **outside** it — `SubLevelTrackingSystem.sendMovementUpdates` asks `SableUDPServer.isConnectedTo(player)` and, when true, hands the snapshot to its UDP pipeline (singleplayer: a direct in-memory drop onto the client's `NETWORK_EVENT_LOOP`; multiplayer: a real UDP socket). The `.mcpr` therefore held the StartTracking/full-sync bundles (carriage geometry at its first pose) and no movement. The player's recorded positions are world-space, hence the drift.

**Fix:**
- [`compat/ReplayModRecordingProbe`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/ReplayModRecordingProbe.java) — reads ReForgedPlay's recording / playback state by **reflection only** (`ReplayModRecording.instance.getConnectionEventHandler().getPacketListener() != null`, `ReplayModReplay.instance.getReplayHandler() != null`). No compile dependency; idle without the mod; any reflective failure logs once and latches to `false`, so nothing can throw inside Sable's tracking tick.
- `mixin/SubLevelTrackingOrderedSnapshotMixin` (the same `isConnectedTo` wrap that already keeps snapshots ordered for 10 ticks after a full sync) also answers "not connected" while the player is recording → Sable takes its ordered-connection fallback, which Replay Mod records and replays through Sable's normal client handler.
- Dedicated servers can't probe a client-only mod, so `client/ReplayRecordingStateClient` sends [`net/ReplayRecordingStatePacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/ReplayRecordingStatePacket.java) (C2S, one boolean) on change and on join; `ship/sable/ReplayRecordingPlayers` keeps the set (cleared on logout / server stop). `PROTOCOL_VERSION` 118 → 119. Server log: `<name> is recording a replay — Sable snapshots now take the ordered connection`.
- **Quick Mode** rebuilds the world without NeoForge's modded handshake, and a NeoForge client then hung forever on "Reconfiguring". `mixin/client/NetworkRegistryReplayPlaybackMixin` wraps the three vanilla-server checks in `NetworkRegistry.initializeOtherConnection(ClientConfigurationPacketListener)` (`NegotiationResult.success`, `CheckExtensibleEnums` / `CheckFeatureFlags.handleVanillaServerConnection`) to pass **only while a replay is playing**. Bytecode-verified against NeoForge 21.1.230 — re-verify on a NeoForge bump.
- `reforgedplaymod` and `replaymod` are on the curated fair-play whitelist — the jar declares **both** `[[mods]]` entries and the Free Play check reports the second one.

**Prior art:** the GPL-3 [Sable Replay Compat](https://modrinth.com/mod/sable-reforgedplay-compat) addon does the singleplayer half the same way (an `isConnectedTo` HEAD inject). Nothing was copied; the two coexist because both only ever force the same answers.

**Caveats:** only replays **recorded** on this version move — older `.mcpr` files hold no pose data and cannot be repaired. A recording player's snapshots take TCP instead of UDP (Sable's own documented Replay-Mod trade-off); other players are unaffected.

**Testing without a GUI:** unzip the `.mcpr` and count `grep -a -o "sable:snapshot[a-z_]*" recording.tmcpr | sort | uniq -c` — a moving train gave 2,434 `sable:snapshot_packet` in 62 s, the broken path (or a parked train) ~3. Sable only sends a snapshot when the pose leaves tolerance, so a dead-player dev save (train never moves) legitimately records none.

**Open follow-up:** the replay camera does not follow the recorded player into a dimensional carriage (board item: *Replay Mod: camera follows the recorded player into dimensional carriages*).

### Dungeon Train Mod Verification (`dtmodverify`) — the Free Play file check

Since 0.1222.0 the Free Play whitelist judges each installed mod **file**, not only its mod id: a jar is
*verified* when its SHA-1 is a published build of an approved mod (Modrinth / CurseForge, baked into
`approved_mods.json` by `scripts/modpack/pull-approved-hashes.py`, refreshed live by the relay's
`POST /approved-mods/verify`), *plausible* when the hash is unknown but the code packages inside are the
claimed mod's, *unknown* when DT has no package knowledge for one of its ids (reported, never Free Play),
and *suspect* when the code is not the mod it claims to be — only *suspect* puts the session in Free Play,
and only while the relay's `enforceHashes` switch is on (ships off).

The engine — jar scanning, hashing, the CurseForge fingerprint, the package fingerprint and the verify
client — lives in the sibling mod [Dungeon Train Mod Verification](https://github.com/bh679/dtmodverify-mc)
(`dtmodverify`), jarJar'd inside the DT jar and declared **optional**: DT reaches it only through
`compat/DtModVerifyBridge` (Stream Detect pattern), and without it DT is the id-only whitelist it was before.
Bumped by hand via `dtmodverify_version` / `dtmodverify_min_version` in `gradle.properties`. Once its
CurseForge listing exists it also gets a `curseforge_only` modpack entry and a `release.yml` dependency, like
the other hybrid siblings.

## Live Eye stream sound and other audio (v0.1269.0)

**OpenAL.** Stream sound needs OpenAL Soft's `ALC_SOFT_loopback` and `ALC_EXT_thread_local_context`. Minecraft's bundled LWJGL 3.3.3 OpenAL Soft has both on macOS, Windows and Linux. If either is missing, the stream goes out silent and the log explains why.

**What never reaches the stream:**
- Voice-chat mods. They use their own OpenAL device, so they are never mirrored.
- Resource packs or server packs that replace a sound file. That sound stays off the stream; the player still hears it.
- Mods that play their own audio streams (e.g. Vista TVs).
- Everything, when an unapproved mod is loaded on the client.

**Vista's ffmpeg** needs its native `aac` encoder. This is probed once per launch with `ffmpeg -encoders`.

**Sound source pool.** While streaming with sound, sounds whose slider is at 0 still occupy (silent) OpenAL sources.

### Live Feed viewer decoder: ffmpeg version and what it will fetch (v0.1285.0)

[PR #2000](https://github.com/bh679/dungeon-train-mc/pull/2000). How a TV's ffmpeg reads the stream:

- **Pacing.** It uses `-readrate 1 -readrate_catchup 2`, which plays at real speed and catches up after a stall. That needs **ffmpeg 7.1 or later**, probed once per launch with `ffmpeg -h long`. Vista's downloaded builds are recent, but Vista prefers a system ffmpeg on PATH, which can be older. An older one gets `-re` instead (no catch-up). The HLS demuxer cannot pace on its own: without either flag it bursts a whole segment, then freezes.
- **What it will fetch.** It may use only `-protocol_whitelist https,tls,tcp`, with plain `http` only for a loopback test relay. Every read times out after 15 s (`-rw_timeout`). Before each run the mod fetches the playlist itself and refuses any playlist listing anything but relative `segNNNNN.ts` entries (or with a `URI=` tag): the TV shows static and the log says why once.
- **Relay URLs.** The status `playlistUrl` and `replayUrl`, and presigned upload targets, must be https (or loopback http). Anything else reads as off air or is dropped.
- **Watchdog.** The stall (20 s without a frame) and idle (30 s unwatched) kills run from the client tick, so they work with no TV in view.


### Skybox Blocks under Iris: reopen and restore hang off Iris' own pipeline call (v0.1283.0)

[PR #1996](https://github.com/bh679/dungeon-train-mc/pull/1996). Three shader-pack-only faults in the Skybox Block depth punch, all invisible on the 2026-09 sweep because its site uses END blocks (whose stencil path clears every frame) with nothing in front of or behind the wall:

- **Stale marks.** The reopen's `0x80` stencil bit was only cleared when a variant with its own sky was on screen; a view of plain `skybox_block` accumulated marks across frames, so nearer blocks were pushed to the far plane wherever a cube had once been visible. `SkyboxStencil.clearBit` now zeroes it at the top of every mark pass — nothing in vanilla or Iris ever clears stencil.
- **Mobs drew through the block.** Iris swaps in a fully buffered entity source and flushes *every* entity from its own `renderLevel` callback at the `"translucent"` profiler constant — after `AFTER_BLOCK_ENTITIES`, and the same instruction its deferred pass starts from. No NeoForge stage and no vanilla instruction sits between the two (the next vanilla `endBatch()` differs between Fancy and Fabulous). The reopen now runs from the Iris-gated `IrisPipelineSkyboxReopenMixin` at the **head** of `IrisRenderingPipeline#beginTranslucents`.
- **The depth restore had never landed.** It drew the cube meshes under vanilla's frustum stack without the identity model-view they need, so translucent terrain and translucent entity layers behind a block showed through. It now runs at the **tail** of the same Iris call, under the identity, before Iris' translucent entity flush — closing the "translucents show through" limit in `docs/shaders/compat-matrix.md`.

The F3+5 panel gained a `Restore:` line (centre-pixel depth before/after, bound framebuffer at reopen and restore); read it with the crosshair on a hole pixel. Verified on Complementary Unbound r5.8.1 + Iris 1.8.14-beta.1 + Sodium 0.8.12 with a live-sky wall, pillars in front, a cow, a floating villager and stained glass behind. Not yet ridden with a Skybox Block inside a moving carriage under a pack.

### Sable's physics chunk tickets block the server thread on unloaded chunks — 26 s freeze on resume (v0.1343.0)

**Symptom:** the first tick after unpausing froze the server for up to 26 s (player log 17 Oct 2026). The stall watchdog stack was `PhysicsChunkTicketManager.update → inhabitChunk → ServerLevel.getChunk(x, z, FULL, true)`, with 138 chunk waits while ~99 carriage groups were resident.

**Cause:** for every *force-loaded* sub-level, Sable's `PhysicsChunkTicketManager.update` "inhabits" each chunk column under the sub-level's box. `inhabitChunk` adds an ENTITY_TICKING ticket (which already loads the chunk asynchronously) and then calls `getChunk(FULL, true)`, blocking until the chunk is loaded or generated. This happens once per (sub-level UUID, chunk), so each newly force-loaded group pays it again. The per-section `addTicket → Level.getChunk(x, z)` that follows blocks the same way. A resume or save hold that force-loads many groups at once stacked these into one very long tick.

**Fix:** [`PhysicsChunkTicketManagerNoSyncLoadMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PhysicsChunkTicketManagerNoSyncLoadMixin.java) skips the blocking wait for a world chunk that isn't loaded (plot chunks and loaded chunks are untouched). The ticket still loads it; `addTicket` hands back an unstored ticket for that section, so the next tick retries it once the chunk lands. A force-loaded group on a still-loading chunk briefly has no terrain collider, which kinematic train groups don't need. Re-verify against the Sable bytecode on any `sable_version` bump.

**Companion fix — never-saved groups no longer wait for the autosave.** `reconcileForceLoads` holds any group that has no serialization pointer (a cull before the first save is unrecoverable). A long backward catch-up therefore kept dozens of fresh groups pinned until the next autosave. When 6 or more such groups are held outside the player's window, DT now runs Sable's per-level `SubLevelHoldingChunkMap.saveAll()` early (30 s cooldown, same train hold as a world save) via `Shipyard.saveSubLevelsNow`, and the next reconcile releases them. Each early save measured 70–205 ms.

### Sable carries mobs onto projectiles between ticks, so `AABB.clip` misses them ([PR #3440](https://github.com/bh679/dungeon-train-mc/pull/3440))

A projectile tests one tick's path at a time. The train moves its mobs 0.1 blocks between two of those tests, so a shot
toward the back of the train that stopped just short of a mob starts its next path inside the mob's box. `AABB.clip` only
counts a path that crosses into the box, so about 3% of arrows and 7% of snowballs went straight through.
`CarriedTargetSweep` adds the missing stretch, starting the path where it ended last tick as seen from the mob's carriage.
It wraps the `clip` call in `ProjectileUtil.getEntityHitResult`, which Sable also redirects: re-check it on a Sable bump.

### Sable's client pose stack is not thread-safe — chunk-mesh workers crashed reading it (v0.1729.0)

[PR #2563](https://github.com/bh679/dungeon-train-mc/pull/2563). **Symptom:** a rare client crash while riding: "Batching sections", `NullPointerException ... ObjectList.getLast() is null` (player report, 8 Nov 2026).

**Cause:** Sable's `clip_overwrite.ClientLevelMixin` keeps its pose suppliers in a plain `ObjectArrayList`. The render thread pushes and pops it every frame (`CameraMixin`, `GameRendererMixin`), and `sable$getPose` reads `getLast()`. Vanilla's section rebuild runs on worker threads and reaches that read through `RenderSection.getDistToPlayerSqr → ActiveSableCompanion.distanceSquaredWithSubLevels → projectOutOfSubLevel`. A pop landing between the worker's size read and its element read hands back the just-nulled slot. A moving train rebuilds sections constantly, so every ride rolls those dice.

**Fix:** [`SablePoseLookupThreadGuardMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/SablePoseLookupThreadGuardMixin.java) (client, `@WrapOperation`, `remap = false`) wraps the `sable$getPose` call in **both** `projectOutOfSubLevel` overloads (a bare method name matched only one; list both descriptors). Off the render thread it returns `subLevel.logicalPose()`, the stack's bottom entry; on the render thread nothing changes. A/B stress test: without it the client crashed in 3 s with the player's exact stack; with it, 1.73 billion push/pops over ~3.5 min, no crash. Bytecode-verified against `sable-2.0.5+mc1.21.1`; re-verify on any `sable_version` bump. Not yet reported upstream.

### A pet that jumped a long way froze out of sight ([PR #3500](https://github.com/bh679/dungeon-train-mc/pull/3500))

On 1.21.1 the client slides every entity teleport over three ticks. A pet that jumped hundreds of blocks to its owner
took the first step, a third of the way, into chunks the client had not loaded. It stopped ticking there, so it stayed
unseen while the server's pet kept following and fighting. Newer Minecraft skips the slide past 64 blocks.

- `client/FarTeleportSnap` applies the same 64-block rule to living entities, measured in world space, so a target in
  Sable plot coordinates is converted first. It clears the mob's plot position and lets Sable work it out again.
- The hook sits at `syncPacketPositionCodec` in `ClientPacketListener#handleTeleportEntity`, ahead of **both** smoothers:
  vanilla's `lerpTo` and Sable's own plot lerp. Either one could leave the mob stranded. Recheck Sable's
  `ClientPacketListenerMixin` on a Sable bump.
- Left alone: mobs already in plot space (PR #2454), and targets whose carriage the client does not have, which
  `PlotLerpRecovery` handles.
- In a log, look for `Placed wolf (id N) at once after a N block jump`.

## Async Locator Refined: explorer maps without a freeze (required, [PR #2908](https://github.com/bh679/dungeon-train-mc/pull/2908))

Vanilla finds an explorer map's target (`TreasureMapForEmeralds.getOffer` → `findNearestMapStructure`, 100 chunks) on the
server thread. In DT's world each candidate chunk samples DT's biome source, and far along the track one search took
**96.5 s** at x=60000; a player's singleplayer server froze for 283+ s when a train cartographer spawned (v0.2031.0).

- **Async Locator Refined** (MIT, `asynclocator`, floor `1.6.0`, the version the jar reports, not the file's
  `1.21.1-1.6.0`) is a required dependency on both sides, since singleplayer runs a server. It runs the search on
  background threads. That covers trades, chest maps, dolphins, Eyes of Ender and `/locate`.
- The trade appears at once with a pending map (`menu.working`, custom data `asynclocator.pending`). The mod fills **that
  stack in place**, so DT's train roll passes map offers through `TradeGearScaler` and the resale floor unchanged
  (`VillagerTrainSpawnEvents#sellsMap`). A copied offer would stay "Working..." for good.
- With the mod: searches of 0.5 to 6 s off-thread, the server at 20 TPS. One 2.1 s "Can't keep up" came when five maps
  finished together: finishing a map runs vanilla's map-preview render on the server thread.
- Without the mod (a server that removed it, a dev run without it), `StructureMapListings` drops map listings in DT's roll
  and, through `MerchantNoStructureSearchMixin`, in vanilla level-ups and new jobs.
- Other mods' compasses still search on the server thread: Deeper Darker's Ancient Compass and Piglin Proliferation's
  Traveler's Compass.

### A search that finds nothing still lagged: the `StructureCheck` lock ([PR #3219](https://github.com/bh679/dungeon-train-mc/pull/3219))

**What happened (v0.2311.0, Lyraluithin):** a train cartographer's ocean-monument map search never ended (about
29 minutes). The server thread stalled 131 times, 1 to 9 s each, `BLOCKED` in
`StructureCheck.handler$…$asynclocator$synchronizeOnStructureLoad`.

**Why:**
- ALR's `StructureCheckMixin` puts `checkStart` and `onStructureLoad` under one `synchronized(StructureCheck)`.
- The background search calls `checkStart` for every candidate. A monument candidate samples DT's biome source in a
  29-block radius, and there are up to about 40,000 candidates.
- The server thread calls `onStructureLoad` for every chunk ahead of the train, so it waits on that lock.
- ALR's `LocateTask.withTimeout`/`cancel` can't stop the search, because vanilla's loop never checks for interruption.

**What DT does:**
- `mixin/ChunkGeneratorSearchBudgetMixin` gives every off-thread `findNearestMapStructure` a 10 s limit
  (`difficulty/StructureSearchBudget`). Successful searches in 21 days of reports took 0.3 to 8.4 s.
- Once the limit is spent, `getStructureGeneratingAt` returns null, so the rest of the loop never takes the lock.
- ALR then marks the trade out of stock and logs `Structure search for [...] near ... gave up after 10000 ms`.
- To test the give-up path, set `-Ddungeontrain.structureSearchBudgetMs=300`.
- Searches on the server thread are left as vanilla runs them.

## Luminous Monsters

Required since PR #2520, floor `[1.3.1,)`, on both modpacks. Audit: `modpack/audits/luminous-monsters.md`. New mods follow `modpack/newmod.md`.

- **Spawn lists.** 10 of the mod's biome modifiers use `neoforge:any`, which cost 28% of plains' hostile spawns. DT overrides those files in `data/luminous_monsters/neoforge/biome_modifier/`, which brings it to 2%. On a version bump, diff the mod's files against these: upstream changes have no effect until copied across.
- **Spawn eggs.** They go straight into vanilla's Spawn Eggs tab. `compat/DisabledModCreativeTabs` hides them unless the existing creative settings are on.
- **Sable.** Miners digging on a moving train was tested by hand. All 16 mobs are plain zombie or skeleton subclasses.
- **Daylight.** These mobs burn in the sun: Savanna Zombies and Cherry Skeletons caught fire in open-roofed rooms at noon.

## Creeper Overhaul

Required since PR #2581 (v0.1747.0), floor `[4.0.6,)`, on both modpacks, with its libraries GeckoLib, Resourceful Lib and Resourceful Config. All four are whitelisted for fair play. Audit: `modpack/audits/creeper-overhaul.md`. Deptest case W covers it missing.

- **Vanilla creeper.** The mod's `remove_vanilla.json` strips the vanilla creeper from every biome it adds creepers to. DT empties that file; `event/NaturalSpawnLevelGate` drops the vanilla creeper from a biome only once one of that biome's own creepers unlocks.
- **Vanilla model.** `ClientConfig.replaceDefaultCreeper` would give the vanilla creeper the mod's model; `client/render/VanillaCreeperRendererClient` re-registers vanilla's renderer, so it keeps its own look.
- **Explosions.** Carriage blocks stay protected by `SableBlockChangeGuardMixin`, which DT applies to every explosion.
- **Ocean creeper.** A water mob, so it has no room.

## Piglin Proliferation

Required since v0.1499.0 ([PR #2288](https://github.com/bh679/dungeon-train-mc/pull/2288)), floor 2.0.16, never jarJar'd (assets are CC BY-NC-SA 4.0). Declared `piglin-proliferation(required)` on Modrinth and CurseForge and shipped in both modpacks. Its `HugeFungusFeatureMixin` (no huge fungi inside traveler camps) runs during Nether generation; no DT mixin targets it. Its Buckler is mob-only in DT, see [Features](Features#piglin-proliferation-piglins-and-buckler-brutes).

## Two Streams: a second Live Feed decoder (v0.1507.0)

[PR #2290](https://github.com/bh679/dungeon-train-mc/pull/2290). The Live Feed now has two client video sources, [`LiveFeedSource.MAIN` and `SECOND`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/LiveFeedSource.java), each with its own ffmpeg decoder and texture (`dungeontrain:live/main`, `live/second`). A second decoder runs only while the relay's status carries a live `second` block **and** something tuned to Stream 2 (a TV on the second cassette, or the worn TV's second pane) is in view; otherwise `SECOND` delegates to `MAIN` and holds no decoder, so a world with no second stream costs exactly what it did before. The viewer poll adds `slot=second` only while `SECOND` was drawn in the last 15 s. `PROTOCOL_VERSION` is 163 (the claim-result packet gained a flag). Vista: both cassettes are `ITvCassette` items with their own broadcast location type (`dungeontrain:live`, `dungeontrain:live_second`), linked in every level at load; `TVBlockEntityMixin` keeps either in the tuner.

## DT Mod Verify: engine integrity

[PR #2462](https://github.com/bh679/dungeon-train-mc/pull/2462). The Free Play file check only trusts the `dtmodverify` engine DT embeds: [`cheat/EngineIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/EngineIntegrity.java) checks it against the hash and version baked at build time (`engineSha1`/`engineVersion` in `approved_mods.json`). A file scan that hasn't finished or couldn't be read counts as unverified until it is judged. Both only matter while hash enforcement is on. Skipped in dev runs; without the engine the id-only check is unchanged.

## Music mods on Live Eye: approved, kept off the stream

[PR #2752](https://github.com/bh679/dungeon-train-mc/pull/2752). **Concerto**, **Dango Music** and **Show the Lyrics** are approved for fair play, and their songs and lyrics never reach the Live Eye stream, so copyrighted music stays off DT's official broadcast.

- **Stream-muted list.** `streamMuted` in `src/main/whitelist/approved_mods.curated.json` is baked into the jar only. The relay can't add or remove an id, so the mute always ships with the approval. `ApprovedModList.isStreamSoundApproved` leaves these ids out of the stream's per-sound check. Stream sound itself stays on, so game sound and voice still go out.
- **Music.** None of the three plays through Minecraft's sound `Channel`, the only thing the stream copies. Concerto opens its own OpenAL device, Dango Music uses Java Sound, and Show the Lyrics reads the system media player.
- **Lyrics.** The stream captures the whole frame, so while the player streams, DT skips the lyric displays (`client/live/StreamHiddenOverlays`): Show the Lyrics' HUD layer and 3D lyrics, Dango Music's HUD and 3D lyrics, and Concerto's in-game HUD. The mixins in `dungeontrain.musicmods.mixins.json` apply only when each mod is installed. A mod update that moves a hook logs a WARN at boot, and that mod's lyrics are back on the stream.
- **Notice.** A one-time title-screen notice follows the Unsupported Mods popup. "Don't show again" is remembered per mod (`streamMutedNoticeSeen` in the Live Eye client config), so a newly installed music mod brings the notice back.
- **Never approve these ids on the relay.** Older jars don't know the list, and a relay approval would put their music back on the stream.

## e4steam: approved for fair play (Steam hosting)

[e4steam](https://www.curseforge.com/minecraft/mc-mods/e4steam) (Kamilchik, Apache-2.0, CurseForge 1633302, modId
`e4steam`) is a fork of e4mc that hosts a single-player world over Steam instead of a relay. DT does not ship or
require it.

- **Fair play** ([PR #2832](https://github.com/bh679/dungeon-train-mc/pull/2832)): `e4steam` sits in the
  `multiplayer` group of `approved_mods.curated.json`, next to `e4mc` and `e4all`. The v0.3.6 NeoForge jar (sha1
  `31a79f63a6f6508adb270cb31eb8a93b2b2c286a`) was checked against its tagged source on 2026-11-22 and matches class
  for class, mixin config and native library hashes included. Its paid Premium build is a separate download and is
  not covered.
- **Commands:** `/e4steam` (start, stop, restart, invite, doctor) and `/e4mc` (stop, restart, doctor, conninfo) are
  in `CommandAllowlist`, so they no longer bring up the Free Play prompt. Both only control the hosting connection
  and only the world's owner can run them. The ban, pardon, banlist and whitelist commands e4steam restores in single
  player still taint.
- **LAN settings screen:** turning cheats on, or setting the game mode to Creative or Spectator, is held behind the
  Free Play prompt by `WorldSettingGate`, even when changed while the world is already shared. Online mode, PvP, max
  players and port give no advantage. One player in Free Play puts the whole world in Free Play
  (`PlayerFreePlayIntegrity`).
- **Steam guests** skip Mojang sign-in and keep a name they pick, as plain 1.21.1 LAN already allows. Leaderboard
  owner proofs check the account UUID, so a borrowed name cannot fake one.
- **Hashes:** it is CurseForge-only, so it stays approved by id (`unmatched`) until `pull-approved-hashes.py` is
  rerun with `CURSEFORGE_API_KEY` set.
- **Tested** in a dev client with e4steam 0.3.6 (no Steam running): a clean join, no prompt for `/e4steam` or
  `/e4mc`, `/ban` still prompts, and cheats turned on through e4steam's LAN settings were held until confirmed.

## Sable: Ragdolls + Ragdoll - Patch: a version mismatch turns death bodies off ([PR #2868](https://github.com/bh679/dungeon-train-mc/pull/2868))

The death body (`ship/sable/DeathBodyRagdoll`) is a Sable: Ragdolls playerless ragdoll. Sable: Ragdoll - Patch mixes into Ragdolls' internals, and a Patch built for another Ragdolls version fails when its target class first loads. A player on Ragdolls 0.8.1 with Patch 1.9.1 crashed on every death and respawn: `RagdollExpireHelperMixin` invokes an `unseatRider(ServerLevel, ServerSubLevel, boolean)` that 0.8.1 no longer has. The class first loaded when DT released the body, and the resulting `MixinTransformerError` is an `Error` but not a `LinkageError`, so the bridge didn't catch it.

- **`RagdollBridge.probe()`** runs on `ServerStartingEvent`. It loads, without initialising, the Ragdolls classes DT's paths reach (`RagdollExpireHelper`, `RagdollBlockOwnership`). If one fails, death bodies are off for the session and one WARN names the class. A missing class (renamed upstream) is skipped.
- It has to happen before any body spawns. Ragdolls expires DT's bodies itself (`PlayerlessDespawnRule.afterTicks`), in its own tick, where DT can't catch anything.
- Every bridge call catches any `Error` except `VirtualMachineError`, as a second line of defence.
- **Matching pairs:** Ragdolls 0.7.5 + Patch 1.9.1, or Ragdolls 0.8.1 + Patch 1.9.2 (the modpack pins since PR #3011).
- **Not covered:** a Patch failure in a Ragdolls class DT doesn't probe, and a player ragdolling themselves (Ragdolls' own feature) on a broken pair.

### Iris' "Reload Shaders" key is unbound by default

Iris binds "Reload Shaders" to R. DT clears that key once, at the first title screen, then writes `config/dungeontrain/iris_reload_keybind_defaulted.marker` and never touches it again, so a key the player binds afterwards survives every update. A key already moved off R is left alone. Iris' other keys keep their defaults. Same helper as TrashSlot and YDM's Weapon Master ([PR #3537](https://github.com/bh679/dungeon-train-mc/pull/3537)).

### Worlds that closed without a finished save (#3572)

A singleplayer run whose game was force-closed, froze or lost power keeps what it was when the world is reopened: Ranked stays Ranked, and Free Play stays Free Play. Between 16 and 21 December 2026 every such world became Free Play; those runs are Ranked again once opened on a version with #3572. See `UncleanWorld`.

The train itself is never restored from the old session: `DriverlessCarriageReaper` removes the old carriages as the world opens and a new train is built. Storage blocks used on the ground are saved in step with the player (`WorldStorageSave`).

### Autosaves write Sable's train files in the background (#3694)

On slow disks a plain write to Sable's storage files held the server thread for seconds. On saves that are not flush saves (the autosave, the singleplayer pause save, plain `/save-all`) DT copies each header and data write and makes it on a background thread, in the order Sable made them (`SableWrites`, `SableFileCloser`, `SubLevelStorageFileAsyncWriteMixin`). Save & Quit, a server stop and `/save-all flush` wait for that queue and then write in place, so they still end with everything on disk.

- **Only on the Sable DT knows:** `SableWriteShape` compares the loaded Sable's storage file with the list of file calls the mixin was written for. If it differs, DT logs `this Sable's storage file is not the one DT knows` once and writes on the server thread as before. `SableWriteShapeTest` fails on a `sable_version` bump until the mixin is re-verified.
- **Off switch:** `-Ddungeontrain.sable.asyncWrite=false`.
- **Log:** the `[DT-SableSave]` line ends with `N writes queued, waited M ms for them`.
- **After a hard kill** while writes are queued, Sable may log `Failed to load sub-level` or `Couldn't find sub-level at index` on reopen, as it does after any kill in mid-save. The train is rebuilt on reopen either way.

### Vista's gaze ray never loads chunks (#3737)

Vista checks whether a player is watching a mob through a TV or mirror with a 64 block ray along the player's view. A vanilla ray loads any chunk it crosses, so a ray that left the loaded area made the server generate chunks on the spot (a 47 s freeze in one player report). DT shortens that ray to the stretch that is already loaded (`GazeRedirectNoSyncLoadMixin`, `LoadedRaySpan`). Rays inside loaded chunks, and all client rays, are untouched.

- **Re-verify on a `vista_version` bump:** `GazeRedirect.clip(Level, Player, Vec3, Vec3, double)` must still be the only caller of `Level.clip` in `GazeRedirect`. If its signature changes, the game fails at startup with a mixin error.

## A host with guests on dies like any other player (PR #3746)

On a LAN, Essential or e4mc world the host is still the singleplayer owner of an integrated server, so every "end the run" path used to treat the host's death as a singleplayer death: shut the world down, delete the save, open a new one. Guests were disconnected and lost their gear.

- **The rule:** `player/SharedRun.endsWorld(server, player)` is true only for the owner of an integrated server with nobody else on (`othersHere`: more than one player, or an open remote connection). Anything that ends or deletes a world, or starts a new run, asks it instead of `isSingleplayer() && isSingleplayerOwner()`. The client wrapper is `DeathScreenLayoutHandler.ownsWorld()`.
- **With a guest on:** the host gets the server death flow (Respawn, tribute room, back on the train). No new world, no new-run loss warnings, no finished-run Ender Chest wipe, and `/new-world` is refused.
- **Saves:** a save that holds another player's `playerdata` is never deleted automatically, by the death screen or by the title-screen dead-run sweep (`RunWorldCleanup`). Same rule as naps (`NapGuests.othersSaved`).
- **Run summaries:** each life carries `multiplayer`, true once the life was shared at any point (`ModDataAttachments.SHARED_LIFE`, set by `event/SharedLifeEvents`; always true on a dedicated server). The relay does not read it yet.
- **Not decided:** party wipes, revives, checkpoints and shared tribute rooms. Nothing here assumes a model for them.
- **Untested:** Essential and e4mc hosting (LAN and dedicated were tested with two clients).

## Joining a server: internet use and Adult or Kid (PR #3749)

A server tells a joining player what it is before they enter the world. The exchange runs in the connection's configuration phase (`net/join/JoinConfigurationTask`), so nothing about the player is sent anywhere first.

- **What a server is:** `event/ServerProfiles` gives `{serverId, internet, mode}`. On a dedicated server both answers come from `config/dungeontrain-multiplayer-server.toml` (`internet = true`, `contentMode = "ADULT"` by default; a copy in the world's `serverconfig/` overrides it; edits are picked up without a restart). On a LAN, Essential or e4mc world they are the host's own answers. The `serverId` is saved with the world (`data/dungeontrain_server_id.txt`).
- **Internet:** joining a server that uses the internet is agreeing to that for that server. A player whose own setting is off sees "Join this server?" (Back / Join). Accepting is remembered per server (`config/dungeontrain-accepted-servers.json`) and does not change their own setting unless they tick "Use these settings everywhere". A player whose setting is on sees no card.
- **Adult or Kid:** a server is for one mode. A player in the other mode gets "Can't join this server" with Back only, in both directions. The server checks the client's answer too and disconnects a mismatch.
- **LAN hosts:** the Adult/Kid row in Options is locked while guests are connected.
- **What a server uploads:** everything about a player goes through `event/UploadConsent.allowed(player)`: the machine's answer and that player's answer, both. "This is a dedicated server" is never a yes on its own (`UploadConsentSourceTest`).
- **`internet = false` is not fully silent:** the server uploads nothing about its players and posts nothing to Discord, but it still downloads shared content (book and photo pools, rooms) and still asks the relay what is waiting for a player at login.
- **Who a report is from:** a player's own game can hand the server a one-hour voucher from the relay (`client/ServerVoucherClient`, `net/relay/PlayerVouchers`, memory only). The server attaches it to that player's run summaries, hack reports and chest reports, and the relay records them as backed by a server. It is refused everywhere else (restores, rooms, backups, the market, build secrets).
- **Offline-mode servers:** player ids there are made from names, so nothing can be proven. Runs still upload and are marked not proven. The relay's `LEADERBOARD_PROOF_REQUIRED` switch (off) would keep such runs off the boards.
- **Needs:** Discord Presence 0.77.0 (`config/NetworkGate`) and relay 0.405.213.
- **Untested live:** the voucher end to end (needs a real Microsoft account), "Use these settings everywhere", the LAN host lock, Essential and e4mc hosting.
