[Home](Home) > [Features](Features) > Drifting Engine Block

# Drifting Engine Block

How a drifting carriage is fuelled: one coal each time it drifts into a new world, retired from the pool when it leaves a world with none left.

## Overview

Every [drifting carriage](Feature-Shared-Carriages) carries a **Drifting Engine Block**. Each engine holds up to 12 coal, and a carriage can carry any number of them: its fuel is all its engines together. One coal burns each time the carriage joins a world from the relay pool, from the first engine that still has coal, which runs dry and goes dark before the next is touched. A carriage that leaves a world with no fuel in any engine is retired: the relay keeps its history but never leases it again. *(12 coal and several engines since v0.1777.0; engines fed above 12 before that keep their coal until it burns away.)*

**Since:** next release ([PR #2604](https://github.com/bh679/dungeon-train-mc/pull/2604)). Needs relay [dp-relay#1124](https://github.com/bh679/dp-relay/pull/1124); against an older relay nothing retires.

## Fuel

### Banked fuel and the input
- **Banked**: what the engine arrived with (its starting two, plus whatever earlier worlds put in, less one per world). Shown on the gauge; nobody can take it out.
- **Input**: one slot for coal or charcoal put in during this world. It counts as fuel at once, can be taken back out until the carriage leaves, and spills if the block breaks. Hoppers can feed it but never drain it.
- When the carriage joins its next world it burns one, everything becomes banked, and the input starts empty.
- **The fire**: an engine burns at full fire (light 13) while it has 2 or more coal, as dim embers (light 7) on its last coal, and goes cold at 0. Each engine shows its own fire, so with several you can see which one is about to go out.
- The input fills only up to 12 with the banked coal. The screen's gauge shows this engine out of 12, and *Fuel for N more worlds* is this engine's own coal. When other engines in the carriage hold coal too, a second line adds how far all of them carry it (*8 across all engines*); an empty engine in a carriage that still drifts reads *This engine is spent*.

### The screen
Under the title, *Carriage: <ID>* names the drifting carriage the engine is in ([PR #2647](https://github.com/bh679/dungeon-train-mc/pull/2647)). The ID is the carriage's id from the world it was first built in, and it stays the same in every world the carriage drifts into: the relay keeps it with the build and hands it back with every lease. A carriage stored before IDs existed takes the ID of the first world that leases it after the update, and keeps it from then on.

The next line names the world the engine came from ([PR #2850](https://github.com/bh679/dungeon-train-mc/pull/2850)): *From Steve's world* for an engine another player placed, *From your world* for one you placed, wherever it has drifted to. The placer's name is recorded when the engine is set down, only with that player's network consent, and travels with the engine to every world. Engines that came with a fresh carriage, were placed before this, or were placed without consent leave the line blank. A name that arrives from another world is shown only if it is a valid Minecraft player name.

Below that, the input slot (a faded coal outline when empty, drawn from the game's own coal texture) sits beside a gauge: banked fuel in ember, this world's input in a lighter ember after it. Under them: *Fuel for N more worlds*, or *No fuel, end of the line*.

Your Edible Backpacks slots show beside the screen, as at a furnace ([PR #3768](https://github.com/bh679/dungeon-train-mc/pull/3768), v0.2841.0). Shift-click works both ways: coal in the inventory or backpack goes into the engine, and whatever doesn't fit stays where it was. Coal taken out goes to the inventory, then to the backpack when the inventory is full. The engine is Dungeon Train's own menu, so `EngineMenu` adds the slots itself with `BackpackSlotAppender`; any new container menu of ours has to do the same.

An engine that isn't in a drifting carriage (placed on the ground, say) reads *Carriage: not found*, and *It recognises no carriage here* takes the place of the fuel lines: fuel only matters to a carriage.

### Fresh carriages and older ones
- A fresh drifting carriage spawns with an engine holding **2** (3 before v0.1778.0).
- A carriage built before engines (the relay has no fuel count for it) is retrofitted once: **2**, or 2 plus one per block and item its riders added since its first upload (shulker contents counted) when that is more than 5 blocks or any items, capped at 12.

## Placement

A new engine is built into the carriage, the same place every time for the same blocks:
1. It takes the place of a **masonry or metal** block facing the room: stone and its kin (bricks, cobblestone, sandstone, tuff, deepslate and more), solid copper, quartz or obsidian. Side walls first, at floor level, nearest the middle of the carriage, firebox facing in; then a floor block or pillar.
2. Only if there is none: **wood or earth** (planks, logs, stems, dirt, mud, moss, clay, terracotta), walls first again.
3. Otherwise it stands on a free floor cell against a side wall.

Never the door ends, the roof, glass, a block that stores contents, or a stair, slab, wall or fence piece. A carriage can hold any number of engines; mining one leaves the others' fuel.

## The block

- **Creative and editor only**: no recipe.
- **Mining**: anyone can mine it. It takes as long as obsidian (fast with a diamond pickaxe) and always drops itself, whatever the tool.
- **Light**: level 13 while it has fuel, like a lit furnace; dark at zero.
- **Making a carriage drift**: setting one down in an ordinary carriage, or saving a template with one in it, makes that carriage drift with two coal. An engine set down in a carriage that already drifts starts cold, with no coal.

## Related
- [Shared Carriages](Feature-Shared-Carriages)
- [Compatibility](Compatibility)
