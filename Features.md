# Features

## Train — `/dungeontrain spawn [count]`

**Since:** [v0.3.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.3.0) — [PR #6](https://github.com/bh679/dungeon-train-mc/pull/6) (supersedes the single-carriage MVP shipped in [v0.2.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.2.0), [PR #5](https://github.com/bh679/dungeon-train-mc/pull/5))

Spawns an N-carriage train 10 blocks in front of the player as a **single Valkyrien Skies ship** moving at 2 m/s along the +X world axis. Carriages sit end-to-end with their door gaps aligned, so the player can walk from the first carriage through to the last uninterrupted. The train carries entities standing on it — walk around inside while it moves, summon a mob, ride the roof.

### Usage

```
/dungeontrain spawn           # default count = 5
/dungeontrain spawn <count>   # count ∈ [1, 20]
```

- Requires permission level 2 (OP or singleplayer cheats on).
- Must be run by a player (uses the player's look direction for spawn placement).
- **Respawning replaces any existing Dungeon Train in the same level.** Every `/dungeontrain spawn` deletes prior trains before placing the new one — you never have to clean up by hand.
- **The bounding volume of the new train is cleared to air before placement** so terrain inside the carriage box cannot wedge the ship.
- Tested in single-player creative. Dedicated server and multiplayer are untested.

### Carriage blueprint

Each carriage is a hardcoded 9 × 5 × 4 (length × width × height) hollow box:

| Part | Blocks | Notes |
|---|---|---|
| Floor | `minecraft:stone_bricks` | 9 × 5 = 45 blocks |
| Walls | `minecraft:stone_bricks` | Perimeter at y=1, y=2 |
| Ceiling | `minecraft:glass` | 9 × 5 = 45 blocks |
| Door gap | air | Middle column of each end wall, y=1–2 (1 × 2 opening) |

An N-carriage train places N copies end-to-end along +X at X-offsets of `i * 9` — end walls touch and door gaps align, so the interior is one continuous corridor.

### How it moves

The whole train is one VS ship driven kinematically: a `TrainTransformProvider` implementing `ServerShipTransformProvider` is attached to the ship at assembly time. On every physics tick (60 Hz) the provider computes:

```
nextPos = currentPos + velocity × (1/60)
```

and returns a new `BodyTransform` with that position plus the target velocity and zero angular velocity. VS uses the returned velocity to carry ride-along entities.

Kinematic drive (prescribe the transform) replaced force-based drive (`applyInvariantForce` with a PD controller) after the force-based variant silently froze at count=20 — see [Compatibility § Force-based drive silently gates above ~3–6M kg](Compatibility) for the finding.

### Internal layout

All VS API usage is confined to two files so a future VS version bump touches a minimal surface area:

- [`TrainAssembler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainAssembler.java) — deletes existing Dungeon Train ships, clears the footprint, places blocks, calls `ShipAssembler.assembleToShip`, attaches the transform provider
- [`TrainTransformProvider.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainTransformProvider.java) — the per-tick kinematic driver; also the marker class used by `deleteExistingTrains` to identify our ships

Supporting files use only vanilla MC + Forge types:

- `CarriageTemplate` — the blueprint (`placeAt` for one carriage, `placeTrainAt` for N)
- `TrainCommand` — Brigadier registration
- `CommandEvents` — Forge `RegisterCommandsEvent` subscriber
- `DungeonTrain` — Forge mod entry point

### Known limitations

- **Does not persist across world reload.** The transform provider is not serialized; a restarted world sees the ship blocks but no driver, so the train stops. Future board item: proper persistence.
- **Kinematic drive cannot be bumped.** External collisions don't push the train — desired for "train on rails" but means you can't TNT-bump it.
- **Single rigid body.** Cannot destroy or decouple a single carriage — the whole train is one VS ship.
- **Hardcoded velocity and direction.** No `speed` / `direction` args on the command yet.
- **Identical carriages only.** No per-carriage procgen variation.
- **Spawn location uses horizontal look direction only.** Looking straight up or down still spawns at your own Y level.

## Versioning

`mod_version` lives in `gradle.properties`. Follows [SemVer](https://semver.org):

| Change | Example |
|---|---|
| Dev commits on a branch | PATCH (`0.3.1`, `0.3.2`, …) |
| Feature merged via Gate 3 | MINOR, reset PATCH (`0.3.x` → `0.4.0`) |
| Breaking save format | MAJOR (`0.x.x` → `1.0.0`) |

Every MINOR/MAJOR bump gets a `v<version>` tag on the merge commit.
