# Features

## Train carriage MVP — `/dungeontrain spawn`

**Since:** [v0.2.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.2.0) — [PR #5](https://github.com/bh679/dungeon-train-mc/pull/5)

Spawns a single train-carriage-shaped Valkyrien Skies ship 10 blocks in front of the player, moving at a constant 2 m/s along the +X world axis. The player can step through either end-door and walk around inside while it moves.

### Usage

```
/dungeontrain spawn
```

- Requires permission level 2 (OP or singleplayer cheats on).
- Must be run by a player (uses the player's look direction for spawn placement).
- Works in single-player creative. Dedicated server and multiplayer are untested (deferred to a follow-up item).

### Carriage blueprint

Hardcoded 9 × 5 × 4 (length × width × height) hollow box:

| Part | Blocks | Notes |
|---|---|---|
| Floor | `minecraft:stone_bricks` | 9 × 5 = 45 blocks |
| Walls | `minecraft:stone_bricks` | Perimeter at y=1, y=2 |
| Ceiling | `minecraft:glass` | 9 × 5 = 45 blocks |
| Door gap | air | Middle column of each end wall, y=1–2 (1 × 2 opening) |

Total: 134 blocks.

### How it moves

The carriage is a Valkyrien Skies ship with a registered `TrainForcesInducer` attachment (`ShipPhysicsListener`). On every physics tick (~60 Hz) the inducer:

1. Reads the ship's current world-space velocity and mass.
2. Applies a proportional corrective force toward the target velocity `(2, 0, 0)`.
3. Adds `mass × 9.81 N` upward to cancel gravity.
4. Applies an angular-damping torque proportional to `-ω × mass` so the train cannot roll, pitch, or yaw.

All forces are applied at the center of mass via `applyInvariantForce` / `applyInvariantTorque` (see [Compatibility](Compatibility) for why this matters).

### Internal layout

All VS API usage is confined to two files so future VS version bumps touch minimal surface area:

- [`TrainAssembler.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainAssembler.java) — places the blueprint and calls `ShipAssembler.assembleToShip`
- [`TrainForcesInducer.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainForcesInducer.java) — the physics-tick driver

Supporting files use only vanilla MC + Forge types:

- `CarriageTemplate` — the blueprint
- `TrainCommand` — Brigadier registration
- `TrainRegistry` — deferred-attach queue (see [Compatibility](Compatibility))
- `CommandEvents` — Forge `RegisterCommandsEvent` subscriber
- `DungeonTrain` — attachment registration in `commonSetup`

### Known limitations

- **Does not persist across world reload.** The `TrainForcesInducer` attachment is registered with `useTransientSerializer()` — a restarted world will see the ship blocks but no driver, so the train stops. Future board item: proper persistence.
- **Hardcoded velocity.** No `speed`/`direction` args on the command yet.
- **Single carriage only.** No coupling, no procgen interior, no enemies.
- **Spawn location uses look direction but only the horizontal component** — looking straight up or down still spawns in front of you at your own Y level.

## Versioning

`mod_version` lives in `gradle.properties`. Follows [SemVer](https://semver.org):

| Change | Example |
|---|---|
| Dev commits on a branch | PATCH (`0.2.1`, `0.2.2`, …) |
| Feature merged via Gate 3 | MINOR, reset PATCH (`0.2.x` → `0.3.0`) |
| Breaking save format | MAJOR (`0.x.x` → `1.0.0`) |

Every MINOR/MAJOR bump gets a `v<version>` tag on the merge commit.
