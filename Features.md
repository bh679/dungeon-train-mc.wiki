# Features

Every feature Dungeon Train ships with. Click through for full details — commands, implementation notes, and known limitations.

## [Train](Feature-Train)

**Since:** [v0.3.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.3.0) · latest: [v0.95.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.95.0) ([PR #132](https://github.com/bh679/dungeon-train-mc/pull/132))

The core feature — `/dungeontrain spawn` builds a train moving at 2 m/s along +X, with three built-in carriage types (standard, windowed, flatbed) plus `open` and (since v0.95.0) `pen` customs in the random pool, laid end-to-end so the interior is one continuous corridor. As of v0.83.0 each carriage is its own [Sable](https://github.com/ryanhcode/sable) sub-level (kinematically driven, ride-along-safe), and groups sharing a `trainId` are extended ahead of the player by an append-only spawner ([`TrainCarriageAppender`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/TrainCarriageAppender.java)). v0.88.0 retired `solid_roof` and the four legacy customs (`oneside`, `otherside`, `opensides`, `sunroof`) so authors could re-author from scratch on top of the new walls/roof part library; the LOOPING cycle is now STANDARD → WINDOWED → FLATBED. v0.89.0 replaces the fixed-tick spawn throttle with a per-carriage **placement state machine** — each spawn runs a 1×3×5 collision check every tick, nudges itself ±0.5 X out of any overlap, and only goes "placed" after 60 clean ticks; the next group spawn waits on the previous carriage's placement-success flag, and auto-spawn extends backward off the tail when a player walks behind the train. v0.94.0 splits the spawn pipeline into two **independent direction lanes** — forward and backward each have their own placement-success gate, so a still-settling carriage at one end never blocks the other end's growth, and both ends can spawn in the same tick when both need extension. v0.95.0 ships the first **author-content pack** — `pen` carriage + `cows`/`pigs`/`sheep` contents + `dirt` floor part, paired through bundled `<id>.contents-allow.json` sidecars so farm interiors only spawn inside `pen` and the workshop carriages stay loot-themed.

→ [Read more](Feature-Train)

## [Login spawn placement](Feature-Login-Spawn)

**Since:** [v0.83.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.83.0) ([PR #120](https://github.com/bh679/dungeon-train-mc/pull/120)) · latest: [v0.181.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.181.0) ([PR #227](https://github.com/bh679/dungeon-train-mc/pull/227))

The first frame the player sees on a fresh world is already at the cached spawn placement next to the train — no vanilla `(0, ~64, 0)` flash, no visible jump. A `PlayerFudgeSpawnMixin` overrides `ServerPlayer.adjustSpawnLocation` to short-circuit to a `SpawnPlacement` cached at server-start. Multi-stage fallback: buffered-X scan with 40-block clear window → random retry → perpendicular walk capped at 60 blocks → **X-slide along the track ±300 blocks** → on-train-roof last resort. Never lands on the rails, never in water, never inside a leaf canopy. v0.181.0 adds a **per-candidate raycast LOS check** (`Level.clip` to `trainCenter.y + 8`) so every accepted spawn has an unobstructed sight line to the train; when no candidate at the original anchor passes LOS, the X-slide phase steps the anchor along the track (skipping tunnel-buried columns) until one does.

→ [Read more](Feature-Login-Spawn)

## [Spawn cinematic + spawn-on-train](Feature-Spawn-Cinematic)

**Since:** v0.293.0 ([PR #365](https://github.com/bh679/dungeon-train-mc/pull/365))

On first entry to a world the player now spawns **standing on a flatbed of the moving train**, and a locked fly-up **intro camera** reveals the train before handing over control (Space to skip; no HUD during the shot). The [login-spawn](Feature-Login-Spawn) ground pose is repurposed as the camera's start (now allowed over water), and the [welcome-book lightning](Feature-Starting-Books) is held until the cinematic ends. Plays once per player per world; toggle via `introCinematicEnabled`. The whole join sits behind one continuous themed loading screen, which at 100% reads **"All Aboard!"** and slowly fades to a dim over the live world with the camera already parked at the shot's opening pose ([PR #1205](https://github.com/bh679/dungeon-train-mc/pull/1205)). The screen now covers the very start of the join too: pressing New World / Load World fades the main menu into the loading screen over about a third of a second — the menu dissolves into its own background, which cross-fades into the themed panel, and the load itself runs behind the finished screen so there is no flash of vanilla Minecraft chrome ([PR #1223](https://github.com/bh679/dungeon-train-mc/pull/1223)).

→ [Read more](Feature-Spawn-Cinematic)

## End exit portal returns you to the train

**Since:** v0.924.0 ([PR #1473](https://github.com/bh679/dungeon-train-mc/pull/1473))

Beat the Ender Dragon and drop into the exit portal and you land **back on the train** — front flatbed of the world's starting-dimension train, facing along the track, inventory intact, with the same deck hold the login placement uses — instead of vanilla's bed / world spawn in an empty Overworld. Handled in [`RespawnDimensionEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RespawnDimensionEvents.java), which hooks both ways vanilla 1.21.1 leaves the End: the first exit (credits → `PlayerRespawnEvent.isEndConquered()`) and every later one (a plain dimension change → `PlayerChangedDimensionEvent`, gated on a real portal transit so DT's own End→Overworld teleports — login placement, the rolled respawn, `/dtp` — don't bounce the player back). In an End-start world this returns you to the End train.

## ~~[Successor-train chain](Feature-Train-Chain)~~ — *retired*

**Active:** [v0.40.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.40.0) – [v0.82.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.82.0). The Sable migration (per-carriage sub-levels, [PR #119](https://github.com/bh679/dungeon-train-mc/pull/119)) eliminated the 128-chunk shipyard wall this feature worked around, so the entire mechanism — `TrainChainManager`, `spawnSuccessor`, `forwardLimit`/`backwardLimit` — was removed. Page kept as historical context only.

→ [Historical context](Feature-Train-Chain)

## [Settings page and `/dungeontrain speed`](Feature-Settings-and-Speed)

**Since:** [v0.11.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.11.0)

Carriage count, target speed, and spawn Y are editable from an in-game settings screen (Esc → Mods → Dungeon Train → Config) and persisted per-world in `dungeontrain-server.toml`. The `/dungeontrain speed <value>` OP command offers the same tweak from a command source, and live trains accelerate/decelerate immediately.

→ [Read more](Feature-Settings-and-Speed)

## [Starter train on login + configurable spawn Y](Feature-Starter-Train)

**Since:** [v0.15.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.15.0) · latest: [v0.83.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.83.0)

The mod starts itself — no `/dungeontrain spawn` needed. On server start, if no Dungeon Train is present, a 10-carriage train is auto-assembled at `(0, trainY, 0)` *before any player joins* — so the world's first frame already contains the train. Spawn altitude is configurable via `trainY` (`[-64, 320]`, default 78). The login teleport itself is its own feature now — see [Login spawn placement](Feature-Login-Spawn) for the cached-placement / mixin / fallback pipeline.

→ [Read more](Feature-Starter-Train)

## [Per-world train toggle + Y at world creation](Feature-World-Creation-Options)

**Since:** [v0.17.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.17.0)

Promotes the starter-train toggle and `trainY` from server-wide TOML to **per-world choices made on the Create World screen**. A "Dungeon Train Options…" button on the World tab opens a sub-screen with a "starts with train" checkbox and a Train Y editor; choices are baked into `dungeontrain_world.dat` and isolated per world.

→ [Read more](Feature-World-Creation-Options)

## ["Dungeon Train" world type (raised floor + dimension picker)](Feature-World-Type)

**Since:** [v0.16.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.16.0) · latest: post-[v0.74.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.74.0) ([PR #105](https://github.com/bh679/dungeon-train-mc/pull/105))

A custom world preset whose overworld floor sits at y=32 instead of vanilla y=-64, removing the unused deep-basement layers (~24% fewer noise samples per chunk-gen). An 11-option Floor Y dropdown on the World tab lets the player pick between −64 and 96 at world creation, and the preset is default-selected when the Create World screen opens. PR #105 adds two more World Type entries — **Dungeon Train (Nether)** and **Dungeon Train (End)** — that start the player and the auto-spawned train in the chosen dimension on first login (worldgen for those dimensions stays vanilla; only the starting dimension changes).

→ [Read more](Feature-World-Type)

## [Stage placeholder blocks](Feature-Stage-Placeholder-Blocks)

**Since:** [v0.864.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.864.0) ([PR #1390](https://github.com/bh679/dungeon-train-mc/pull/1390))

Editor blocks that stand in for "whatever this stage is built from" — ten most-used solid slots, stairs/slabs/button/plate, a 13-block wood set and a 28-block stone set — and are swapped for the stage's real blocks when the carriage spawns, so one build serves every stage. Each stage's answers are baked into `stages.json`; the Stage Palette panel (families × block types) shows them per stage and lets you override any slot or lock the wood/stone family from a held block. In the editor the blocks render as the selected stage's target with their own tile ghosted over.

→ [Read more](Feature-Stage-Placeholder-Blocks)

## [In-world carriage template editor](Feature-Carriage-Editor)

**Since:** [v0.13.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.13.0) · latest: [v0.50.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.50.0)

Build your own carriage variants directly in Minecraft and save them as structure NBT. `/dungeontrain editor enter <variant>` teleports you to a dedicated plot wrapped in a bedrock cage; whatever you build inside is captured on `save` and stamped whenever that variant spawns. v0.25.0 adds a three-tier loader (config override → bundled jar resource → hardcoded), plus `/editor devmode` and `/editor promote` to ship authored templates with the mod. v0.26.0 adds unlimited custom named variants via `/editor new <name> [source]` (seeded from an existing variant) and rename-on-save via `/editor save [new_name]` (`standard`/`flatbed` protected), with all variants joining the rolling-cycle so long trains show every registered one. v0.31.0 adds **variant blocks** — hold the variant-place hotkey (default Z, see v0.50.0) and right-click a block in the plot with another block in hand to mark that position as random across the held candidates; every spawned carriage rolls a different one deterministically. Particle outlines on flagged blocks, client-side item-icon HUD on hover. v0.35.0 adds an **empty-space placeholder** — a sentinel entry meaning "render as air at spawn time," so positions can randomly be gaps without authoring a second template (originally a vanilla command block; v0.903.0 / [PR #1443](https://github.com/bh679/dungeon-train-mc/pull/1443) replaces it with the translucent `variant_placeholder` ghost cube, which has no right-click screen so blocks place against it without shift, and normalises legacy command-block entries on load). v0.36.0 unifies the carriage / pillar / tunnel / track editors under **Carriages** / **Tracks** / **Architecture** categories with `/dt editor <category>`, adds a top-centre status HUD (with a yellow `[DEV]` badge while devmode is on), a short `/dt` alias for every `/dungeontrain` subcommand, and context-aware `/dt save [default]` / `/dt save all [default]` / `/dt reset [default]` that dispatch to whichever plot the player is standing in. v0.40.0 swaps the invisible barrier-block cage for **bedrock** so bounds are visible in every game mode. v0.41.0 adds **carriage parts** — four reusable kinds (FLOOR / WALLS / ROOF / DOORS) authored as their own NBT templates and overlaid on top of the monolithic carriage NBT at spawn time; a per-variant `<id>.parts.json` sidecar declares per-kind candidate names with deterministic per-carriage random pick, so a single variant can render different floors / walls / roofs / doors from car to car. Parts get their own 2D plot grid in the Carriages category (kind on Z, name on X), per-`(kind, name)` variant authoring (Hold Z + right-click), and a `Save / All` + `New / Remove` editor menu split. Variants without a `parts.json` sidecar render exactly as before — fully opt-in. v0.42.0 adds a **`Clear` button** to the editor menu (carriages / contents / parts) that wipes every interior block of the current plot to air, gated behind a `ConfirmScreen` — distinct from `Reset` (which deletes the on-disk template), Clear only mutates the world so the author can rebuild from a clean slab without re-registering. Barrier cage survives, contents-plot Clear preserves the carriage shell stamped as visual context. v0.43.0 adds a **New source picker** — clicking `New` drills into a Blank / Current / Standard chooser before naming, so authors can start an empty plot, copy the model they're standing in, or copy the canonical baseline. Player is automatically teleported into the new plot after creation. Applies to carriages, contents, and parts. v0.50.0 moves the variant-place modifier from sneak to a rebindable Forge `KeyMapping` (default **Z**) under the *Dungeon Train* Controls category — sneak no longer hijacks placement, so authors can move-while-clicking inside the editor. v0.836.0 ([PR #1357](https://github.com/bh679/dungeon-train-mc/pull/1357)) lets a book & quill signed inside a plot be credited to **any author name** — the sign screen's "by" line becomes a required, editable field (*Sign and Close* turns into *Next: Author* until one is typed), so stocked lore books read as fiction rather than carrying the builder's username; live-train signing is unchanged.

→ [Read more](Feature-Carriage-Editor)

## [Carriage contents variants (editable interiors)](Feature-Carriage-Contents)

**Since:** [v0.36.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.36.0) · latest: v0.300.0 ([PR #377](https://github.com/bh679/dungeon-train-mc/pull/377))

A second catalogue of NBT templates — this time *inside* the carriage shell. `/dungeontrain editor contents enter <name> [shell]` teleports you to a plot at y=250 z=80 where the chosen shell is stamped as non-editable context and the contents fill the interior. Every spawned carriage rolls a contents variant deterministically from `(world seed, carriage index)` — same math as the shell pick, independent catalogue — so walking back over the same stretch always shows the same mix. The `default` built-in fallback places a single `stone_pressure_plate` at the floor centre, so every pre-existing world gets a minimal default without authoring. Flatbed carriages are skipped (no walls → any interior would float visibly). Decorative entities (armor stands, paintings, item frames) save and load in the editor plot; ship-side render is blocked by a VS limitation documented in [Compatibility](Compatibility). v0.92.0 adds a [per-carriage allow-list](Feature-Carriage-Contents#per-carriage-allow-list-v0920) — a **Contents** drilldown in the X-menu (carriage editor only) with one red/green Toggle per registered content, persisted as a `<id>.contents-allow.json` sidecar; `OFF` excludes that content from this carriage's spawn pool. Author-side knob for shaping which contents pair with which shells. v0.97.0 ships three more bundled contents (`library`, `seating`, `shop`), wires up dev-mode write-through for the allow-list sidecar so X-menu Contents toggles ship in the next build alongside parts and weights edits, and adds a `window2` wall to the `windowed` pool. v0.300.0 turns `shop` into a group of themed merchant carriages — a **toolsmith** plus a new **leatherworker** stall (group weight 3) whose chest rolls leather, the full leather-armour set, leather horse armour, a complete dye set, emeralds, a cauldron and a potion via the bundled `lethershopchest` loot table.

→ [Read more](Feature-Carriage-Contents)

## [Procedural item naming](Feature-Item-Naming)

**Since:** [v0.191.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.191.0) ([PR #237](https://github.com/bh679/dungeon-train-mc/pull/237))

Naturally-spawned weapons, tools, shields, and armor roll a procedurally-composed display name at chest/pot generation time — *"Doombringer of Dreams, Wraith of Iron Blade"*, *"Pope of Cherry Grove Hoofs"*, *"Supreme World Overlord of TechnoBlade"*. Ports the original Unity DungeonTrain `SharedLines` weighted-text system: ~1,400 entries across 33 themed pools (Title Prefix, Title Post-Prefix, Food, Places, Animals, Names, Music, Discord People, Colors, Feelings, Materials/Elements, plus 11 MC-themed pools — Dimensions, Biomes, Hostile Mobs, Lore, TechnoBlade epithets, Minigames, Enchantments, etc.). 30% naming gate for plain items, 50% for enchanted (enchanted items roll the longer 4-segment chain). Material slot reads the item's actual material (Iron, Diamond, Netherite, ...) 50% of the time, or rolls a fantasy element (Mithril, The Night, Crystal) the other 50%. Item-type synonym suffix (Blade / Tunic / Hoofs / Wood-Wrecker / Stocking-Things) attaches with weighted placement — 65% none, 30% end, 4% start, 1% "X of …". Deterministic per chest position — same world seed always rolls the same names. Crafted items stay vanilla-named; the hook is wired to `ContainerContentsRoller.rollItemStack` only.

→ [Read more](Feature-Item-Naming)

## [Procedural armor appearance — dye & trim](Feature-Armor-Appearance)

**Since:** [v0.193.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.193.0) ([PR #241](https://github.com/bh679/dungeon-train-mc/pull/241))

Naturally-spawned armor now rolls two independent cosmetic effects alongside the existing naming gate. **Leather** pieces have a 30 % chance to be dyed in one of the 16 vanilla `DyeColor`s (white, orange, magenta, … black) via the standard `DYED_COLOR` data component. **Any `ArmorItem`** (leather + chainmail + iron + gold + diamond + netherite + turtle) has an independent 15 % chance to receive a random armor trim — pattern picked uniformly across the registered patterns, material weighted toward common metals (iron / copper / redstone / quartz at weight 3, gold / lapis / amethyst at 2, diamond / emerald / netherite at 1). A leather chestplate can roll both a dye AND a trim on the same spawn. Rolls share the existing `(world seed, carriage index, slot)` determinism mix and use five independent salts (`SALT_DYE_*`, `SALT_TRIM_*`), so adding the effect leaves prior durability/enchantment/name outcomes untouched on old worlds. Crafted armor is unaffected — the hook lives in `ContainerContentsRoller.rollItemStack`, the same single entry point used by procedural item naming.

→ [Read more](Feature-Armor-Appearance)

## Repairing armor keeps its trim (Keep Trim)

**Since:** v0.839.0 ([PR #1359](https://github.com/bh679/dungeon-train-mc/pull/1359))

Combining two damaged trimmed armor pieces in a **crafting grid** (2x2 inventory or crafting table) no longer strips the trim — vanilla rebuilds the repaired item from scratch and keeps only durability and curses. The repaired piece keeps the trim of the **left-most** input (top-most if both sit in the same column). The rule is strict: an untrimmed piece on the left yields an untrimmed result even when the right piece is trimmed, so put the trim you want to keep on the left. The anvil already keeps the left item's trim in vanilla and is untouched. Provided by the sibling mod [Keep Trim](https://github.com/bh679/keeptrim-mc) (one mixin on `RepairItemRecipe.assemble`), built into the Dungeon Train jar for Modrinth and manual installs since v0.909.0 ([PR #1452](https://github.com/bh679/dungeon-train-mc/pull/1452)), and installed as its own required mod by the CurseForge app (it was a separate download everywhere between v0.863.0 / [PR #1388](https://github.com/bh679/dungeon-train-mc/pull/1388) and v0.908.x). See [Compatibility → Keep Trim](Compatibility#keep-trim).

## [Weighted carriage selection](Feature-Carriage-Weighting)

**Since:** [v0.37.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.37.0)

Per-variant integer weights (0..100) bias the seeded random carriage pick in `RANDOM` + `RANDOM_GROUPED` modes — set `standard=5, windowed=0` to make one variant dominate and another never appear, without changing `LOOPING` or the fixed-flatbed separator rhythm. `/dungeontrain editor weight <variant> <n>` edits live from in-game (writes `config/dungeontrain/weights.json`, reloads immediately); the editor status HUD grows a second centred line `weight = N` for carriage plots, orange when zero. Default weight is `1`, so worlds with no `weights.json` produce the pre-feature uniform distribution byte-for-byte.

→ [Read more](Feature-Carriage-Weighting)

## [Auto-generating static tracks beneath the train](Feature-Track-Generation)

**Since:** [v0.20.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.20.0) · latest: [v0.46.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.46.0)

A 5-wide stone-brick bridge deck with two east-west rails auto-generates in world space below every Dungeon Train, with stone-brick pillars descending to solid terrain wherever the bed floats over air, water, or forest canopy. Tall pillars get wider spacing and thickness so deep terrain reads as a viaduct instead of toothpicks. v0.30.0 splits pillars into three editable `StructureTemplate` sections — top cap, repeating middle, ground base — each designable across the full track width via `/dungeontrain editor pillar enter <section>`. v0.33.0 makes the **bed + rail rows** editable too — a 4×2×W tile authored via `/dungeontrain editor track enter` that tiles every 4 blocks along the train axis, plus a `clearBlocksAhead` floor clamp so the authored rail layer can't be destroyed by VS-AABB float precision. v0.38.0 adds **stair adjuncts** — a fourth editable template (`PillarAdjunct.STAIRS`, 3×8×3) that spawns alongside roughly every 40 blocks of track, alternating +Z / −Z sides via `Mirror.LEFT_RIGHT`; authored under the same `/dungeontrain editor pillar` subtree (`enter stairs`). v0.46.0 brings every track-side template — track tile, all 3 pillar sections, stairs, and both tunnel kinds — full **variant parity with carriages**: multiple named NBTs per kind, weighted random pick per instance, per-block randomization sidecars, and a unified 5-block-gap editor grid. Placed blocks are plain world state, so the bridge stays behind the train forever.

→ [Read more](Feature-Track-Generation)

## [Track-side template variants](Feature-Track-Variants)

**Since:** [v0.46.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.46.0)

Every track-side template (track tile, pillar TOP/MID/BOT, stairs adjunct, tunnel SECTION/PORTAL) supports the same two layers of authorable variation that carriages do: **multiple named NBTs per kind** with weighted random pick per instance, and **per-block randomization sidecars** (`*.variants.json`) for shift-right-click cell-level randomization. Editor plots laid out on a unified 5-block-gap grid — track-side row at `Z=74`, variants along `+Z` per kind, pillar parts and tunnel kinds stacked on `+Y`. New `/dungeontrain editor tracks new <kind> <name>` clones the variant the player is currently on; `/tracks reset <kind>` deletes it. Legacy single-file paths (`pillars/pillar_*.nbt`, `tunnels/section.nbt`, etc.) auto-migrate to `<kind>/default.nbt` on first server start.

→ [Read more](Feature-Track-Variants)

## [World-space block-variant menu](Feature-Block-Variant-Menu)

**Since:** [v0.56.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.56.0) · latest: [v0.282.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.282.0) ([PR #348](https://github.com/bh679/dungeon-train-mc/pull/348))

A billboarded worldspace UI for managing per-cell block variants in any editor plot (carriage / contents / part / track). Tap **Z** while looking at a flagged block to open a panel anchored to the targeted face listing every candidate's name + weight, with a six-cell toolbar `Copy | Add | Lock | Remove | Clear | X`. Hold-Z + right-click still appends a held block — the legacy flow from v0.31.0 is preserved; tap-vs-hold detection runs client-side (≤ 8-tick press without an interaction = tap). `Add` captures the player's main hand; empty hand → the air-sentinel (rendered as `nothing`). `Copy` produces a `dungeontrain:variant_clipboard` ItemStack visually mimicking the placeholder ghost cube (its model parents `dungeontrain:block/variant_placeholder`; a command block before v0.903.0); placing it elsewhere creates a new flagged cell with the same list. **Lock groups**: clicking `Lock` cycles the cell's lock-id `0 → nextFreeLockId() → 0` (template-local positive integer). Cells with the same non-zero lock-id share their state list (auto-propagated on edit) AND their random pick at spawn — `CarriageVariantBlocks.pickIndexFromLockGroup` hashes the lock-id where the unlocked path hashes the local position, so every cell in the group lands on the same index. The only way two cells join a group is via Copy/Paste of the clipboard. Schema bumped v3 → v4 (cells with `lockId>0` now serialise as `{ "lockId": K, "states": [...] }`; lockId=0 cells stay as bare arrays so v3 sidecars round-trip diff-clean). Protocol bumped 4 → 5 with three new packets. First `DeferredRegister<Item>` in the project. **v0.174.0** adds **mob entries** (schema v6 → v7): hold a vanilla `SpawnEggItem` instead of a block on either authoring path (Z + right-click or C-menu **Add**) and the candidate becomes a mob spawn — when it rolls at carriage spawn, the cell becomes air and the mob spawns at that position via the existing 48-block deferred entity pass. The `VariantState` record gains an optional `entityId` field; mob entries auto-stamp the COMMAND_BLOCK sentinel as their `state` so every existing applier branch routes through the AIR-on-empty path. The C-menu and HUD overlay render the spawn-egg item icon and a light-purple `(mob)` label. Track/tunnel sidecars accept mob entries but currently log+air at runtime (carriage-side queueing infra only) — non-carriage mob spawning is a follow-up. **v0.239.1** adds a **T/R/B half-mode pill** (Top / Random / Bottom) to rows whose block has `SLAB_TYPE` or `HALF` — slabs, stairs, and trapdoors. Cycle on tap; `T` and `B` lock the half explicitly, `R` rolls TOP/BOTTOM at spawn via the existing flip seed. Stairs and trapdoors keep their L/R/O facing pill and gain the new T/R/B pill alongside (independent control over facing and half). The `"half"` JSON field is additive on v7 entries — no schema bump; legacy entries derive their value at read time (LOCK rotation → halfMode from captured `SLAB_TYPE`/`HALF`, RANDOM → halfMode=RANDOM), so existing prefabs spawn bit-for-bit identically. **v0.282.0** ([PR #348](https://github.com/bh679/dungeon-train-mc/pull/348)) makes **slimes and magma cubes** spawned from mob entries roll a random size (1–4) per spawn — the variant spawn path skips vanilla's `finalizeSpawn` size roll, so previously every variant slime appeared at the smallest size; a spawn egg tagged with an explicit `Size` keeps it.

→ [Read more](Feature-Block-Variant-Menu)

## [World-space container contents menu](Feature-Container-Contents-Menu)

**Since:** [v0.74.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.74.0)

A second world-space menu mirroring the [block-variant menu](Feature-Block-Variant-Menu) — this one for authoring **what items spawn inside a container**. Tap **C** while looking at any block with an inventory BlockEntity (chest, barrel, hopper, dispenser, dropper, shulker, furnace, modded containers — anything implementing `Container`) and a panel anchored against the targeted face appears with a 5-cell toolbar `Add | min | max | Clear | X` and per-row `<item-name> | xN (count max) | wN (weight) | ×`. **Add** captures the held item; **min** / **max** cycle the slot-count range that gets filled at spawn; per-entry `count` is a *maximum* (actual stack size rolls uniformly in `[1, count]` per slot). At carriage spawn, three independent deterministic rolls keyed on `(worldSeed, carriageIndex, localPos, …)` produce the inventory: K = uniform(min, effectiveMax), Fisher–Yates picks K slots, each slot weight-rolls an entry and rolls a count. Add `minecraft:air` with high weight for sparse fills. Pool sidecar at `config/dungeontrain/containers/<plotKey>.contents.json` with bundled-resource fallback at `/data/dungeontrain/containers/`. Hooked into 3 carriage placement callsites (shell, contents, parts); track / tunnel placements are follow-up. Protocol bumped 6 → 9 with four new packets.

v0.826.0 ([PR #1342](https://github.com/bh679/dungeon-train-mc/pull/1342)) adds three random-potion placeholder entries (`random_potion` / `random_good_potion` / `random_bad_potion`) with per-row **Scale** (tier follows distance, or flat) and **Form** (Any / Potion / Splash / Lingering) toggles, and makes authored potions spawn exactly as placed — see [Potion entries](Feature-Container-Contents-Menu#potion-entries--random-placeholders-and-authored-potions-spawn-as-placed).

→ [Read more](Feature-Container-Contents-Menu)

## Lucky loot — Luck potions add bonus items to train chests

v0.850.0 ([PR #1372](https://github.com/bh679/dungeon-train-mc/pull/1372)). DT's train loot is not vanilla loot-table machinery — `ContainerContentsRoller` bakes a chest's `Items` NBT at carriage placement, before any player exists — so vanilla Luck (`quality` weighting) never touched it. Now every chest and barrel also pre-rolls a set of **bonus candidates from its own pool** at placement ([`LuckyBonusRoller`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/LuckyBonusRoller.java), stored as `NeoForgeData.dt_lucky_bonus` on the block entity so it survives Sable moves, carriage snapshots and save/load; book placeholders excluded). The **first open** spends them ([`LuckyLootEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LuckyLootEvents.java), `RightClickBlock` in plot space): an opener with Luck gets several extra items dropped into **empty slots only** — stronger Luck, more items — with an action-bar "Lucky!" line; an opener without Luck gets nothing. Either way the bonus is consumed, so an already-looted chest can't be revisited with a potion. Base loot is never replaced and the base roll stays deterministic per seed — only whether the bonus is claimed depends on who opens the chest. Bad Luck does nothing; shulkers, dispensers and furnaces carry no bonus.

**Vases** (v0.867.0, [PR #1393](https://github.com/bh679/dungeon-train-mc/pull/1393)): decorated pots bake a **single** bonus candidate from their own pool at placement (`LuckyBonusRoller.VASE_BONUS`, same `NeoForgeData.dt_lucky_bonus` slot, baked even when the pot's base roll came up empty) and spend it on **break** rather than open — `LuckyLootEvents.onBlockDrops` (`BlockDropsEvent`, which covers mining and projectile shattering alike and hands over the pre-removal block entity). A breaker with any Luck gets the item **50% of the time** (`vaseBonusFor`, a coin flip — a vase only ever holds one item, so there is no tiered range), dropped into the same drop list and level as the pot's own contents, so on a carriage it spawns in plot space like the pot's own drop. The same PR fixed the chest bonus action-bar line, which had been rendering its raw lang key.

## [Prefab library (block-variant + loot)](Feature-Prefab-Library)

**Since:** post-[v0.76.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.76.0) ([PR #108](https://github.com/bh679/dungeon-train-mc/pull/108))

Two named prefab libraries authors curate by hand and browse via two new **left-side tabs** in the creative inventory. **Block-variant prefabs** are saved per-cell `List<VariantState>` snippets (the same shape the [block-variant menu](Feature-Block-Variant-Menu)'s Copy button captures); **loot prefabs** are saved per-container `ContainerContentsPool`s captured from the [container-contents menu](Feature-Container-Contents-Menu). Save buttons added to both world-space menus open a modal name screen; on submit the server writes a JSON sidecar and broadcasts a registry sync. Tab entries are vanilla `BlockItem` stacks (oak_planks, chest, barrel, etc.) with discriminator NBT, so the icon matches the source block exactly and tooltips are decorated with the prefab id. Right-clicking a block-variant prefab pastes the snippet to a target cell (cancels vanilla placement); right-clicking a loot prefab places the actual container block normally and a post-place handler rolls the pool to fill the new BlockEntity. Loot prefabs work anywhere; block-variant prefabs require an editor plot. Protocol bumped 9 → 11.

→ [Read more](Feature-Prefab-Library)

## [Editor floating panels + template-type menus + on-top teleport](Feature-Editor-Floating-Panels)

**Since:** [v0.115.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.115.0) ([PR #156](https://github.com/bh679/dungeon-train-mc/pull/156))

Three new in-world UI families that float above editor templates plus a landing-on-top default teleport. Per-plot label panels (name + `×N` weight + `[-]`/`[+]` arrows + Save/Reset/Clear + Contents + Enter buttons) hover above each cage with a green frame for the player's current plot. Template-type menus at the start of every variant row list every variant — name click teleports, weight cell click bumps `+1` (shift `-1`), header click jumps to the first variant; the active row is tinted green. When the player is in a plot, a companion duplicate of the type menu floats next to the per-plot panel sharing its billboard frame. Every editor `enter()` (slash commands + every panel/menu name click) now lands the player **on top** of the cage instead of inside; the per-plot panel's new `[Enter]` button explicitly teleports to the floor. Both panel families scale via the Options menu's worldspace slider. Three new packets, `PROTOCOL_VERSION` 16 → 19. v0.135.0 replaces the per-row type menu with a full [template navigation menu](Feature-Template-Navigation-Menu) — see that page for the layout and dispatch changes.

→ [Read more](Feature-Editor-Floating-Panels)

## [Template navigation menu](Feature-Template-Navigation-Menu)

**Since:** [v0.135.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.135.0) ([PR #176](https://github.com/bh679/dungeon-train-mc/pull/176))

Replaces every per-row type panel with one wider nav panel at every row start: a category bar across the top (`Carriages | Contents | Tracks`, click to run `/dt editor <id>`), a type-tab strip with the row's own type expanded leftmost and every other type collapsed to a clickable header that teleports to its first variant, the variant list inside the expanded column unchanged, and inline sub-variants drawn as horizontal cells next to **every** variant that has children — not just the active one. Server populates the per-variant `subVariants` list from `CarriageContentsGroupStore` for CONTENTS variants. Panel grows up to `2.25×` its base width to fit wide sub-variant rows; past that, the row wraps once below the variant (hard cap at 2 lines, overflow truncated). The standalone sub-variants companion next to the per-plot panel — including the sub-variant weight editor from [v0.134.0 / PR #175](https://github.com/bh679/dungeon-train-mc/pull/175) — is untouched. Wire format: `Menu` gains `activeCategoryId`/`categoryBar`/`typeStrip`; `Variant` gains a recursive `subVariants` list. ARCHITECTURE is filtered out until it has stamped plots.

→ [Read more](Feature-Template-Navigation-Menu)

## [Editor help panel](Feature-Editor-Help-Panel)

**Since:** [v0.146.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.146.0) ([PR #187](https://github.com/bh679/dungeon-train-mc/pull/187))

A worldspace onboarding panel that appears beside the first [template navigation menu](Feature-Template-Navigation-Menu) every time the editor is active. Teaches the three keybinds (`X` Editor Menu, `C` Container Menu, `Z` Block Variant Menu) and frames user-content authoring. A clickable "Read the Wiki to learn more" button opens the [Editor](Editor) wiki page via vanilla `ConfirmLinkScreen` — same UX as the title-screen Discord button. The panel has its own cylindrical-billboard anchor (offset 5 blocks perpendicular to the row direction) so it stays at a stable world position and rotates independently to face the camera, instead of orbiting the nav menu's anchor. Pure client-side: one renderer, one raycast, one input handler, eight new lang keys — no new packets, no server-side touches.

→ [Read more](Feature-Editor-Help-Panel)

## [In-world command menu](Feature-Command-Menu)

**Since:** [v0.39.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.39.0) · latest: [v0.116.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.116.0) ([PR #157](https://github.com/bh679/dungeon-train-mc/pull/157))

A worldspace point-and-click menu toggled by the `X` key that mirrors a curated slice of `/dungeontrain` commands. A flat, billboarded panel floats 2.5 blocks in front of the player; crosshair-raycast hover, click to select, world keeps ticking. Automatically switches between a main menu (Editor / Train ▸ / Options ▸ / Debug ▸) and an editor menu (DevMode toggle, Enter category picker, Save ‖ All, Reset, Clear, New ‖ Remove with confirmation screens) based on whether the player is standing in an editor plot. Also promotes Contents to a first-class editor category so `/dt editor contents` loads every content plot at once and `/dt save` / `/dt reset` dispatch correctly inside them. v0.42.0 adds the `Clear` button — wipes every interior block of the current plot to air without touching the on-disk template; barrier cage survives and contents-plot Clear preserves the carriage shell stamped as visual context. v0.43.0 swaps `New`'s straight-to-typing flow for a Blank / Current / Standard source picker (plus auto-teleport into the new plot after naming), and changes menu activation to fire on **mouse release** rather than press — slide off a button before releasing to cancel a click. v0.45.0 pairs `Reset | Clear` on a single 50:50 row, adds a `[-] Weight (N) [+]` nudge row for carriage variants, introduces reusable `Stay` and `Triple` menu primitives, adds a **`Rename` button** (parts / carriages / contents) with the typing field pre-filled to the current id and hidden for protected built-ins, and moves the typing field **inline at the clicked button row** instead of at the top of the panel. v0.57.0 replaces the editor menu's bottom `< Back` row with an **`Exit`** button that runs `/dt editor exit` — unwinds the editor session and teleports the player back to where they entered, instead of merely popping to the main menu while leaving them stranded in the plot. v0.90.0 promotes the main menu's flat `Debug Scan` row to a `Debug ▸` drill-in containing a new **Wireframes ▸** sub-menu — five individually toggleable debug overlays (gap cubes, gap line, next-spawn preview, post-spawn collision box, HUD Δx line) plus an `All On / All Off` Split master at the top. The post-spawn collision wireframe — always-on between v0.89.0 and v0.90.0 — now defaults off like the others. v0.107.0 adds an **Options ▸** submenu with three independent display-scale steppers — All Displays / Worldspace / HUD, range `[0.2, 2.0]` snapped to multiples of `0.1`. Worldspace scales the X menu and every editor menu uniformly (renderer scales `PoseStack`; raycast divides hit point by the same factor); HUD scales the version overlay and editor status bar via a new `HudText` helper. Defaults to a more compact UI (Worldspace `0.7`, HUD `0.4`); persists to a new client-scoped config at `<minecraft>/config/dungeontrain-client.toml`. v0.112.0 gates **cross-category clicks in `Enter ▸`** behind an unsaved-changes confirmation screen — comparing live block state to a post-stamp snapshot baseline (kept stable against parts overlay drift and the variant-cell preview ticker), surfacing per-template name/Save/View rows with a Continue button that flips between `Don't save - continue` and `Continue` based on outstanding edits. Carriages, contents, track tile, pillar sections, adjuncts, and tunnels are all detected. Same-category clicks keep the [v0.109.0](#enter-template-list-v01090) templates picker. New packets `EditorUnsavedRequest/List` and `EditorChangesRequest/List` carry the lists; protocol bumped to 16. v0.116.0 adds a **`+ New` footer row** to every floating template-type menu (the v0.115.0 worldspace panels at the start of each variant row), one-click authoring a new variant of the type the player is looking at — clicking opens the keyboard `X` menu rooted directly at the [source picker](Feature-Command-Menu#new-source-picker-v0430) for that menu's category via a new `CommandMenuState.openAt(MenuScreen)` (single-screen stack, so `< Back` closes the menu cleanly instead of falling through to MainMenu / EditorMenu). Carriages / contents / parts route to the existing Blank / Current / Standard picker; tracks collapse to a single name TypeArg via a new `NewSourcePickerScreen.Category.TRACKS`, mirroring `EditorMenuScreen.newEntryFor` for tracks. Pure additive client-side wiring on top of existing slash commands. v0.787.0 keeps the editor menu the **same width on every tab** (the Current tab no longer widens the panel) and adds a **Save icon in the header** that pulses green while the plot has unsaved edits and sits blue once saved — see [Header Save icon](Feature-Command-Menu#header-save-icon--one-panel-width-v07870).

→ [Read more](Feature-Command-Menu)

## [Narrative lectern + book progression](Feature-Narrative-Lectern)

**Since:** [v0.177.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.177.0) ([PR #223](https://github.com/bh679/dungeon-train-mc/pull/223)) · latest: [v0.184.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.184.0) ([PR #230](https://github.com/bh679/dungeon-train-mc/pull/230))

The first **custom block** in the codebase and the first **light-emitting block** — a vanilla-lectern look-alike that loads ~50 KB of long-form narrative from the [original itch.io game](https://brennanhatton.itch.io/dungeontrain) as signed-book + lectern primitives. Stories parse from `data/dungeontrain/narratives/stories/`, loaded through vanilla's datapack `ResourceManager` channel (a translation datapack can override any story to localize it — [PR #735](https://github.com/bh679/dungeon-train-mc/pull/735)). As of v0.184.0, the **first** right-click on a `narrative_lectern` resolves the world's next-unread letter via `BookFactory.buildOrRandomForLectern`, places it on the vanilla `LecternBlockEntity` (reused via `BlockEntityTypeAddBlocksEvent` — no custom BE), and **locks that book to the lectern**. Subsequent clicks see the BE's non-empty book and skip resolution — the locked content opens unchanged, surviving save/load via vanilla BE serialization. Progression is **world-scoped** (one cursor per save, shared by all players); each new world starts fresh. A `narrative` content cell ships in `black` / `cracked` / `pen` / `windowed` carriage templates so the lecterns drop into worlds without authoring. Commands under `/dungeontrain narrative …`: `list`, `book`, `lectern`, `spawnlectern`, `progress`, `reset`, `reload`. v0.180.0 added `.lightLevel(s -> 12)` so the lectern always glows — between glowstone (15) and a soul torch (10) — making it visible from a distance in dark carriages and reading as interactive at a glance.

→ [Read more](Feature-Narrative-Lectern)

## [Random books — chest-loot flavour with world-scoped read tracking](Feature-Random-Books)

**Since:** [v0.182.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.182.0) ([PR #228](https://github.com/bh679/dungeon-train-mc/pull/228)) · world-scoped: [v0.184.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.184.0) ([PR #230](https://github.com/bh679/dungeon-train-mc/pull/230))

A parallel content track to the [narrative lectern](Feature-Narrative-Lectern): standalone flavour books that scatter through carriage loot as vanilla written books. Each `data/dungeontrain/narratives/random_books/<id>.json` declares a book with `title`, `author`, `generation`, `weight`, and a `variants[]` array of body strings. A new editor-only placeholder item `dungeontrain:random_book` is the only thing authors place — at carriage-spawn time, `ContainerContentsRoller.rollItemStack` substitutes it with a stamped vanilla `WRITTEN_BOOK` rolled deterministically per `(worldSeed, carriageIndex, localPos, slot)`. Every rolled book carries a `RandomBookTag` identity component `(basename, variantIndex)`; a `LivingEquipmentChangeEvent` handler marks `(book, variant)` tuples as seen the first time *any* player holds them, and on re-hold of an already-world-seen tuple swaps the stack's `WRITTEN_BOOK_CONTENT` to an unseen pick via `RandomBookFactory.pickUnseenForWorld` (cycle resets silently once everything's been seen world-wide). Pre-mutation happens on equip rather than on right-click because `WrittenBookItem.use` opens the book screen client-side from the local stack before the server's response arrives. New `Dungeon Train — Narrative` creative tab groups the random book + narrative lectern; `dungeontrain:random_book` is also seeded into 16 prefab loot tables (pot=9, mining/villager/horse/loot_irongold=2, others=1). Ships with one bundled book: `musings_of_faulthurst` (16 short musings). Commands under `/dungeontrain narrative randombook …`: `list`, `give`, `progress`, `reset`. v0.184.0 moves the seen-tracking from per-player to world-scoped (matching the narrative lectern); legacy per-player data in `dungeontrain_narratives.dat` is silently dropped on first load. v0.265.1 ([PR #328](https://github.com/bh679/dungeon-train-mc/pull/328)) adds a second, organic source — breaking a vanilla bookshelf has a ~1/100 chance (config `narrative.randomBookFromBookshelfOneIn`) to drop a Random Book in place of a plain book (Silk Touch + chiseled bookshelves excluded; new item entities inherit the drop's velocity so they ride a moving Sable carriage), and rebalances the brick/fish/mining loot pools to make random books rarer.

→ [Read more](Feature-Random-Books)

## [A Note From Faulthurst — the stat book](Feature-Stat-Book)

**Since:** [v0.669.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.669.0) ([PR #1113](https://github.com/bh679/dungeon-train-mc/pull/1113)) · toned follow-ups: v0.886.0 ([PR #1417](https://github.com/bh679/dungeon-train-mc/pull/1417))

A one-page note signed by Faulthurst that names one real number from the reader's current run — opener (always by name), stat line, closing remark. The coin-flip half of a `stats_book` loot slot, and one per subject in a Stat Room. v0.886.0 grows it to 15 openers and 61 tails, each tail carrying a tone: positive lines never follow a grim reading, negative lines only do. Kill counts are read against carriages travelled (`KillBudget`) — within budget is plain, over is grim, and zero kills gets its own kind line once the run is far enough in.

→ [Read more](Feature-Stat-Book)

## [Community books — player-written books as per-player chest loot](Feature-Community-Books)

**Since:** [v0.485.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.485.0) ([PR #807](https://github.com/bh679/dungeon-train-mc/pull/807))

Books written and signed by real players, moderated and shared through the mod's relay, then handed back out as vanilla written books in carriage chests. Distinct from [Random Books](Feature-Random-Books) (bundled JSON flavour books): community books are authored by the playerbase and their selection is **personal to each player**, not world-scoped. The loot slot is an editor-only placeholder `dungeontrain:random_playerbook` baked **pending** at container-load and resolved **per player when it first reaches their inventory** (a per-second inventory sweep, so it resolves out of chests, chiseled bookshelves, hoppers, or shift-click). `SharedBookSelector` runs a priority chain over the relay pool snapshot: **eligibility** (no repeat within a life, unless still-unread and two carriage groups behind — the far-behind escape) → **language bucket** (your language + translations drain before other languages; an absent family falls back to English) → **unread-first** (soft, and persists across lives *and* worlds) → **weight tier** (translated books docked one weight) → seeded random. On pool exhaustion the per-life de-dup relaxes and repeats a community book rather than degrading to a built-in; if the relay is unreachable or empty the pending placeholder is already a real built-in book, so the slot is never empty. Read history is **global and client-side** (`dungeontrain-client.toml`, mirrored to the server via `SharedBookReadSyncPacket` → `SharedBookReadMirror`) — because DT death spawns a fresh-seed world, this is what makes a book read in one run stay read in the next; the relay also personalises the pool per account (`/books/pool?uuid=`). Server master switch `discoverSharedBooksEnabled` (no per-player consent needed to read loot). Since v0.608.0 ([PR #1033](https://github.com/bh679/dungeon-train-mc/pull/1033), relay [PR #430](https://github.com/bh679/dp-relay/pull/430)) book text is **sanitized on both sides of the wire** — the relay cleans what it serves (on intake *and* on serve, so books stored before the guard existed are cleaned as they're handed out), and the mod cleans again at `BookFactory.buildPlainBook` rather than trusting the relay. Control characters, lone surrogates, ZWSP/BOM and Zalgo combining stacks go; `§` is stripped from titles and author names (which reach chat and tooltips) but **kept in page bodies**, where styling your own book is a feature. Bidi marks and ZWNJ/ZWJ are deliberately preserved — stripping them would mangle right-to-left writing and break emoji sequences. Every length cap now truncates without splitting a surrogate pair, closing the one purely-structural crash a player could trigger (an emoji landing on the title or page cap).

→ [Read more](Feature-Community-Books)

## [Book voting — 👍/👎 on community books, vote-tinted burns, vote-weighted loot](Feature-Book-Voting)

**Since:** [v0.489.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.489.0) ([PR #816](https://github.com/bh679/dungeon-train-mc/pull/816))

Every player-written [community book](Feature-Community-Books) ends with a **virtual vote page from the train itself** — a dimmed page (visibly not the author's parchment) reading *"The train asks,"* plus one of 10 questions (stable per book), with thumbs-up/down sprites labelled **(Y)es**/**(N)o**. Zero mixins: the page is appended via the public `BookViewScreen.setBookAccess` on `Init.Post`, so the vanilla forward arrow and page indicator discover it on their own. Clicking a thumb or pressing **Y**/**N** from *any* page commits instantly — the vote is sent (`BookVotePacket`, PROTOCOL 46 → 47), the book closes, and the train answers with one of 30 gray chat lines (10 yes / 10 no / 10 general). The server re-validates the held stack's identity, stamps `dt_book_vote` (±1) into CUSTOM_DATA — so the vote works fully offline — and consent-gates a POST to the relay's `/books/vote` (durable outbox, last-write-wins on `clientTsMs`, same-vote retries deduped server-side). The stamped vote **tints the burn**: green (👍) or red (👎) flame dust mixed 50:50 with the vanilla orange flame; unvoted books stay orange and Death Notes keep their soul burn (soul takes precedence). Relay-side (dp-relay ≥ 0.52.0), votes become a bounded factor `clamp(1 + 0.5·(up−down)/(up+down+K), 0.5, 1.5)` applied as a weighted sample **within** the operator's curation weight tier in `/books/pool` selection — tiers stay absolute, worst within-tier skew 3:1, and a downvoted book gets rare but never impossible. Dev-authored content (random/starting/narrative books, letters, deathnotes) is not votable — enforced client-side *and* in the packet handler. Kill switch `BOOK_VOTES_ENABLED` relay-side; no votes → selection byte-identical to before. Since [v0.494.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.494.0) ([PR #821](https://github.com/bh679/dungeon-train-mc/pull/821)) the entire vote flow — prompts, (Y)/(N) labels, and all 30 train replies — is localized into all 19 non-English languages (hotkeys stay Y/N everywhere).

→ [Read more](Feature-Book-Voting)

## [Shared carriages — community-built carriages that travel between worlds](Feature-Shared-Carriages)

**Status:** in testing — off by default (`sharedCarriagesEnabled`)

Certain carriage slots become community-authored spaces that live on the mod's relay and travel between players' worlds. A shared slot either **leases** an existing player-built carriage from the pool — its blocks placed back verbatim, chests exactly as left — or drops a fresh blank `shared` template that only enters the pool once someone actually builds in it. The build's **furnishings travel with it** — armor stands, item frames, paintings and the animals or villagers standing in it are saved with the blocks, placed back in the receiving world, and ride the moving train there (players, echoes and bosses are never carried). A leased carriage is **locked to one world** until returned or ~1 h of silence, so a build is edited by one player at a time and then carries those changes on to the next world (submit → lease → save → return, a straight NBT round-trip; the relay never parses the blob). Moderation is **serve-now**: an automatic text scan of the carriage's sign/book/named-item text on every upload flags offensive builds out of the pool, backed by an in-game `/reportcarriage` command and a relay admin **Carriages** review page (flag, reports, lease state, scraped text, moderation reason, and a full edit history with Approve / Flag / Reject). The carriage analog of [Community Books](Feature-Community-Books) — books are handed out as loot; shared carriages hand out an editable space that carries your changes back.

→ [Read more](Feature-Shared-Carriages)

## [Whole carriages — rooms and groups you build as one piece](Feature-Whole-Carriages)

**Status:** editor live; spawning off by default (`whole` shell weight `0`, *Whole group every* off)

The editor's new **Whole** section, first in the row, holds templates saved as a single build: a **Room** is one complete carriage, shell and interior together; a **Group** is a whole run of three. Rooms roll into the train the way [shared carriages](Feature-Shared-Carriages) do — the `whole` entry in the carriage weights sets how often a slot draws from the room pool, and the pool's own weights, gates and Stage links pick which — while groups replace an entire carriage group one in every *N*, the same seeded lottery [dimensional carriages](Feature-Dimensional-Carriages) use (portals win). Both are stamped verbatim and then get their Z-menu variant pools and C-menu container prefabs rolled on top. Other creators' carriage or contents builds can be loaded straight into the room pool from *Find a Builder*, and Firefly_on_ytb's `basiccave1` and `jungletemple` ship as the first two whole rooms.

→ [Read more](Feature-Whole-Carriages)

## [Build profiles — your Train Builder creations follow you](Feature-Build-Profiles)

**Status:** in testing — off by default (`builderProfileEnabled`)

Saving in the Train Builder also uploads the build to your own profile on the mod's relay, so what you make travels with you between worlds instead of living on one machine. Every kind the builder authors goes up — carriages, carriage rooms, shell parts, track tiles, tunnels, portal rooms — and a **My Builds** screen off the builder's pause menu lists them as 3D tiles, each labelled *saved* or *on the train*. **Submit to the Train** publishes a carriage of yours into the [shared carriage](Feature-Shared-Carriages) pool so it can be leased into anyone's run; **Take Off the Train** pulls it back. A build stays private to you until you submit it — saving is not publishing — and the relay enforces that line itself: a lease only ever serves a build that is both published and a carriage. Building from the platform saves the whole parked run as one **carriage group**, because which carriage follows which is part of what you made; groups reopen in the builder but cannot yet be placed on a train. Uploading requires both the server switch and the player's own network consent.

→ [Read more](Feature-Build-Profiles)

## Dimensional carriages tell you who built them

**Since:** [v0.845.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.845.0) — [PR #1368](https://github.com/bh679/dungeon-train-mc/pull/1368)

Walk into the room of a dimensional carriage whose template carries a builder credit (the *Built by* set in the editor, or the download credit of a build pulled from another player's profile) and a quiet gray chat line names them — one of eight phrasings, e.g. *"The train speaks of AntonioMacarely here."* — once per visit, in the same voice as the [drifting carriage](Feature-Shared-Carriages) credit line. Enter one you built yourself and it reads *"You built this one."* Uncredited rooms stay silent. Read from local data, so it needs no network consent, and it is translated into all 20 languages.

## [Credits page — Translators, Writers, Builders, Funders and Community](Feature-Credits-Page)

**Since:** [v0.841.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.841.0) — [PR #1363](https://github.com/bh679/dungeon-train-mc/pull/1363)

The title-screen **Credits** page thanks the people whose work rides every train, in three lists under *Made by*: **Translations** (from the build-time credits plus anyone the relay has approved since — those above 1% of a language first), **Writers** (players with 20 or more community books the train loved — a book counts when its up-votes beat its down-votes better than ten to one), and **Builders** (whoever originally built each shipped carriage, dimensional carriage or contents template). Each list opens on its top names with **See more**, then pages of ten with Previous / Next and **See less**; the Writers list ends with how to get on it. Writers and Builders are refreshed from the community relay every time the page opens and cached for offline launches, so a credit set after a release shows before the next one. Two Tallyman leaderboards go with them: **Most Templates Built** and **Most Praised Writers**. Since v0.849.0 your own row on any card carries an **Edit** button: rename yourself (every card follows), be listed as Anonymous, or restore your name. Since v0.872.0 two more cards follow: **Funders** (everyone who has funded the game, by all-time contribution, with the amount beside the name — hideable from the Edit button) and **Community** (the Discord's Value Adders by MEE6 level; link your Discord with `/dtlink <code>` from the card's footer to get the Edit button on your line).

→ [Read more](Feature-Credits-Page)

## [Starting books — welcome lightning strike + read-and-burn](Feature-Starting-Books)

**Since:** [v0.185.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.185.0) ([PR #231](https://github.com/bh679/dungeon-train-mc/pull/231))

A third narrative-pool track, sibling to [Random Books](Feature-Random-Books) and the [Narrative Lectern](Feature-Narrative-Lectern). On first login and every respawn after death, a cosmetic **colored lightning strike** lands 2 blocks in front of the player — vanilla `LightningBolt` with `setVisualOnly(true)` for the flash + thunder, overlaid by a 25-block vertical column + ground burst of tinted `DustParticleOptions` particles (HSV random hue, full saturation/value — distinct vibrant color every strike). A vanilla `WRITTEN_BOOK` `ItemEntity` lands at the strike point with a 1 s pickup delay, carrying one of the 12 bundled welcome messages (12 books, 19 total variants — Brennan Intro, The Game, Blank Pages, A Paper Algorithm, etc., generated from the original itch.io game's `unused/Welcome Messages/` drafts). The strike defers 10 ticks after `PlayerLoggedInEvent` so [Login spawn placement](Feature-Login-Spawn)'s placement-retry loop finishes teleporting the player first. Closing the book screen sends a client `ScreenEvent.Closing` → server `StartingBookClosedPacket` (PROTOCOL 20 → 21); the server drops the book forward via `Player.drop(stack, false, false)` and registers it for the burn lifecycle. A single `EntityJoinLevelEvent` handler catches every starting-book `ItemEntity` (close-flow drop, Q-throw, death-drop), tags it for 60 ticks of `FLAME` + `SMOKE` particles, sets a vanilla fire block on the supporting surface, then extinguishes + discards on burn-out with a `FIRE_EXTINGUISH` poof. The lightning-spawned welcome book itself is exempt from burn via a per-entity `dt_starting_spawn_book` persistent-data flag set before `addFreshEntity`. Pagination uses a stricter rule than the other narrative loaders — every `\n\n` in the source is exactly one page break (no greedy collapse), so authors can place blank pages between sections via doubled-up breaks; locked down by 11 unit tests in `StartingBookPaginationTest`. Per-player first-login receipt persists in `NarrativeProgressData` (`starting_book_received` root-level UUID list) alongside the world-scoped story + random-book maps. Commands under `/dungeontrain narrative startingbook …`: `list`, `give`, `reload`, `reset`.

→ [Read more](Feature-Starting-Books)

## [Auto-generating stone-brick tunnels](Feature-Tunnel-Generation)

**Since:** [v0.23.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.23.0) · latest: [v0.85.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.85.0)

Wherever the train's corridor runs through thick enough rock or dirt, a stone-brick tunnel auto-generates: walls, arched roof, floor extension, and sea-lantern wall lamps every 10 blocks (baked into the section NBT). v0.29.0 turns the tunnel geometry into **editable NBT templates** — `/dungeontrain editor enter tunnel_section|tunnel_portal` lets you redesign the section + portal models in-world the same way you already customise carriages; the v0.23.0 procedural paint remains as the fallback. v0.46.0 brings tunnels into the [unified track-side variant system](Feature-Track-Variants) — both section and portal support multiple named NBTs with weighted random pick per tunnel. v0.85.0 moves placement entirely to **chunk-gen time** (no more runtime drain) and adds an extended qualifier that tolerates soft spots inside an active tunnel run; portals + 20-block approach trench are pulled out for now and will return when worldgen-time portal stamping lands.

→ [Read more](Feature-Tunnel-Generation)

## [Main menu Dungeon Train wordmark](Feature-Main-Menu-Logo)

**Since:** [v0.101.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.101.0) ([PR #139](https://github.com/bh679/dungeon-train-mc/pull/139))

The Minecraft main menu shows the **Dungeon Train** wordmark instead of the vanilla "MINECRAFT" logo, with the "Java Edition" subtitle removed. Rendered at 343×41 px (≈ 1.25× vanilla `LOGO_WIDTH`), centered, 5 px below vanilla's logo origin. A `LogoRenderer.renderLogo` mixin (`@Inject(HEAD, cancellable=true)`) bypasses vanilla's two-stacked-tile blit so the single-row 1440×173 source artwork renders cleanly at its natural aspect ratio. Panorama fade-in alpha is honored via `RenderSystem.setShaderColor`. Side effect: the Mojang vertical-flash intro (which reuses `LogoRenderer`) also shows the new wordmark.

→ [Read more](Feature-Main-Menu-Logo)

## [Main menu buttons — Discord + Train Editor](Feature-Main-Menu-Buttons)

**Since:** [v0.144.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.144.0) ([PR #185](https://github.com/bh679/dungeon-train-mc/pull/185))

Two new buttons on the vanilla title screen — **Discord** opens the project's community invite (`discord.gg/jdKAwb6rbW`) via vanilla `ConfirmLinkScreen`; **Train Editor** opens a four-tile picker asking what you want to build — Train Outside, Inside Carriage, Tracks & Tunnels, Train Dimensions — and only then launches a fresh creative-mode world on the Dungeon Train default preset, automatically running `/dungeontrain editor <category>` for the tile you picked once the player has spawned in (40-tick settle delay + visible chat heads-up). The Mods row is split 50/50 between the two new buttons; the existing Options + Quit Game row absorbs the displaced NeoForge Mods button at 33/33/33.

→ [Read more](Feature-Main-Menu-Buttons)

## [Shaders menu — pick, download and apply a shader pack](Feature-Shaders-Menu)

**Since:** [v0.795.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.795.0) ([PR #1298](https://github.com/bh679/dungeon-train-mc/pull/1298))

A **Shaders** page on the title screen (between `Mods` and `Options`) and in the Esc menu (beside `Mods`), listing the nine Iris shader packs measured to render Dungeon Train's bands and dimensional carriages correctly. Each is shown as a screenshot of the same carriage from the same camera at the same hour — with an unshaded control frame to compare against — and one click downloads it from the author's own Modrinth listing (host-allowlisted, size-capped, SHA-512 verified, staged as a `.part` file) and turns it on. The running pack carries a green edge, a downloaded one a fainter blue; the list sorts by our pick, performance cost, closeness to vanilla, or mood; and once a pack is on, the button opens Iris' own options for it. Nothing is mirrored or bundled — most of these packs are all-rights-reserved.

→ [Read more](Feature-Shaders-Menu)

## [Community Videos page — every Dungeon Train video, from the main menu](Feature-Community-Videos)

**Since:** [v0.842.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.842.0) ([PR #1362](https://github.com/bh679/dungeon-train-mc/pull/1362))

A play-button icon in the title screen's icon column (between Credits and Discord) — green-dotted while a streamer is live (v0.878.0) — opens **Dungeon Train Community Videos** — the relay's curated list of every video the community has made about the game on YouTube, Bilibili, Twitch and Instagram. One toolbar row: platform icon toggles, a Twitch streamers toggle, a ★ dev-picks toggle, an uploader search box with a suggestion panel, and a Default / Views / Recent / Dev picks sort. Rows show a YouTube thumbnail or platform tile, uploader, views and how long ago (v0.878.0), and open in the browser; the Default order alternates the newest video with the top dev pick (v0.878.0); Twitch **streamers** are one purple row each, with a pulsing green dot when the relay has verified them live with the game right now. Players can **submit** a video link (it goes to a review queue) or, while live with "Dungeon Train" in their stream title, their own Twitch channel (verified on Twitch and listed at once) and **flag** a video as not about the game or not safe for kids — enough flags remove it from every list or from the kid-mode list, and one adult's "not safe for kids" pulls it from the kid list at once. Brennan's YouTube, Bilibili, Instagram and Discord sit bottom-right; Creator Tools and this page link to each other. Chinese-language clients get the Bilibili mark on the icon instead of a separate title-screen button. While OBS or Streamlabs is running, the icon slides out a "Streaming? Share link!" tag and the Submit button pulses red (v0.924.0).

→ [Read more](Feature-Community-Videos)

## [Pause menu buttons — Abandon This Run](Feature-Pause-Menu-Buttons)

**Since:** [v0.333.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.333.0) ([PR #492](https://github.com/bh679/dungeon-train-mc/pull/492))

The singleplayer pause menu's vanilla **"Save and Quit to Title"** slot becomes a single **red "Abandon This Run"** button — one click kills the player and opens the [narrative death screen](Feature-Death-Screen-Buttons), ending the run like any in-world death (via a serverbound `AbandonRunPacket` → `player.kill()`). Holding **Shift** swaps the red button in-place for the normal exits: **Exit to Title** (grey) and **Quit Game** (dark grey), both of which save the world and reuse the death screen's Sable-safe teardown (no [#679](https://github.com/ryanhcode/sable/issues/679) "Saving world…" hang). Singleplayer only — multiplayer keeps the vanilla Disconnect button.

→ [Read more](Feature-Pause-Menu-Buttons)

## [Narrative loader — lectern + book per Letter, with world-scoped progression](Feature-Narrative-Loader)

**Since:** [v0.178.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.178.0) ([PR #223](https://github.com/bh679/dungeon-train-mc/pull/223)) · world-scoped + lock-on-first-read: [v0.184.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.184.0) ([PR #230](https://github.com/bh679/dungeon-train-mc/pull/230))

Loads ~50 KB of long-form narrative content from the original itch.io game into Minecraft as signed-book + lectern primitives. Stories (~120 Letters) ship as JSON in `data/dungeontrain/narratives/stories/`, loaded through vanilla's `ResourceManager` datapack channel ([PR #735](https://github.com/bh679/dungeon-train-mc/pull/735) — a translation datapack can override any story/random-book/starting-book/death-lore file, replacing the earlier raw classpath scan which bypassed datapacks entirely). A `narrative_lectern` block always renders with a book on top; its first right-click resolves the world's next-unread Letter via `BookFactory.buildOrRandomForLectern` and **locks that book to the BE** for the lectern's lifetime. Subsequent clicks bypass resolution. Atomic resolve + read-mark on the first click ensures a one-and-done viewer advances the world cursor. **World-scoped progression** persists per-overworld via `SavedData` (`<world>/data/dungeontrain_narratives.dat`) — one cursor for all players, fresh per save. Read detection fires on both lectern right-clicks (`PlayerInteractEvent.RightClickBlock`) and inventory book opens (`PlayerInteractEvent.RightClickItem`), with each book stamped with its `(story, letter)` identity in `DataComponents.CUSTOM_DATA`. Books are paginated to vanilla limits (≤ 256 chars/page, ≤ 100 pages) on the paragraph → sentence → word boundary chain. New `narrative` content cell + `narrative.group.json` ship two themed sub-variants (`dungeonnarrative`, `seatingnarrative`) whitelisted in `black`/`cracked`/`pen`/`windowed` carriage templates. A one-shot Python converter at `scripts/narrative/txt_to_json.py` parses the original Unity-era `.txt` format (`Letter X-` chapters, `Alt`/`Alt 2-` variant blocks, `[bracketed editor notes]` stripped + captured with `(variant, offset, text)` records). First registered block in the codebase — uses `BlockEntityTypeAddBlocksEvent` to reuse vanilla `LecternBlockEntity` instead of registering a custom BE type. Commands: `/dungeontrain narrative {list,book,lectern,spawnlectern,progress,reset,reload}`.

→ [Read more](Feature-Narrative-Loader)

## [Death screen — the narrative recap](Feature-Death-Screen-Buttons)

**Since:** [v0.315.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.315.0) ([PR #427](https://github.com/bh679/dungeon-train-mc/pull/427)) · **current layout** [v0.323.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.323.0)

Replaces the vanilla `DeathScreen` on singleplayer Dungeon Train worlds with **`NarrativeDeathScreen`** — a slow, single-button retrospective the train tells *about you*, one page at a time over a cinematic cross-fade: **the fall** (this-life headline + cause of death) → **the deeds** (combat grid + an animated portrait of the passenger you befriended or killed) → **the cargo** (most-used weapon, worn armour, loot, books) → **all your lives** (cross-world lifetime totals) → **the creator's ledger** (one [feedback-survey](Feature-Feedback-Survey) question per page) → **the platform** (**Board anew** / **Leave the line**). Pages sit over [ride-photo backgrounds](Feature-Death-Screen-Buttons#backgrounds--transitions) captured during the run. Death ends the run — there is no in-world respawn. Stats are tracked server-side per life by [`RunStatsEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) / [`PlayerRunState`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java), rolled into a `DeathStatsPacket` (with the server-chosen `DeathNarrative` lore) and pushed to the client on death. **Board anew** launches a fresh random-seed save inheriting the dying world's settings + DT options; the transition mirrors vanilla "Save and Quit to Title" and pre-drains Sable train sub-levels before disconnect to avoid the Sable issue #679 `chunkMap.hasWork()` shutdown spin. Supersedes the pre-#427 two-panel run-recap layout. Since [PR #824](https://github.com/bh679/dungeon-train-mc/pull/824) reboarding also **discards the old world by default** — the run is one world per ride, so the dying world's chunk save is skipped (`ServerLevel.noSave`) and its folder deleted after teardown, keeping the world list and disk clean. A grey **trash chip** left of the top *reboard* chip toggles this (strike-through = world kept; persisted client-side as `world.deleteOnReboard` in `dungeontrain-client.toml`); since [PR #1364](https://github.com/bh679/dungeon-train-mc/pull/1364) the chip is **hidden unless Shift is held**, and stays visible while the toggle is off so an opted-out player can find their way back. Deletion is double-gated: only auto-generated `<prefix><epoch-millis>` saves (`Dungeon Train `, `Dev World `, `World `) ever delete — renamed/hand-made worlds and `train editor N` worlds are always kept, and the leave/quit paths always save. While discarding, the teardown screen swaps vanilla's "Saving world" for a randomised **"Leaving the world behind…"** farewell (11 lines, all 20 languages; zh_cn/zh_tw draw from a 21-line pool that adds 10 classical Chinese sayings).

Since [PR #1030](https://github.com/bh679/dungeon-train-mc/pull/1030) (v0.606.0) the vanilla **Immediate Respawn** game rule is honoured in spirit: with the rule on, dying skips the death screen entirely and performs the same reboard as **Board anew** — the world is discarded and a fresh run starts on the spot (`InstantRespawnReboard`, hooked via a `ClientPacketListener` mixin). Holding **Shift** while dying keeps the current game mode, matching the reboard chip. Singleplayer/host only — on a remote server the rule keeps its vanilla respawn-in-place behaviour.

→ [Read more](Feature-Death-Screen-Buttons)

## Crash recovery — salvage a crashed run into the Ender Chest

**Since:** [PR #1364](https://github.com/bh679/dungeon-train-mc/pull/1364) (v0.842.0)

A run only ends properly through the death screen; a client **crash** (OOM, driver fault, force-quit) leaves the save on disk with no way back to your gear. Now the next launch detects it and, at the title screen, offers to put you back into that world **for salvage only**: reach an Ender Chest and stash what you can — the Ender Chest ([EnderChestPersistence](Compatibility)) is the one thing that carries to the next run. The card says plainly that a world saved mid-crash will be buggy and should be abandoned for a fresh run once you've stashed. Buttons: **Salvage** / **Not now** (asks again next launch) / **Discard** (forgets the run; the save is left alone).

Detection is a dead-man's-switch file, not crash-log parsing: `<gameDir>/dungeontrain/session/run-state.json` is written on joining a singleplayer Dungeon Train play world (`CrashRunTracker`) and deleted on every clean exit — quit to title / fresh world / Abandon (`LoggingOut`), closing the window (`GameShuttingDownEvent`), and the narrative death screen opening. Surviving a restart means the last session crashed. The offer is skipped when the save is gone, and when the run was **already Free Play** (`SaveFreePlayProbe` reads `allowCommands`, the `run_cheated` attachment and the game mode from both `playerdata/` and the owner copy embedded in `level.dat`). Salvage pre-answers vanilla's "experimental settings" card (`ExperimentalWarningSeal` sets the same `level.dat` flag as *I know what I'm doing!*) so the reopen goes straight in. Inside a salvage session a top-centre banner keeps the reminder up and the pause menu gains **Start a Fresh Run**, which rolls a new world via `launchWorld` rather than the kill-the-player Abandon path. Train Editor / builder worlds and multiplayer are never tracked. Client-only; no packets, mixins or save-format changes.

## [Title screen panorama](Feature-Title-Screen-Panorama)

**Since:** [v0.102.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.102.0) ([PR #140](https://github.com/bh679/dungeon-train-mc/pull/140))

Replaces the vanilla rotating cubemap behind the main menu with six in-world captures from a Dungeon Train world. Pure resource override at `assets/minecraft/textures/gui/title/background/panorama_<0..5>.png` — Forge resource precedence beats vanilla at the same path, so the existing `PanoramaRenderer` keeps spinning and blurring the new images with no mixin or code path. Pairs with the [main menu logo replacement](Feature-Main-Menu-Logo) shipped in v0.101.0.

→ [Read more](Feature-Title-Screen-Panorama)

## [Version + branch overlay](Feature-Version-Overlay)

**Since:** [v0.7.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.7.0) · latest: [v0.73.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.73.0)

Displays `Dungeon Train v<version> (<branch>)` in the top-left corner of both the in-game HUD and the main-menu title screen. **Hidden on release builds** (jars built on `main`) — the overlay only shows on feature branches and dev builds ([PR #99](https://github.com/bh679/dungeon-train-mc/pull/99)). Values are baked at build time from `mod_version` and the current git branch, so spot-checking which build is installed never requires loading a world. v0.34.0 extends the in-game line with a live ` — Carriage: +N` suffix showing the player's closest train carriage index (0 = origin, positive forward, negative back) — pushed by the server on change, cleared when the player drifts > 128 blocks from any train.

→ [Read more](Feature-Version-Overlay)

## [Versions page — installed vs newest on each launcher, with release notes](Feature-Versions-Page)

**Since:** [v0.858.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.858.0) ([PR #1381](https://github.com/bh679/dungeon-train-mc/pull/1381))

Clicking the top-left version label now opens a **Versions** page: the installed build (`You are on v0.800.0 — 54 versions behind (25 releases)`), the newest modpack release on your launcher, the newest on the other launcher when it is ahead — with the words `CurseForge is delaying Dungeon Train releases` when CurseForge's review queue has left it behind Modrinth — and a **Companion mods** check of AIN/AIS/PMOB/ECP/TE against their newest builds. The selected row's release notes sit beneath (cumulative for a newer release; fullscreen with a tab per version), and the page **opens by itself at launch** when you're behind. Modrinth is the yardstick; CurseForge is read from the keyless cfwidget mirror. **v0.861.0** ([PR #1384](https://github.com/bh679/dungeon-train-mc/pull/1384)) adds **tag filtering**: every release-notes entry carries tags (New Feature, Bug Fix, Editor, Train, World, Loot, Books, Mobs, Community, … 17 in all), a row of chips above the notes shows each with its count most-to-least, and picking one or several keeps only those changes — in fullscreen the chips describe just the selected version. Release announcements open with the same tag counts.

→ [Read more](Feature-Versions-Page)

## [Difficulty scaling — mob gear & villager trades](Feature-Difficulty-Scaling)

**Since:** [v0.227.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.227.0) ([PR #279](https://github.com/bh679/dungeon-train-mc/pull/279)) · latest: [v0.290.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.290.0) ([PR #358](https://github.com/bh679/dungeon-train-mc/pull/358))

The train gets harder the further you ride. Every hostile mob spawned in a carriage rolls armor / weapon / enchantments / potion effects scaled to a **difficulty tier** = `abs(travelledCarriageIndex) / carriagesPerTier` (default 20 carriages per tier), derived from the furthest-progressed boarded player this life — reset on death, lowered by walking the train backward. v0.230.0 replaced the original 5-rung `tiers.json` ladder with a smooth **procedural curve** ([`ProceduralTiers`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java)): overlapping leather→chainmail→iron→diamond→netherite material bands, ramping slot/weapon/enchant chances, and potion effects that layer in (Speed @ tier 15, Strength @25, … Slow Fall @90) with `+1` amplifier every 25 tiers. Rolled gear is [AIN](Feature-Item-Naming)-named + AIS-statted, hostile-only, and [PlayerMobs](Feature-Carriage-Contents) scale on the same tier (no effects). **v0.290.0** caps carriage **villager** trade level to the dominant mob weapon stage — none→1, wood→2, stone→3, iron→4, diamond→5 — so merchant strength tracks the mobs you're fighting. **v0.416.0** keeps gear scaling past the netherite / level-50 material cap — a per-tier attack/armor stat bonus so late-game mobs stay dangerous instead of plateauing (`difficultyScaleHostileGearPastCap`, default on). Both default-on; `difficultyEnabled` / `carriagesPerTier` live in `dungeontrain-server.toml`.

→ [Read more](Feature-Difficulty-Scaling)

## [Villager trading — Trade Anything + beyond-Master progression](Feature-Villager-Trading)

**Since:** [v0.504.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.504.0) ([PR #828](https://github.com/bh679/dungeon-train-mc/pull/828))

Every villager gains a **Trade Anything** slot at the top of its trade list — insert any item and it exchanges for goods the villager buys, priced by real material worth (recipe + smithing derivation, durability, enchantments), with an emerald → emerald-block payout ladder, purchase-time emerald-block change-making, and 10%-margin stock buy-back. Powered by the new companion mod **Trade Everything** (bundled via jarJar). On top, villager trades now scale with the villager's **own carriage**: levels cap by local mob gear stage, and from carriage 30 sold gear keeps improving past vanilla Master — re-enchanted at powers past the 30-level table, AIS-statted slightly ahead of the local tier, and priced by enchant value. ⚠️ Balancing under active review.

→ [Read more](Feature-Villager-Trading)

## [Advancements](Feature-Advancements)

**Since:** [v0.236.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.236.0) ([PR #292](https://github.com/bh679/dungeon-train-mc/pull/292)) · latest: v0.310.0 ([PR #413](https://github.com/bh679/dungeon-train-mc/pull/413))

Two custom advancement tabs — **Dungeon Train** (player milestones: riding, exploring, chest streaks, narrative reading) and **Editor** (content-authoring milestones). Both persist across worlds via a per-UUID JSON sidecar at `<minecraft>/config/dungeontrain-achievements/`, so earning a milestone in one save unlocks it on every subsequent save — and since v0.310.0 ([PR #413](https://github.com/bh679/dungeon-train-mc/pull/413)) this extends to **every** advancement, vanilla Minecraft and other mods included (the hidden `recipes/*` tree stays per-world). The carts-per-life tier (Dungeon Train Explorer / Long-Haul Passenger / Nearing Infinity) is driven by [`PlayerRunState`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) counters reset on death; time-on-train milestones (Settling In / Enjoying the Ride / I Live Here Now) accumulate cross-world via `GlobalPlayerStats`. v0.245.0 redefines the carts counter as **absolute** (forward + backward both count) and adds **The Long Way Back** — a side-branch goal off Dungeon Train Explorer that requires ≥100 carriages forward AND ≥100 carriages back in a single life, gated by a new `dungeontrain:carts_both_directions` trigger. v0.268.0 adds four **dimension** advancements chained into one lineage — **Inter-Dimensional Passenger** / **Void Passenger** (board the train in the Nether / End) and **Nether Return Again** / **End of the Line** (read every Nether / End starting book) — and promotes **Inter-Reality Passenger** to the grand slam over every book including those dimensions. Book-set membership is now folder-driven (`StartingBookContext.achievementSetId()`), so new sets need no engine code. v0.271.0 adds **Come Along With Me** — the first multiplayer advancement, granted on login when you join a multiplayer world or someone joins yours (every online player is awarded, via the new `dungeontrain:multiplayer_join` trigger). v0.301.0 adds a first-run **keybind hint** — earn a Dungeon Train advancement before you have ever opened the advancements screen and a grey chat line reminds you of your (rebindable) advancements key; it picks from twelve train-flavoured lines and stops for good once you open the tab. v0.502.0 adds **Cover me in ...leather?** ([PR #830](https://github.com/bh679/dungeon-train-mc/pull/830)) — a challenge under Dungeon Train Explorer for wearing a full leather set whose AIS-rolled armor total beats a full vanilla diamond set (>20); realistically earnable around the first Nether band, where loot rolls scale past it.

→ [Read more](Feature-Advancements)

## AIS data integrity — session Free Play on changed settings

**Since:** v0.501.0 ([PR #829](https://github.com/bh679/dungeon-train-mc/pull/829))

Dungeon Train's balance is tuned against [Adventure Item Stats](Compatibility#adventure-item-stats-ais)' standard settings. At every server start, [`AisDataIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/AisDataIntegrity.java) compares `config/adventureitemstats.properties` against the **installed AIS build's own defaults** (read live from AIS's `AisConfig.defaults()` — always consistent with whatever AIS version the release ships, with a guarded built-in fallback). When the settings deviate, the whole session runs in **Free Play** through the existing `RunIntegrity.isCheated` seam: advancements/stats don't persist to the cross-world profile, the Ender Chest swaps to the Free Play slot, and the Free Play effect shows. **Session-only** — restoring the standard settings restores normal play on the next boot; nothing is written to the world or players. (Cheating *during* a tainted session still records the permanent `RUN_CHEATED` flag, quietly.) The join notice explains the cause, lists the exact deviating keys, and ends with a clickable line running **`/fixaisconfig`** — open to everyone (it can only write the known-good defaults, and it's allowlisted so clicking never taints), it backs up the old file to a timestamped `.bak-*` sibling before restoring and reports the backup name in chat.

## Free Play Ender Chest — Expand to 114 slots

**Since:** v0.883.0 ([PR #1412](https://github.com/bh679/dungeon-train-mc/pull/1412))

In Free Play the Ender Chest — already locked onto [Ender Chest Persistence](Compatibility#ender-chest-persistence-ecp)'s separate Free Play slot so cheated items never reach a legit stash — gains an **Expand** button. Pressing it grows the chest from 27 to **114 slots**, `(5 + 9 + 5) × (3 + 3)`: the vanilla 9×3 stays where it is at the bottom-centre, three rows are added above it inside the (now double-chest-sized) window, and a **five-column wing** spanning all six rows hangs on each side, drawn the way Edible Backpacks draws its panels. Existing items don't move: slot indices 0–26 are the vanilla 27 in both sizes. A **Shrink** button replaces Expand once expanded and is enabled only while every extra slot is empty (the server re-checks), so nothing can ever be orphaned. The expansion follows the player to every Free Play world; legit runs keep the vanilla chest and never see a button.

How: the Free Play chest opens through DT's own menu type `dungeontrain:ender_chest` (`FreePlayEnderChestMenu` / `FreePlayEnderChestScreen`, slot geometry in the pure, unit-tested `EnderChestLayout`). Capacity is changed by swapping the player's live `PlayerEnderChestContainer` for one built at the wanted size — the class hard-codes `super(27)`, so `PlayerEnderChestContainerSizeMixin` swaps that constant for a thread-local that `EnderChestExpansion` raises only around its own construction, and `PlayerEnderChestAccessor` installs the result. A per-player flag lives at `<instance>/dungeontrain/enderchest/<uuid>.dat`; see the Compatibility note for how it is restored at login relative to ECP.

## [Feedback survey — death-screen NPS + difficulty poll](Feature-Feedback-Survey)

**Since:** v0.309.0 ([PR #411](https://github.com/bh679/dungeon-train-mc/pull/411)) — via [Discord Presence](Compatibility#discord-presence) 0.19.0

A **Give Feedback** button on the [death screen](Feature-Death-Screen-Buttons) opens a short survey that walks the player through one question at a time — a 0–10 rating + optional comment each — posting every answer to the community Discord. DT ships one question ("How would you rate the difficulty progression?") after Discord Presence's built-in NPS question; an answered question is never re-asked, and the button hides once everything's answered. The survey system lives in Discord Presence and loads questions from `data/<ns>/dp_surveys/*.json` data files, so any mod or datapack can add more with no code.

→ [Read more](Feature-Feedback-Survey)

## [Mod recommendations — tell the creator what you play with](Feature-Death-Screen-Buttons#6--the-recommendations)

**Since:** v0.544.0 ([PR #889](https://github.com/bh679/dungeon-train-mc/pull/889))

If you run mods beyond Dungeon Train and its modpack, the [death screen](Feature-Death-Screen-Buttons) gains a page asking which of them you'd recommend **to the creator** — a scrollable grid of exactly those mods, ordered by how many other Dungeon Train players run each (from the relay's `/mods/popular` aggregate; the counts themselves are never shown). Pick a tile, say why in a line, send; the tile sinks to the bottom and you can go again as often as you like. A pinned tile takes the name of a mod you *don't* have but wish the train supported, and each request leaves its own card. A comment is required — a bare tile click isn't a recommendation — and the page never appears at all on a clean modpack install. Comments reach the private Discord survey channel only; the relay stores the modId and nothing you typed.

→ [Read more](Feature-Death-Screen-Buttons#6--the-recommendations)

## [World disintegration — repeating Void & End bands](Feature-World-Disintegration)

**Since:** v0.347.0 ([PR #533](https://github.com/bh679/dungeon-train-mc/pull/533))

As the train travels, the world periodically breaks apart into a repeating cycle — **Overworld → Void → End islands → Void → (repeat forever)** — anchored to a fixed block distance from spawn. The void stretches show the floating track suspended in empty space with the sky and fog turned to the End; the island stretches are **real End world-gen** (islands generated from the actual End noise router and trilinearly interpolated like the End's own `NoiseChunk`, with vanilla chorus plants clustered in `end_highlands` patches). Only endermen spawn in the broken bands, and the [train](Feature-Train) rides level through the whole thing on its preserved bed + rails. Phase lengths are config-driven (default 500 blocks each).

→ [Read more](Feature-World-Disintegration)

## [Nether structures — fortresses and bastions in the Nether band](Feature-Nether-Structures)

**Since:** v0.577.0 ([PR #997](https://github.com/bh679/dungeon-train-mc/pull/997))

The Nether crossing has looked like the Nether since v0.354.0, but generated no structures — you rode through empty country. It now grows all four vanilla Nether structures: **fortresses** (with their blaze spawners, wither skeleton halls and loot), **bastion remnants** (piglin brutes, treasure rooms, Pigstep, the netherite upgrade template), **nether fossils** in soul sand valleys, and **ruined portals**. These are the real vanilla structures re-sited in place, not copies, so `/locate structure minecraft:fortress` finds them and their loot and spawns are vanilla's. Fortresses stand on their own bridge supports over the lava; where one lands across the line, the train tunnels straight through it. Deliberately rarer than the real Nether — a straight corridor samples structures far more densely than wandering does. Toggle with `netherStructures`.

→ [Read more](Feature-Nether-Structures)

## Chuncks — a mostly-void band of scattered floating chunks

**Since:** [v0.485.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.485.0) ([PR #810](https://github.com/bh679/dungeon-train-mc/pull/810))

A late-cycle world-gen band (after the upside-down band, alongside the [void & End bands](Feature-World-Disintegration)) that the train crosses: mostly open void, sprinkled with the occasional real overworld chunk — some full-height islands, others just a floating slab of surface with a flat cut-off bottom. The void thickens gradually on approach (with an overworld buffer before the band) and the train keeps rolling across on its floating track. Fully configurable: band length, void density, slice ratio, entry fade, and lead-in gap.

## Spheres — floating spheres of lifted natural terrain over void

**Since:** v0.930.0 ([PR #1484](https://github.com/bh679/dungeon-train-mc/pull/1484))

The last band of the world-gen cycle, after [Chuncks](#chuncks--a-mostly-void-band-of-scattered-floating-chunks) behind a plain-overworld lead gap. On the way in the ground crumbles away from below until only the track is left; then the train rolls out into open sky scattered with **spheres of the natural world** — each one cut from the vanilla terrain at its own X/Z and *lifted* to its own height, so a grassy cap, a beach, a pond or a stretch of ocean floats with the rock beneath it, some far above the track, some passing right under it. The bed cuts a clean slot through any sphere that crosses the line; tunnel shells, pillars and lane terrain dissolve with the ground they belonged to. Sky is the normal overworld sky; every carved chunk is lit as open sky (the raw section writes the carve uses never reach the light engine, so the sky light is stamped to full daylight instead of recomputed). Ambient mobs don't spawn in the band — there is nothing for them to stay on. Water and lava inside a sphere stay put; nothing pours off its underside into the void. Fully configurable under `[worldgen]` `spheres*`: band length, entry fade, lead-in gap, placement cell size, density, radius range, how high the spheres float, and how much of each sphere sits below its natural surface (`spheresSurfaceBias`, default 0.65 — a surface cap with rock beneath). Disabling the band restores the previous cycle exactly.

Under the hood: a pure, seed-stable 3-D cell field ([`SphereField`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SphereField.java)) that any chunk can rebuild from its own coordinates, with the natural surface sampled from the chunk generator's noise (`getBaseHeight`) rather than from neighbour chunks; a carve-and-lift pass on new-chunk load ([`WorldSpheresEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldSpheresEvents.java)) that gather-writes each column from a snapshot the way the upside-down mirror does; chunks no sphere touches skip terrain fill, surface rules and decoration entirely. Cost is about half a millisecond per carved chunk (`[gen.timing] spheres=`).

## [Chunk dimensions — a portal room made of real world generation](Feature-Chunk-Dimensions)

**Since:** [v0.797.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.797.0) ([PR #1301](https://github.com/bh679/dungeon-train-mc/pull/1301))

A dimensional carriage whose pocket room is one chunk of genuine world generation — 16 × 16 across and two chunk sections tall — with real terrain, caves, decoration, a guaranteed structure and the mobs that live there, sealed in a box of sky-rendering skybox blocks and entered through doorways that stand on its ground. Three variants: Overworld, Nether (from Diff-Level 4) and End (from Diff-Level 5), weighted 50 : 8 : 2. One room in ten borrows another dimension's structure — an End city in a meadow, a bastion in a birch forest. Nothing is ever loaded or generated in the live world to build one: the chunk is sampled into a throwaway `ProtoChunk` and decorated in a `WorldGenRegion` built over it, which is what keeps heightmap-relative features landing in the room instead of on the train's surface, and what stops a tree at the sample's edge spilling into the sealed basement.

→ [Read more](Feature-Chunk-Dimensions)

## Dimensional carriages tile exactly as their author built them

**Since:** v0.799.0 ([PR #1305](https://github.com/bh679/dungeon-train-mc/pull/1305))

An Endless Repetition room's **Room Walls** setting now defaults to **Kept**: every copy is the room as drawn — no seam carved between neighbours, no outer face bricked up with mirrored blocks, and the corridor mouth's plane is the copy's own end wall rather than a plane of the room's floor block the game invented for open-sided rooms. **Merged** (the previous behaviour) is still available per room in the editor and is stored as an explicit `sealed` segment; rooms already standing in a world take the new look on their next re-stamp. The same PR makes the editor's *Test the Carriage* stamp a room at its template's true size (it read a plot-layout cache and could clip an edge off a freshly resized room), restores the Book room's floor and walls, and adds player-built rooms — Outside the Box, Foundation and Chess by Firefly_on_ytb, Suspicious Furniture Store and Nostalgia by Lil Detective Crunch, Peatear Griffin by Dot — plus Bigger, Smallpat, a second Single Pillar and an Ender room. See [Editor → Portal rooms → Room Walls](Editor-Templates#room-walls-kept--merged).

## Dimensional carriages draw the whole room, and nothing vanishes while you're through the door

**Since:** v0.875.0 ([PR #1402](https://github.com/bh679/dungeon-train-mc/pull/1402))

A dimensional carriage is two copies of one corridor — the carriage on the train and a twin at the world floor — and what you see of the *other* copy's occupants are **puppets**: per-tick stand-ins drawn on the client, not entities. A player clearing a horde reported the zombies going invisible while still hitting them and the frame rate collapsing over a few minutes; the room held 64 mobs but only 16 puppets could be drawn, the 16 were open to loot and XP orbs, and which 16 won was re-rolled by the level's scan order every tick. Now the budget is spent by tier (players, then living things, then scenery) and nearest-first with a stable tiebreak, and the snapshot is **delta-encoded** — a puppet is described once and thereafter costs a pose or a single key — so the cap is **96**, enough for an authored room. Puppets move in the client tick at vanilla's own `lerpTo(…, 3)` pacing (no stutter), sit on the carriage's pose rather than its lagging bounding box (no shimmer on a moving train), stand at their own height on stairs and trapdoors, and flinch and fall over in step with the mob they stand for. Two behaviours came with it: **XP orbs** dropped in the other copy drift toward your mirrored position, cross the midpoint and are collected as normal; and **mobs on the carriage side no longer despawn** the moment you step into the twin — vanilla's 128-block rule saw you 140 blocks below them. Log floods fixed on the way: the "puppets capped" line fires only when the count changes, and the whole-train roster (`[trains]`) is behind `/dungeontrain debug trains-trace`. `/dungeontrain debug puppet-trace` logs per-tick puppet coordinates for chasing shimmer.

## Dimensional carriages always lead somewhere

**Since:** [v0.781.0](https://github.com/bh679/dungeon-train-mc/pull/1273) ([PR #1273](https://github.com/bh679/dungeon-train-mc/pull/1273)) · relay side [dp-relay #537](https://github.com/bh679/dp-relay/pull/537)

A dimensional carriage is a three-carriage group — entry corridor, sealed cart, exit corridor — whose crossing is a teleport at the corridor midpoint into an identical twin corridor beside a pocket room under the world. When that teleport is refused (the twin's chunks fell behind the train, nothing to land on, no room that fits), the player used to walk up to the black plate between the pair's two doors and have to mine it. Two changes: **either corridor now places and relocates the pair's room**, both anchored on the entry corridor's origin, so walking the train backwards into an exit corridor connects it like a forward approach; and a corridor whose swap keeps being refused for about two seconds **opens that plate itself** ([`PortalWalkThrough`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalWalkThrough.java)), with an action-bar line saying so — the group becomes a walk-through until the next re-stamp closes it and the portal gets another try. Nothing is recorded; a *severed* pair (shell mined open past the midpoint) is still the only permanent state. Each life's crossings that worked and ones that didn't are tallied at zero per-tick cost and reported once at death (`/telemetry/portal-stats`, see [Development → Data Explorer](Development#data-explorer)), which is how "do dimensional carriages break too often" becomes a number per version. `/dungeontrain portal diagnose` reports the walk-through state per corridor.

## [Talk with the dev from the main menu](Feature-Menu-Chat)

**Since:** [PR #618](https://github.com/bh679/dungeon-train-mc/pull/618) (first release after v0.381.0)

Direct two-way chat with the developer on the title screen. Once the dev has replied in a player's thread, an envelope button appears above the accessibility button; unread messages pop up a preview callout and pulse the envelope. It opens a dedicated chat window — the dev's replies stream in live, the player writes back from a send box, and offline sends queue durably until reconnect. The window shows conversation only (dev replies, the player's `@dev`-tagged or menu-sent lines, compact survey answers) — automated game reports are filtered out. In Discord the dev sees ✅ when a message reached the player's game and 👀 once it was actually read.

→ [Read more](Feature-Menu-Chat)

## [Localization credits](Feature-Localization-Credits)

**Since:** v0.446.0 ([PR #736](https://github.com/bh679/dungeon-train-mc/pull/736))

A localization resource pack can ship a small `assets/dungeontrain/localization_credits/<slug>.json` alongside its `lang/<locale>.json` override, crediting a translator's name and an optional link. When a player's currently selected language has a credit, the title screen shows "Localized by \<name\>" immediately left of the vanilla language button — silent otherwise, and wrapping to a second line if the text wouldn't fit before the screen edge. The credit's `human_reviewed` flag also drives the language-selection list badge: reviewed languages show the DT logo solid, machine-translated ones show it faded with a small blue "AI" label (v0.490.0). Since v0.499.0 a blue **AI-fraction ring** around that logo shows *how much* of each translation is AI-generated without human review — full circle = pure machine translation, emptying as human review lands — fed by generated per-locale counts stamped from the provenance sidecars and lockstep-checked in CI.

→ [Read more](Feature-Localization-Credits)

## [Client Options Screen](Feature-Client-Options-Screen)

**Since:** v0.684.0 ([PR #1137](https://github.com/bh679/dungeon-train-mc/pull/1137))

The "Dungeon Train…" screen off vanilla's Options menu is rebuilt on Minecraft's own `OptionsSubScreen`, replacing a single hand-laid-out column that ran off the bottom of the window (and the Done button with it) at small window sizes or high GUI Scale. Settings are now split across three tabs — **General**, **Train**, **Editor** — each with its own scrolling list and Done pinned in the footer. Rows pair two-to-a-row where their caption fits, full width where it doesn't. The Editor tab absorbs the former "Editor Settings…" sub-screen's display-scale steppers (now sliders) plus the four per-menu worldspace/screenspace choices. The Internet Connection row is temporarily removed — it could be turned off but not back on.

→ [Read more](Feature-Client-Options-Screen)

## Versioning

`mod_version` lives in `gradle.properties`. Follows [SemVer](https://semver.org):

| Change | Example |
|---|---|
| Dev commits on a branch | PATCH (`0.3.1`, `0.3.2`, …) |
| Feature merged via Gate 3 | MINOR, reset PATCH (`0.3.x` → `0.4.0`) |
| Breaking save format | MAJOR (`0.x.x` → `1.0.0`) |

Every MINOR/MAJOR bump gets a `v<version>` tag on the merge commit.
