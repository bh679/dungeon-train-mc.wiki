# Advancements

**Since:** [v0.236.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.236.0) ([PR #292](https://github.com/bh679/dungeon-train-mc/pull/292)) — **93 advancements** as of v0.501.1.

Dungeon Train ships **two custom advancement tabs**, shown on the vanilla advancement screen
(press **`L`** in any Dungeon Train world):

- **Dungeon Train** (78) — player-facing milestones: riding, exploring, chest-hunting,
  reading the train's books, and befriending (or murdering) your fellow passengers.
- **Editor** (15) — content-authoring milestones that walk you through the build pipeline.

Both tabs **persist across worlds** by player UUID — earning an advancement in one world unlocks
it on every later world. **Since [v0.310.0](https://github.com/bh679/dungeon-train-mc/pull/413)
this extends to _every_ advancement** — vanilla Minecraft and other mods included, not just the
two Dungeon Train tabs (see [Cross-world persistence](#cross-world-persistence) below). Icons
below are framed by tier: ⬛ **Task** (plain), 🟡 **Goal** (rounded), 🟣 **Challenge** (spiked).
The **Hint** column mirrors the in-game tooltip shown for an advancement you haven't earned yet
(`???` where no hint is written).

## Dungeon Train tab

![Dungeon Train advancement tree](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/tree-dungeon-train.png)

| Icon | Advancement | Description | Hint | Type | Unlocks from |
|:---:|---|---|---|:---:|---|
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/minecart__task.png" width="36" height="36" alt="Dungeon Train"> | **Dungeon Train** | All aboard. | — | Task | — *(root)* |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/minecart__task.png" width="36" height="36" alt="Dungeon Train Explorer"> | **Dungeon Train Explorer** | Traverse 100 carriages in a single life. | How far through the train can you make it? | Task | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/leather_chestplate__challenge.png" width="36" height="36" alt="Cover me in ...leather?"> | **Cover me in ...leather?** | Wear a full set of leather armor with better combined stats than full diamond. | Some of this loot rolls better than it looks. | Challenge | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/clock__task.png" width="36" height="36" alt="Enjoying the Ride"> | **Enjoying the Ride** | Spend two hours on board the train. Time accumulates across every world. | Lets log some hours. Dying is fine. | Task | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/golden_apple__goal.png" width="36" height="36" alt="One Long Ride"> | **One Long Ride** | Spend an unbroken hour aboard the train in a single life. The platform is a rumour now. | Dying resets it. How long can you stay? | Goal | Enjoying the Ride |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/totem_of_undying__challenge.png" width="36" height="36" alt="Reality Escaped"> | **Reality Escaped** | Spend two unbroken hours aboard the train in a single life — no death, no dismount. Just you and the rails. | Double it. | Challenge | One Long Ride |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/red_bed__goal.png" width="36" height="36" alt="Settling In"> | **Settling In** | Spend ten hours aboard the train — long enough to settle in. Time accumulates across every world. | You'll likely need more then one life to hit this timeframe. | Goal | Enjoying the Ride |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/painting__challenge.png" width="36" height="36" alt="I Live Here Now"> | **I Live Here Now** | A full day on the rails — twenty-four hours aboard. The platform has long since gone. The horizon is just track. The train is home. | Investing crazy hours into the game | Challenge | Settling In |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/iron_bars__challenge.png" width="36" height="36" alt="Help, I Can't Get Off"> | **Help, I Can't Get Off** | Three days on the rails. You've tried the doors. They don't open. They never did. | Please tell me you took breaks. | Challenge | I Live Here Now |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/rail__task.png" width="36" height="36" alt="Escaping Spawn"> | **Escaping Spawn** | Ride 10,000 metres aboard the train in a single life. | Just stay aboard and dont die. | Task | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/map__task.png" width="36" height="36" alt="Covering ground"> | **Covering ground** | Ride 100,000 metres aboard the train across all your runs. | Keep riding. | Task | Escaping Spawn |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/powered_rail__goal.png" width="36" height="36" alt="Cross-Country"> | **Cross-Country** | Ride 100,000 metres aboard the train in a single life. | Thats a long ride without dying. | Goal | Covering ground |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/minecart__challenge.png" width="36" height="36" alt="The Long Run"> | **The Long Run** | Ride 250,000 metres aboard the train in a single life — without dying once. | Wow. In one life? | Challenge | Cross-Country |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/filled_map__challenge.png" width="36" height="36" alt="I got so far"> | **I got so far** | One million metres. You tried so hard and got so far — but in the end, does it even matter? | Deaths don't matter, distance does. | Challenge | Covering ground |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/netherrack__goal.png" width="36" height="36" alt="Inter-Dimensional Passenger"> | **Inter-Dimensional Passenger** | Ride the train into the Nether, where the overworld gives way to netherrack and fire. | Can the train take you there? | Goal | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/obsidian__goal.png" width="36" height="36" alt="Voided Warranty"> | **Voided Warranty** | Ride the train into the void, where the world has crumbled away to nothing beneath the rails. | Stay aboard past the point where the ground gives out. | Goal | Inter-Dimensional Passenger |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/end_stone__goal.png" width="36" height="36" alt="End of the Line"> | **End of the Line** | Reach the floating End islands adrift in the disintegration band. | Ride on through the dark — pale islands drift out there. | Goal | Voided Warranty |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/crying_obsidian__goal.png" width="36" height="36" alt="The Upside Down"> | **The Upside Down** | Ride the train into the upside-down, where the sky mirrors the ground and the world hangs the wrong way round. | Some stretches of track don't just look wrong. They are wrong. | Goal | End of the Line |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/heavy_core__goal.png" width="36" height="36" alt="Reassembly Required"> | **Reassembly Required** | Ride out through the scattered islands as the upside-down disperses and the real overworld reassembles beneath you. | The world's stitching itself back together. | Goal | The Upside Down |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/grass_block__goal.png" width="36" height="36" alt="Re-Over-World"> | **Re-Over-World** | Cross all the way through the void and the End, and ride back onto solid overworld ground. | All the way through the dark, and out the far side. | Goal | Reassembly Required |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/ender_eye__goal.png" width="36" height="36" alt="Nether Return Again"> | **Nether Return Again** | Loop all the way around — the Nether, the void, the End islands, back to solid ground — then ride the train into the Nether a second time. | ??? | Goal | Re-Over-World |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/chest_minecart__goal.png" width="36" height="36" alt="Long-Haul Passenger"> | **Long-Haul Passenger** | Traverse 1,000 carriages in a single life. | Make it really far. | Goal | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/furnace_minecart__challenge.png" width="36" height="36" alt="Nearing Infinity"> | **Nearing Infinity** | Traverse 10,000 carriages in a single life. | Absurdly far. | Challenge | Long-Haul Passenger |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/stone_brick_stairs__task.png" width="36" height="36" alt="Over the Top"> | **Over the Top** | Run across the roof of a carriage group without dropping inside. | Skip a carriage | Task | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/stone_brick_slab__challenge.png" width="36" height="36" alt="Skip the Grind"> | **Skip the Grind** | Run the length of 3 carriage groups along the train roof — in one go, without dropping inside. | Dont touch the ground, dont leave the train. | Challenge | Over the Top |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/dandelion__task.png" width="36" height="36" alt="Pacifist"> | **Pacifist** | Traverse 100 carriages in a single life without dealing any damage. | Not every journey needs a fight. | Task | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/oxeye_daisy__goal.png" width="36" height="36" alt="Turn the Other Cheek"> | **Turn the Other Cheek** | Traverse 250 carriages in a single life without dealing any damage. | Keep the peace a little longer. | Goal | Pacifist |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/elytra__challenge.png" width="36" height="36" alt="Pure of Heart"> | **Pure of Heart** | Traverse 1,000 carriages in a single life without dealing any damage. | How far can you go without lifting a finger? | Challenge | Turn the Other Cheek |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/writable_book__challenge.png" width="36" height="36" alt="The Far Start"> | **The Far Start** | Carry your starting book beyond 150 carriages. | How far can you take that first book? | Challenge | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/recovery_compass__goal.png" width="36" height="36" alt="The Long Way Back"> | **The Long Way Back** | Traverse 100 carriages forward and 100 carriages back in a single life. | Sunken Cost Fallacy on going back? | Goal | Dungeon Train Explorer |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/nether_star__challenge.png" width="36" height="36" alt="Everything Burrito"> | **Everything Burrito** | Earn every other Dungeon Train advancement. The whole train, all wrapped up. | The final advancement. | Challenge | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/map__task.png" width="36" height="36" alt="Far Afield"> | **Far Afield** | Ride through 10 different biomes in a single life. | the biomes are counting. | Task | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/compass__goal.png" width="36" height="36" alt="Many Lands"> | **Many Lands** | Ride through 17 different biomes in a single life. | the biomes are counting further. | Goal | Far Afield |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/filled_map__challenge.png" width="36" height="36" alt="World Without End"> | **World Without End** | Ride through 25 different biomes in a single life. | thats a lot of biomes | Challenge | Many Lands |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/lodestone__challenge.png" width="36" height="36" alt="Terra Omnia"> | **Terra Omnia** | The whole world, and worlds beyond. Stand in every biome the Overworld, the Nether, and the End have to offer — all in a single life. | There's still ground you haven't stood on. | Challenge | World Without End |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/player_head__goal.png" width="36" height="36" alt="Others?"> | **Others?** | Come within 4 blocks of another on the train. | Am I alone? | Goal | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/player_head__goal.png" width="36" height="36" alt="Come Along With Me"> | **Come Along With Me** | Join a multiplayer world, or have someone join yours. | The game is better with friends | Goal | Others? |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/echo_shard__task.png" width="36" height="36" alt="Hello, Old Soul"> | **Hello, Old Soul** | Come within two blocks of your own echo — a passenger reincarnated from one of your past lives. | You'll know it when you see it. | Task | Others? |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/echo_shard__task.png" width="36" height="36" alt="A Stranger's Ghost"> | **A Stranger's Ghost** | Come within two blocks of someone else's echo — a passenger reincarnated from another player's past life. | Not every echo out here is yours. | Task | Hello, Old Soul |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/emerald__goal.png" width="36" height="36" alt="Befriending the Dead"> | **Befriending the Dead** | Befriend someone else's echo. Trade gifts both ways with a stranger's past life. | Be kind to a stranger you'll never meet. | Goal | A Stranger's Ghost |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/obsidian__goal.png" width="36" height="36" alt="Erased"> | **Erased** | Shove someone else's echo off the train and into the void. | Off the train, into the nothing — they won't climb back. | Goal | A Stranger's Ghost |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/skeleton_skull__goal.png" width="36" height="36" alt="Not Your Ghost to Keep"> | **Not Your Ghost to Keep** | Kill someone else's echo. | Someone, somewhere, will feel that. | Goal | A Stranger's Ghost |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/crossbow__goal.png" width="36" height="36" alt="Assassination Attempt"> | **Assassination Attempt** | Kill a Death Note echo before it kills you. | Someone wanted you gone. | Goal | Not Your Ghost to Keep |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/wither_skeleton_skull__goal.png" width="36" height="36" alt="Lay to Rest"> | **Lay to Rest** | Kill your own echo. Some pasts are better left behind. | To become new, you must kill the old. | Goal | Hello, Old Soul |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/totem_of_undying__goal.png" width="36" height="36" alt="Old Friends, New Life"> | **Old Friends, New Life** | Befriend your own echo. Make peace with who you were. | Be kind to yourself. | Goal | Hello, Old Soul |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/obsidian__goal.png" width="36" height="36" alt="Repressed Memory"> | **Repressed Memory** | Shove your own echo off the train and into the void. | Meet your old self out over the abyss, and let go. | Goal | Hello, Old Soul |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/rail__goal.png" width="36" height="36" alt="Reboarder"> | **Reboarder** | Help a passenger off the moving train. If they come back, they won't talk about it. Most are lying. | Not everyone needs to be onboard. | Goal | Others? |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/iron_sword__goal.png" width="36" height="36" alt="Murderous Intent"> | **Murderous Intent** | Kill a fellow passenger — a PlayerMob, or another player. Nobody saw anything. | Do you have it in you? | Goal | Reboarder |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/poppy__task.png" width="36" height="36" alt="Simon's Desperation"> | **Simon's Desperation** | Give an item to a passenger and get nothing in return. Perhaps you'll get better luck next time. | Give a little. | Task | Others? |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/emerald__goal.png" width="36" height="36" alt="Come On, Grab Your Friends"> | **Come On, Grab Your Friends** | Trade gifts both ways with the same passenger. You give, they give. On this train, that's everything. | Get a little. | Goal | Simon's Desperation |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/shield__goal.png" width="36" height="36" alt="That's What Friends Are For"> | **That's What Friends Are For** | Kill a monster that was attacking a passenger. Dying together sucks a little less than dying alone. | Lend a helping hand | Goal | Come On, Grab Your Friends |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/player_head__challenge.png" width="36" height="36" alt="So Many Potential Friends!"> | **So Many Potential Friends!** | Encounter 1,000 players across all your runs. | You have many lifetimes to meet a lot of people. | Challenge | That's What Friends Are For |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/name_tag__task.png" width="36" height="36" alt="The Denamed"> | **The Denamed** | Give a passenger a name. Most of them have forgotten their own. | Take it from them. | Task | Others? |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/book__task.png" width="36" height="36" alt="The Enchiridion"> | **The Enchiridion** | So you have read a book. There are more… | Can you read? | Task | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/book__task.png" width="36" height="36" alt="Collecting Stories"> | **Collecting Stories** | Read a single story from start to finish for the first time. | Where do the lecterns go? | Task | The Enchiridion |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/knowledge_book__challenge.png" width="36" height="36" alt="A Library In Motion"> | **A Library In Motion** | Read every letter of every narrative story carried by the train. | How many stories are there? | Challenge | Collecting Stories |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/enchanted_book__challenge.png" width="36" height="36" alt="Every Reality, Every Word"> | **Every Reality, Every Word** | Read every variant of every letter of every narrative story. | The stories change, re-reading is key. | Challenge | A Library In Motion |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/campfire__task.png" width="36" height="36" alt="Don't know, Don't wana know"> | **Don't know, Don't wana know** | Burn 10 books without reading them | They burnt regardless of how read they are | Task | The Enchiridion |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/bookshelf__challenge.png" width="36" height="36" alt="Nothing But Books"> | **Nothing But Books** | Fill your entire inventory with story books. Empty books don't count. | A whole inventory of stories. Why need anything else? | Challenge | The Enchiridion |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/writable_book__task.png" width="36" height="36" alt="Taking Notes"> | **Taking Notes** | Open ten random books. Re-reads count. | Its in the books | Task | The Enchiridion |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/written_book__task.png" width="36" height="36" alt="A Stranger's Story"> | **A Stranger's Story** | Open a chest book credited to a real passenger from another train. Someone out there wrote this for you. | Not every book in these chests was written by the game. | Task | Taking Notes |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/writable_book__task.png" width="36" height="36" alt="Ghostwriter"> | **Ghostwriter** | Sign a book and send it into the void — a stranger, somewhere, will read your words. | Try writing something down. | Task | A Stranger's Story |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/writable_book__task.png" width="36" height="36" alt="A Death Note"> | **A Death Note** | Sign a Death Note. When you fall, your echo will hunt the name you wrote. | Some books only work once you're gone. | Task | Ghostwriter |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/soul_lantern__task.png" width="36" height="36" alt="Self-Fulfilling Prophecy"> | **Self-Fulfilling Prophecy** | Write your own name in a Death Note. | Some names come full circle. | Task | A Death Note |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/written_book__goal.png" width="36" height="36" alt="I Must Know"> | **I Must Know** | Read at least one variant of every Faulthurst volume. | Then keep reading. | Goal | Taking Notes |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/enchanted_book__challenge.png" width="36" height="36" alt="Faulthurst's Favourite"> | **Faulthurst's Favourite** | Read every variant of every Faulthurst book. The margins are full now. | ??? | Challenge | I Must Know |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/chest__challenge.png" width="36" height="36" alt="Respect The Rules"> | **Respect The Rules** | Open 100 distinct chests in a single life. Open the same chest twice and the streak resets. | That one about opening chests x 100 | Challenge | Challenges |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/chorus_fruit__task.png" width="36" height="36" alt="The Same But Different"> | **The Same But Different** | Open ten starting books. They're not quite the same. They're not quite different. | Is that what the starting book said last time? | Task | The Enchiridion |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/popped_chorus_fruit__goal.png" width="36" height="36" alt="Welcome Back"> | **Welcome Back** | Read at least one variant of every starting book the train hands out. | How many ways to start this are there? | Goal | The Same But Different |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/soul_lantern__goal.png" width="36" height="36" alt="The Great Beyond"> | **The Great Beyond** | Complete the feedback survey after death. | The afterlife is just a feedback survey. | Goal | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/bell__goal.png" width="36" height="36" alt="Summon The Creator"> | **Summon The Creator** | Tag @dev or @brennanhatton in chat | He is in chat if you call | Goal | The Great Beyond |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/written_book__goal.png" width="36" height="36" alt="The Creator Answers"> | **The Creator Answers** | Receive a message from the Developer | He doesn't always reply... but sometimes he does | Goal | Summon The Creator |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/rail__task.png" width="36" height="36" alt="Track Record"> | **Track Record** | Drop off the train and stand on the rails it rides. The ground moves differently down here. | Its not on the train. | Task | Dungeon Train |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/dirt_path__task.png" width="36" height="36" alt="Off the Rails"> | **Off the Rails** | Leave the train and the tracks behind. The world is bigger than the corridor — and quieter. | Escaping the train? | Task | Track Record |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/cobblestone_stairs__task.png" width="36" height="36" alt="Beneath the Candy Kingdom"> | **Beneath the Candy Kingdom** | Use a tunnel stairwell — down from the surface, or up from the dark. | Take the stairs deep underground. | Task | Off the Rails |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/stone_brick_stairs__task.png" width="36" height="36" alt="Taking the Stairs"> | **Taking the Stairs** | Climb the stairs beside a bridge pillar. Somebody built these. Nobody knows who. | Thats one way to get back board. | Task | Off the Rails |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/minecart__task.png" width="36" height="36" alt="Back on Track"> | **Back on Track** | Get off the train, then climb back aboard. From the rails or from a running leap — the train doesn't ask. | Why'd you leave in the first place? | Task | Taking the Stairs |

## Editor tab

![Editor advancement tree](https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/tree-editor.png)

| Icon | Advancement | Description | Hint | Type | Unlocks from |
|:---:|---|---|---|:---:|---|
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/command_block__task.png" width="36" height="36" alt="Editor"> | **Editor** | Build the train you ride. | — | Task | — *(root)* |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/minecart__task.png" width="36" height="36" alt="Architect"> | **Architect** | Create a new carriage from scratch in the editor. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/command_block__task.png" width="36" height="36" alt="Block Variants"> | **Block Variants** | Apply a block-variant entry to a cell. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/iron_bars__task.png" width="36" height="36" alt="Locked In"> | **Locked In** | Use a block-variant lock id to keep cells in sync. | — | Task | Block Variants |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/chest__task.png" width="36" height="36" alt="Loot Master"> | **Loot Master** | Define a new contents pool. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/trapped_chest__task.png" width="36" height="36" alt="More Variety"> | **More Variety** | Add a new entry to a contents pool. | — | Task | Loot Master |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/iron_block__task.png" width="36" height="36" alt="Modular Thinking"> | **Modular Thinking** | Save a new carriage part template. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/paper__task.png" width="36" height="36" alt="Packaged"> | **Packaged** | Save your authored content as a package. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/writable_book__goal.png" width="36" height="36" alt="Ship It"> | **Ship It** | Export a package zip ready to share. | — | Goal | Packaged |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/stone_brick_wall__task.png" width="36" height="36" alt="Pillar of the Community"> | **Pillar of the Community** | Save a new pillar section variant. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/stone_brick_stairs__task.png" width="36" height="36" alt="Step By Step"> | **Step By Step** | Save a new stair (pillar adjunct) variant. | — | Task | Pillar of the Community |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/hopper__task.png" width="36" height="36" alt="Roll With It"> | **Roll With It** | Edit a container's contents pool. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/shulker_box__task.png" width="36" height="36" alt="Curator"> | **Curator** | Save a contents template to disk. | — | Task | Roll With It |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/rail__task.png" width="36" height="36" alt="Trackmaker"> | **Trackmaker** | Save a new track tile variant. | — | Task | Editor |
| <img src="https://raw.githubusercontent.com/wiki/bh679/dungeon-train-mc/images/advancements/tube_coral_block__task.png" width="36" height="36" alt="Tunnel Vision"> | **Tunnel Vision** | Save a new tunnel variant. | — | Task | Editor |

## The Long Way Back (v0.245.0, [PR #306](https://github.com/bh679/dungeon-train-mc/pull/306))

New side-branch advancement off **Dungeon Train Explorer**. Awarded when the player has traversed ≥100 carriages forward AND ≥100 carriages backward in a single life — proves you actually paced the train rather than just being carried by it. Frame: `goal`, icon: `minecraft:recovery_compass`.

Shipped alongside a semantic change to the underlying counter:

- **Before v0.245.0:** the per-life carriage counter recorded **net forward** movement only — walking backward was silently dropped. A player who walked 5 forward then 5 back was credited 0.
- **From v0.245.0:** the counter records **total absolute** carriages traversed — both directions count. A player who walks 5 forward then 5 back is credited 10. Explorer (100), Long-Haul (1,000), and Nearing Infinity (10,000) all fire on absolute traversal.

Existing achievement holders are unaffected (they already met the threshold). Mid-run players in older saves load cleanly: their stored "forward" value becomes the new "absolute" value with backward subtotal 0 — consistent with how they actually moved.

## Dimension advancements + folder-driven sets (v0.268.0, [PR #331](https://github.com/bh679/dungeon-train-mc/pull/331))

Four new Dungeon Train–tab advancements tied to the Nether and the End, plus an engine change that makes future book-set advancements **zero-code**.

**The chain.** The five link into one lineage (display-only — the parent link organises the tree, it does **not** gate earning):

`Dungeon Train (root) → Inter-Dimensional Passenger → Void Passenger → Nether Return Again → End of the Line → Inter-Reality Passenger`

- **Inter-Dimensional Passenger / Void Passenger** reuse the existing `editor_action` `boarded` trigger with a vanilla `player` → `location.dimension` predicate (`minecraft:the_nether` / `minecraft:the_end`) — no Java. Earnable once the train is boarded in a run that started in that dimension (see [World Type](Feature-World-Type), [Login spawn](Feature-Login-Spawn)).
- **Nether Return Again / End of the Line** complete the per-dimension [starting-book](Feature-Starting-Books) sets (`nether_starting_books` / `end_starting_books`). Completion is *delivery*-tracked — credited once every welcome-book variant for that dimension has been handed to you across that many dimension-start runs (per-installation cycling). These two dimension sets are the delivery-tracked half of Inter-Reality Passenger; its lifecycle half is **read**-tracked (see below).

**Folder = set (zero engine code).** Set membership derives entirely from the starting-book folders. `StartingBookContext.achievementSetId()` is the single place a folder is declared an achievement set (`nether` → `nether_starting_books`, `end` → `end_starting_books`); `AchievementEvents.notifyStoryProgress` loops the folders and fires whatever it declares. Adding books, variants, or a whole new dimension folder auto-extends the relevant sets with **no achievement-code change**.

**Inter-Reality Passenger → grand slam.** `allStartingBooksSeen` was reworked to a per-context check (dimension folders → per-install delivery store; lifecycle folders → world snapshot), so it now requires the Nether/End books too and auto-includes any future folder. Players who already earned it keep it (vanilla never revokes).

**v0.269.0 — lifecycle half made earnable ([PR #332](https://github.com/bh679/dungeon-train-mc/pull/332)).** The world-snapshot store for the lifecycle folders (DEFAULT / `new_world` / `joined_world`) was never written on a normal install — only the (empty) RESPAWN cycling path could write it — so the non-dimension half could never complete. It is now marked **on read**: every delivered starting book carries a `(basename, variant)` identity on its `StartingBookTag`, and reading it (the [close-and-burn flow](Feature-Starting-Books)) records the variant via `NarrativeProgressData.markStartingBookVariantSeen`, matching the *"Read every starting book"* wording. **Single-player caveat:** `joined_world` is only delivered in multiplayer, so the grand slam is completable in multiplayer (or via creative / the `give` command), not in pure single-player.

**Superseded by the v0.400.1 rework below** — the paragraph above describes the original book-set design; "Nether Return Again" and "End of the Line" no longer work this way.

## Advancement rework: Nether Return Again, End of the Line, Inter-Reality Passenger (v0.400.1)

This reshuffles the tail of the dimension chain described above. The chain is now:

`... Hell on Rails → Voided Warranty → End of the Line → Re-Over-World → Nether Return Again` (zone-traversal chain, Dungeon Train tab), with **Inter-Reality Passenger** moved to hang off **Welcome Back** instead.

- **"End of the Line"** is now the title of the advancement for reaching the floating End islands (previously "Tastes like Cheese?", id `reached_end_islands`) — a `gameplay_action` zone-crossing trigger, not a book-set. The old book-set advancement that used to hold this title (`read_all_end_starting_books`, "read every End starting book") has been **removed**.
- **"Nether Return Again"** (id `read_all_nether_starting_books`, kept unchanged so existing holders don't lose it) no longer tracks Nether book-reading. It now fires as a `gameplay_action` once the player re-enters the End islands zone *after* already having earned **Re-Over-World** — i.e. complete one full loop (void → End islands → back to solid Overworld ground), then ride back into the End a second time. See `ZoneProgressEvents.java`.
- **"Re-Over-World" and "Nether Return Again" are both `"hidden": true`** — per vanilla advancement behaviour, a hidden advancement doesn't show as a locked node in the tree at all; it only appears once earned. So neither shows up until the player actually reaches it.
- **"Inter-Reality Passenger" has been pulled out of the loaded advancement set entirely** — its file was renamed `inter_reality_passenger.json.disabled` (JSON has no comment syntax, so this is the closest equivalent to "commenting it out"), so it doesn't show anywhere in the tree or count toward the advancement total. The file (still parented under **Welcome Back**, criteria swapped to vanilla `minecraft:impossible`) stays in the repo — restore it by dropping the `.disabled` suffix once new Overworld-reality-specific starting books exist to gate it on (a future `StartingBookContext`, mirroring `NETHER`/`END`).
- The underlying `nether_starting_books` / `end_starting_books` / `all_starting_books` story-set-completed triggers in `AchievementEvents.java` / `StartingBookContext.java` still fire (harmless, no advancement currently listens to them) — left in place rather than ripped out, since the book-tracking machinery is expected to be reused when the Overworld-reality content lands.

## Welcome Back fix: dropped the unreachable Nether/End requirement (v0.448.0, [PR #738](https://github.com/bh679/dungeon-train-mc/pull/738))

[PR #639](https://github.com/bh679/dungeon-train-mc/pull/639) restricted new-world creation to the Overworld-start preset — the Nether/End Dungeon Train world types were dropped from the `#minecraft:normal` world-preset tag, so the Create World screen's World Type cycle can no longer select them (see [World Type](Feature-World-Type)). That silently broke **Welcome Back** (`starting_books_all_titles`): its "read at least one variant of every starting book" check spanned *every* [starting-book](Feature-Starting-Books) folder, including the `nether`/`end` dimension-routed pools — and a run can no longer be dimension-routed into either, so those two titles could never be delivered to a fresh player again. Welcome Back — and transitively **Everything Burrito**, which requires every other advancement — was permanently unobtainable for anyone creating a new world after #639.

**Fix:** `AchievementEvents.allStartingBookTitlesSeen()` now sources its basename list via a new `StartingBookRegistry.basenames(Predicate<StartingBookContext>)` overload, filtered to `ctx.achievementSetId().isEmpty()` — i.e. only the lifecycle folders (`default`/`new_world`/`joined_world`/`respawn`). This mirrors the dimension-routed-vs-lifecycle split `allStartingBooksSeen` (the Inter-Reality Passenger grand-slam check, itself disabled — see above) already used. Players who already earned Welcome Back keep it; legacy Nether/End-start saves are untouched. PR #639's Overworld-only restriction itself was left as-is — out of scope for this fix.

## Multiplayer advancement (v0.271.0, [PR #335](https://github.com/bh679/dungeon-train-mc/pull/335))

**Come Along With Me** — the first advancement that recognises playing with others. Granted on `PlayerLoggedInEvent` when the joined session is multiplayer:

- **Dedicated server** (or any host the player doesn't own) → multiplayer on its own (`MinecraftServer.isSingleplayerOwner` is always `false` on a dedicated server).
- **Integrated LAN host** → multiplayer once a second player connects.

When detected, **every currently-online player** is awarded — so the LAN host earns *"someone joined yours"* at the same moment the guest earns *"joined a multiplayer world"*. Opening a single-player world to LAN does not re-login the host, so awarding all online players when the guest connects is what retroactively grants the host. Idempotent: vanilla advancement dedupe makes the repeated firing a no-op once earned.

Backed by a new marker trigger `dungeontrain:multiplayer_join` ([`MultiplayerJoinTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/MultiplayerJoinTrigger.java)) — carries only the optional `player` predicate, no extra conditions. Persists cross-world via the existing sidecar like every other `dungeontrain:*` advancement. The title is an Adventure Time *"Dungeon Train"* (S5E36) reference.

## So Many Potential Friends! (v0.288.0, [PR #356](https://github.com/bh679/dungeon-train-mc/pull/356))

Encounter **1,000 distinct players** (PlayerMobs) across your whole Dungeon Train career. An "encounter" is recorded the first time a given PlayerMob comes within ~16 blocks during a run — a 10-tick proximity scan in [`RunStatsEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) feeds both the death-screen **MET** cell (per-run) and an all-time cumulative counter. Frame: `challenge`, icon: `minecraft:player_head`. The title is an Adventure Time reference, on theme with its parent *Come On, Grab Your Friends*.

It reuses the same all-time pattern as the train-time milestones: a new tier trigger [`EncounteredPlayersTrigger`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/EncounteredPlayersTrigger.java) (`dungeontrain:encountered_players`, matches cumulative count ≥ `threshold`) backed by a fourth cumulative field `playersEncountered` on [`GlobalPlayerStats`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalPlayerStats.java). Each new per-run encounter bumps the counter once and fires the trigger via `AchievementEvents.notifyEncounter`.

**Tree placement.** It extends the social branch as a child of *That's What Friends Are For*:

`Simon's Desperation → Come On, Grab Your Friends → That's What Friends Are For → So Many Potential Friends!`

The same PR also re-parents **Murderous Intent** under **Reboarder** (helped a passenger off the train → killed one). The per-run encounter / kill / befriend / damage figures it shares are shown on the [death-screen combat strip](Feature-Death-Screen-Buttons).

## Advancements keybind hint (v0.301.0, [PR #381](https://github.com/bh679/dungeon-train-mc/pull/381))

A first-run nudge that points new players at this screen. The first time you earn a **Dungeon Train** gameplay advancement *before* you have ever opened the advancements screen, a short, train-flavoured line appears in chat about a second later — e.g. *"All aboard! Press **L** to see all your Dungeon Train advancements."* It reappears on each earn until you open the advancements screen once, then never shows again.

- **Live keybind, never hardcoded** — the key shown is read from your controls (`options.keyAdvancements`), so it reflects your actual binding and updates if you rebind "Advancements".
- **Random wording** — one of twelve conductor-style lines per showing.
- **Grey, no sender** — a plain grey system line (no `[Dungeon Train]` prefix), shown one second after the advancement so it lands just below the vanilla *"… has made the advancement"* message.
- **Quietly self-terminating** — opening the advancements screen flips a per-install client flag (`advancementsHint.openedBefore` in `dungeontrain-client.toml`); the hint never returns once you've seen the tab.

**How it's wired.** The earn is detected server-side in [`AchievementEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/AchievementEvents.java) (any `dungeontrain:` advancement not under `editor/`), which sends a marker [`AdvancementsHintPacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/AdvancementsHintPacket.java) to that player. The "have you opened it" flag and the keybind are client-only, so the client decides whether to show the hint and renders it with the live key (~1 s later, via a client-tick countdown). The login-replay that re-fires every stored advancement is guarded, so returning players are not spammed; creative-mode earns produce no hint (gameplay advancements are gated there already).

## Train-traversal advancements (v0.301.0, [PR #382](https://github.com/bh679/dungeon-train-mc/pull/382))

Five new **Dungeon Train**–tab advancements that recognise *where you are relative to the train* as it rides the world — the rails beneath it, the world beside it, and the staircases and tunnel stairwells along the route.

`Track Record → Off the Rails → { Taking the Stairs → Back on Track, Beneath the Candy Kingdom }`

- **Track Record** — stand on the rail bed below the train (off the carriages, on the tracks it rides).
- **Off the Rails** — off every carriage *and* off the corridor: stepped off the side, out into the world.
- **Back on Track** — board a carriage again after getting off, whether you dropped to the tracks or leapt off entirely.
- **Taking the Stairs** — climb a bridge-pillar side staircase.
- **Beneath the Candy Kingdom** — use a tunnel stairwell (the surface entrance pavilion or its descending shaft). An Adventure Time reference — the Candy Kingdom tunnels of S5's *"Beneath the Candy Kingdom"*.

**How it's wired.** All five fire one parameterised marker trigger `dungeontrain:gameplay_action` ([`GameplayActionTrigger`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GameplayActionTrigger.java), the gameplay analogue of `editor_action`); like every `dungeon_train/*` advancement they are gated to survival/adventure by the game-mode mixin.

- **Landing / leaving / returning** — [`TrackPresenceEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TrackPresenceEvents.java) scans every 10 ticks. The corridor is static world geometry (the train only moves +X), read from the live train's [`TrackGeometry`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/TrackGeometry.java); "on a carriage" uses the carriage `worldAABB` with *strict* horizontal bounds (so standing or towering up beside the train does not count) plus a short off-grace, so coupling-seam crossings and roof-running don't misfire.
- **Stairs** — [`TrackGenerator`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/track/TrackGenerator.java) records each placed pillar-stairs and tunnel entrance+shaft footprint into a per-dimension `StairsLocationData` `SavedData` at worldgen; [`StairsUsageEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/StairsUsageEvents.java) fires the marker when a player stands inside one. Indexing is metadata only — no placed-block changes — and covers chunks generated from this version onward.

The same PR also reworded **Simon's Desperation** (*"…Perhaps you'll get better luck next time."*).

## Over the Top (v0.321.1, [PR #459](https://github.com/bh679/dungeon-train-mc/pull/459))

New stepping-stone advancement that sits **between Dungeon Train Explorer and Skip the Grind**:

`Dungeon Train Explorer (100 carts) → Over the Top → Skip the Grind`

- **Over the Top** — traverse the roof of one enclosed carriage group in a single continuous run, landing on the coupling pad on the far side, without ever dropping inside. Frame: `task`, icon: `minecraft:stone_brick_stairs`.

**What counts.** A run is the player's uninterrupted time above roof height — scanning every 10 ticks. "Above roof height" includes: standing on the glass roof, standing on the edge-stair blocks at the roof ends, and towering up immediately adjacent to the carriage sides. Only dropping inside an enclosed carriage (below the interior ceiling) or falling off the train entirely ends the streak.

**How it's wired.** [`RoofRunEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RoofRunEvents.java) classifies each player as `ON_ROOF`, `ON_TOP_OTHER` (coupling pad / airborne over the top), `BELOW_ROOF`, or `OFF`. When the player transitions from `ON_ROOF` to `ON_TOP_OTHER` (reaching the pad after a roof run), the trigger fires with `groups = 1`; the existing `dungeontrain:roof_run_groups` trigger (threshold ≥ 1) awards this advancement. Skip the Grind uses threshold ≥ 3 and fires when the player has covered three distinct group roofs. Reuses `HORIZONTAL_PADDING = 2.0` and `ENCLOSED_END_PADDING = 1.0` constants for edge-case detection.

## Summon The Creator → The Creator Answers (v0.411.0 / v0.417.0)

A small hidden two-node chain off **The Great Beyond**, breaking the fourth wall a little:

`The Great Beyond → Summon The Creator → The Creator Answers`

- **Summon The Creator** (v0.411.0, [PR #678](https://github.com/bh679/dungeon-train-mc/pull/678)) — tag `@dev` or `@brennanhatton` in chat. Fires the `dungeontrain:gameplay_action` marker trigger (action id `tagged_creator`) from `AchievementEvents.notifyTaggedCreator`, called wherever chat-mention detection lives. Earns regardless of whether Brennan is actually online. Icon: `minecraft:bell`.
- **The Creator Answers** (v0.417.0, [PR #690](https://github.com/bh679/dungeon-train-mc/pull/690)) — receive an actual relayed Developer message in your in-game chat. Fires the same `gameplay_action` trigger (action id `creator_answered`) from the new `AchievementEvents.notifyCreatorAnswered`, called from both delivery sites in [`DevMessageConsent`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/DevMessageConsent.java) — immediate delivery when consent is already valid, and the held-message flush once the player types `@Dev` to accept the consent prompt. Icon: `minecraft:written_book`.

Both are `"hidden": true`, so — like the rest of this tree — neither shows as a locked node until its parent is earned.

## Advancement tabs (v0.1195.0, [PR #1883](https://github.com/bh679/dungeon-train-mc/pull/1883))

Dungeon Train's advancements are spread across themed tabs. Like the rest of Dungeon Train's advancements, most entries stay hidden until you get close, so this section describes how the tabs behave rather than what is on them.

**The tabs**
- The player tabs are **Dungeon Train**, **Train Explorer**, **Challenges**, **Others**, **The Enchiridion** and **The Darkroom**, plus one more you find late in the game.
- **Editor** holds the content-authoring advancements.
- They always appear in that order, in vanilla and in Better Advancements. This is done by `mixin/AdvancementTreeOrderMixin` and `advancement/TabOrder`.

**Unlocking and copies**
- A tab opens when you earn its gateway advancement.
- Some advancements show up in two tabs. The second one is a mirror ("copy") that is granted along with the original.

**Earned progress**
- Every advancement kept its id when the tabs were split, so progress you already earned carries over.
- `ids_before_tab_split.txt` in the tests pins this.

**Finishing a tab**
- Every player tab has a final advancement. It is earned once everything else on that tab is earned.
- The Dungeon Train tab's capstone counts the Dungeon Train tab and the other tabs' final advancements.

**Click to pin**
- Clicking a final advancement pins it. Every advancement it still needs is ringed in aqua, and so is each tab that holds one.
- The pin stays while you change tabs. Clicking any other advancement clears it.

**Gold tabs**
- A finished tab is drawn gold.
- While that tab is selected, the window's border is gold too.

**Other mods' tabs**
- Minecraft's and other mods' advancement tabs are hidden by default. Turn them back on with **Options → Dungeon Train… → General → Other Advancement Tabs**.
- Their advancements are still earned either way.

**Other mods' cards** (v0.1468.0, [PR #2254](https://github.com/bh679/dungeon-train-mc/pull/2254))
- Only advancements in Dungeon Train's tabs pop up a card (and its sound) when earned. Minecraft's and other mods' are still earned and still announced in chat, just without the card.
- Turn their cards back on with **Options → Dungeon Train… → General → Other advancement cards** (config `advancements.hideOtherCards`).
- The card is never created: `mixin/client/ClientAdvancementsCardGateMixin` skips the `addToast` call in `ClientAdvancements.update` for advancements whose root is outside the `dungeontrain` namespace (`AdvancementTabGate#shouldSuppressCard`). So Advancement Plaques has no plaque to draw for them either.

**Layout data**
- All of this comes from `data/dungeontrain/advancement_tabs.json`: tab names and order, gateways, copies, each tab's final advancement, and which advancements count toward the capstone and the reset.
- The in-repo editor at `scripts/advancements/editor` edits that file and the advancement JSON. Its README covers how to use it.

**Code**
- `advancement/TabGateways`
- `TabCompleteAdvancements`
- `CompletionistAdvancement`
- `client/CapstoneNeeds` (the pin)
- `client/TabCompletion` (gold)
- the `client/Advancement*Mixin` tab and window hooks, plus their `betteradvancements/` twins

## Dots for skipped hidden advancements (v0.1343.0, [PR #2097](https://github.com/bh679/dungeon-train-mc/pull/2097))

On the Dungeon Train, Secrete Menu and Enchiridion tabs, an earned advancement whose parents are still hidden is drawn linked to the nearest one you can see. When **two or more** hidden advancements sit between them, the link gets an empty column with three dots across it, so you can tell something is missing there. With only one hidden, the line stays plain.

- Works on vanilla's advancements screen and on Better Advancements'. BA's "direct lines" option draws slanted lines and shows no dots.
- The server counts the skipped advancements while re-homing the link (`mixin/PlayerAdvancementsRehomeMixin`) and sends them in `net/AdvancementGapsPacket`, just before the vanilla advancements packet. Protocol 146.
- The client keeps the counts in `client/AdvancementGapsClient`. `mixin/client/AdvancementsCompactLayoutMixin` moves a marked link's subtree one column right, and `client/HiddenGapConnector` cuts the line and draws the dots for `mixin/client/AdvancementWidgetGapMixin` and its `betteradvancements/` twin.
- The threshold, column shift and line split live in `advancement/HiddenGap`, tested by `HiddenGapTest`.

**Revealed advancements slot into their chain** (v0.1351.0, [PR #2110](https://github.com/bh679/dungeon-train-mc/pull/2110)). A link is written when its advancement is sent, so a parent revealed later used to hang off as a side branch until relog. The server now remembers the parent each frontier advancement was sent with and, when a reveal changes the nearest visible ancestor, sends a re-link in the same `AdvancementGapsPacket` (protocol 147). The client moves the advancement under the revealed parent in place (`mixin/client/AdvancementNodeAccessor`), so its progress is untouched and no toast replays, then reruns the layout and rebuilds an open advancements screen. Logic in `HiddenGap#changedLinks` and `HiddenGap#moveUnder`.

## Revealed advancements in chat (v0.1377.0, [PR #2149](https://github.com/bh679/dungeon-train-mc/pull/2149))

Three seconds after you earn an advancement, chat lists what that earn just made visible on your advancements screen: `Revealed: [A], [B]`, with each name hoverable for its description. After six names the rest are shown as `+N more`. Advancements you have already earned are left out.

If a whole tab appears for the first time, a bold aqua line comes first: **New advancement tab unlocked: <Tab>! Press L to explore it**. The tab name is white and the key is your own advancements binding.

Only tabs the advancements screen would show count ([`AdvancementTabGate`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/AdvancementTabGate.java)), so by default that means Dungeon Train's tabs only. Minecraft's and other mods' tabs stay quiet unless **Options → Dungeon Train** shows them. Logging in or reconnecting never prints a line.

The check runs on the client, because that tab setting lives there. [`ClientAdvancementsRevealMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/ClientAdvancementsRevealMixin.java) hands each applied advancement update to [`AdvancementRevealClient`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/AdvancementRevealClient.java). An update counts as an earn when it carries a completed advancement. Selection and wording live in [`AdvancementReveal`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/AdvancementReveal.java).

## Advancements that wait for a first find (v0.2508.0, [PR #3434](https://github.com/bh679/dungeon-train-mc/pull/3434))

Some advancements stay off the screen until you have come across the thing they are about, so the list does not give it away early. They appear quietly, with no toast or chat line, and you can see them from then on.

- The reveal carries into your other worlds on the same difficulty. Free Play never banks it.
- If you already had progress on one of them, it is shown again when you log in.
- Each advancement's visibility rule is set in `advancement_tabs.json`, or with the Visibility choice in the in-repo editor (`scripts/advancements/editor`).

## No advancements while AFK, and its exemptions (v0.1339.0 / v0.1344.0, [PR #2087](https://github.com/bh679/dungeon-train-mc/pull/2087), [PR #2098](https://github.com/bh679/dungeon-train-mc/pull/2098))

A displayed advancement is refused while the player counts as AFK: a pause screen is open, the mouse has been still for 30 seconds, or there has been no input for 5 minutes (`event/PlayerActivityTracker#isAfk`). `mixin/PlayerAdvancementsAfkGateMixin` asks `advancement/AfkAdvancementGate` at the head of `PlayerAdvancements.award`. Scan and threshold advancements just grant later, once the player is back.

Three kinds of grant always pass: the login replay of advancements already earned, advancements with no display (recipes), and the ids in `AfkAdvancementGate.EXEMPT`. That list holds one-shots the rule would otherwise lose for good:

- **Earned on a pause screen.** Every pause screen counts as AFK, and the client reports the screen closing a tick after the packet that earns these, so before the list they could never be earned.
- **Arriving on their own.** Relay replies, poll results and passive pickups land whenever they land, often while the player is idle.

Each entry carries a one-line reason. `AfkAdvancementGateTest` checks every id is a shipped advancement, so a rename can't silently drop one. Only add one-shots: anything that re-fires recovers by itself.

### Auto-pause, long reads and AFK telemetry (v0.1367.0, [PR #2131](https://github.com/bh679/dungeon-train-mc/pull/2131))

- **Auto-pause has its own, slower clock** (`client/AfkAutoPause`): the pause menu opens after 2 minutes with no key, click, scroll or mouse movement in the world, or 5 minutes with a screen open. The server's 30-second mouse rule still stops the train clock and advancements; "not getting anywhere" no longer opens the menu on its own.
- **New book pages renew presence** (`client/ClientActivityReporter`). Screen clicks prove presence only 5 minutes into a pause (`PlayerActivityTracker#countsAsMenuPresence`). On a `BookViewScreen` (lecterns too), a page not yet seen in this opening restarts that measure, up to 60 minutes per opening. The progress rule still applies: a reader who has not crossed 3 carriages in 10 minutes is AFK however many pages they turn.
- **Per-life AFK record** (`player/AfkLifeStats`, attachment `dungeontrain:afk_life_stats`, persisted, cleared on respawn): seconds the clock stood stopped per reason, how much of that had a container open, stop counts, auto-pauses (world / over a screen, from the `cause` byte on `PlayerPausedPacket`, protocol 151) and refused advancements. Sent as `afk` on the run summary (`discord/RunSummaryReporter`); the relay keeps it from dp-relay 0.253.1.

## Tab-complete cards come last (v0.1642.0, [PR #2458](https://github.com/bh679/dungeon-train-mc/pull/2458))

A tab-complete advancement used to be granted inside the earn event of the advancement that finished its tab. Both then
went out in one update packet, built from a `HashMap`, so the client showed their cards in hash order and the
tab-complete often came first. `DeferredCapstoneGrants` now runs the live capstone check 10 ticks after the earn, so
the tab-complete rides its own packet after the card it crowns. A check that grants a tab-complete leaves the
Everything Burrito for the next check (which the tab-complete's own earn schedules), so the burrito lands last of all.
Login and difficulty-swap backfills still check immediately. With Advancement Plaques installed these advancements
show the Night Crest plaque (see [Compatibility](Compatibility)).

## Cross-world persistence

`GlobalAchievementStore` mirrors earned advancements to a per-UUID JSON sidecar at `<minecraft>/config/dungeontrain-achievements/<uuid>.json`, **outside any individual world save**. On `PlayerLoggedInEvent` the sidecar is replayed onto the world's `PlayerAdvancements` — silent (vanilla's "first packet" reset suppresses toast spam, and the gamerule `announceAdvancements` is temporarily disabled during replay). On `PlayerLoggedOutEvent` the sidecar reconciles against the world's state, so `/advancement revoke` sticks across worlds.

### Every advancement, not just Dungeon Train's (v0.310.0, [PR #413](https://github.com/bh679/dungeon-train-mc/pull/413))

Originally only `dungeontrain:*` advancements were stored. As of v0.310.0 the store keeps **every advancement that appears in the advancements screen** — vanilla Minecraft (Story / Nether / The End / Adventure / Husbandry), Dungeon Train, and any other mod — so your full vanilla and modded progress now follows you into every new world, exactly as the Dungeon Train tabs always have.

- **What carries:** any advancement with a display. One policy — `shouldPersist(holder) = holder.value().display().isPresent()` — is shared by the earn-append, login back-fill, and logout revoke-reconcile sites in [`AchievementEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/AchievementEvents.java).
- **What doesn't:** the hidden, display-less `recipes/*` tree (the hundreds of recipe-unlock advancements). Recipe-book unlocks stay per-world — a fresh world still discovers recipes through normal play. This is the same display-less partition the *Everything Burrito* capstone uses to skip recipe advancements.
- **Existing saves are back-filled:** on login the world's already-earned advancements are swept into the store *before* replay, so progress earned before this update — which never re-fires `AdvancementEarnEvent` — still carries forward to your next world.
- **No migration:** the sidecar JSON schema is unchanged; existing files just start accumulating vanilla/mod ids.

### Free Play never writes to the profile (v0.831.0, [PR #1350](https://github.com/bh679/dungeon-train-mc/pull/1350))

The sidecar is a record of what you *earned*, so every write to it goes through `RunIntegrity.persistsAdvancement`: a Free Play run (cheats available, creative, a cheat mod, retuned config, `keepInventory`, …) still earns advancements live — toast, chat line, the lot — but nothing from that run is banked to the cross-world profile. `dungeontrain:editor/*` authoring advancements are the one exemption (authoring legitimately happens in creative).

That includes advancements Dungeon Train grants from code rather than from a criterion trigger. As of v0.831.0 the last remaining unconditional write — one code-granted advancement that had been banking regardless of Free Play — goes through the same gate, and any advancement whose prerequisite is another advancement now verifies that prerequisite against the **banked profile**, not just the live tree: `/advancement grant` can put an advancement in front of you, but it can't make the profile believe you earned it. Two consequences worth knowing:

- Command-granted advancements are never recorded, even if the tree's ordering is satisfied live.
- Operators can't bank anything: with cheats available the run is Free Play by definition (`OperatorIntegrity`).

The relay's Advancements page ([dt.brennan.games](https://dt.brennan.games/#/advancements)) counts Discord announcement posts, not profile records, so a command grant in Free Play still shows there — that page is a *what was announced* feed, not a *what was earned* ledger.

### Half-finished advancements carry over too (v0.1439.0, [PR #2220](https://github.com/bh679/dungeon-train-mc/pull/2220))

The store above holds only *finished* advancements. Until v0.1439.0 a half-done multi-criteria advancement (a camera-tab photo collection, vanilla Adventuring Time) kept its progress only in the world it was earned in, so every new world (a new run, a fresh world after a pack update, a difficulty swap) started it from zero.

- **[`KeptAdvancements`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/KeptAdvancements.java)** ([PR #3573](https://github.com/bh679/dungeon-train-mc/pull/3573)) makes sure Advancement Points, once earned, stay earned. It keeps the exact ids a player has been paid for in a `kept` partition of `GlobalAchievementStore` (`perktest_kept` in perks test worlds), never a point total, so points can always be recounted. [`AdvancementCredit`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/AdvancementCredit.java) counts it together with every difficulty's profile, each id once. It is sealed, backed up, restored and struck by relay revocations like the others, and never replayed onto the tree. Points lost before this existed come back at login from the relay's record of clean earns (from 2026-10-16); no perk is taken back while that answer is pending.
- **[`GlobalCriteriaProgress`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalCriteriaProgress.java)** banks the criteria held for every unfinished, GUI-visible advancement with more than one criterion, per difficulty profile: `<gameDir>/dungeontrain/achievements/<uuid>[.<difficulty>].criteria.json` (`{"progress": {"<advancement>": ["<criterion>", …]}}`). Same cache + single background writer as `GlobalAchievementStore`.
- **Live:** `AdvancementProfiles.recordProgress` listens to NeoForge's `AdvancementProgressEvent`. A grant banks the world's held criteria, a revoke strikes the criterion, and a finished advancement drops its entry (the finished store has it). Quiet during replay and during the difficulty swap's `clearProfile`. Free Play banks nothing, but its revokes still count.
- **Login / swap:** `absorbCriteria` banks the world's partial progress (this is also what recovered progress made before v0.1439.0), then `replayCriteria` re-awards the profile's criteria silently after the full replay. Criteria earned across two worlds that now add up to a finished advancement are banked as earned.
- **Cleanup:** relay revocations strike the advancement from every partition, and the Video Tools *Advancements* reset deletes the files.

The photo tallies behind the camera tab's tiers (animal / hostile / passenger shot counts) and the photographed-biome album were per-world player data with the same problem. [`GlobalPhotoProgress`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/photo/GlobalPhotoProgress.java) mirrors them to `<gameDir>/dungeontrain/stats/<uuid>.photos.json`. The world copy stays the working copy, login merges the two (larger count, union of biomes), and every change is pushed back unless the run is Free Play. The Video Tools *Stats* reset deletes it.

**Earlier photos stay viewable (v0.2727.0, [PR #3655](https://github.com/bh679/dungeon-train-mc/pull/3655)).** When a photo advancement has more than one set of photos, its photo screen gets pages: **Now** for the current set and **Before** for older ones. Photos are kept on the player's own computer, in [`EarnedPhotoSets`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/EarnedPhotoSets.java). The client tells the server which advancements have older photos (`net/EarlierPhotosPacket`), and [`EarlierPhotoTiles`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/EarlierPhotoTiles.java) keeps those on the advancements screen. Protocol 273.

Time-on-train (`Settling In` / `Enjoying the Ride` / `I Live Here Now`) and the player-encounter total (`So Many Potential Friends!`) are similarly cross-world via [`GlobalPlayerStats`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalPlayerStats.java), flushed on logout + server stop.

## Requirement values: one home, relay-editable (v0.848.0, [PR #1366](https://github.com/bh679/dungeon-train-mc/pull/1366))

Every milestone advancement — carriages traversed, metres ridden, biomes visited, time aboard, books read, chests opened, players encountered — keeps its number in **one place**: `criteria.<name>.conditions.<field>` in its datapack JSON, where `<field>` is one of `threshold`, `thresholdReads`, `thresholdMeters`, `thresholdTicks` ([`RequirementField`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/requirement/RequirementField.java)). The advancements that Java code grants directly (the Pacifist tiers, The Far Start, Not My Chest / Look Don't Touch tiers, Contained Loop) carry theirs the same way — a typed `dungeontrain:code_granted` criterion, or an optional `threshold` on `gameplay_action` — and read it back through [`AdvancementRequirements`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/requirement/AdvancementRequirements.java) instead of a constant.

**The description shows the live number.** Lang lines say `Traverse %s carriages in a single life.`; at datapack load [`ServerAdvancementManagerRequirementsMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/ServerAdvancementManagerRequirementsMixin.java) turns each description into a translatable whose argument is the requirement — counts and metres as grouped digits (`1,000`), ticks as `dungeontrain.requirement.hours/days.{single,some,plural}` (`2 hours`, `1 day`, `3 days`, localised per client). The generated `advancement-tree.js` on the relay and the wiki gallery substitute the same value.

**Editable on the relay.** The explorer's Advancements page ([dt.brennan.games/#/advancements](https://dt.brennan.games/#/advancements)) has a *Requirement* editor at the top of each milestone's drilldown row (tick fields edit in hours). A saved value:

- is served anonymously at `GET /<CAP>/advancement-requirements` (edge-cached 5 min) and fetched **once per launch** by every server and client ([`AdvancementRequirementOverrides`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/requirement/AdvancementRequirementOverrides.java)), cached under `<gameDir>/dungeontrain/advancement-requirements.json`;
- is applied at the next datapack load (world open, `/reload`) — the log line `Advancement requirements: 35 loaded, N overridden by relay: …` is the proof. A fetch that lands after the world loaded, with a different set, triggers one automatic data-pack reload; a failed fetch is retried at server start;
- is pulled back into the datapack JSON by `scripts/advancements/import-requirement-edits.py`, the second step of the Monday `import-english-edits.yml` PR (defer-not-clobber when git has moved on, same policy as the text importer).

*Revert to jar value* deletes the row; players fall back to the jar at their next launch. Values affect what the game checks **and** what the tooltip says, in every language.

## Enabled / Burrito switches: relay-settable per advancement (v0.885.0, [PR #1416](https://github.com/bh679/dungeon-train-mc/pull/1416), [dp-relay #576](https://github.com/bh679/dp-relay/pull/576))

The same page has two checkbox columns per Dungeon Train advancement, **Enabled** and **Burrito** (also at the top of each row's drilldown). Ticked is the jar's baseline; the relay stores only the exceptions (`PUT|DELETE /<ADMIN_CAP>/advancement-flags/<id>/<flag>`), which ride the same public `advancement-requirements` payload as `flags` — one fetch per launch, same disk cache.

- **Enabled off** (`disabled`): [`AdvancementDisabler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/requirement/AdvancementDisabler.java) drops the advancement from the datapack map inside the same mixin, before vanilla parses it, and re-parents its children to the nearest surviving ancestor (vanilla would otherwise orphan them). Absent from the registry means not earnable, not on the L screen, and not a prerequisite of the capstone. Log line per datapack load: `Advancement flags: N disabled by relay: […] (re-parented child→parent, …)`. The root cannot be disabled.
- **Burrito off** (`notRequired`): the advancement stays in the game but the capstone's registry walk skips it — read live on every check ([`AdvancementRequirementOverrides.notRequired()`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/requirement/AdvancementRequirementOverrides.java)), so it needs a fetch but no datapack reload. The capstone itself and its successor can't carry this flag (the code skips them anyway).

A machine picks flags up once per launch; a player made eligible for the capstone only by a new `notRequired` receives it at their next login or next earn, like any backfill. There is nothing to import back into the repo — the jar has no per-advancement flag, the baseline is always "enabled, required".

## Life-disqualified advancements: fade, red hint line, tracking toasts (v0.895.0, [PR #1429](https://github.com/bh679/dungeon-train-mc/pull/1429))

Some advancements can only be earned within one life, and a single action rules them out until the next one (the Pacifist chain — any damage dealt; Contained Loop — an ender chest opened; The Far Start — the starting book burned). The advancements screen now shows that state, on both the vanilla screen and Better Advancements.

- **Ruled out this life:** the tile fades to 50 % (frame and icon), the connector into it stops at the frame edge, and the hover hint gains a red **"Lost for this life."** line in place of the usual footer. Hovering shows the tile at full opacity — the red line carries the message. Everything clears on respawn.
- **Tracking:** click a trackable tile to track it (footer **"Click to track"** / **"Tracking — click to stop."**). A tracked tile gets a yellow halo — its own task/goal/challenge frame, 2 px larger, tinted yellow, drawn behind it (faded with the tile when lost). Closing the screen after a change prints *Tracking A, B — you will be told if it gets ruled out.* (already-lost tiles can still be toggled but are left out of that line).
- **Toasts:** a tracked advancement that is lost raises a red-bordered **"Lost this life"** toast; a tracked *streak* advancement whose count restarts (Not My Chest / Still Not My Chest — chest or barrel opened; Look Don't Touch / Museum Rules — any block broken; Chests ×100 — the same chest opened twice) raises an amber **"Streak reset"** toast, only when there was a streak to lose. Streak tiles never fade — they are not lost for the life. Roof Run / Roof Runner are deliberately not trackable (a roof run is seconds long; a toast per drop would be spam).

Server side, nothing new is stored for the "lost" set: [`LifeDisqualification`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/LifeDisqualification.java) re-derives it from persisted per-life state (`PlayerRunState.damageDealt()`, `OPENED_ENDER_CHEST_THIS_LIFE`, the new `STARTING_BOOK_BURNED_THIS_LIFE` attachment), so a relog agrees with the pre-relog screen. Earned advancements are never reported. It pushes [`LifeDisqualifiedPacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/LifeDisqualifiedPacket.java) (full set + newly-lost + streak-reset lists) on login, respawn and every flip; [`LifeDisqualificationClient`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/LifeDisqualificationClient.java) mirrors it and raises [`DisqualifiedAdvancementToast`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/DisqualifiedAdvancementToast.java) — its own `Toast` class, so Advancement Plaques (which intercepts vanilla `AdvancementToast`) leaves it alone. The tracked set is a per-install choice in `<gameDir>/dungeontrain/user/tracked-advancements.json` ([`TrackedAdvancements`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/TrackedAdvancements.java)).

Presentation lives in one place for both screens — [`AdvancementTileDecor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/AdvancementTileDecor.java) — called from `AdvancementWidgetHideDescMixin` and its BA twin. Three things it learned the hard way: vanilla's `blitSprite` does not enable GL blending (so a half-alpha shader colour is ignored in the tree until you `enableBlend()` yourself); the hover tooltip redraws the frame and icon over the tree, so any tree-only treatment vanishes on hover; and BA calls `RenderUtil.setColor(rgb)` immediately before its frame blit and icon, which has to be wrapped to keep the fade. The incoming connector is clipped with a scissor in `drawConnectivity` (screen-space in 1.21.1 — transform the edge through the pose first), popped before the children draw their own lines. Clicks are resolved without touching either tab's private geometry: `drawHover` records the hovered id ([`HoveredAdvancement`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/HoveredAdvancement.java)) and the screens' `mouseClicked` mixins read it back.

## All at Once / The Challenge (v0.1270.0, [PR #1982](https://github.com/bh679/dungeon-train-mc/pull/1982))

Two Challenges-tab advancements for keeping every "do without" challenge at once, for a whole life: **All at Once** (100 carriages, totem, goal) and its child **The Challenge** (1,000, bedrock, challenge). The rules: no apple or edible backpack in the inventory, eat nothing but melon, wear no armor (an elytra is fine), break no block (vases count), open or break no chest or barrel, deal no damage, open no ender chest. Fail one, fail all. Respect The Rules, Cover me in ...leather? and Challenge Complete are not part of it.

**The individual challenges are unchanged.** Breaking a block still only restarts the Look, Don't Touch streak, but it rules these two out for the rest of the life. Every rule-break site calls [`AllAtOnceAdvancement.markLost`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/AllAtOnceAdvancement.java), which sets one per-life attachment (`ALL_AT_ONCE_LOST_THIS_LIFE`, serialized, cleared on respawn) and greys both tiers out through `LifeDisqualification`. The grant also re-reads the older per-life flags and the damage tally. A save whose life was already underway when this shipped is closed until respawn (`LifeChallengeAdvancements.closeUntrackedChallenges`). Thresholds sit in each tier's `code_granted` criterion, so the editor and relay can rebalance them. Both count toward Challenge Complete and the Everything Burrito.

**Selecting either one highlights the rules it combines**, in game and in the advancement editor. The list is the `needs` table in [`advancement_tabs.json`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/resources/dungeontrain/advancement_tabs.json) (advancement → the challenges it combines). In game, [`CapstoneNeeds`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/CapstoneNeeds.java) pins it like a capstone and haloes each rule in aqua. Earned rules are haloed too, since every rule still applies. The editor's `neededBy` outlines the same set.

## Milestone announcements in #passenger-log (v0.1115.0, [PR #1778](https://github.com/bh679/dungeon-train-mc/pull/1778))

Three advancements are rare enough that the whole community hears about them: **Everything Burrito** (`dungeon_train/completionist`), **It's Not That Simple** (`dungeon_train/start_again`) and **The Long Run** (`dungeon_train/the_long_run`, 250,000 m in one life). Earning one on a clean run posts a top-level report to the public `#passenger-log` feed (the same channel as the death manifest and echo stories) that @-mentions Brennan.

- **What it says:** "🏆 *player* earned *advancement*", then the advancement's **hint** — never its description, which other players are meant to discover — and the carriage/difficulty line.
- **The photo:** the ride gallery's framed third-person capture around the player (`RideSnapshotCapture.requestEchoCapture` on the player themself), with the vanilla "Challenge Complete!" toast painted on afterwards offscreen (`client/snapshot/ToastOverlayPainter`), since the snapshot pass draws the level only. The server holds the post up to 10 s for it (`discord/MilestonePostBuffer`, like `DeathReportBuffer`) and posts text-only otherwise. Two packets carry the round trip: `CaptureAdvancementPacket` (S→C) / `AdvancementPhotoPacket` (C→S, ≤1 MB). PROTOCOL_VERSION 111.
- **When it stays quiet:** Free Play (any `RunIntegrity.isCheated` cause — creative, cheats, a console grant, an unapproved mod) and cross-world replays on login (the hook sits in `AchievementEvents.onAdvancementEarn`'s `!replaying` block). Dev builds route to the dev channel, as the echo stories do.
- **The ping** uses Discord Presence 0.64.0's `postReportTopLevel(…, pingUserIds)` — a trusted `allowed_mentions.users` allow-list, so no player text can ever mention anyone. It reaches Discord while the relay's hook guard is in its default `warn` mode; in `enforce` mode Brennan's id must be in `HOOK_PING_ALLOW_IDS`.

Entry point: [`MilestoneAdvancementReporter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/discord/MilestoneAdvancementReporter.java).

### First passenger ever (v0.1120.0, [PR #1781](https://github.com/bh679/dungeon-train-mc/pull/1781))

The same announcement fires for **any** `dungeontrain:*` advancement (the Secrete Menu tab included, `editor/*` excluded) the first time **anyone, ever** earns it on a clean run: the player gets a gold chat line — *"You're the first passenger ever to earn X. The whole train heard."* — and `#passenger-log` gets the post under a "🥇 *player* — first passenger ever to earn *X*" title. A milestone that is also a first posts once (the pending post is retitled).

- **The relay decides.** [`FirstEverAdvancements`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/FirstEverAdvancements.java) asks `POST /advancements/first-claim` (`AdvancementFirstClient`); the relay records the first clean claimant atomically in `adv_firsts` (dp-relay `advancement-firsts.js`). All-time, never per era. Only a *fresh* record is a first — the holder re-earning after a Start Again wipe or in a new world is not celebrated again.
- **Pre-seeded.** Every advancement anyone had earned before this shipped was recorded with its earliest earner (114 of them at launch, from the relay's retention-proof `adv_alltime` tally), so only never-earned advancements can be claimed; the relay's daily fold keeps the record book current for clients that never claim.
- **Fail-closed.** Relay unreachable, slow, or unseeded → nothing. Free Play → nothing. Cross-world replays → nothing. The dev cap answers without recording, so dev builds never take a real record.

## How the carts counter works

[`BoardingProgressEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/BoardingProgressEvents.java) scans every 10 ticks for boarded players, finds the leader's current carriage AABB, and computes `delta = current - data.lastLeaderCarriage()` — naturally signed. The delta is passed to [`AchievementEvents.notifyCartAdvance`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/AchievementEvents.java), which calls `PlayerRunState.recordCartMovement(signedDelta)`:

- `cartsSinceDeath += |signedDelta|` (absolute total)
- if `signedDelta < 0`: `cartsBackwardSinceDeath += |signedDelta|`

The forward subtotal is derived as `cartsSinceDeath − cartsBackwardSinceDeath`. Two custom triggers fire per advance: `dungeontrain:carts_in_run` (matches absolute total ≥ threshold) and `dungeontrain:carts_both_directions` (matches when both forward and backward subtotals ≥ threshold).

## Implementation entry points

- [`advancement/CartsInRunTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/CartsInRunTrigger.java) — single-threshold tier trigger (Explorer / Long-Haul / Nearing Infinity).
- [`advancement/CartsBothDirectionsTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/CartsBothDirectionsTrigger.java) — dual-direction trigger (The Long Way Back).
- [`advancement/ModAdvancementTriggers.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/ModAdvancementTriggers.java) — registry for all trigger types: `unique_chests_opened`, `carts_in_run`, `carts_both_directions`, `story_set_completed`, `editor_action`, `train_time`, `random_books_read`, `starting_books_read`, `multiplayer_join`, `encountered_players`.
- [`advancement/MultiplayerJoinTrigger.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/MultiplayerJoinTrigger.java) — marker trigger for **Come Along With Me**; fired from `AchievementEvents.onPlayerLoggedIn` for every online player when the session is multiplayer.
- [`advancement/GlobalAchievementStore.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalAchievementStore.java) — cross-world per-UUID sidecar reader/writer.
- [`advancement/GlobalPlayerStats.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/GlobalPlayerStats.java) — cross-world cumulative train-time store.
- [`player/PlayerRunState.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) — per-life counters (chest streak + carts forward/backward).
- [`event/AchievementEvents.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/AchievementEvents.java) — wires gameplay signals to triggers and reset-on-respawn; the folder-loop that fires the per-dimension book sets + the grand-slam `allStartingBooksSeen` live here.
- [`narrative/StartingBookContext.java`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/StartingBookContext.java) — `achievementSetId()` is the single declaration of which starting-book folders are achievement sets (the folder-driven engine).
- Advancement JSONs: `src/main/resources/data/dungeontrain/advancement/dungeon_train/` and `…/editor/`.

## Related

- [Death screen recap](Feature-Death-Screen-Buttons) — its combat strip shows the per-run encounter / kill / befriend / damage stats; **So Many Potential Friends!** counts the same encounters all-time.
- [Narrative lectern](Feature-Narrative-Lectern) — drives `Collecting Stories` and `A Library In Motion`.
- [Random books](Feature-Random-Books) — drives `Taking Notes`.
- [Starting books](Feature-Starting-Books) — drives `Welcome Back`; no longer drives `Inter-Reality Passenger` (disabled), `Nether Return Again`, or `End of the Line` (both now zone-traversal advancements — see the v0.400.1 rework above).
- [Carriage editor](Feature-Carriage-Editor) — most Editor-tab achievements trigger here.
