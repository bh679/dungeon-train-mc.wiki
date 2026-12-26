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

## Server Test: servers are being tested (PR #3722)

Every dedicated server is in **Server Test** for now.

- Players see a blue "Server Test" badge and one chat line on joining.
- Nothing on a server counts towards Ranked: no leaderboards, stats or banked advancements.
- Advancements, the Ender Chest, the Dungeon Chest and tribute rooms there are saved apart from both Ranked and Free Play.
- Free Play still applies on top, for example for an operator.
- A world started on a server during testing stays Server Test for good, also when copied to singleplayer.
- Singleplayer, Open to LAN and Essential worlds are unchanged.

Running a server: see the [server guide](https://github.com/bh679/dungeon-train-mc/blob/main/docs/guides/server.md).

## Java safety check (Java4Shell)

**Since:** v0.1904.0 ([PR #2754](https://github.com/bh679/dungeon-train-mc/pull/2754)). Since v0.1912.0 ([PR #2763](https://github.com/bh679/dungeon-train-mc/pull/2763)) it comes from the bundled sibling mod [MC Java Safety Check](https://github.com/bh679/mcjavasafetycheck-mc) (`mcjavasafetycheck`, jarJar'd). DT names itself the sender (`compat/MCJavaSafetyCheckBridge`), so the card reads the same.

When the game starts, Dungeon Train checks whether the Java it runs on is exposed to **Java4Shell** ([CVE-2026-114938](https://cert.europa.eu/publications/security-advisories/2026-021)). This is a heap overflow in HotSpot's AVX-512 Base64 decode shortcut, which a hostile multiplayer server could use to crash the game or run code. If the PC is at risk, a card opens over the title screen once per session and walks the player through a fix.

- **Who sees it:** only players on an x86-64 CPU with AVX-512 (Intel Ice Lake+, AMD Zen 4+), running an affected Java (17.0.6 to 17.0.21.0.x, or 21, 25 or 27 below 21.0.13.1, 25.0.5.1 or 27.0.1.1) with `UseBASE64Intrinsics` on. Apple silicon, older CPUs, Java 8/11 and fixed builds never see it. The check reads JVM flags only and never feeds the JVM a trigger string ([`JavaRceCheck`](https://github.com/bh679/mcjavasafetycheck-mc/blob/main/src/main/java/games/brennan/mcjavasafetycheck/check/JavaRceCheck.java)).
- **Main card:** written so it doesn't read like a scam pop-up. A yellow title names Dungeon Train as the sender, the body calls the flaw publicly reported and links the official CERT-EU advisory, and a line says nothing was sent and Dungeon Train never asks for passwords or payment. Below that are **Update Java** (blue) and **Use Arguments**, plus a "Continue anyway" link.
- **Update Java:** steps for the player's actual setup. [`JavaSetup`](https://github.com/bh679/mcjavasafetycheck-mc/blob/main/src/main/java/games/brennan/mcjavasafetycheck/check/JavaSetup.java) works it out from `java.home` and `java.vendor`.
  - **Minecraft Launcher, CurseForge or ATLauncher:** close and reopen the launcher, which updates its Java. **Quit Game** is the main button.
  - **Modrinth App or Prism:** re-download Java in the launcher.
  - **Java the player installed:** **Get \<vendor\>** opens Temurin, Microsoft, Oracle, Azul or Corretto's download page.
- **Use Arguments:** the JVM argument `-XX:-UseBASE64Intrinsics` with a Copy button and the path to the setting in the player's own launcher. A **Learn more** link explains in three lines what the argument switches off. Once it's in effect the check reads "workaround active" and the card stops appearing by itself.
- **Continue anyway:** a second warning with **Don't show me again**. That choice is remembered per Java version (`warningDismissedFor` in `mcjavasafetycheck-client.toml`; DT hands over an older `javaRceWarningDismissedFor` from `dungeontrain-client.toml` once, then clears it), so changing Java shows the warning again.
- **Layout:** every page has one button row, at most three controls, and a small Back. Esc steps back.
- **Servers:** dedicated and integrated servers log a WARN block with the fix on start ([`JavaRceServerCheck`](https://github.com/bh679/mcjavasafetycheck-mc/blob/main/src/main/java/games/brennan/mcjavasafetycheck/server/JavaRceServerCheck.java)).
- **Dev:** `./gradlew runClient -PjavaRceWarning` forces the card on any machine (it sets the sibling's `mcjavasafetycheck.warning=force`).

DT's own decoding of relayed Base64 already avoids the flaw (`StrictBase64`, [#2726](https://github.com/bh679/dungeon-train-mc/pull/2726)); this card covers everything else in the player's JVM.

## Low storage warnings

When the drive holding the game is nearly full, the player gets a chat line and a corner popup: gold under 5 GB (once per session), red under 1 GB (repeats every 2 minutes). Options / Dungeon Train / Performance / **Low Storage Warning** picks which ones show:

| Choice | Gold, under 5 GB | Red, under 1 GB |
|---|---|---|
| All (default) | chat + popup | chat + popup |
| Under 1 GB | nothing | chat + popup |
| Popup Only | popup | popup |
| Off | nothing | nothing |

The `[x]` ending each chat line opens that setting. The drive is checked and logged in every mode. Client config key: `lowDiskWarning`. A dedicated server's own message to its ops ignores this setting. To see the warnings in a dev build: `./gradlew runClient -PfakeFreeMB=800`.

## Mods tab in the options (JEI off by default)

**Since:** v0.2249.0 ([PR #3146](https://github.com/bh679/dungeon-train-mc/pull/3146)).

**Options > Dungeon Train > Mods** gathers Dungeon Train's settings for the other mods in the pack. Every row whose mod is missing greys out with a "Needs <mod>" tooltip.

- **JEI (recipe viewer)**: off by default (`[mods] jeiEnabled` in `dungeontrain-client.toml`). Off hides the item list and bookmarks and blocks the recipe screen; Ctrl+O can't bring it back ([`compat/jei/JeiGate`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/jei/JeiGate.java)). The modpack keeps JEI opt-in.
- **Trash slot**: shows or hides TrashSlot's bin on the inventory screens through TrashSlot's own save state (`compat/TrashSlotToggle`). Off by default, as the modpack seeds it.
- **Trash slot keys / Weapon Master key**: "Set in Controls" buttons. They open vanilla Controls scrolled to those keys and outline them (`client/ModKeysLink`). The keys ship unassigned (`TrashSlotKeybindDefault`, `WeaponMasterKeybindDefault`) and stay that way until the player sets them.
- **BetterNether Tabs**: on by default (`[creative] betterNetherTabs`). Shows BetterNether's creative tabs and lists their blocks in creative search, so the Respawner Statue, Cincinnasite Anvil and the rest are easy to find. Disabled gear stays out either way. Creative only, also in the editor X menu. *(v0.2354.0, [PR #3270](https://github.com/bh679/dungeon-train-mc/pull/3270))*
- **Mod Block Tabs / Mod Blocks in Search**: moved here from the Editor tab; shown only while the player is in Creative. Since #3270 they cover the other bundled mods' tabs (BetterEnd, Biomes O' Plenty, VanillaBackport, Exposure, Creeper Overhaul), still off by default. Since #3509, turning **Mod Block Tabs** on also puts those tabs' blocks in creative search, whatever **Mod Blocks in Search** says.
- **Other advancement tabs / cards, Book File Buttons, Insert Page Button**: moved here from General.
- **Mod settings**: one button per installed bundled client-side mod that has its own settings screen (`client/ModSettingsButtons`, a curated list: nothing Dungeon Train checks for Free Play).

## A crashed run comes back as a nap

If the game really crashes mid-run, the run is turned into a nap at the title screen and the player reboards into it. *([#2904](https://github.com/bh679/dungeon-train-mc/pull/2904))*

- **What counts as a crash:** a `crash-reports/crash-*.txt` or a JVM `hs_err_pid*.log` written after the run started (`client/crash/CrashEvidence`). A force-quit or power cut leaves neither and gets the older Salvage card, so killing the game is never a save that needs no bed.
- **What is kept:** the nap is built from the crashed save without reopening it (`nap/CrashNapBuilder`). It keeps the player as last saved (inventory, effects, attachments), the last X they stood at on the train (`NapGateData`), the world's carriage depth and band place, the difficulty offset, advancements, stats, narrative progress and the echo's record. The nap-save count is not raised.
- **What the player sees:** "Your game crashed, but we saved your inventory and your place on the train. Reboard to keep playing." OK returns to the title screen, where New World reads **Reboard**. The crashed world is deleted like any napped world.
- **Java-side crashes too:** vanilla's emergency save disconnects before writing the crash report, which used to read as a clean exit and drop the run. `MinecraftEmergencyCrashMixin` marks the crash first, so the run is kept, and it is saved at the moment of the crash. *([#2907](https://github.com/bh679/dungeon-train-mc/pull/2907))*
- **Falls back to Salvage** when there is no crash evidence, the slot already holds a nap, the save can't be read, the player was dead, or the world isn't a DT run world.

## Resting at a bed: one click when you are backed up (PR #3521)

Choosing **Main Menu** at a train bed used to ask everyone to confirm with "This feature is still in development". Now it only asks players the relay has no backup of, and says why. *([#3521](https://github.com/bh679/dungeon-train-mc/pull/3521))*

- **Backup first:** the prompt takes a player backup as it opens (`NapService` → `PlayerBackupEvents.backUpNow`). If it is still on its way, Main Menu greys out for up to 3 s.
- **Backed up:** one click saves and leaves.
- **Not backed up:** "Dungeon Train Server can't be reached. Your stuff is only saved locally." with the items you carry and **Main Menu**, **Try Online Backup**, **Back**. It also retries quietly every 10 s while open.
- **Internet features off:** says so instead, with Main Menu and Back, and never retries.
- **A backup lands while that screen is up:** "Backup online successful", the items go green, and **Continue** saves and leaves. Escape goes back to the prompt.
- **Code:** `client/nap/NapPromptScreen` (pages), `NapLeaveGate` (leave, wait or ask, and the retry timing), `NapBackupResultPacket`, `NapTryBackupPacket`. `PlayerBackupSpool.submit` takes a callback for how the first try at sending went; a newer backup nobody waits on answers for the one it replaced.

## Resting needs a safe spot (PR #3668)

Beds, respawn anchors and other rest spots refuse to work while hostile mobs are within 12 blocks (5 up or down), with Minecraft's own "monsters nearby" message. *([#3668](https://github.com/bh679/dungeon-train-mc/pull/3668))*

- **Beds:** the monsters vanilla counts, day and night, on the train or off it. Vanilla's own range is 8.
- **Anchors and other rest spots:** every hostile mob, magma cubes and ghasts included, plus any mob that is after the player. Calm endermen and zombified piglins don't count.
- **A refused anchor does nothing:** it no longer sets the spawn point.
- **Checked twice:** the rest prompt doesn't pause the game, so mobs are checked again when an anchor's or other rest spot's prompt is accepted.
- **Code:** `nap/NapEligibility` (`restBlocked`, `monstersNearby`, `hostilesNearby`), `RespawnAnchorBlockMixin`, `NapBedEvents.onTrySleep`.

## Each nap is copied to the relay

A nap is the only copy of a life: its world is deleted, and the nap is one file, `dungeontrain/naps/<uuid>-<slot>.dat`. With internet features on, DT now sends that file, byte for byte, to the relay when it saves a nap (bed naps and crash naps). *([#3274](https://github.com/bh679/dungeon-train-mc/pull/3274), relay [#1489](https://github.com/bh679/dp-relay/pull/1489))*

- **How:** `NapStore.save` hands the written file to `backup/NapBackupUpload`, which spools it through `PlayerBackupSpool.naps()` (`dungeontrain/nap-backup-spool/`, one file per napId) and sends `POST /backup/nap`. Stored before sent, so an offline nap goes up at the next world start. Never sent: the install key or the nap list.
- **Relay:** `nap-backups.js` keeps each player's newest 20 plus one a day for 60 days, mirrored to R2. Admins see them on the explorer player page under **💤 Naps**, with a download.
- **Restoring a lost nap (admin only):** a copied nap file put back by hand still does not wake (`NapStoreTest#copiedFileIntoFreshInstallIsRefused`). To bring one back, an admin opens the player's page in the Data Explorer → **Naps** → **Restore to player**, then picks **Keep as saved** (Ranked or Free Play, as it was saved) or **Wake as Free Play**. Nothing is restored without that click.
  - The next time the player opens the game with internet features on, it fetches the relay-signed copy and checks the SHA-256. Then it claims the restore once ([`NapRestoreClient`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/relay/NapRestoreClient.java)), re-seals the nap under this computer's key and shows a "Your Nap Is Back" card. Reboard then wakes it.
  - [`NapRestore`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/nap/NapRestore.java) refuses the restore, and the panel shows the reason, if: the nap already woke here; the slot holds another nap, or this same nap while it can still wake; the nap's world still exists; or the file or SHA doesn't match.
  - An admin can cancel a restore that is queued, or one the game claimed and never answered. If the original nap still exists on another computer, both copies could wake, so only restore a nap that is really lost.
  - Relay: `nap-restores.js`; game routes `/nap-restore/pending|claim|ack`.

## Soul campfires heal nearby players

A lit soul campfire gives Warmth Of The Fire to hurt players within 2 blocks, on the ground or on the train. It heals 1 heart every 4 seconds, in every dimension ([PR #3453](https://github.com/bh679/dungeon-train-mc/pull/3453)).

Code: `event/SoulCampfireHealEvents`. It scans every 40 ticks of the server's own clock and each scan heals 1 HP, so `SCAN_PERIOD_TICKS` sets the speed. Don't time it with a counter in the level tick event: that runs once per dimension, which made the overworld heal 4 times too fast and the other dimensions not at all.

### Switched off for now

Both rules are still in the code. Set the constant to `true` to bring one back.

- **Placed unlit** (PR #3445, `SoulCampfirePlacement.STARTS_UNLIT`): a soul campfire placed by a Survival or Adventure player lands unlit and has to be lit by hand. Applied by `mixin/CampfirePlacedUnlitMixin`. It shipped in v0.2524.0, so fires placed unlit while it was on stay unlit until lit. On a drifting carriage, lighting alone is not uploaded (`SharedCarriageChangeFilter`), so one lit after placing shows unlit in other worlds.
- **Burning out** (PR #3449, `SoulCampfireBurnout.BURNS_OUT`): a soul campfire goes out, with a hiss and smoke, after healing 15 hearts (30 HP) in total, shared by everyone at the fire. Lighting it again gives a fresh 15 hearts. The total is saved in the campfire's block entity. It was on in v0.2528.0 only; fires that went out then stay out until lit.

## Recipes stay unlocked between runs

[PR #3497](https://github.com/bh679/dungeon-train-mc/pull/3497). Crafting recipes a player unlocks stay in their recipe book for every new run. Vanilla saves the book inside the world, so each new run used to start empty.

- **Where:** `<gameDir>/dungeontrain/stats/<uuid>-recipes.json` (`player/GlobalRecipesKnown`), one file for all difficulties. It only grows; the Video Tools profile reset clears it with advancements.
- **How:** unlocks are saved as they happen, and put back just before the book is sent on joining (`player/RecipeCarryOver`, `mixin/ServerRecipeBookMixin`), with no pop-ups or "new" glow.
- **Free Play, creative and perks test worlds** add nothing, but do get the saved recipes.
- **Older worlds:** a player with no file yet starts it from the first world they open. Other older worlds keep their own book but don't add to the file.
- **Trader asks:** the list of items a player can ask a trader for includes recipes they know, so it starts longer in new runs.

## Selling a renamed item asks first

[PR #3588](https://github.com/bh679/dungeon-train-mc/pull/3588). Taking a villager or wandering trader trade whose payment holds an item the player renamed on an anvil opens a small card over the trade screen: the item and "Sell <name>?" on one row, then **Keep it** / **Sell it**. Hovering the item shows its tooltip; hovering **Sell it** shows the payout in that slot.

- **Who renamed it:** the anvil stamps `dungeontrain:renamed_by` (the renamer's UUID) on the result when the player types a new name, and removes it when the name is cleared (`trader/RenamedItems`, `mixin/AnvilRenamedByMixin`). The mark lives on the item, so it carries across worlds, chests and backups. Names the game gives items (generated gear names, albums) never ask, and nor do items renamed before this was added.
- **What asks:** any take of the trade result (click, shift-click, number key, Q) while a cost slot or DT's extra-cost grid holds an item the same player renamed (`client/trade/RenamedSellPrompt`, `mixin/client/ContainerScreenSellConfirmMixin`, `MerchantScreenSellConfirmMixin`). Esc or the inventory key closes the card and leaves the trade screen open. Client only: **Sell it** sends the ordinary container click.
- **Not covered:** the Broker's consignment listings.

## Photos keep their pictures through a nap

A nap deletes the world, and an Exposure photo only names its picture in its world's store, so carried photos used to wake up blank. *([#2965](https://github.com/bh679/dungeon-train-mc/pull/2965))*

- **What is carried:** every photo in the inventory, offhand, armour, Edible Backpacks slots, stacks, bundles and shulker boxes, plus the run's camera shots on the death photo page. The same applies to Free Play's keep-inventory death (`PendingInventory`) and a difficulty's locker (`LoadoutStore`).
- **How:** before the carry, `compat/photo/album/CarriedPhotos#keep` saves each picture as `<gameDir>/dungeontrain/carried_photos/<hash>.png` and notes the hash (and a non-default palette) in the frame's extra data (`KeptPicture`). The photo keeps its own Exposure id. On login, `CarriedPhotos#lend` writes the picture back into the new world under that id when the world lacks it.
- **Id guard:** Exposure ids are `<name>_<game time>`, and a woken world starts its clock again. `mixin/ExposureIdentifierUniqueIdMixin` adds `_dt<n>` to a new shot whose id the world already holds (`ExposureIdGuard`). A carried photo whose id holds a different picture moves to its kept picture's `dt_album_<hash>` id.
- **Clean-up:** at server start, `CarriedPhotoSweep` deletes kept pictures older than 7 days that no waiting nap, locker or keep-inventory carry names. If one of those can't be read, nothing is deleted.
- **Ride photos:** the ride gallery is copied to `dungeontrain/nap-ride-snapshots/<world>/` when the napped run is left, and put back when the woken world sends `NapWokePacket` (PROTOCOL 229).
- **Older naps:** camera shots whose picture never came are dropped on wake, so the photo page shows no "photo lost" tiles.
- **Not covered:** crash naps (`CrashNapBuilder`) still leave photos blank.

## The echo remembers the whole run through a nap

PlayerMob keeps its record of a life in the world save (`data/playermob_lives.dat`), so a nap used to leave it behind and the echo was made only from what happened after waking. *([#3558](https://github.com/bh679/dungeon-train-mc/pull/3558))*

- **What is carried:** how the player treated PlayerMobs, their reflexes, reading and writing, the animals they tamed and their trades. Crash naps carry it too, as of the last save.
- **How:** `compat/EchoLifeCarry` takes the player's entries out of PlayerMob's saved data, the nap holds them as `echoLife` (`nap/NapSnapshot`), and `PlayerMobLifeBridge#restoreLife` puts them in the new world before login. Other players' records are left alone.
- **Pets:** last-seen times are stored relative to the nap, because the new world's clock starts again.
- **If it can't be read:** a warning is logged and the nap still works, without the record. Naps saved before this wake the same way.

## Animated logo on the main menu and loading screens

The website's twisted-ring logo is drawn live in the game by a core shader (`client/logo/`, `shaders/core/logo_ring`), in a Minecraft item-sprite pixel style. *([#2608](https://github.com/bh679/dungeon-train-mc/pull/2608))*

- **Main menu:** a huge ring turns slowly in the bottom right, over the Live Feed when someone is streaming, otherwise a slideshow of tributed photos credited to their photographer (bundled ride photos when offline).
- **Loading screens:** the progress bar is eight carriages filling in. At 100% a portal opens, the train drives in, and the last four carriages come out of a second portal and circle into the logo, slowing to its speed over 20 s.
- **Setting:** *Main Menu Backdrop* (Dungeon Train settings, General): live + photos (default), photos only, or none, which keeps Minecraft's own panorama. Stored in `dungeontrain-menu-client.toml`.

## Tribute room button on the main menu (PR #3723)

[PR #3723](https://github.com/bh679/dungeon-train-mc/pull/3723). A square button wearing the Dungeon Chest sits right of **New World** on the title screen. One press opens a new world with the player standing in their tribute room, alive and empty handed: no run to play and no death screens first.

- **When it shows:** perks are on, a room is saved for the next run's kind (its difficulty, or Free Play), and no run is waiting to reboard. First-time players and players with "Reboard" on the button never see it. With Shift held and the world-list permission, the cog takes its square.
- **In the room:** the TV shows the perks menu, as there is no death recap. The same now holds for a room a player is put back in after a crash.
- **Leaving:** a tube starts a new run; the pause menu's Main Menu goes back to the title screen. The world the button made is deleted either way.
- **How:** the client sets a one-shot flag (`portal/tribute/PendingMenuVisit`) that the integrated server honours only for a brand-new world. `portal/tribute/TributeMenuVisit` keeps the owner off the train (no placement, intro or starting book) and stands their room through `TributeRoomVisitService#beginFromMenu`, the path that stands a player back in a room after a cut-short visit. If the room cannot stand, the player starts a normal run on the train.

Code: `client/TributeRoomMenuButton`, `client/TributeRoomMenuAccess` (the rule), `client/DevQuickWorldHandler`. Tests: `TributeRoomMenuAccessTest`, `PendingMenuVisitTest`, `TributeRoomStoreHasRoomTest`.

## Loading Changelog: what's new on the loading screen

Options, Dungeon Train, General, **Loading Changelog** picks what the loading screen's story line shows. *([#3604](https://github.com/bh679/dungeon-train-mc/pull/3604), [#3671](https://github.com/bh679/dungeon-train-mc/pull/3671), [#3675](https://github.com/bh679/dungeon-train-mc/pull/3675))*

- **Default:** the usual stories until all 14 have been shown twice on this computer, then the same as On. Stories shown the fewest times come first, so it takes 28 loads. Counts are in `dungeontrain/story-reads.json` (`client/loadingnews/StoryReads`).
- **Regular players:** with more than 60 plays on the relay (all time), every story added over two weeks ago counts as already shown twice, so only the newest are left to show. The game asks once per computer, only with internet consent, and the relay answers yes or no, never the number (`client/loadingnews/RegularPlayer`). With no answer, stories count as normal.
- **Off:** always the stories.
- **On:** each change since the version last played, once, then the stories again.
- **Only:** always the changelog, unseen changes first, then looping.
- **What it remembers:** a change counts as seen once it is on screen, and the next load carries on from there (`dungeontrain/played-versions.json`). A new version drops the unseen ones and starts again from the version just played.
- **Older installs:** Off used to be the default, so a saved Off becomes Default once. An Off chosen after that stays.

## Loading Text Speed

Options, Dungeon Train, General, **Loading Text Speed** sets how fast the loading screen's stories and updates play: 50% to 300% in steps of 25, 100% by default. *([#3760](https://github.com/bh679/dungeon-train-mc/pull/3760))*

- **From the loading screen:** move the mouse over the story or update and a small `− 1× +` fades in below it. Click, or scroll over the text, to go from 0.5× to 3×. It is hidden until the mouse moves, and while an update is paused (`client/loadingnews/SpeedHover`). *([#3788](https://github.com/bh679/dungeon-train-mc/pull/3788))*
- **When it applies:** right away, without moving the line on screen. Text runs on its own clock, real time × speed (`client/loadingnews/LoadingTextClock`). Saved as `loadingTextSpeedPercent` in the client config.
- **The wait:** the screen stays until the text finishes once the world is ready, so slower text can mean a longer wait. Space skips it.

## End exit portal returns you to the train

**Since:** v0.924.0 ([PR #1473](https://github.com/bh679/dungeon-train-mc/pull/1473))

Beat the Ender Dragon and drop into the exit portal and you land **back on the train** — front flatbed of the world's starting-dimension train, facing along the track, inventory intact, with the same deck hold the login placement uses — instead of vanilla's bed / world spawn in an empty Overworld. Handled in [`RespawnDimensionEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RespawnDimensionEvents.java), which hooks both ways vanilla 1.21.1 leaves the End: the first exit (credits → `PlayerRespawnEvent.isEndConquered()`) and every later one (a plain dimension change → `PlayerChangedDimensionEvent`, gated on a real portal transit so DT's own End→Overworld teleports — login placement, the rolled respawn, `/dtp` — don't bounce the player back). In an End-start world this returns you to the End train.

## Nether portals travel along the ride

A lit Nether portal on the overworld ride is a portal **along the track**, not a door to the real Nether dimension. Step in and, after the normal few seconds and the usual Nether-portal loading screen, you step out of another portal in a band's **core**: from the first overworld stretch you reach the first Nether band; from any later non-Nether band you go *back* to the previous Nether; from inside a Nether band you go back to the band just before it. You land the same proportion of the way through the destination as you were through the band you left, and new exit portals are built 48 blocks off the side of the track so they never sit on the rails or in a tunnel. Each trip pairs its two frames ([`NetherPortalLinks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/world/NetherPortalLinks.java)), so re-entering either end returns you to the other exactly, like a vanilla pair — the only way a portal standing in a transition is ever reached. Everything is vanilla's own machinery: a mixin at the head of `NetherPortalBlock#getPortalDestination` hands vanilla a same-level transition built by its own exit-portal search ([`NetherPortalBandJump`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/NetherPortalBandJump.java), target math in [`NetherPortalJump`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/NetherPortalJump.java)); timing, cooldown, sound and chunk ticket are untouched, the train stays where it is and nothing is said in chat. Portals in other dimensions, and anything that is not a player, stay vanilla. Toggle with `netherPortalBandJump` (common config, default on). *(v0.1200.0, [#1897](https://github.com/bh679/dungeon-train-mc/pull/1897))* Since v0.1203.0 ([#1904](https://github.com/bh679/dungeon-train-mc/pull/1904)) a trip into a Nether band counts as the real thing for advancements — **We Need to Go Deeper** and the Nether tab open just as they would through a real portal.


### Portals built on the train

**Since:** [PR #2508](https://github.com/bh679/dungeon-train-mc/pull/2508)

A frame built on a carriage moves with the train, so where it leads is worked out on each trip, from where the train is at that moment. Inside a Nether **core** it leads to the band before that Nether, and all looks of one Nether count as one band. Anywhere else, including the fades at a Nether's edges, it leads into a Nether core by the usual rules.

The exit portal of such a trip leads **back to the frame**, wherever the train has got to. [`TrainFrameReturns`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/TrainFrameReturns.java) lands the player in the frame, waking the carriage first if it has unloaded (the player waits in the exit portal for up to 10 seconds, and walking out cancels). Anyone who steps into that exit goes back, not only the player who built the frame. If the frame is broken, the carriage is gone or the server has restarted, the exit behaves like any other portal. The record is held in memory only, because trains do not survive a restart.

Exit portals in a Nether or Deeper Dark core stay under its roof, and a portal copied into a dimensional carriage's twin room is never used as an exit ([`PortalForcerRoofCapMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/PortalForcerRoofCapMixin.java)).


## Frostbite in the End deep down the line

**Since:** v0.1409.0 ([PR #2187](https://github.com/bh679/dungeon-train-mc/pull/2187))

From the second cycle on, the End band's sky is bitterly cold: anyone outdoors, on the train or off it, freezes the way powder snow freezes them. [`EndFrostbite`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/wind/EndFrostbite.java) drives vanilla's `ticksFrozen`, so the frost overlay, the slowness and the freeze damage once fully frozen are all vanilla's and sync to the client on their own. Leather armour slows the frost rather than stopping it ([PR #2190](https://github.com/bh679/dungeon-train-mc/pull/2190)): each piece in `#minecraft:freeze_immune_wearables` doubles the time to freeze (1, 2, 4, 8, 16x for 0 to 4 pieces). Vanilla's `canFreeze()` is false with any leather on and gates its own fully-frozen hit, so `EndFrostbite.hurtIfVanillaWont` deals that hit on the same 40-tick cadence only when vanilla won't; powder snow is untouched. The pace ramps with the distance travelled: 30 s on the roof to freeze solid where the cold first appears, and the gap to powder snow's 7 s halves every cycle (one `WorldGenCycle.period()`) without ever closing. Fractional rates are applied with a stateless step on the level's game time, so there is no per-player state. Shelter on the train is stricter than the wind's: `TrainExposure.enclosed` needs solid carriage blocks within 8 along both axes at foot and head height, within 8 overhead and within 6 underfoot, all read from the carriage's own plot. Flatbeds, coupling pads, open roofs, doorways and tunnels all leave you in the cold; the first cycle never freezes, and the End-sky fade at the band's edges nets a thaw below about two-thirds sky.

The Speedster perk Wind Resistance ([PR #3075](https://github.com/bh679/dungeon-train-mc/pull/3075)) slows the frost too: the net frost gain (not vanilla's thaw add-back) is multiplied by `SpeedsterPerks.windFactor`, the same 0.9 per rank that cuts the wind's push, so the time to freeze is divided by it. It stacks with leather, and the perk card shows it as the `end_frost` stat. Perks are still test-world only (`PerksGate`).

**Off the train** ([PR #3631](https://github.com/bh679/dungeon-train-mc/pull/3631)): the frost used to stop a block or so from a carriage; it now covers all the land, bridges and air under the End sky. Anyone not over a carriage deck is warm only if [`WorldShelter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/wind/WorldShelter.java) finds a roof within 32 blocks overhead and walls in at least 6 of 8 directions within 12 blocks, at foot and head height. That covers End cities, village houses, player huts, caves and lidded holes, and leaves room for a doorway or a straight tunnel; trees, overhangs and low-sided bridges stay cold. It reads blocks rather than structure records because the End bands copied from the real End carry none. Rooms wider than about 24 blocks read as outdoors.


## Late-run phantoms

**Since:** v0.1779.0 ([PR #2615](https://github.com/bh679/dungeon-train-mc/pull/2615))

From the second cycle on, phantoms come for riders whether or not they have slept. [`LatePhantomSpawner`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LatePhantomSpawner.java) rolls each survival player every 30 s once they are past the second cycle's start (`WorldGenCycle.worldXOfBase(1, 0)`, X 101,762 with the default order); the whole first cycle, Far Lands included, has none. Vanilla's own rules apply otherwise: at or above sea level, able to see the sky, the group appearing 20 to 34 blocks overhead. The curve ([`LatePhantomRate`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/spawn/LatePhantomRate.java)) is keyed to blocks past the start, one step per 200 blocks: the night chance climbs from 15% to 90% over 150 steps (30,000 blocks), the group from 1 to 4 phantoms (+1 every 40 steps), and the spawner backs off at 6 tagged phantoms within 48 blocks. By day the chance is a quarter and the group wears infinite Fire Resistance. Past the top of the curve each phantom also rolls potion effects off the same curve as every other mob, its effect level counting one per step from there (`DifficultyApplier.applyEffectsAtLevel`).

No late phantoms under the End/void or Nether sky box (vanilla has none in either dimension), read from [`BandSky`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/BandSky.java), the same End/Nether sky intensities the client sky and the train wind use (refused at 0.5 or above); none in a dimensional carriage (`PortalTwinSpace.isInside`, `PortalCarriageEvents.isInsidePortalStructure`, for the player and the spawn point) and none spawned inside a carriage box. Roofed stretches (upside-down lid, stacks, the sunk approach) fall out of the sky test. Vanilla insomnia phantoms are untouched and still come on top. Every check logs at DEBUG with its chance or the rule that refused it.

### Phantom Skies effect

While late-run phantoms can spawn on you, a **Phantom Skies** effect shows, with the Phantom Membrane as its icon ([PR #3797](https://github.com/bh679/dungeon-train-mc/pull/3797)). It goes about 2 seconds after you're safe. The effect and the spawner ask the same rule ([`LatePhantomSpawner.canSpawnOn`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LatePhantomSpawner.java)), so they always agree.

The inside of a carriage counts as cover, open-topped ones included: no late phantoms spawn on you there. On a roof, a flatbed or a coupling pad they do. None spawn in Peaceful. Phantoms already in the air stay when you go inside.

## Structures and native mobs in the BetterEnd band

[PR #2494](https://github.com/bh679/dungeon-train-mc/pull/2494). The BetterEnd End band builds the real End's structures and spawns its native mobs.

- **Structures:** [`EndBandStructures`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/EndBandStructures.java) works out starts from the End's own structure sets, so a sampled chunk gets its bridges, small islands, lakes, mountains, ice stars, giant glowshrooms, sulphuric caves, villages and End cities. Eternal portals are left out.
- **Entities:** shulkers and other structure entities move to the display world with their blocks. Any that land in the band's fade or the train's reserved space are dropped.
- **Height:** BetterEnd samples copy up to the End's ceiling, so tall structures and high islands are not cut off.
- **Mobs:** [`EndBandSpawnRules`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/EndBandSpawnRules.java) admits whatever a column's biome lists. Endermen and shadow walkers ignore the overworld's sky light where block light is 0, because the real End has no sky. Vanilla End columns keep their endermen-only rule.
- **Off switch:** `endBandStructures` in the common config, default on. It affects newly generated chunks only.
- **Limits:** generated structures carry no structure records, so `/locate` and structure-based advancements do not see them.


## Waiting for a portal's exit to load

[PR #2513](https://github.com/bh679/dungeon-train-mc/pull/2513). A Nether or Otherside portal trip on the ride doesn't generate its exit on the server thread. If the chunks within 20 blocks of the exit aren't loaded, [`PortalExitWait`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalExitWait.java) asks for them in the background, keeps the player in the portal, and reruns the trip once they're ready.

- **Why:** the worst measured trip froze the server for 71.8 s and dropped the client. With the wait on, the same trip took 3.7 s and the server kept running.
- **Cancelling:** stepping out cancels, and stepping back in resumes. On a frame built on a carriage, only sideways or vertical movement counts as stepping out, because the train carries the player along the track.
- **Timeout:** a wait gives up after 60 s. The chunks keep generating, so the next try carries on from there.
- **Untested:** a frame on a moving carriage, and multiplayer.

## End gateways on the ride

[PR #2510](https://github.com/bh679/dungeon-train-mc/pull/2510). An End gateway in the overworld dimension leads back along the track instead of to the exit it generated with (`100 50 0`, near the ride's start). Keep this out of public text: the changelog only says "Exploration fix".

- **Destination:** the same relative spot in the core of the overworld band before the End: WWOO on Lap 1, the Lost City on Lap 2 (`NetherPortalJump#previousOverworldX`). The End's disintegrating edge counts with the End, and stretches under 1,000 blocks are passed over.
- **Pairs:** the far end is a vanilla gateway beside the track. Both ends stay paired in `dungeontrain_end_gateway_links`, so each returns to the other. A gateway within 16 blocks of the far end is reused.
- **Travellers:** players and a player's ender pearl. Mobs and items stay put. The opening is one block high, as in vanilla, so getting in takes a pearl or elytra.
- **Generation:** the far end generates in the background, because doing it on the server thread stalled the server for 28 to 49 s and timed a client out. The player waits above the train's height behind the loading screen, and `EndGatewayArrivals` builds the gateway and sets them down when the chunks are ready.
- **Untouched:** the real End dimension, worlds without the train, and `netherPortalBandJump` off.

## Structures and time of day in the Biomes O' Plenty End band

[PR #2505](https://github.com/bh679/dungeon-train-mc/pull/2505). The Biomes O' Plenty End band builds rare End cities, and its endermen ignore time of day.

- **End cities:** a BoP pass reads starts through its own generator and structure sets. Only `minecraft` and `biomesoplenty` structures are built, because BetterEnd's also list vanilla End biomes. Cities use the vanilla End band's placement (`dungeontrain:end_city`: spacing 40, 1 in 5 kept), so most passes through the stretch show none. The `endBandStructures` switch covers this band too.
- **Height:** BoP samples copy up to the End's ceiling, as BetterEnd samples do.
- **`end_corruption`:** [`BopEndBiomeWeights`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/BopEndBiomeWeights.java) lowers it from about 11% of the highlands zone to about 1%. The other zones are unchanged. Already generated chunks keep their blocks, but their biome label may no longer match them.
- **Time of day:** the real End has none, so in BoP and BetterEnd columns the sky stops counting for endermen. [`EndBandSpawnRules`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/EndBandSpawnRules.java) lets them spawn wherever block light is 0, and [`EnderManEndBandMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/EnderManEndBandMixin.java) stops them teleporting away in the sun or despawning faster in bright light. The vanilla End band keeps vanilla's rules.
- **Mobs:** BoP's End biomes list no mobs, so endermen spawn only from the vanilla patches, and a BoP column admits nothing else.

## Old-version bands wear that version's textures

([PR #3743](https://github.com/bh679/dungeon-train-mc/pull/3743)) In the legacy bands, blocks are drawn with the textures of the Minecraft version the band comes from. The blocks are unchanged; only the look differs, and only in the world of that band.

| Band | Build |
|---|---|
| Beta, Far Lands, Skylands | Beta 1.7.3 |
| Alpha | Alpha 1.1.2_01 |
| Infdev, Indev floating | Infdev 20100618 (Mojang hosts no Indev build) |
| Classic | Classic 0.30 |
| Caves of Chaos | 1.12.2 |

Amplified, Superflat, Void and Lost City stay modern.

- **Download.** Only with internet consent. [`OldTextureDownload`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/oldtextures/OldTextureDownload.java) fetches each build from Mojang's own servers at a SHA-1 pinned address, checks the hash in memory, cuts out the pictures and drops the rest. No `.jar` is written to disk and nothing of Mojang's ships in our jar.
- **Tables.** `assets/dungeontrain/old_textures/<era>.json` maps a modern texture name to a tile of the old `terrain.png`, or to a 1.12 file name. A block the old version never had has no row and stays modern.
- **Pack.** The cut pictures live in `<game dir>/dungeontrain/old_textures`, a hidden always-on resource pack ([`OldTexturePack`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/oldtextures/OldTexturePack.java)). Textures fetched this session show from the next resource load, in practice the next launch. Delete the folder to fetch again.
- **Swap.** [`OldVersionTextures`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/oldtextures/OldVersionTextures.java) is called from the same two meshing mixins as the upside-down flip (vanilla and Sodium). The era of a block is `LegacyBands.kindOfChunk`, the same per-chunk answer the terrain uses, so the look changes on hard chunk edges exactly where the terrain does.
- **Never swapped:** the train (Sable sub-level blocks) and dimensional rooms and hallways (twin space). The track is world blocks, so it does change. Water, lava, chests, signs and mobs stay modern.
- **Tint.** Alpha, Infdev and Classic painted grass and leaves green themselves, so their biome tint is dropped. Beta keeps biome tint.
- No consent, offline or first launch: modern textures everywhere.

## Comets in the spheres band

v0.1579.0 ([PR #2365](https://github.com/bh679/dungeon-train-mc/pull/2365)). Over the spheres band's void, comets fall on the train. A comet is a full-bright magma block that spins on its own tilted axis and trails flame and sparks. It roars louder as it nears, explodes on whatever it meets (carriage or sphere, power 3, with fire), and shakes the screen and rolls thunder when it lands close.

- **Showers carry every strike.** [`CometShowers`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/CometShowers.java) runs at most one shower per train. The far sky fills with comets all falling one way, then its strikes come down along that line one at a time: each launches only once the last has landed. The sky stays full a while after the last strike. [`CometShowerPlan`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/CometShowerPlan.java) sizes them by depth:

  | Where | Strikes / min | Strikes per shower | Gap | Speed | A shower about every |
  |---|---|---|---|---|---|
  | Cycle 0 (from the void sky) | 0.05 to 1 | 1 to 2 | 8 s | x1 | 20 min to 2 min |
  | Cycle 1 | 4 | 3 | 4 s | x1.5 | 45 s |
  | Cycle 2 | 8 | 6 | 3 s | x2 | 45 s |
  | Cycle 3 on | 10 | 8 | 2.5 s | x2.5 | 48 s |

- **Near misses** ([`SpheresComets.nearMissChancePerTick`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SpheresComets.java)) fall at random only while no shower is on, beside, over or ahead of the train. One that falls past the train is dropped by the server and flown on into the abyss by the client.
- **Client-drawn.** The server sends launch / landed / ended (`CometPacket`) and shower start (`CometShowerPacket`); `ClientComets` flies each comet from its start and velocity. `CometSound` layers three vanilla loops whose volume we set ourselves (Ambient slider); `CometShake` scales by the Distortion Effects slider, with thunder on the Weather slider.
- **Lingering tail.** ([PR #3426](https://github.com/bh679/dungeon-train-mc/pull/3426)) When a comet hits the train, the flame and spark particles it left fade 5x slower, about 17 seconds instead of 3.5. `CometPacket` carries `hitTrain`, and `CometTail` scales each particle's age and lifetime by 5. Comets that hit a sphere, miss or burn out fade as before.
- **Distant comets** (`DistantComets`) are purely visual and client-only: a spinning magma head of mixed size plus one additive streak, pinned to the sky around the camera, growing in, and falling out of sight. Two per real comet in cycle 0, three after; during a shower they come one a second, parallel to its strikes and as fast, in place of the usual ones.
- **Debug:** `/dungeontrain debug comet [aimed|miss|ahead|shower]` reports the comet rate where you stand, or launches one or a shower at the nearest train.

Overworld only, and skipped for players in a dimensional carriage. Protocol 169.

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

Editor blocks that stand in for "whatever this stage is built from" — ten most-used solid slots, stairs/slabs/button/plate, a 13-block wood set and a 28-block stone set — and are swapped for the stage's real blocks when the carriage spawns, so one build serves every stage. Each stage's answers are baked into `stages.json`; the Stage Palette panel (families × block types) shows them per stage and lets you override any slot or lock the wood/stone family from a held block. In the editor the blocks render as the selected stage's target with their own tile ghosted over. Since v0.1046.0 the stage fence and stage stone walls carry the vanilla `wooden_fences` / `walls` tags, so they join each other (and vanilla fences/walls) in the editor and on the train.

The **Stage Pedestal** ([PR #3509](https://github.com/bh679/dungeon-train-mc/pull/3509)) becomes the pedestal that suits the stage's stone or wood, and holds one item of loot. See [Stage Pedestal](Feature-Stage-Placeholder-Blocks#stage-pedestal).

The **Stage Chair, Stool, Bar Stool and Shelf** ([PR #3599](https://github.com/bh679/dungeon-train-mc/pull/3599)) become BetterNether / BetterEnd furniture and a VanillaBackport shelf in the stage's wood, in every stage. See [Stage furniture and shelf](Feature-Stage-Placeholder-Blocks#stage-furniture-and-shelf).

→ [Read more](Feature-Stage-Placeholder-Blocks)

## [Track Stage blocks](Feature-Stage-Placeholder-Blocks#track-stage-blocks)

**Since:** next release ([PR #3063](https://github.com/bh679/dungeon-train-mc/pull/3063))

A second set of the 69 stage placeholder blocks (`dungeontrain:trackstage_*`, amber rail stripe on every tile) for track, pillar, stairs and tunnel templates. They resolve by **track band**, not carriage stage: Default, Nether and Deeper Dark, the same bands where the tracks and tunnels change look. Each band has its own palette in `data/dungeontrain/track_stages.json`, baked from that band's templates. The **Track Stage Blocks** creative tab shows only while the editor is on Tracks & Tunnels, and there the Stages tab lists the three bands to edit. Both stage block tabs list the numbered blocks last.

→ [Read more](Feature-Stage-Placeholder-Blocks#track-stage-blocks)

## Dungeon Train flags

**Since:** next release ([PR #2749](https://github.com/bh679/dungeon-train-mc/pull/2749))

Eight editor-only placeholder blocks, **Dungeon Train Flag 1 to 8** (`dungeontrain:flag_1`…`flag_8`, wall forms `wall_flag_N`, one item each, at the end of the Stage Blocks tab). Put one in a template, either standing or on a wall, and when the room rolls it becomes a vanilla banner, named "Dungeon Train", showing one of 34 Dungeon Train logo designs made only from vanilla patterns and dyes (`data/dungeontrain/flag_designs.json`).
- **One design per number:** every copy of Flag N in the same roll shows the same design, and Flags 1 to 8 never share one.
- **Roll key:** a train carriage rolls by world seed + carriage index, so its shell, parts, contents and variant cells agree, and rebuilding it keeps its flags. A portal room and all its copies share a key from its pair. The editor's Test rolls fresh on every reseed.
- **Editor plots keep them:** flags stay placeholders there, so saving keeps them.
- **Breaking one:** drops the banner with its design and name.
- **Variants:** flags work as variant options too. A lock group picks the same slot, so a pair can share Flag 1 or show two different numbers.
- **In bundled content:**
  - shop: Flag 1 at weight 3.
  - dressing room: Flag 1 on all four banners, plus Flags 2/3 and 4/5.
- **Code:** `block/flag/FlagRoll` (design pick), `FlagPlaceholders` (swap), and `train/FlagPlaceholderProcessor`. Placeholder art comes from `scripts/flags/build-placeholder-assets.py`.

## Cushions in block variants

**Since:** v0.2781.0 ([PR #3708](https://github.com/bh679/dungeon-train-mc/pull/3708))

Cushions are entities with no spawn egg, so their own item adds them: hold a cushion and Z + right-click a block to add a **cushion** row to that cell (nothing is placed in the plot). It spawns like a mob row.

- **Colours:** a white cushion row has the same **Colours** pill as a white bed (16 swatches, one colour rolled per cushion), plus a **Stage** row with **1** and **2**: the stage's accent and second accent, the colours stage glass uses. Other cushion colours stay as added.
- **Stage Cushions:** **Stage Cushion (Primary)** and **(Secondary)**, at the end of the furniture row in the Stage Blocks tab, are editor items that add a cushion row set to that stage colour. They are not placeable blocks.
- **On the train:** cushions a carriage spawns are carried with it and keep their footing while it moves; players can sit on them. A cushion a player places on a carriage by hand is not carried and pops off.
- **Saved as:** `{"entity": "minecraft:cushion", "colours": ["red", "blue", "stage_primary"]}` (fixed colours keep `"nbt": "{color:\"red\"}"`).
- **Code:** `editor/VariantCushions`, `editor/VariantBedColours` (stage bits), `item/StageCushionItem`, `train/TrainStaticContentsCarrier`.

## Signs in block variants

**Since:** next release ([PR #2840](https://github.com/bh679/dungeon-train-mc/pull/2840), lock in [PR #2848](https://github.com/bh679/dungeon-train-mc/pull/2848))

A sign can be one of a variant cell's block options. A sign row in the Z menu has a **Sign** pill that opens a popup. Its top row is three icons: **🔒 lock**, **honeycomb** (wax toggle) and **book & quill** (edit text).

- **Lock:** every sign row of the cell copies this one's mount (or Auto), facing/rotation, text, colour, glow and wax, keeping its own wood. While locked, an edit to any of them reaches them all, signs added later join the lock, the Text row is hidden and the row pill reads *Locked*. Unlocking keeps every row as it is, text still shared. A wood with no block for the locked mount keeps its own mount.
- **Mount:** Wall, Standing, Hanging, Wall hang (the four sign blocks of the row's wood), or **Auto**, which picks one at spawn from the blocks around it: a wall behind, then a ceiling, then a side bracket, else standing. Auto is offered only on carriage, whole, contents, part and portal-room plots, the ones whose placer runs the post-overlay pass.
- **Text:** *Same in cell* writes one text into every sign row of the cell (signs added later join it), or *Own* for each row's own text.
- **Wax (honeycomb):** on by default for new sign rows, so passengers can't rewrite them.
- **Edit text (book & quill):** front and back, four lines each, dye colour and glow. Lines are held to the narrowest sign they can land on (a hanging sign's lines are narrower).

The text lives in the row's existing `nbt`, in vanilla sign format, so every placer stamps it. Auto and shared are one additive sidecar field, `"sign"` (a comma list of `auto`, `shared`, `locked`), left out when unset; older templates load and re-save unchanged.

- **Code:** `editor/SignVariants` (mounts, text, Auto rule), `SignRowEdits` (menu edits, lock), `SignMountPass` (Auto at spawn, via `ConnectPass.note`), `client/menu/blockvariant/SignPopupLayout` and `SignTextScreen`.

## Seasonal carriages (date periods)

**Since:** next release ([PR #2831](https://github.com/bh679/dungeon-train-mc/pull/2831))

Any template with a spawn gate can be locked to one or more of 22 festivals. It then spawns only while one of them is on; with none picked it spawns all year.
- **Periods:**
  - New Year, Lunar New Year, Valentine's Day, Carnival, Holi, Nowruz, Eid al-Fitr, Passover, Easter, Songkran
  - Vesak, Eid al-Adha, Matariki, Obon
  - Rosh Hashanah, Mid-Autumn Festival, Halloween, Day of the Dead, Diwali, Hanukkah, Christmas, Kwanzaa
- **When they fall:** `data/dungeontrain/date_periods.json` holds three kinds of rule:
  - fixed month-days, which may wrap the year end;
  - days counted from Western Easter (computed each year);
  - a per-year table of main days for lunar and lunisolar festivals, verified for 2026 to 2036.

  A year missing from the table switches that festival off and logs a warning. Vesak is published only to 2027.
- **Hard gate:** no empty-pool fallback lets an out-of-season template in. The one exception is a slot where every candidate is out of season.
- **"Today":** the server's own date, read once at server start, so a world running past midnight keeps its picks.
- **Stages:** a Stage-linked template keeps its own dates. A group member inherits its template's dates.
- **Editor:**
  - The data sheet has a **Dates** line, and the settings page a **Dates** button. Both open a tick-box picker grouped by months, showing each festival's next window.
  - Commands: `… period <template> <id> on|off` and `… period <template> clear`.
  - Saved as `"periods": [...]` in the kind's `weights.json`.
- **Dev:** `/dungeontrain debug date <yyyy-mm-dd|clear>` fakes the date. `/dungeontrain debug date-periods` lists the periods on and each dated room's share of the draw.
- **Code:** `template/dateperiod/` (`DatePeriods`, `DateToday`, `Easter`) and `TemplateGate#periods`.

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

## Decorated pots, goat horn sounds and random variant placeholders

1 in 80 vanilla decorated pots that DT fills with loot is built with sherd art: one random sherd (of the 23 in `minecraft:decorated_pot_sherds`) on a random side, then a 1 in 10 chance of each further side, stopping at the first miss, each repeating the previous sherd half the time. About 1 pot in 800 shows two sides, 1 in 8,000 three. The roll is seeded per pot without the difficulty index, so a pot looks the same on every re-roll; a template pot that already carries sherds keeps them, and Gloomslate Pots are skipped (`editor/RandomVariantLoot#decoratePot`, hooked in `ContainerContentsRoller`'s pot path).

Goat horns from loot always carry an instrument now: a loot entry can't store one, so plain `minecraft:goat_horn` entries get a random sound from `minecraft:goat_horns` when the chest rolls. Two placeholders join `random_potion` for authors: **Random Pottery Sherd** (`dungeontrain:random_pottery_sherd`, any sherd, count kept) and **Random Goat Horn** (`dungeontrain:random_goat_horn`). Both sit in the creative tab after Random Bad Potion; `prefabs/loot/goat.json` carries one Random Goat Horn at weight 1. Shipped in #2637.

## Record Deaths: your death cinematic as a video

**Since:** v0.1944.0 ([PR #2799](https://github.com/bh679/dungeon-train-mc/pull/2799))

Opt-in, off by default: **Options › Dungeon Train › General › Record Deaths**. While on and in a world, the client grabs the finished frame (HUD included, exactly what the player sees) at 1280×720, 30 fps, and encodes it with the game's sound into an in-memory MPEG-TS ring that keeps only the last ~9 s. Nothing reaches disk while you are alive.

- **On death** (`DeathMomentScreen` opening) the ring stops trimming. About 1 s later the last ~5.5 s are cut into a short silent clip that loops behind the first death page, the same backdrop a Live Eye streamer gets (`LiveDeathClip.offerLocal`; a streamer's own broadcast clip still wins and is the only one uploaded).
- **When the cinematic ends** (any way out: hand-over, skip, disconnect) the whole recording, 8 s before the death plus the cinematic, is remuxed to `dungeontrain/death-videos/death-<date>_<time>.mp4`, and chat shows "Death video saved" with the file name as a link. Quitting the game mid-cinematic keeps the raw `.ts` instead.
- Sound comes through the Live Feed's audio mirror, now shared by a ref count and `MirrorMixBus`, so a stream and the recorder both hear the game. It follows the stream's sound rules (not the player's own sliders; unapproved sounds left out). The stream's "is live" name pill is left out of the picture.
- Needs ffmpeg (the Live Feed's); turning the setting on starts its setup when missing. Videos are local only, never uploaded, never deleted, and kept out of Dungeon Backup archives.
- Costs about one CPU core for the always-on encoder while enabled.

Code: `client/live/deathrec/` (`DeathRecorder`, `DeathRecEncoder`, `DeathRecRing`, `DeathVideoSaver`, `DeathScreenClip`); config `deathRecording.enabled` in `dungeontrain-client.toml`.

## Clean HUD for filming (PR #3527)

Press **U** (rebindable, Dungeon Train category) to clear the screen for a shot and keep the hotbar. Press it again to bring everything back. It is also listed on the Video Tools page.

- **Hidden:** chat, the dev read-out, F3 and the F3+4 / F3+5 / F3+8 panels, toasts and advancement plaques, Jade's box, and the Free Play and Test effect icons.
- **Kept:** hotbar, held item, crosshair, hearts, hunger, XP, boss bars, titles, action bar and every other effect icon.
- Opening chat still shows it. Popups that arrive while it is on are dropped; the advancements still count.
- Client only and never saved: it turns off on leaving the world, and does not affect Free Play.

Code: `client/videotools/CleanHud`. Advancement Plaques queues its toasts without firing `ToastAddEvent`, so those are stopped in `ClientAdvancementsCardGateMixin`.

## A gentler first run: echoes at Diff-Level 1, drifting carriages at Diff-Level 2

> Added in v0.2354.0 ([#3272](https://github.com/bh679/dungeon-train-mc/pull/3272))

A player who has never reached **Diff-Level 1** meets no PlayerMobs: no train group spawns (so none from behind either) and no PlayerMob cells in carriage or room variants. Until they first reach **Diff-Level 2**, nothing becomes drifting: no shared slot, Group carriage or dimensional room is leased or registered fresh (no Drifting effect, no upload), and a Drifting Engine Block doesn't convert a carriage. Builds already drifting in a world keep drifting. Death Note echoes and dev commands are not gated.

Each unlock is reached once and kept for every later run (a new world each time). [`difficulty/ProgressionUnlocks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProgressionUnlocks.java) saves it outside the world through `OneOffRewardMarkers` (`<gameDir>/dungeontrain/user/rewards/<uuid>.properties`, keys `playermobs_unlocked` and `drifting_unlocked`), reads it at login, and records it from `BoardingProgressEvents`. One unlocked player online unlocks both for the whole train. With nobody online, a singleplayer world checks its owner's saved unlock (the first train is built before the owner logs in); a dedicated server stays locked until someone joins. The drift gate is `SharedCarriageGate.canDriftNow()`. Delete the properties file to lock a player again.

## Echo Preview: the echo page on the death screen

**Since:** v0.1903.0 ([PR #2751](https://github.com/bh679/dungeon-train-mc/pull/2751)); Reading and Trading corners since v0.1917.0 ([PR #2768](https://github.com/bh679/dungeon-train-mc/pull/2768))

A singleplayer death screen page, **the echo** ("Who did you leave behind?"), sits right after the cargo page. On the left, always in view, the echo itself stands under an in-game "Echo of <name>" tag, acting out its personality at a tempo set by its reaction speed. On the right, two tabs:

- **Statistics:** "Personality:" with PlayerMob's spawn-egg words on two axes (friendliness, then fight: *Friendly, Shy*, *Very Skeptical, Very Aggressive*), or *Passive* when both sit at 4 to 6. Three minimal bars for fight / flight, friendliness and reaction speed, each score worded by one of three words picked at random when the page opens. A radar graph of eight corners: the six reaction skills (Melee, Ranged, Blocking, Placing, Movement, Quickswap), then **Reading** (book) and **Trading** (emerald); hover an icon for its score. It is raised level with the personality row when the name leaves room. Reading averages PlayerMob's `Reading` (how often books were opened) and `ReadingFocus` (how long they were read), then adds half the `Writing` score, capped at 10 (`EchoSummaryReader#readingCorner`). Trading is PlayerMob's `Shopping` score (the share of villagers met that were traded with). Both are read as plain snapshot NBT, so an echo from an older PlayerMob shows them at 0. "carriage: #" (the fall page's count) under the echo's feet.
- **Inventory:** armour slots left of the echo, offhand right, the HUD armour bar under its feet (hover for points), a 3x3 grid (main hand first, then the backpack) and an item details panel (hovered item, else the clicked one).

How it works: `echo/EchoSummaryReader` reads the player's last `GlobalLifeStore` record (PlayerMob writes it at the head of `ServerPlayer.die`, before DT's death handler), builds a throwaway ghost for appearance and gear, and loads `DispositionTraits` for the traits and per-channel reaction speeds. `DeathStatsPacket` carries it as an optional `EchoSummary` (nap and logout send none). Reaction scores are PlayerMob's `ReflexTally`, which starts from a prior of 0, so a short life reads slow with a near-empty hexagon; creative players are never scored. Client side lives in `client/deathpages/EchoPage` and its tabs.

## Echo drops credit their player

**Since:** v0.1081.0 ([PR #1733](https://github.com/bh679/dungeon-train-mc/pull/1733))

When an echo lets go of a non-stackable item — gear it had equipped when it died, a piece it dropped while swapping to better gear, or a gift — the item's lore gains a line naming the player the echo came from, in AIN's "Crafted by" colour. Wording follows how the item left: a player kill draws Grim phrases (*"Pried from the hands of …"*), any other death Wistful ones (*"Still warm from …"*), a gift Gift ones (*"A gift from …"*), with Plain and Heroic phrases always possible; the name reads as *the echo of X*, *X's echo*, *X*, *the ghost of X* or *something that looked like X*. Lore never grows past four lines — a new credit replaces the oldest earlier echo credit, else the last line — and each player's echoes credit an item at most once (`CUSTOM_DATA.dungeontrain_echo_credits`). Stackables, backpack loot spilled on death and plain PlayerMobs are untouched. Hooked at `Entity.spawnAtLocation` (`echo/EchoDropCredit`); off-switch `echoDropCredit` in the common config.

## Gear remembers where it came from (Shift)

**Since:** v0.1771.0 ([PR #2607](https://github.com/bh679/dungeon-train-mc/pull/2607))

Holding Shift over armour, a weapon, a tool, a shield, elytra or a rare vault find (heavy core, spawn eggs) adds a dark grey section at the foot of its tooltip. Nothing shows without Shift, and nothing hints at it.

- **Who:** `Found by X`, `Made by X` or `Bought by X`. A craft that AdventureItemNames already credited ("Crafted with Love by X") shows only the date.
- **When:** the real-world day it was first held, in the viewer's language.
- **Vault number:** `Vault find #N` for ominous and green vault finds, and for tridents from plain trial vaults.
- **Echo drop number:** `Echo drop #N` on gear an echo dropped: which drop of that echo it came from, counted on the relay across all players. Gear dropped again gets a new number; no relay answer means no number. Not on gifts, stackable items or items inside a box. *([#3643](https://github.com/bh679/dungeon-train-mc/pull/3643))*
- **Carriage:** the [carriage id](Development#carriage-ids-v017680) of the carriage it was rolled in, when it was rolled in one.
- **Older items:** gear that reaches a player without having been marked as new (owned before this update, or from `/give` or creative) gets one of 14 lines such as *"Older than the train's ledger. / First entry: Alex."*, picked at random.
- **Fair play mark:** an item the game has marked for fair play shows it at the top of this section, on any item (since v0.2244.0, [PR #3142](https://github.com/bh679/dungeon-train-mc/pull/3142)). The mark stays with the item and is never shown without Shift.

How it works: items are marked `fresh` where they come into being (carriage rolls inside `ProvenanceScope`, vault rewards, any loot table via `FreshLootModifier`, mob drops, crafts, trades). The first real player to hold one is written in once a second by `ProvenanceSweep`. Everything lives in `CUSTOM_DATA.dungeontrain_provenance`; `client/ProvenanceTooltip` only reads it.

## Note echoes wear their author's skin

**Since:** v0.1577.0 ([PR #2388](https://github.com/bh679/dungeon-train-mc/pull/2388))

The echo a Love Note or a Death Note sends now arrives wearing its author's real skin and arm model, not the default skin their UUID happens to map to. When the author dies, `event/AuthorSkinCapture` reads the skin texture URL + `slim`/`wide` model off their authenticated profile (no network — the same read PlayerMob's own reincarnation does) and `DeathNoteEvents` sends it as the note's `authorSkinRef` (`narrative/AuthorSkinRef`, `slim;<url>` / `wide;<url>`; the relay field already existed). `DeathNoteEchoSpawner.bakeSkin` then puts that URL into the echo's `SourceProfileSkin` ref and sets the slim flag. A note with no captured skin — uploaded before this build, or signed by an offline/dev profile — falls back to the old default-skin look.

## Killing your own Love Note echo costs a Vow of Peace

**Since:** v0.2228.0 ([PR #3125](https://github.com/bh679/dungeon-train-mc/pull/3125))

If the player a Love Note echo was sent to kills it, they take Dungeon Totems' **Vow of Peace** for 5 minutes. It is put on the way a Totem of Pacifism save leaves it: hurting anything during the vow drops you to half a heart (and restarts the vow at Dungeon Totems' 4-minute after-save time) instead of killing you. Anyone else killing the echo, and every Death Note echo, takes no vow. `event/LoveNoteVow` decides; `compat/DungeonTotemsBridge#vowOfPeace` calls `DungeonTotemsApi.curseAsSaved` (Dungeon Totems 0.31.0+, now the floor). Without Dungeon Totems, or with an older one, nothing happens.

### Totem of Insomnia phantoms wait while you're inside (PR #3282)

Dungeon Totems 0.32.0 ([PR #46](https://github.com/bh679/dungeontotems-mc/pull/46)) makes a Totem of Insomnia's phantoms hunt the one who called them. They arrive with a loud screech and circle over that player, keeping up with the moving train. While the player is under cover they wait and screech every 15 to 25 seconds; after 1 second in the open they swoop, 8 to 12 seconds apart. At most 6 hunt one player. DT tells them what counts as cover: a rider inside a carriage (`TrainExposure.classifyCover` is `UNDER_COVER`), since carriages are Sable sub-levels the world's sky check can't see; anywhere else, Dungeon Totems' own test (no sky above the eyes). On pads, roofs and flatbeds you are in the open, and a swoop's knockback can throw you off the train. `compat/DungeonTotemsBridge#shelteredFromPhantoms`, registered through `DungeonTotemsApi.setPhantomShelter` (Dungeon Totems 0.32.0+, now the floor).


### Holy Senity (PR #3593)

Dungeon Totems 0.36.0 ([PR #50](https://github.com/bh679/dungeontotems-mc/pull/50)) adds **Holy Senity**, the one totem you craft. The recipe has a Totem of Undying in the middle, Void Totems above, below and on both sides of it, and a Feather, a Boom, a Fire and any one curse totem in the corners, in any order. It unlocks in the recipe book once you hold a Void Totem. Since Dungeon Totems 0.38.0 ([PR #52](https://github.com/bh679/dungeontotems-mc/pull/52), DT PR #3638) the recipe book gives each corner totem its own corner, so it shows, asks for and fills in one of each.

It saves you from every death except `/kill`, with the vanilla totem's pop (Regeneration, Absorption, Fire Resistance), and leaves no curse. On a void death it lands you on the train's nearest front pad, the same as the Void Totem (`compat/DungeonTotemsBridge` rescue target). It is never found as loot. Trade Everything values it at 496 sixteenths (about 31 emeralds).

### Zombified players are always hungry (PR #3636)

Dungeon Totems 0.37.0 ([PR #51](https://github.com/bh679/dungeontotems-mc/pull/51)) gives every Zombified player **Hunger** until they are cured: half a drumstick every 40 seconds. Milk does not lift it, and it comes back if a totem save clears it. Raw meat and rotten flesh still fill the bar and add no extra Hunger. Any other Hunger, the Totem of Hunger's curse included, is left alone. Code: `curse/ZombieHunger` in Dungeon Totems.

## Your pets are safe from you

**Since:** v0.1356.0 ([PR #2115](https://github.com/bh679/dungeon-train-mc/pull/2115))

A player's own punches, sword sweeps, arrows, tridents and thrown potions no longer hurt animals they have tamed (anything that is an `OwnableEntity`: wolves, cats, parrots, horses, donkeys, mules, llamas, camels). A melee swing is stopped at `AttackEntityEvent`, so there's no knockback or weapon wear. Everything else the owner causes is stopped at `LivingIncomingDamageEvent` (`source.getEntity()` is the shooter, not the projectile). **Explosions still count:** damage tagged `IS_EXPLOSION` goes through, so TNT you lit next to your dog still hurts it. Other players, mobs, falls and fire can all still hurt your pets.

It's per player, on by default: **Options > Dungeon Train > General > Protect My Pets** (client config `[pets] protectOwnPets`). The client sends the choice to the server on login and on every toggle (`PetProtectionSyncPacket` → `event/PetProtectionMirror`). A player whose choice hasn't arrived yet counts as protected. Rule: `event/OwnPetProtectionEvents`.

## Sword sweeps miss your friends (PR #3762)

A sword sweep passes over any PlayerMob who counts as your friend: no damage, no knockback, no cooled feeling. Hitting them directly still hurts them. *([#3762](https://github.com/bh679/dungeon-train-mc/pull/3762), 0.2835.0)*

- **Who counts:** a PlayerMob whose feeling toward you is above 6 out of 10, the same line the death screen uses. Everyone else is swept as usual.
- **Always on.** Arrows, potions and TNT are unchanged.
- **How:** `mixin/PlayerSweepFriendMixin` adds `event/FriendlySweep` to the ally check in vanilla's sweep loop, before the knockback is applied.

---

## Train Crawl option

**Since:** v0.2808.0 ([PR #3724](https://github.com/bh679/dungeon-train-mc/pull/3724))

Low blocks on the train can drop a player into a crawl: jump under a 2-high ceiling, or run at a low block, and you go flat for a moment. It is kept as a feature. Each player can turn it off: **Options > Dungeon Train > General > Train Crawl** (client config `trainCrawl`, on by default). With it off the player stays standing whenever they fit; a 1-high gap still forces a crawl and a 1.5-high gap a crouch.

The client sends the choice to the server on login and on every toggle (`TrainCrawlSyncPacket` → `event/TrainCrawlMirror`). A player whose choice hasn't arrived yet counts as on. Rule for players who turned it off: `ship/sable/SubLevelPoseFit` (why it is needed: [Compatibility](Compatibility)).

**Third choice, FIXED** ([#3754](https://github.com/bh679/dungeon-train-mc/pull/3754), on trial until players have tested it; client config `trainCrawlFixed`, off by default). The button cycles ON / OFF / FIXED. FIXED does everything ON does and adds more places to crawl: start a sprint right beside a foot-height gap in the train and you crawl under it, from any side, riding the train or standing off it. A sprint that was already running adds nothing new. It must never refuse a crawl that ON gives. The rule is `ship/sable/TrainCrawlEntry`; `client/TrainCrawlEntryClient` watches the player and tells the server (`TrainCrawlEntryPacket`), which follows the crawl its client reports.

A bug report whose comment mentions "crawl" gets one extra chat line saying it is a feature, with a link that opens the setting (`client/bugresponse/CrawlReportHint`; words in `bug_response/keywords.json`). It only shows while that player still has the option on.

## Away players in multiplayer (PRs #3742, #3755)

Since v0.2811.0 ([PR #3742](https://github.com/bh679/dungeon-train-mc/pull/3742)). A multiplayer world cannot pause, so the singleplayer pause and train rollback do nothing there. A player who is away is taken out of the game instead.

| Who is away | 4 minutes | 5 minutes |
|---|---|---|
| A guest, or anyone on a dedicated server | Warning | Disconnected. Saved on the server, rejoins on the train |
| The host, alone on a world open to LAN | Warning | Bed save (a nap), then the title screen |
| The host, with guests online | Warning | The world pauses for everyone until the host is back |
| Singleplayer, not shared | Unchanged | Unchanged |

- **The clock:** the server's own presence clock ([`PlayerActivityTracker`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/PlayerActivityTracker.java)): looking around, clicks, keys and input in screens. It counts game ticks, so a lagging server gives more real time, never less. Riding the train does not count.
- **The warning** goes to chat and the action bar, and is drawn along the bottom of any open screen, because chat behind a screen is blurred ([`AfkWarningNotice`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/AfkWarningNotice.java)). There is always a full minute between the warning and leaving.
- **A lone host's bed save** follows every rule a bed has. If a bed would refuse (a monster nearby, another player saved in the world, off the train), the world is saved and closed and nothing is deleted.
- **Not affected:** Free Play, spectators, dead players, editor and Train Builder worlds, tribute room visits.
- **No setting.** The 5 minutes is fixed, for operators too.
- **A world open to LAN no longer counts as pausable:** no forced pause menu that pauses nothing, and no train rollback.
- **Code:** rules and timers in [`MultiplayerAfk`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/MultiplayerAfk.java); the one place a player is disconnected is [`SafeLeave`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/SafeLeave.java).
- **World pause** (v0.2827.0, [PR #3755](https://github.com/bh679/dungeon-train-mc/pull/3755)): Minecraft's own tick freeze, so time, the train and mobs all stop while the server and chat keep running. Guests get a "World paused" screen with chat already open and a Disconnect button; the host gets Back to Game, and any key or click works. Nobody can attack, break, use or be hurt while it is held. A player who joins mid-pause gets the same screen.
- **The pause ends** when the host is back, the host or the last guest leaves, or someone unfreezes the world with `/tick unfreeze`. If the guests all leave, the lone-host rule takes over.
- **Pause code:** [`HostAwayPause`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/HostAwayPause.java) on the server, [`WorldPauseClient`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/WorldPauseClient.java) for the screens. Walking during the pause is stopped by the screen only, not by the server.
- **Untested:** Essential worlds.

## Pets stay with you

**Since:** v0.1548.0 ([PR #2351](https://github.com/bh679/dungeon-train-mc/pull/2351))

A tamed animal (any `OwnableEntity`) on a carriage follows one rule: **sitting** pets stay with their carriage, anything else goes to its owner.

- **Carriage unloads** (the contents-despawn sweep: no player within 55 blocks for 5 s): standing pets are teleported to their online owner first; sitting pets are frozen with the carriage's contents and come back in their seat when it reloads, wherever they came from.
- **Carriage deleted** (reap, duplicate sweep, train wipe, and the snapshot prune every server start runs): pets aboard or frozen in its snapshot go to their owner, unless an upload of their [drifting carriage](Feature-Shared-Carriages) is known to have carried them, in which case they leave with it. Matched by each pet's own id (`train/PetRoster`).
- **Drifting carriage uploads** carry sitting pets only. A standing pet is never uploaded, so it can't turn up tamed in another world. Mobs frozen while nobody is near are still in every upload, and a pet sitting down, standing up or leaving queues a new one, so the relay's copy matches the carriage ([PR #3402](https://github.com/bh679/dungeon-train-mc/pull/3402)).
- **Save & Quit** with a pet sitting in a drifting carriage: the pet leaves with it, the same as when the train leaves the carriage behind (v0.2052.0, [PR #2921](https://github.com/bh679/dungeon-train-mc/pull/2921)).
- **Retaming a drifted pet:** in a world its owner has played in, it stays theirs; their right-click stands it up. In a world its owner has never joined (not online, no saved player data, not the singleplayer host), anyone can tame it again with the vanilla item (bone, cat food, parrot seeds) at vanilla's odds. A failed roll leaves it with its old owner, still sitting. Only pets that came from a carriage; code: `event/DriftedPetRetameEvents` (v0.2052.0, [PR #2921](https://github.com/bh679/dungeon-train-mc/pull/2921)).
- **Owner offline:** a frozen pet waits in world data (`data/dungeontrain_pending_pets.dat`, up to 32 per owner) and is respawned beside the owner 5 s after they are back. A live one is left where it is.
- **Landing:** vanilla's follow-teleport beside a grounded owner; otherwise the owner's feet when they ride a carriage; otherwise the first ground below them, so a pet is never dropped under a flying owner.

Code: `train/CarriagePets`, `world/PendingPets`, `event/PendingPetsEvents`. Log lines start `[DungeonTrain] Pet ` / `Sitting pet `.

## Tribute webhooks: your Tributes on your own Discord

**Since:** v0.1917.0 ([PR #2767](https://github.com/bh679/dungeon-train-mc/pull/2767))

**Options > Dungeon Train > Account > Tribute webhook** takes up to 25 Discord webhook links. Every photo the player pays Tribute to also posts to each of them: their own prints and found photos alike, in Free Play too, whether or not it beats their best Tribute, and with Public posts off. The public tribute-photos channel keeps its own rules. Hidden in Kid mode, and nothing posts while Dungeon Train's internet connection is off.

- **Where the links live:** `config/dungeontrain-tribute-webhook-client.toml` (`[tributeWebhook] urls`). The screen never shows a full link, only `discord.com` and the webhook id. **Send test** posts a short text message from the client.
- **Who posts:** the Minecraft server, because the photo is encoded there (in singleplayer, that's the player's own game). The client sends its links on login and whenever they change (`TributeWebhookSyncPacket`). The server keeps them in memory only (`discord/TributeWebhookMirror`), never logs them, and forgets them on logout.
- **Guards:** `discord/TributeWebhook#isValid` accepts only `https://{discord,discordapp,ptb.discord,canary.discord}.com/api/webhooks/<id>/<token>` (and, since v0.2030.0, Fluxer's official hosts: see Fluxer links below), with no port, query or userinfo. The server re-checks every link, so a player can't point it anywhere else. Posts never ping anyone, aren't retried and aren't queued to disk. On a third-party multiplayer server, that server's operator could capture a player's links; the screen's footnote says so.

Code: `discord/TributeWebhook`, `discord/TributePhotoReporter#postPersonal`, `client/TributeWebhookScreen`.

### Named links and the passenger log

**Since:** v0.1963.0 ([PR #2821](https://github.com/bh679/dungeon-train-mc/pull/2821))

The row is now **Discord webhooks**. Each link has an optional name (sorted by name, unnamed ones shown as "Webhook 3" and listed last) and its own switches for **Tributes** and **Passenger log**. A new link gets both; a link saved before v0.1963.0 keeps Tributes only.

- **Passenger log** sends the player's own death manifest (with the ride photo, text only if none arrives), their milestone announcements, PlayerMob photos of them and their echo encounter stories. The public feed's rules (short runs, Free Play, Public posts off) don't apply; Test mode, Kid mode and the internet connection off still send nothing. Milestones in Free Play aren't announced anywhere, so they don't come here either.
- **Storage:** names and switches sit next to `urls` in the same toml, as `names` and `feeds` lists keyed by webhook id (`<id>=<name>`, `<id>=tributes,passenger_log`). Names never leave the computer; the server gets each link with a feed mask (`TributeWebhookSyncPacket`, protocol 205).
- **Debugging:** `discord/PassengerLogWebhooks` logs at debug how many of a player's links a post goes to, never the links.

Code: `discord/PassengerLogWebhooks`, `discord/WebhookFeed`, `discord/WebhookSettings`, `config/TributeWebhookClientConfig`.

### Fluxer links

**Since:** v0.2030.0 ([PR #2896](https://github.com/bh679/dungeon-train-mc/pull/2896))

The same screen takes **Fluxer** webhook links next to Discord ones. Fluxer's execute route accepts Discord's message body (username, avatar, embeds, `allowed_mentions`, `payload_json` + `files[0]`), so Tributes and the passenger log post to it unchanged.

- **Accepted forms:** `https://fluxer.com/api[/v1]/webhooks/<id>/<token>`, `https://web.fluxer.app/api[/v1]/webhooks/<id>/<token>` and `https://api.fluxer.app[/v1]/webhooks/<id>/<token>`. `isValid` checks each host against its own path pattern; the server re-checks.
- **Official hosts only:** self-hosted Fluxer instances are refused. On a multiplayer server the server fetches the link, so an open host list would let a player point it at local services or a cloud metadata address. Allowing any public host was considered and rejected: a hostname can resolve differently between the check and the connection (DNS rebinding).
- **Guilded** is not supported; it shut down on 2025-12-19.
- Links go straight from the player's game or the Minecraft server, never through the relay.

## [Procedural armor appearance — dye & trim](Feature-Armor-Appearance)

**Since:** [v0.193.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.193.0) ([PR #241](https://github.com/bh679/dungeon-train-mc/pull/241))

Naturally-spawned armor now rolls two independent cosmetic effects alongside the existing naming gate. **Leather** pieces have a 30 % chance to be dyed in one of the 16 vanilla `DyeColor`s (white, orange, magenta, … black) via the standard `DYED_COLOR` data component. **Any `ArmorItem`** (leather + chainmail + iron + gold + diamond + netherite + turtle) has an independent 15 % chance to receive a random armor trim — pattern picked uniformly across the registered patterns, material weighted toward common metals (iron / copper / redstone / quartz at weight 3, gold / lapis / amethyst at 2, diamond / emerald / netherite at 1). A leather chestplate can roll both a dye AND a trim on the same spawn. Rolls share the existing `(world seed, carriage index, slot)` determinism mix and use five independent salts (`SALT_DYE_*`, `SALT_TRIM_*`), so adding the effect leaves prior durability/enchantment/name outcomes untouched on old worlds. Crafted armor is unaffected — the hook lives in `ContainerContentsRoller.rollItemStack`, the same single entry point used by procedural item naming.

→ [Read more](Feature-Armor-Appearance)

## Armor and toughness keep paying off past 80%

**Since:** v0.1418.0 ([PR #2195](https://github.com/bh679/dungeon-train-mc/pull/2195))

Vanilla stops armor helping at 80% of a hit blocked: `CombatRules.getDamageAfterAbsorb` clamps effective armor at 20 points, so with AIS raising the armor and toughness attributes to 1024, anything past roughly 100 armor did nothing. Dungeon Train lifts that clamp for **every living entity** (players and mobs). Wherever vanilla blocks less than 80% nothing changes, including how toughness stops big hits piercing armor. Past 80%, armor climbs **very slowly** toward 90% and never reaches it: `90% - 10% x 3000 / (3000 + x - 20)`, where `x` is vanilla's unclamped armor points plus any **spare toughness** (toughness beyond what vanilla needed to reach the 20-point cap, counted one for one). Examples: 120 gives about 80.3%, 520 about 81.4%, 1044 about 82.5%, and 2048 (armor and toughness both maxed) about 84%. Protection enchantments and Breach are applied by vanilla before and after this, unchanged. Curve: `combat/ArmorReductionCurve`; hook: `mixin/CombatRulesArmorCurveMixin` (`@WrapOperation` on the first `Mth.clamp`).

## Weapon tooltips count damage enchants

[PR #2475](https://github.com/bh679/dungeon-train-mc/pull/2475). The Attack Damage line only sums attribute modifiers (vanilla's and the ones AIS rolls), while enchantments add their damage at hit time, so enchants never reached the number. Now Sharpness adds to the Attack Damage number, and Smite, Bane of Arthropods and Impaling get their own line (`+7.5 vs Undead`), so the main number stays true for every mob. Amounts are read from each enchantment's data. Display only: `client/EnchantDamageTooltip` edits tooltip lines from `ItemTooltipEvent` and leaves the stack's attributes alone, so nothing counts twice in combat. Power and Protection are unchanged.


## Enchantments past their max never top out

[PR #3014](https://github.com/bh679/dungeon-train-mc/pull/3014). Enchant Max, Enchant Bonus and deep-train loot put enchantments past their vanilla max, where several vanilla formulas stop improving, reach a hard 100%, or break. Now every effect either keeps rising or climbs toward a limit it never reaches. Levels I to the vanilla max are exactly vanilla.

- **Protection** (all kinds, plus Feather Falling): past vanilla's 20-point cap (80% blocked) damage taken is `0.2 x 20 / points`, the same shape as the Resistance soft cap. 40 points let 10% through, 80 points 5%. Hook: `mixin/CombatRulesMagicAbsorbMixin`.
- **Lure:** vanilla Lure VI+ never gets a bite. Past III the wait left after Lure III is scaled by `3 / level`, so it is always shorter and never zero. Hook: `mixin/FishingHookLureMixin`.
- **Flame:** a target burns 5 s per level. Hook: `mixin/AbstractArrowFlameMixin`.
- **Data overrides** (`data/minecraft/enchantment/`, vanilla files with one value swapped for a `lookup` of the vanilla levels plus a `fraction` fallback): Swift Sneak climbs toward walking speed; Depth Strider past III adds `neoforge:swim_speed` toward 2x; Thorns' chance climbs toward 100% and its max damage keeps rising; Fire Protection's burn time and Blast Protection's knockback climb toward 100%; Quick Charge's time falls toward 0; Frost Walker's radius climbs toward 16.
- **Breach** ([PR #3783](https://github.com/bh679/dungeon-train-mc/pull/3783), `breach.json`): I to IV take 15 points each off the share armour blocks, as in vanilla. Past IV it stays at 60 points off, and what armour still blocks is multiplied by a hand-drawn `lookup` (V to XX), then `1.2 / level`. Through armour that blocks 80%: IV 80%, V 87.9%, VI 92.8%, VIII 96.3%, X 97.5%, XX 98.8%, never 100%. Armour that blocks 60% or less is already fully ignored at IV, as in vanilla.

Curves: `difficulty/EnchantSoftCurves`. Tests: `EnchantSoftCurvesTest`, `EnchantmentOverrideJsonTest`. Known limits only at extreme levels: Quick Charge rounds to whole ticks (instant from about XXXI), and Efficiency/Respiration reach their 1024 attribute ceilings around level 32.

### Unbreaking past III

[PR #3620](https://github.com/bh679/dungeon-train-mc/pull/3620), Dungeon Perks [#29](https://github.com/bh679/dungeonperks-mc/pull/29) (0.25.0). Tools keep vanilla's curve (skip L/(L+1) of their wear). Armour follows vanilla to III (20%, 26.7%, 30%), then skips `80% - 16/(L+29)`: each level adds less than the one before, and it never reaches 80% (IV 31.5%, X 39%, 50 59.7%, 100 67.6%, 255 74.4%). The data override is `data/minecraft/enchantment/unbreaking.json`, the same curve is `EnchantSoftCurves.unbreakingArmourSkip`, and `GearValueFormula` prices armour with it.

Higher levels come from anvil merging while Enchant Max is active. Vanilla prices double with every anvil use, so Enchant Max also raises the anvil's Too Expensive limit with every point: `40 x 2^b`, where `b = (sqrt(8 x points + 1) - 1) / 2` (40 with no points, 80 at 1, 160 at 3, 320 at 6, 640 at 10, 1280 at 15, 2560 at 21; capped at 32767 because the price syncs as a short). It doubles with each full level past the max ([PR #3649](https://github.com/bh679/dungeon-train-mc/pull/3649), Dungeon Perks 0.28.0; before that it stayed at 40 for the first 8 points). The price itself is not lowered. This is `CrafterPerks.anvilLimit` in Dungeon Perks. Enchantment levels past X show as Roman numerals in every language (`ClientLanguageEnchantLevelMixin`), since vanilla's lang files stop at X. The only ceiling is Minecraft's 255 limit on stored levels.
## Loyalty tridents always come back

**Since:** v0.1711.0 ([PR #2546](https://github.com/bh679/dungeon-train-mc/pull/2546))

Vanilla only flies a Loyalty trident home while it is ticking and its owner is in the same dimension. On a moving train that fails all the time: the train carries the thrower away, the trident's chunk stops ticking and unloads, and it stays there for good. It was also lost when the thrower went through a portal or it fell into the void.

Every Loyalty trident a player throws is now tracked. At the end of each level tick one is handed straight back to its online, living, non-spectating owner when any of these holds:

- its block is no longer entity-ticking (left behind; chunks stop ticking before they unload, so this runs before the trident is saved and no copy comes back when the chunk reloads),
- the owner is in another dimension,
- it is below the world's minimum build height.

It goes into the owner's inventory, or is dropped at their feet when the inventory is full, with the trident return sound. A creative-only pickup is just removed, like vanilla. While it still ticks near its owner, vanilla's own return flight is left alone, including a trident stuck in a moving carriage. Offline, dead or spectating owners are left to vanilla.

Code: `event/LoyaltyTridentRecall` (decision in `shouldRecall`, tested by `LoyaltyTridentRecallTest`), owner UUID via `mixin/ProjectileOwnerAccessor`. Debug log: `[LoyaltyTridentRecall] returned trident to <name>`.

## Channeling lightning counts as your kill

[PR #3448](https://github.com/bh679/dungeon-train-mc/pull/3448). Vanilla's lightning damage names nobody, so a mob killed by a Channeling trident's bolt went uncredited unless you had already hit it. The bolt's thrower is now recorded as the last striker, so the kill, or a death from the fire the bolt leaves, counts towards the run's kills and gives XP and player-only drops. Storm lightning is still nobody's kill. Vanilla's per-mob "killed" statistic doesn't count these deaths.

Code: `event/KillCredit` (`onStruckByLightning`, `onDeath`), tested by `KillCreditTest`.

## Bows and crossbows gain damage with depth

[PR #2536](https://github.com/bh679/dungeon-train-mc/pull/2536), with [AIS 0.8.0](https://github.com/bh679/adventureitemstats-mc/pull/10). Bows and crossbows carry a rolled **Ranged Damage** stat, shown in green like a sword's Attack Damage: 6 on a plain bow, 7 on a plain crossbow. The number is what a full-power shot deals, and it adds 0.10 per difficulty tier wherever gear is rolled (chests, trades, mob gear). Power counts in the number. A partly drawn shot does proportionally less.

Bows mobs spawn holding roll it too. They scale from tier 1, not past the material cap like melee gear, because a bow has no material to improve. Tier 0 stays vanilla.

## Max durability that grows with level

[PR #3363](https://github.com/bh679/dungeon-train-mc/pull/3363), with [AIS 0.10.0](https://github.com/bh679/adventureitemstats-mc/pull/13). Gear found on the train rolls a random max durability, anywhere from vanilla up to a max that grows with level. It is never below vanilla, and level 0 and loot off the train stay vanilla.

| New max | Level 10 | Level 50 | Level 100 |
|---|---|---|---|
| Armour and shields (+4% per level) | 1.4x | 3x | 5x |
| Everything else (+2% per level) | 1.2x | 2x | 3x |

- **Chests** use the level they are found at. **Trades** roll a few levels ahead, like their other stats.
- **Vaults** multiply the part above vanilla by their stat boost. Dungeon Trial vaults also roll 2000 carriages further on.
- **Mobs:** ordinary gear starts past level 58, with its other stats. Lucky mobs and held bows roll from level 1.
- **PlayerMobs:** each piece rolled for one also gets a random current durability, spread evenly from two uses left to new ([PR #3793](https://github.com/bh679/dungeon-train-mc/pull/3793)). Echoes keep the wear their player's gear had. Code: `difficulty/GearWear`.
- Crafted gear keeps its vanilla max. A netherite upgrade keeps the same multiple of the new item's own max.

Rates: `ItemStatLevelScaling#maxDurabilityFactor`. The roll is AIS's `StatsModifier.applyMaxDurability`.

## Repairing with a material doesn't raise later anvil costs

[PR #3625](https://github.com/bh679/dungeon-train-mc/pull/3625). Repairing an item with its material on an anvil (diamonds on a diamond pickaxe) leaves its prior-work penalty as it was, like a plain rename, with or without a new name (`mixin/AnvilMaterialRepairCostMixin`). Combining two items and adding enchanted books still raise it, the repair itself still costs levels, and the Too Expensive limit still applies. `/dungeontrain debug hack-check` checks each kind of job on a real anvil (`command/AnvilCostDebug`).

## Repairing armor keeps its trim (Keep Trim)

**Since:** v0.839.0 ([PR #1359](https://github.com/bh679/dungeon-train-mc/pull/1359))

Combining two damaged trimmed armor pieces in a **crafting grid** (2x2 inventory or crafting table) no longer strips the trim — vanilla rebuilds the repaired item from scratch and keeps only durability and curses. The repaired piece keeps the trim of the **left-most** input (top-most if both sit in the same column). The rule is strict: an untrimmed piece on the left yields an untrimmed result even when the right piece is trimmed, so put the trim you want to keep on the left. The anvil already keeps the left item's trim in vanilla and is untouched. Provided by the sibling mod [Keep Trim](https://github.com/bh679/keeptrim-mc) (one mixin on `RepairItemRecipe.assemble`), built into the Dungeon Train jar for Modrinth and manual installs since v0.909.0 ([PR #1452](https://github.com/bh679/dungeon-train-mc/pull/1452)), and installed as its own required mod by the CurseForge app (it was a separate download everywhere between v0.863.0 / [PR #1388](https://github.com/bh679/dungeon-train-mc/pull/1388) and v0.908.x). See [Compatibility → Keep Trim](Compatibility#keep-trim).

## [Weighted carriage selection](Feature-Carriage-Weighting)

**Since:** [v0.37.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.37.0)

Per-variant integer weights (0..100) bias the seeded random carriage pick in `RANDOM` + `RANDOM_GROUPED` modes — set `standard=5, windowed=0` to make one variant dominate and another never appear, without changing `LOOPING` or the fixed-flatbed separator rhythm. `/dungeontrain editor weight <variant> <n>` edits live from in-game (writes `config/dungeontrain/weights.json`, reloads immediately); the editor status HUD grows a second centred line `weight = N` for carriage plots, orange when zero. Default weight is `1`, so worlds with no `weights.json` produce the pre-feature uniform distribution byte-for-byte.

→ [Read more](Feature-Carriage-Weighting)

## Carriage sizes — Room, Half and Group

**Since:** v0.1103.0 — [PR #1755](https://github.com/bh679/dungeon-train-mc/pull/1755)

A carriage template is one of three lengths: a **Room** (one carriage), a **Half** (half a group, placed two in a row) or a **Group** (the whole run of three). Each group of the train is filled one of three ways — three Rooms, two Halves or one Group carriage — drawn by the **layout weights** on the X menu's *Layout* tab (`/dt editor layout rooms|halves|group <n>`). Inside each layout the templates are picked by their own weights as before.

In the editor each size has its own row of plots, tab and floating menu, alongside rows for **Flatbeds** and **Portals**. A template's data sheet has a *Carriage: Room · Half · Group* switch that resizes it and moves it to the matching row, and a *Carriage blocks win* switch that makes its contents fill only the carriage's empty space instead of replacing its blocks. Flatbed variants are picked by weight per group, and both ends of a group always get the same one.

## Transition flatbeds

**Since:** v0.1376.0 · [PR #2150](https://github.com/bh679/dungeon-train-mc/pull/2150)

At every dimension or band transition the train lays a whole **flatbed group** (the group-sized `flatbedgroup` shell), so the player is out in the open as the world changes. The landmarks come from the live `CycleLayout`, per doubling run ([`TransitionLandmarks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/TransitionLandmarks.java)): the Nether mountain rise (lap 1) and core, the End void and islands core, the upside-down core, the middle of the Reassembly, the spheres structure-boost peak, the sunk approach to Amplified, the Far Lands (three into the core, mid-core, core end), the Infdev 227 onset, the Superflat core and the starts of Chuncks and Stacks.

Every landmark is **timed** to the carriage the lead rider will be standing in when they cross the line. The prediction uses train speed plus that player's pace ([`PlayerCarriagePace`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/train/PlayerCarriagePace.java)): average forward carriages per second over at most the last 4 Diff-Levels travelled this life, pauses included, backward steps counted as standing still, a 20 s seed prior, reset on respawn. Players who have outrun the generated train still count. A claim is made when the group holding the predicted carriage spawns and is saved per train (`dungeontrain_transition_flatbeds` SavedData), so respawned or backward-generated groups come back the same. Portal groups take no claim; a target inside one slides to the next group. A world that cannot build `flatbedgroup` falls back to a single flatbed carriage.

Config (`common/train`): `transitionFlatbeds` (default true), `transitionFlatbedPace` (seed pace, default 0.25 carriages/s). Debug: `/dungeontrain debug transition-flatbeds` lists each landmark's X and its claim or predicted carriage; claims and portal deferrals log as `[transition-flatbed]`.

## Train wind

v0.1407.0 ([PR #2173](https://github.com/bh679/dungeon-train-mc/pull/2173)). Deep down the line the roof of the train and anywhere the walls do not protect you face gusts of wind that grow stronger forever. Streaks in the air show the wind just before it hits; arrows, dropped items and lighter creatures go first. A **Wind** volume slider lives in the sound options. Shelter is decided by `WindVisualShelter`: inside a carriage, under terrain or in a tunnel the air is still.

**The wind blows the weather** (v0.1408.0, [PR #2186](https://github.com/bh679/dungeon-train-mc/pull/2186)). Client-only; no packets, config or lang keys. `client/wind/AmbientWind` is fed once per client tick from `WindClientEvents` with the same visual wind the streaks use, and holds the drift velocity, an eased rain slant, the snow scroll and a per-tick per-block shelter cache.
- **Ambient particles drift downwind** in the ground frame (no carriage velocity, so a campfire beside the track smokes downwind and stays behind as the train passes): smoke, snowflakes, ash, spores, cherry petals, drips, rain splashes and dust plumes, plus modded particle ids containing leaf/petal/ash/spore/snow/smoke/pollen (`WindParticleTypes`; Windy's own particles, clouds and `dripping_*` are excluded). `ParticleEngineWindDriftMixin` tags a weight at creation and `ParticleWindDriftMixin` nudges the position after `Particle.tick`, easing into the wind and re-checking shelter every 8 ticks.
- **Rain slants** downwind: `LevelRendererWeatherSlantMixin` shears each sheet vertex by its height in `renderSnowAndRain` (top upwind, bottom downwind) and swings with gusts. While leaning, the weather radius is widened (up to 15 columns) so the shifted curtain still covers the sky on every side. Vertex-level rather than a matrix push, so the band injectors that cancel the method cannot unbalance it, and Iris draws the same sheared geometry.
- **Snow does not slant.** Its sheets stay upright and the snow texture's U scrolls along each column quad's own axis at snowflake drift speed, freezing in place when the wind stops. If the captured axis is not unit length the snow falls back to vanilla.
- **Close snowflakes:** `WindSnowflakes` spawns a few real snowflake particles near the camera, mostly upwind and already moving with the wind, so looking into the wind the snow comes at you. At most 4 per tick, scaled by wind and rain level, halved on Decreased particles, off on Minimal, only where it is snowing in the open.
- No wind (off, Nether, End, a dimensional carriage) means vanilla behaviour. Known cost: on Fast graphics the widened radius draws up to about 9x the weather columns while the rain leans (about 2x on Fancy).

**The wind follows you off the train** (v0.1411.0, [PR #2191](https://github.com/bh679/dungeon-train-mc/pull/2191)). Client-only. When no carriage is under the player, `wind/GroundExposure` classifies them against the world instead of returning not-on-train: solid terrain within 12 overhead is a tunnel, and a solid block within 8 upwind at foot or eye height is a lee. Carriage blocks upwind count too (read from the Sable plot), so standing beside the train with it upwind is sheltered. Players in water are skipped. The server push loop is unchanged: mobs, items and projectiles are still only pushed on the train. The F3+8 wind HUD shows `(train)` or `(ground)` on the exposure line.

**Feel the wind** (v0.1506.0, [PR #2296](https://github.com/bh679/dungeon-train-mc/pull/2296)). Client-only. Early on players could not tell they were being blown: the sound followed wind strength (about 22% volume when the push starts) and read the wind 40 ticks ahead, so short early gusts had faded before the shove landed. `client/wind/WindFeel` now tracks the **wind on you**: the wind's strength at the player while exposed and pushable, with the sneak and air factors but before grip, so it is felt even standing firm (`WindFeelMath.feltTarget`, zero below push 0.0002, a square-root rise to full at 0.005).
- **Louder when it is on you** (`WindSound`): the breeze holds 20% to 80% volume by that level and rises faster; the gust layer also follows the wind now, so it lasts through the shove.
- **Ear buffet**: a third loop (the elytra sound at half pitch with a 4 Hz flutter) that only plays while the wind is on you.
- **Edge streaks** (`WindFeelOverlay`, a GUI layer under the crosshair): a few wisps within the outer third of each screen edge. Each edge has its own flow (`WindFeelMath.edgeFlow`): a side wind blows in from the upwind edge, wind in your face sends them out past both edges, wind behind brings them in from both. An edge fades out just before its flow turns around (`edgeWeight`), so it never has streaks both ways, and the more the wind runs along the view the more they follow perspective (bigger and faster near the edge).
- **Wind effects setting**: Options → Dungeon Train... → Train → Wind effects, OFF / 1 to 6 (client config `wind.screenEffects`, default 3), scaling the streaks' count, brightness and thickness.
- **Nothing in a calm**: Windy's streak density, DT's fallback streaks and the blown snowflakes are multiplied by `WindFeelMath.calmFade`, zero at push 0.0002 (Windy 0.01) and unchanged from 0.002.
- The F3+8 wind HUD adds a `Felt:` line (wind on you and the felt level).

**Calmer below the train** (v0.2156.0, [PR #3038](https://github.com/bh679/dungeon-train-mc/pull/3038)). The wind is full at the train's base (`trainY`) and above; below it, it fades smoothly toward nothing: `1 / (1 + (depth/8)^1.2)`, so 50% at 8 blocks down, 30% at 16, 16% at 32 and 8% at 64. `WindZones.depthFactor` is folded into the per-position factor `WindZones.positionFactor` (the post-Nether caves times depth), so the server push, client push, sound, streaks, mob arrow aim and the F3+8 panel all agree. Tune it with `DEPTH_HALF_BLOCKS` and `DEPTH_POWER`. The F3+8 Zone line shows `below train %`. `WindField` and the tuner are unchanged.

**Elytras feel the wind** (v0.2678.0, [PR #3605](https://github.com/bh679/dungeon-train-mc/pull/3605)). Gliders used to be skipped (the F3+8 HUD said `elytra`); now a crosswind drifts them, a headwind slows them and a tailwind carries them further. The push while gliding is multiplied by the wind profile's `elytraFactor` (shipped at 1.0, so the same as any airborne player; tuner box "gliding ×"). Because a glider keeps 99% of its speed each tick, the push builds up much more than on a falling player. A tailwind keeps adding up to 1.6 blocks/tick downwind for gliders (walkers stop at 0.6), so it never adds to a rocket boost. Shelter rules are unchanged: tunnels and lees still shelter a glider.

### Windswept effect

While the wind is strong enough to move you, a **Windswept** effect shows (v0.2614.0, [PR #3539](https://github.com/bh679/dungeon-train-mc/pull/3539)). It is off while your grip holds, so a breeze shows nothing until you jump and it drifts you. Sneaking, knockback resistance and the Wind Resistance perk all count. It stays for 2 seconds after the wind lets go.

- The player's own client adds and removes it (`ForceEffectClient`), from the same push it applies (`WindPush.moves`, against the 0.003 blocks a tick under which Minecraft zeroes movement). The server never holds it, so milk and `/effect clear` don't clear it and other players don't see it.
- The icon is vanilla's Wind Charged icon, mapped through the `mob_effects` atlas.

## [Auto-generating static tracks beneath the train](Feature-Track-Generation)

**Since:** [v0.20.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.20.0) · latest: [v0.46.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.46.0)

A 5-wide stone-brick bridge deck with two east-west rails auto-generates in world space below every Dungeon Train, with stone-brick pillars descending to solid terrain wherever the bed floats over air, water, or forest canopy. Tall pillars get wider spacing and thickness so deep terrain reads as a viaduct instead of toothpicks. v0.30.0 splits pillars into three editable `StructureTemplate` sections — top cap, repeating middle, ground base — each designable across the full track width via `/dungeontrain editor pillar enter <section>`. v0.33.0 makes the **bed + rail rows** editable too — a 4×2×W tile authored via `/dungeontrain editor track enter` that tiles every 4 blocks along the train axis, plus a `clearBlocksAhead` floor clamp so the authored rail layer can't be destroyed by VS-AABB float precision. v0.38.0 adds **stair adjuncts** — a fourth editable template (`PillarAdjunct.STAIRS`, 3×8×3) that spawns alongside roughly every 40 blocks of track, alternating +Z / −Z sides via `Mirror.LEFT_RIGHT`; authored under the same `/dungeontrain editor pillar` subtree (`enter stairs`). v0.46.0 brings every track-side template — track tile, all 3 pillar sections, stairs, and both tunnel kinds — full **variant parity with carriages**: multiple named NBTs per kind, weighted random pick per instance, per-block randomization sidecars, and a unified 5-block-gap editor grid. Placed blocks are plain world state, so the bridge stays behind the train forever.

→ [Read more](Feature-Track-Generation)

## [Track-side template variants](Feature-Track-Variants)

**Since:** [v0.46.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.46.0)

Every track-side template (track tile, pillar TOP/MID/BOT, stairs adjunct, tunnel SECTION/PORTAL) supports the same two layers of authorable variation that carriages do: **multiple named NBTs per kind** with weighted random pick per instance, and **per-block randomization sidecars** (`*.variants.json`) for shift-right-click cell-level randomization. Editor plots laid out on a unified 5-block-gap grid — track-side row at `Z=74`, variants along `+Z` per kind, pillar parts and tunnel kinds stacked on `+Y`. New `/dungeontrain editor tracks new <kind> <name>` clones the variant the player is currently on; `/tracks reset <kind>` deletes it. Legacy single-file paths (`pillars/pillar_*.nbt`, `tunnels/section.nbt`, etc.) auto-migrate to `<kind>/default.nbt` on first server start.

→ [Read more](Feature-Track-Variants)

## [World-space block-variant menu](Feature-Block-Variant-Menu)

**Since:** [v0.56.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.56.0) · latest: v0.1317.0 ([PR #2062](https://github.com/bh679/dungeon-train-mc/pull/2062) — conditional entries: an option only places next to chosen blocks, or when a lock group rolled them)

A billboarded worldspace UI for managing per-cell block variants in any editor plot (carriage / contents / part / track). Tap **Z** while looking at a flagged block to open a panel anchored to the targeted face listing every candidate's name + weight, with a six-cell toolbar `Copy | Add | Lock | Remove | Clear | X`. Hold-Z + right-click still appends a held block — the legacy flow from v0.31.0 is preserved; tap-vs-hold detection runs client-side (≤ 8-tick press without an interaction = tap). `Add` captures the player's main hand; empty hand → the air-sentinel (rendered as `nothing`). `Copy` produces a `dungeontrain:variant_clipboard` ItemStack visually mimicking the placeholder ghost cube (its model parents `dungeontrain:block/variant_placeholder`; a command block before v0.903.0); placing it elsewhere creates a new flagged cell with the same list. **Lock groups**: clicking `Lock` cycles the cell's lock-id `0 → nextFreeLockId() → 0` (template-local positive integer). Cells with the same non-zero lock-id share their state list (auto-propagated on edit) AND their random pick at spawn — `CarriageVariantBlocks.pickIndexFromLockGroup` hashes the lock-id where the unlocked path hashes the local position, so every cell in the group lands on the same index. The only way two cells join a group is via Copy/Paste of the clipboard. Schema bumped v3 → v4 (cells with `lockId>0` now serialise as `{ "lockId": K, "states": [...] }`; lockId=0 cells stay as bare arrays so v3 sidecars round-trip diff-clean). Protocol bumped 4 → 5 with three new packets. First `DeferredRegister<Item>` in the project. **v0.174.0** adds **mob entries** (schema v6 → v7): hold a vanilla `SpawnEggItem` instead of a block on either authoring path (Z + right-click or C-menu **Add**) and the candidate becomes a mob spawn — when it rolls at carriage spawn, the cell becomes air and the mob spawns at that position via the existing 48-block deferred entity pass. The `VariantState` record gains an optional `entityId` field; mob entries auto-stamp the COMMAND_BLOCK sentinel as their `state` so every existing applier branch routes through the AIR-on-empty path. The C-menu and HUD overlay render the spawn-egg item icon and a light-purple `(mob)` label. Track/tunnel sidecars accept mob entries but currently log+air at runtime (carriage-side queueing infra only) — non-carriage mob spawning is a follow-up. **v0.2227.0** ([PR #3124](https://github.com/bh679/dungeon-train-mc/pull/3124)) makes **stairs platforms** spawn their mob entries: each rolled mob cell is queued by world position (`StairsPlatformMobs`, saved per level) and spawned once its chunk is entity-ticking, through the carriage spawner, honouring the cell's difficulty band. Each cell spawns once ever, so the down-stairs cross-chunk repair can't duplicate them; a Track Test spawns them at once and as authored. Track tiles, pillars, stairs, stairs entrances and tunnels still air their mob cells. **v0.239.1** adds a **T/R/B half-mode pill** (Top / Random / Bottom) to rows whose block has `SLAB_TYPE` or `HALF` — slabs, stairs, and trapdoors. Cycle on tap; `T` and `B` lock the half explicitly, `R` rolls TOP/BOTTOM at spawn via the existing flip seed. Stairs and trapdoors keep their L/R/O facing pill and gain the new T/R/B pill alongside (independent control over facing and half). The `"half"` JSON field is additive on v7 entries — no schema bump; legacy entries derive their value at read time (LOCK rotation → halfMode from captured `SLAB_TYPE`/`HALF`, RANDOM → halfMode=RANDOM), so existing prefabs spawn bit-for-bit identically. **v0.282.0** ([PR #348](https://github.com/bh679/dungeon-train-mc/pull/348)) makes **slimes and magma cubes** spawned from mob entries roll a random size (1–4) per spawn — the variant spawn path skips vanilla's `finalizeSpawn` size roll, so previously every variant slime appeared at the smallest size; a spawn egg tagged with an explicit `Size` keeps it. **v0.931.0** ([PR #1485](https://github.com/bh679/dungeon-train-mc/pull/1485)) adds an **On / R / Off pill** to rows whose block *latches* a toggled state without a standing signal — trapdoors, doors and fence gates (`open`), levers (`powered`) and copper bulbs (`lit`). `On` spawns it thrown/open/lit, `Off` (the default, matching the old placement-state capture) spawns it closed, `R` rolls it per carriage with its own seed salt so a corridor can mix open and closed trapdoors; the editor preview shows the chosen state and blinks under `R`. Signal-following blocks (redstone lamps and torches, pistons, dispensers, hoppers, buttons, pressure plates, rails, note blocks) deliberately get no pill — a stamped `on` would revert on the first neighbour update. The `"active"` JSON field is additive (no schema bump); entries without it derive the mode from the stored state, so a hand-authored `open=true` reads as `On` and everything else spawns exactly as before. Protocol 76 → 77 (`activeMode` byte on the sync packet, `SET_ACTIVE_MODE` op). **v0.953.0** ([PR #1534](https://github.com/bh679/dungeon-train-mc/pull/1534)) makes cells work with **two-block blocks** — doors, beds, tall grass/flowers, pitcher plants: a rolled one spawns with both halves (a bed's head follows its rolled facing), and aiming at either half opens the same menu, anchored on the half you looked at. Cells that also hold one-block entries get a **Span** toolbar button whose popup sets, per cell, **How many** spaces a one-block pick fills (1 / 2 / R), its **Position** (1 / 2 / R, for 1 or R) and **Repeat** (Same / Random re-roll, for 2 or R); unset follows the first entry (door first → 2 / Same, one-block first → 1 / Pos 1). Stored as an additive per-cell `"span"` beside `lockId`; protocol 88 → 89. See [Block variants](Editor-Block-Variants#doors-beds-and-tall-plants-since-v09530). **v0.1046.0** ([PR #1684](https://github.com/bh679/dungeon-train-mc/pull/1684)) adds a **Def / Auto / Lock** connect pill to fence, pane, iron-bars and wall rows (stage walls included). `Def` places the captured arms as before; `Auto` re-derives the arms from the real neighbours once the carriage is placed (and in the editor preview); `Lock` shows **N / E / S / W** toggles and keeps exactly those arms for the carriage's life — through the Sable lift and later neighbour changes — until the block itself is replaced (`ForcedConnectCells` + `ForcedConnectShapeMixin`). Shown only on carriage, whole, contents, part and builder plots (tracks and portal rooms don't apply it). Additive `"connect"` JSON field; protocol 101 → 102. **v0.1092.0** ([PR #1742](https://github.com/bh679/dungeon-train-mc/pull/1742)) adds a **Grow** pill to rows of column-forming blocks — vines, cave vines (glow berries), weeping/twisting vines, kelp, ladders, chains, scaffolding, bamboo, sugar cane, cactus, big dripleaf, pointed dripstone and chorus. Its popup sets **Grow** (Off / On, default Off), **Min** / **Max** length (1–32, rolled per spawn from the variant seed), **Direction** (Up / Down, only for blocks that grow either way) and **Tip** (On / Off, only for blocks with a distinct end piece). At spawn the block grows into a column that stops at the first block in its way, the edge of its own template piece, or where the next block can't survive, and never overwrites anything; a cell whose own block can't survive there doesn't grow. Works in every template type — carriages, contents, parts, whole carriages, tunnels, track tiles (bed→rail only), pillars and arches, stairs, portal rooms with their floor/roof planes, and chunk frames. A green outline in the editor shows the longest reach; editor plots are never grown into, so nothing is captured back into a template. Additive `"growth"` JSON field (`"down 2-5"`, `"up 3-3 notip"`); protocol 107 → 108. Mirror and rotate now also keep each entry's connect mode. **v0.1317.0** ([PR #2062](https://github.com/bh679/dungeon-train-mc/pull/2062)) adds **conditional entries**: every row gets an **If** pill whose popup gates that option on its surroundings. **Touching** mode picks sides (N S E W U D) with the band picker's clicks — click toggles one, shift-click toggles all the others, none = all — and the option is eligible when *any* selected neighbour ends up as one of the listed blocks (added from the hand with **+ Held**, OR'd, matched on block type so rotation/half/open rolls don't matter; empty hand = air, which also matches empty cells). **Group** mode targets a lock group anywhere in the template and lists that group's own blocks as on/off toggles. A failed condition drops the option and the cell rolls the rest by weight; all options gated out leaves the cell empty. A variant neighbour is judged on its own deterministic roll (re-derived, so placement order never matters), a plain neighbour on the stamped template; cells gating on each other are cut deterministically. Works in carriages, contents (difficulty band included), parts, whole rooms, portal rooms, tunnels and track tiles; mirror/rotate turn the sides. Additive `"if"` JSON token (`"down+north=minecraft:oak_planks"`, `"group3=…"`), also carried by the Variant Clipboard; protocol 141 → 142. **v0.1622.0** ([PR #2436](https://github.com/bh679/dungeon-train-mc/pull/2436)) adds **candle and flower pot options**. Candles and candle cakes join the On / R / Off pill (lit), and a **Candles** pill sets the count (As is / Rnd / 1-4); new candle rows start lit with a random count. Flower pot rows get a **Plant** pill: As is, or Pick from Random (any plant a pot accepts, modded included) or a chosen list of up to 12 plants. Every shipped flower pot is now Random, except the dog bowls in `worf`. Additive `"candles"` / `"pot"` JSON fields; protocol 171 → 172. See [Candles and flower pots](Feature-Block-Variant-Menu#candles-and-flower-pots). **v0.1842.0** ([PR #2679](https://github.com/bh679/dungeon-train-mc/pull/2679)) adds a **Trap** pill to plain chest rows: a 0-100% chance (default 0) that the spawned chest is a trapped chest, kept on the row rather than the loot so a linked chest stays linked. Additive `"trapped"` JSON field; protocol 187 → 188. See [Trapped chests](Feature-Block-Variant-Menu#trapped-chests). **v0.1862.0** ([PR #2710](https://github.com/bh679/dungeon-train-mc/pull/2710)) adds a **Size** pill to slime, magma cube and End slime mob rows. Its popup toggles sizes **1 2 3 4**, and on an End slime row also its type (**Chorus / Mossy / Lake / Amber**); a spawn picks from the lit ones, none lit = any. End slimes with no type set now spawn as any of the four (before, always Chorus, because the variant path skips BetterEnd's biome-based pick). An egg with its own `Size` / `Variant` NBT still wins, and the editor mob ghost shows the selection. Additive `"slime": {"sizes": [2, 4], "types": ["mossy"]}` JSON field; protocol 190 → 191. The same release adds the `mossslime`, `lakeslime` and `amberslime` End enemy rooms. **[PR #3707](https://github.com/bh679/dungeon-train-mc/pull/3707)** adds an **Edit** pill to player mob rows (`playermob:player_mob`). It opens the PlayerMob mod's own screen on a frozen stand-in of that row's mob; closing the screen saves the mob (name, skin, gear, backpack, traits) into the row, and the row label then shows the name. An edited row spawns exactly that mob; a row never opened still spawns a random one. A cell can hold any number of player mob rows (other mobs still refuse an identical second row). Relationships are not saved, and quitting with the screen open leaves the row unchanged. The name, skin, reading, writing, shopping and per-action reaction speed controls come with PlayerMob 0.149.0 ([playermob-mc #306](https://github.com/bh679/playermob-mc/pull/306)); with an older PlayerMob the pill opens the screen without them.

→ [Read more](Feature-Block-Variant-Menu)

## [World-space container contents menu](Feature-Container-Contents-Menu)

**Since:** [v0.74.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.74.0)

A second world-space menu mirroring the [block-variant menu](Feature-Block-Variant-Menu) — this one for authoring **what items spawn inside a container**. Tap **C** while looking at any block with an inventory BlockEntity (chest, barrel, hopper, dispenser, dropper, shulker, furnace, modded containers — anything implementing `Container`) and a panel anchored against the targeted face appears with a 5-cell toolbar `Add | min | max | Clear | X` and per-row `<item-name> | xN (count max) | wN (weight) | ×`. **Add** captures the held item; **min** / **max** cycle the slot-count range that gets filled at spawn; per-entry `count` is a *maximum* (actual stack size rolls uniformly in `[1, count]` per slot). At carriage spawn, three independent deterministic rolls keyed on `(worldSeed, carriageIndex, localPos, …)` produce the inventory: K = uniform(min, effectiveMax), Fisher–Yates picks K slots, each slot weight-rolls an entry and rolls a count. Add `minecraft:air` with high weight for sparse fills. Pool sidecar at `config/dungeontrain/containers/<plotKey>.contents.json` with bundled-resource fallback at `/data/dungeontrain/containers/`. Hooked into 3 carriage placement callsites (shell, contents, parts); track / tunnel placements are follow-up. Protocol bumped 6 → 9 with four new packets.

v0.826.0 ([PR #1342](https://github.com/bh679/dungeon-train-mc/pull/1342)) adds three random-potion placeholder entries (`random_potion` / `random_good_potion` / `random_bad_potion`) with per-row **Scale** (tier follows distance, or flat) and **Form** (Any / Potion / Splash / Lingering) toggles, and makes authored potions spawn exactly as placed — see [Potion entries](Feature-Container-Contents-Menu#potion-entries--random-placeholders-and-authored-potions-spawn-as-placed).

v0.1138.0 ([PR #1803](https://github.com/bh679/dungeon-train-mc/pull/1803)) lets the menu open on **suspicious sand and gravel**. An authored pool rolls the single item they dig up, and blocks with no pool keep vanilla archaeology loot. See [Suspicious sand and gravel](Feature-Container-Contents-Menu#suspicious-sand-and-gravel--authored-dig-loot).

v0.1523.0 ([PR #2320](https://github.com/bh679/dungeon-train-mc/pull/2320)) makes **vaults** loot containers.
- The menu opens pre-filled with vanilla trial reward loot.
- A **Key** row picks the Trial Key or Ominous Trial Key, which also sets the vault type.
- Each player's reward is rolled from the pool when they unlock the vault.

New Trial Vault carriages ship with it. See [Vaults](Feature-Container-Contents-Menu#vaults-authored-per-player-rewards-and-an-unlock-key).

v0.1676.0 ([PR #2499](https://github.com/bh679/dungeon-train-mc/pull/2499)) gives vault rewards stronger stats by vault type. See [Reward stat boost](Feature-Container-Contents-Menu#vaults-authored-per-player-rewards-and-an-unlock-key).

v0.1711.0 ([PR #2547](https://github.com/bh679/dungeon-train-mc/pull/2547), relay [#1054](https://github.com/bh679/dp-relay/pull/1054)) remembers rare vault finds across every passenger.
- The relay numbers each rare reward per item. The first passenger ever to pull one is told so in chat.
- Finds from the tougher vaults carry their number, who pulled them and the date in their description.
- No relay answer means no number. Free Play finds are never counted.

v0.1771.0 ([PR #2607](https://github.com/bh679/dungeon-train-mc/pull/2607)) moves the number, puller and date out of the description into the item's [Shift details](#gear-remembers-where-it-came-from-shift). Older finds move theirs the first time a player holds them.

v0.2357.0 ([PR #3276](https://github.com/bh679/dungeon-train-mc/pull/3276)) numbers tridents from plain trial vaults too. Their other rare finds (mace, heavy core, spawn eggs) still only count.

v0.1735.0 ([PR #2568](https://github.com/bh679/dungeon-train-mc/pull/2568)) adds a **minimum stack size** to every loot entry.
- The count cell reads `x2-5` once a min is set. Clicks still step the max.
- Cmd-click the count cell to type Min and Max. This is the only way to set the min.
- Saved as `"minCount"`, written only when above 1, so older pools load unchanged.
- Vault rewards rolled above an item's stack size pay out as separate items (totem 3-7 gives 3 to 7 totems). Chests still give one stack.
- Adds the **Luck II** potion (`dungeontrain:strong_luck`, 2:30), which unlocks the bigger chest bonus and the 2x vault reward.

v0.1743.0 ([PR #2578](https://github.com/bh679/dungeon-train-mc/pull/2578)) adds **book enchantments** to loot entries.
- An enchanted book added from the hand keeps its enchantments.
- Book rows get **Enchants** (how many random enchantments, e.g. 1-7), **Level** (a min-max range, each enchantment capped at its own top level; `max` by default) and a **List** of every enchantment the roll could pick, each on or off.
- Enchantments a mod adds later stay off until a builder decides: the List cell turns amber ("3 new") and the menu says so on opening.
- The rarest vault's book reward now gives 1-3 books with several strong enchantments.

v0.1753.0 ([PR #2589](https://github.com/bh679/dungeon-train-mc/pull/2589)) makes rarest-vault gear far stronger and rebalances the rarest and ominous vault tables.
- Dungeon Trial vault rewards roll as if found 2000 carriages further on, then take 1.25x damage and armor. See [Reward stat boost](Feature-Container-Contents-Menu#vaults-authored-per-player-rewards-and-an-unlock-key).
- Vaults already placed keep their old item list; the stronger roll applies to them too.

v0.1756.0 ([PR #2588](https://github.com/bh679/dungeon-train-mc/pull/2588)) lets a container item in a loot pool come out **pre-filled**.
- Container rows get a **Contents** cell: click it holding a loot prefab to fill that item from the prefab, or with anything else to clear it.
- Saved as `"contents": "<prefab id>"`, written only when set, so older pools load unchanged.
- The fill is fixed per outer roll and differs per slot. It is one level deep (containers inside roll empty), and a missing prefab gives an empty item.

[PR #3509](https://github.com/bh679/dungeon-train-mc/pull/3509) makes **BetterEnd pedestals** and the [Stage Pedestal](Feature-Stage-Placeholder-Blocks#stage-pedestal) loot containers. Each holds one rolled item, always a count of 1. Infusion and Eternal Pedestals are left out.

→ [Read more](Feature-Container-Contents-Menu)

## Links in chat, and links to a setting

Our own addresses are clickable in game chat, Live chat and title-screen chat. Every other address stays plain text.

- **What links:** `dungeon.training`, `brennan.games` and `brennanhatton.com` (subdomains included), and our own mod and modpack pages on CurseForge and Modrinth. `OwnAddresses` checks the parsed host and path, so look-alikes don't link. The project list is `own_projects.json`.
- **On air:** `PatternCensor` hides web addresses in chat while a stream is live, but leaves ours readable.
- **Typing on air:** while a Live Eye streamer has a text box open (chat, a sign, a menu search box), viewers see a chat-style bar bottom left above the hotbar, "Name is typing" with three dots (`client/live/StreamTypingBar`). It is drawn on the viewers' copy only, uses the Name on stream setting ("Typing" with no name or in Kid mode), and what is typed still never goes out.
- **Links to a setting:** a line holding `Options / Dungeon Train / General / Difficulty` draws that path as a link, in the reader's language, that opens the Options screen at the setting. Leaving the setting off opens the tab.
- **`/options dungeontrain <tab> [setting]`** sends that line. Only the Developer can run it: on the Live page, in #live-eye (everyone in that stream's chat gets it), or in a player's Discord thread (only that player). Each step autocompletes, and an unknown name is never sent.
- **Settings list:** `options_catalog.json`. `OptionsCatalogTest` fails when it no longer matches the Options screen; run it with `DT_UPDATE_OPTIONS_CATALOG=1` to refresh it. Each release copies it to the relay.
- Older clients show the path as plain text.

## Report Live chat bots

**Since:** v0.1881.0 ([PR #2732](https://github.com/bh679/dungeon-train-mc/pull/2732), relay [dp-relay#1311](https://github.com/bh679/dp-relay/pull/1311))

A player whose Discord is linked (`/discord`, then `/dtlink` in Discord) sees a grey `[⚑]` after each Kick and Twitch line in the Live chat. Click it, confirm, and the line is deleted the way an admin's delete does it: in game, on the website, in #live-eye, and on Kick or Twitch. The channel owner's and moderators' lines can't be reported.

- **Proof of who reports:** `/discord` codes now come with a report key, kept in `config/dungeontrain/live-report-key.json` (`client/live/ReportKeyStore`). A report (`POST /live/chat/report`) must carry it; a uuid alone is refused (`bad_key`). Links made before this need `/discord` once more (`relink_needed`).
- **Limits:** 10 reports per reporter an hour; anyone banned from the Live Eye chat can't report.
- **For a later consensus rule:** the relay keeps one row per reporter and message (`live_chat_reports`); `distinctReporters(senderKey)` counts them.
- Code: `client/live/LiveBotReport` (flag, confirm, chat action `live-bot-report`); relay `live-chat-reports.js`.

## Report a found photo

**Since:** v0.1996.0 ([PR #2857](https://github.com/bh679/dungeon-train-mc/pull/2857), relay [dp-relay#1373](https://github.com/bh679/dp-relay/pull/1373))

A found community photo shows a faint warning icon after **X** in its button row (full brightness on hover, tooltip "Report this photo"). It opens a reason picker drawn over the photo:

- **Text with an inappropriate message >** and **Something else >** each open the same 8 topics: Sexual content, Self-harm or suicide, Personal info, Violence or threats, Hate speech, Bullying or harassment, Dangerous or illegal, Swearing. These are the relay's moderation categories, minus spam.
- **Hate symbol** is a reason on its own.
- Clicking a reason outlines it and turns **Cancel** into a red **Report** button. Sending prints a short chat reply and closes the photo, which then burns as usual. Esc clears the selection, then goes back a page, then closes the picker; the photo stays open.

How it works:

- **Drawn inside Exposure's photo screen** (`client/PhotoReportOverlay`), not as a screen of its own: opening another screen would close the photo, count the view and burn it before a reason is picked. While open, the picker takes clicks, scroll and keys.
- **What is sent:** `PhotoReportPacket` carries only the reason (`hate_symbol`, `text:<topic>` or `other:<topic>`). The server reads the photo id from the hand, checks the reason (`compat/photo/PhotoReportReason`) and network consent, and queues `POST /photos/report` on the relay outbox (`compat/photo/PhotoReports`). PROTOCOL 215.
- **Relay** (`photoreports.js`): one report per player per photo, 20 per hour per player. An approved photo is held (`pending`, out of the pool) once at least 2 players report it and they make up at least 25% of its viewers (`PHOTO_REPORTS_MIN`, `PHOTO_REPORTS_RATIO`). Each report pings the ops webhook. The admin Photos page has a **Reported** filter with each photo's reasons.
- Only found photos get the icon. Your own prints keep Trash, and book and lectern reports are unchanged.

### Kid mode and the review page

**Since:** v0.1998.0 ([PR #2859](https://github.com/bh679/dungeon-train-mc/pull/2859), relay [dp-relay#1376](https://github.com/bh679/dp-relay/pull/1376))

- **Hidden from kids at once:** any report sets `player_photos.kidSafe = 0`. A Kid-mode world (or one whose host can't be resolved, fail-closed like the book pool, `WorldLanguage.hostFetchesKidSafeBooks`) asks `/photos/pool?kidsafe=1` and never gets it. The answer's `notKidSafe` names held photos reported since they were fetched, and `SharedPhotos.refreshPool` drops them. Adult worlds are unchanged.
- **Review page:** relay dashboard Photos > **Reports** (`#/photos/reports`). Tiles on the left with Keep and Ban; a preview on the right with the reasons, "n reports of m viewers", and Keep, Adults only, Hold, Ban, Undo and full size. Keys: arrows, K, A, H, B (twice), U, Enter.
  - **Keep:** live and kid-safe. **Adults only:** live, still hidden from kids. **Hold:** out of every pool. **Ban:** rejected, image deleted, no undo.
  - A new report after a review brings the photo back to *To review* and hides it from kids again. A review never revives an expired photo.
  - Relay: `photoreports.js` (`review`, `undo`, `queue`), routes `GET /photos/reports`, `POST /photos/<id>/review[/undo]`; page `web/js/photo-reports-view.js`.

## [Community item trade values](Feature-Item-Values)

**Since:** v0.1055.0 ([PR #1696](https://github.com/bh679/dungeon-train-mc/pull/1696), relay [PR #618](https://github.com/bh679/dp-relay/pull/618))

What items trade for with villagers is tuned by the community at [dungeon.training/items](https://dungeon.training/items/). Discord members suggest a value (or the villager trade they want), vote Support / Reject on each other's suggestions with a reason, and approvers settle them on the same page. Every item shows its icon, value and what a villager actually pays. Approved values ship in the next build through `./gradlew pullTradeValues`.

→ [Read more](Feature-Item-Values)

## Wandering traders sell one Dungeon Train item

[PR #2507](https://github.com/bh679/dungeon-train-mc/pull/2507) gives every wandering trader one extra offer at the top of its list, with a stock of 1. It is rolled once, when the trader's stock is first generated.

| Item | Weight | Price |
|---|---|---|
| Disposable Camera | 5 | 6 emeralds |
| Edible Backpack | 3 | 10 emeralds |
| Your Photo Album | 3 | 6 emeralds |
| Golden Edible Backpack | 1 | 10 emerald blocks |
| Live Eye | 1 | 40 emeralds |

- The Live Eye follows the [same rules as loot](#live-eyes-and-tvs-in-train-loot), so a buyer who can't have one gets a TV.
- The album becomes the buyer's own when taken in hand.
- Traders whose stock was generated before this update keep their old list.

## Community Rewards and the Contribute screen

**Since:** v0.1400.0 ([PR #2146](https://github.com/bh679/dungeon-train-mc/pull/2146), relay [PR #866](https://github.com/bh679/dp-relay/pull/866), [PR #839](https://github.com/bh679/dp-relay/pull/839))

Every "Support the solo-dev" button (title screen, pause menu, builder pause menu, Credits) and the death screen's Contribute window open one Contribute screen: three gift tiers, a featured Community Reward with arrows to browse the rest, See All Rewards, Any Amount and Monthly on Patreon, and a currency picker (gifts are made in AUD). The rewards page shows Community Rewards (purple) and Personal Rewards (green, what each gift to the dev brings: name aboard, Priority Books, book copying from $30).

A Community Reward is one gift that switches something on for everyone for 30 days; a gift while it is on queues the next month. Only rewards whose effect is built can be given: the relay's `REWARDS_OPEN` (today `quicker_streams`, A$94: stream delay 30s to 6s) is sent as `rewardsOpen`, and every other Give reads "Soon". Give opens the relay's `rewards_pay` checkout (Stripe), which returns to [dungeon.training/thanks](https://dungeon.training/thanks/); the Stripe webhook (and the 15-minute poller as backstop) records the gift and turns the month on. Dev builds: `/dungeontrain-debug-contribute none|some|all|give|relay` previews reward states.

### Amounts follow the rewards already on

**Since:** v0.1606.0 ([PR #2420](https://github.com/bh679/dungeon-train-mc/pull/2420), relay [PR #997](https://github.com/bh679/dp-relay/pull/997), 0.284.8)

Each reward has a **solo base**: what it costs to run alone. It is raised by the cost factor of every other reward that is on, prorated by how much of the new gift's month that reward overlaps, which counts its queued months too. So whichever reward is given first is the smaller gift, and a reward about to end barely moves the others.

```
amount(R) = ceil(base(R) × Π over other rewards O: 1 + (factor[O→R] − 1) × overlap)
```

**Solo bases (A$):**

| Reward | Base |
|---|---|
| Quicker Streams | 94 |
| Two Streams | 100 (was 140) |
| Voice on Stream | 160 |
| HD Streams | 90 |
| Replays Kept | 80 |
| Live Translations | 90 |

**Factors** (row is the reward being given, column is the reward that is on; blank means no raise):

| Reward being given | Quicker on | Two on | HD on | Replays on |
|---|---|---|---|---|
| Quicker Streams | | ×2 | | |
| Two Streams | ×1.4 | | ×1.2 | |
| Voice on Stream | | ×2 | | |
| HD Streams | | ×2 | | ×1.5 |
| Replays Kept | ×1.2 | ×2 | ×2 | |
| Live Translations | | ×1.5 | | |

**Overrides:** both tables live in the relay's `rewards.js`, and env `REWARD_PRICE_AUD_<ID>` / `REWARD_FACTOR_<ROW>_<COL>` (a factor must be ≥ 1) override them.

**How the quote flows:**
- The checkout charges the quote and records it in Stripe `metadata.price_aud`.
- `reward-gifts.js` credits the gift at that amount, never below the base.
- The jar's donation summary carries `rewardPrices: {id: {aud, base, raisedBy: [{id, untilMs}]}}`.
- The support page's summary keeps `rewardPrices` as numbers and adds `rewardQuotes`.

**In the mod:**
- `client/live/life/LiveRewards` parses the quotes.
- `client/support/CommunityRewards` (`amountShort`, `amountFull`, `raisedLine`) shows a raised amount on the Contribute card, the rewards page and the payment confirm.
- A grey "Higher while X is on" line names the raising rewards.
- A relay that sends no quotes leaves the lang-key amounts.

**Tier buttons:** the $10/$30/$70 tier row shows only while the relay's `/links` carries `payment_checkout` (env `PAYMENT_CHECKOUT_URL`). A local test relay without it shows Any Amount and Patreon instead.

### Live on TikTok

The Dungeon Train TikTok is fed by hand from TikTok LIVE Studio, which shows the relay's Live screen page. While a player's stream is the one on that page and TikTok says the account is live, the relay's presign reply carries `outputs.tiktok: "live"` and the streamer sees one chat line per stream: "You are also live on [TikTok logo]" ([`LiveStreamController`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/LiveStreamController.java), [`LiveWatchLinks`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/LiveWatchLinks.java)). TikTok viewers are added to the viewer count. With the TikTok Streams switch off (Options, Account, Socials) TikTok gets the off-air train clips and no line is said. The TikTok read is unofficial; when it fails there is no count and no line.

## Two Streams: a second Live Feed channel

**Since:** v0.1507.0 ([PR #2290](https://github.com/bh679/dungeon-train-mc/pull/2290); relay [PR #931](https://github.com/bh679/dp-relay/pull/931) adds the second slot, [PR #933](https://github.com/bh679/dp-relay/pull/933) the side-by-side Live page and Twitch restream)

The Two Streams Community Reward (from A$100, one month) opens a second Live Feed channel. While it is on and someone is already live, the next Live Eye put on goes live on the second channel instead of showing the takeover prompt (the relay's claim answers `channel: "second"`; the client says "Two Streams is on: you are live on the second stream"). The relay's status carries the primary stream as before plus a `second` block while both are up, so older clients and relays keep working: with one stream, or no second slot, everything below is the single-stream behaviour it always was.

- **Placed TVs** right-click through off, Stream 1, Stream 2, off; the Stream 2 step exists only while the server knows a second Live Eye is running (two streamers on it, or its 30 s relay poll). The second stream is a second cassette, `dungeontrain:live_cassette_2` (never a player's item, like the first); a TV on it shows Stream 1 while nobody is on the second. Sneak + empty hand stays Vista's default. ([`TvChannelCycle`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/vista/TvChannelCycle.java), [`TVBlockMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/vista/TVBlockMixin.java))
- **TV rooms** that come on while two streams are live tune half their screens to Stream 2, seeded per screen ([`TvSpawnPower.rollSecond`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/vista/TvSpawnPower.java)).
- **A TV on your head** shows both streams, one above the other, unless the pinned box is at its largest size. In the inventory, click a pane to watch only that stream, click again for both. The TV item remembers the pick (`tv_stream` component, written by [`TvStreamChoicePacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/TvStreamChoicePacket.java)); a switched-on, tuned TV that is broken drops with its stream ([`TvDropMemory`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/TvDropMemory.java)) and comes back on it when worn or placed. A TV with no memory follows Options / Dungeon Train / Stream "TV on your head shows" (Both by default). ([`HeadViewerPanes`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/HeadViewerPanes.java))
- **Server side**, a server may have two streamers at once ([`LiveStreamers`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/LiveStreamers.java)); an earlier streamer is only turned into a TV when the relay actually cut them off (`LiveClaimResultPacket.tookOver`).
- **Website**: the Live page shows both streams side by side by default with a Side by side / Stream 1 / Stream 2 picker (remembered per browser) and the Fit/Fill toggle applies to both halves; the Twitch restream composes both streams side by side while two are live, and Twitch chat can vote (`!view`, once per 5 minutes) for side by side or a single stream.

## Live Feed adaptive quality

**Since:** v0.1510.0 ([PR #2305](https://github.com/bh679/dungeon-train-mc/pull/2305)).

A Live Eye stream now picks its bitrate from how well the streamer's own upload keeps up, so a connection a little slower than the stream no longer makes viewers' playback drop. Measured on prod before this change: about 35% of stream-minutes came from streamers whose upload was just under the fixed 2,500 kbit/s.

- **Measuring:** every segment PUT to storage is timed ([`LiveUploadHealth`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/LiveUploadHealth.java)): how much of real time uploading takes, and the speed it reached. Relay presign calls are never counted, so a relay stall never lowers anyone's quality.
- **Deciding** ([`LiveQualityGovernor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/LiveQualityGovernor.java)): a ladder of 100/80/62/48/36/26/20% of the player's `bitrateKbps` (2500, 2000, 1550, 1200, 900, 650, 500 by default; floor 500). Steps down once uploads take over 90% of real time, straight to the rung the measured speed carries with 25% headroom; steps up one rung after 3 minutes of headroom; 45 s cooldown after any switch. Never above the player's own setting.
- **Switching mid-stream:** the encoder is swapped in the same relay session. The new ffmpeg appends to the old playlist (`append_list`, continuing segment numbers, `#EXT-X-DISCONTINUITY` at the join) and carries on its clock (`-output_ts_offset`), so web viewers, TVs, the relay's renditions and Twitch's copy see one discontinuity, not a new stream. The uploader holds the playlist while the old encoder writes its ENDLIST, which is taken out before anyone sees it. Picture size only changes between streams (Twitch is pushed with `-c:v copy`).
- **Remembering:** the upload speed a stream measured is saved as `learnedUploadKbps` in the live client config; the next stream starts at a rung that speed carries, and at 854×480 when it is under 1.3 Mbit/s.
- **Telling the streamer:** one chat line the first time a stream is lowered; every switch logs `live quality A -> B kbit/s`.
- **Off switch:** `adaptiveQuality = false` in `dungeontrain-live-client.toml` streams at `bitrateKbps` as before.
- **Testing:** `scripts/live/stub-relay.py --throttle-kbps N` (or `GET /ctl?throttle=N` while running) plays a slow streamer; `/report` lists recent segment sizes and lateness.

## Tipped arrows in train loot

[PR #3502](https://github.com/bh679/dungeon-train-mc/pull/3502) adds Healing and Regeneration to the pool. A loot entry for a tipped arrow with no potion stored gets its effect when the chest rolls. All of them within the same 50 carriages share one effect, picked with even odds per world:

| Carriages | Arrow |
|---|---|
| 0–49 | Weakness |
| 50–99 | Slowness or Healing |
| 100–149 | Poison or Regeneration |
| 150–199 | Harming or Healing |
| 200–249 | Poison II or Regeneration |
| 250+ | Harming II, Healing II or Regeneration II, picked again every 50 carriages |

Healing is there because it damages skeletons and zombies, which Harming heals. Neighbouring stretches never share an effect. Table: `ContainerContentsRoller#ARROW_EFFECT_TIERS`.

---

## Lucky loot — Luck potions add bonus items to train chests

v0.850.0 ([PR #1372](https://github.com/bh679/dungeon-train-mc/pull/1372)). DT's train loot is not vanilla loot-table machinery — `ContainerContentsRoller` bakes a chest's `Items` NBT at carriage placement, before any player exists — so vanilla Luck (`quality` weighting) never touched it. Now every chest and barrel also pre-rolls a set of **bonus candidates from its own pool** at placement ([`LuckyBonusRoller`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/LuckyBonusRoller.java), stored as `NeoForgeData.dt_lucky_bonus` on the block entity so it survives Sable moves, carriage snapshots and save/load; book placeholders excluded). The **first open** spends them ([`LuckyLootEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LuckyLootEvents.java), `RightClickBlock` in plot space): an opener with Luck gets several extra items dropped into **empty slots only** — stronger Luck, more items — with an action-bar "Lucky!" line; an opener without Luck gets nothing. Either way the bonus is consumed, so an already-looted chest can't be revisited with a potion. Base loot is never replaced and the base roll stays deterministic per seed — only whether the bonus is claimed depends on who opens the chest. Bad Luck costs items (see below); shulkers, dispensers and furnaces carry no bonus.

**Vases** (v0.867.0, [PR #1393](https://github.com/bh679/dungeon-train-mc/pull/1393)): decorated pots bake a **single** bonus candidate from their own pool at placement (`LuckyBonusRoller.VASE_BONUS`, same `NeoForgeData.dt_lucky_bonus` slot, baked even when the pot's base roll came up empty) and spend it on **break** rather than open — `LuckyLootEvents.onBlockDrops` (`BlockDropsEvent`, which covers mining and projectile shattering alike and hands over the pre-removal block entity). A breaker with any Luck gets the item **50% of the time** (`vaseBonusFor`, a coin flip — a vase only ever holds one item, so there is no tiered range), dropped into the same drop list and level as the pot's own contents, so on a carriage it spawns in plot space like the pot's own drop. The same PR fixed the chest bonus action-bar line, which had been rendering its raw lang key.

**Luck III to V and Bad Luck** ([PR #3116](https://github.com/bh679/dungeon-train-mc/pull/3116)): every Luck level up to V now counts (`LuckyBonusRoller.levelOf`). Chests and barrels claim I 3-7, II 5-10, III 8-13, IV 11-16, V+ 14-20 bonus items and bake 20 candidates (was 10; each candidate is seeded by its own slot key, so the first ten are unchanged and already-placed chests keep theirs). Vases bake 2 candidates and give a quarter of an item per level on top of a quarter (I 50%, II 75%, III one, IV one + 25% of a second, V+ one + 50%). Vaults follow [`VaultLuck`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/VaultLuck.java): `floor(L/2)` extra Best rolls, an odd level adds one roll that is Best or Basic on a coin, an even level a 50% Basic roll; the coin is fixed per player and vault (`VaultLoot.luckCoin`), and a vault with no Best tier makes every roll Basic. **Bad Luck** (Unluck or negative Luck) now has a cost on the first open: chests lose 1-3 (I) or 3-6 (II+) rolled items, a vase's own item crumbles 50% (I) or always (II+) (settled before the break in `BreakEvent` / `ProjectileImpactEvent`, because the pot spills its item before `BlockDropsEvent`), and a vault holds back a quarter or half of its Basic items. Never the last item, never a vault's Best items. Luck is rolled once per container with the Hoarder Luck perk counted (`HoarderLuck.luckFor`); a perk roll of 0 leaves Bad Luck in force.

## Streamer Twitch links in Live chat

**Since:** v0.1672.0 ([PR #2498](https://github.com/bh679/dungeon-train-mc/pull/2498); relay [dp-relay #1022](https://github.com/bh679/dp-relay/pull/1022)).

A streamer with a Twitch saved on their account gets a clickable channel link in Live chat. Streamers without one get no line.

| Where | Goes live | You join |
|---|---|---|
| In game | "X is live. Their Twitch: twitch.tv/x", once per streamer and channel per 2 hours | "You're watching X. Their Twitch: twitch.tv/x", only you see it |
| Website chat | "X is live…", from the relay, or from the page if the stream starts with it open | "You're watching X…", only you see it |
| Twitch chat | "Now playing: X · twitch.tv/x", on go-live and every 15 minutes (`TWITCH_SHOUT_EVERY_MS`) | No join event; the repeat covers it |

Game and website chat never repeat on a timer. The relay's line stays out of Discord, where the go-live post already names the channel. Kid mode has no Live chat, so it shows neither line.

## Live Eye links follow the stream outputs

**Since:** v0.1975.0 ([PR #2833](https://github.com/bh679/dungeon-train-mc/pull/2833); relay [PR #1357](https://github.com/bh679/dp-relay/pull/1357))

The relay re-sends the Live Feed to DT's Twitch (plus simulcasts to YouTube, Kick and others) and, for streamers who opt in, to their own Twitch channel. Any of these can be paused (Nov 2026: paused to cut transfer costs). The relay's `stream-outputs.js` says which are `paused`, `on` or `live`, from the dt-twitch worker's own status files plus the Socials switches, and shows it on `/health` (`streamOutputs`), on `/live/status` and the claim reply (`outputs`), and on `/twitch/link/status` (`restreamPaused`).

- **Going-live line:** paused Twitch/YouTube/Kick logos are left out, and "…and on your channel" needs the restream running (`LiveWatchLinks`). Released jars stop saying it too: while the restream is paused the claim reply sends `twitch.restream: false`.
- **Options → Account / `/twitch`:** "Twitch restream is paused right now" while paused. The opt-in still saves.
- **Discord live post:** links DT's Twitch only while the push runs. **Event countdown (old jars):** a link to one of DT's own channels falls back to the update page while that output is paused.
- A relay that sends nothing (older) changes nothing in the mod. Streamer shout-outs ("Their channel", "Their Twitch") are unaffected.

## Live Eye status card

**Since:** v0.2591.0 ([PR #3517](https://github.com/bh679/dungeon-train-mc/pull/3517))

What the streamer sees while wearing the Live Eye: frame corners, one small card top-left, and the stream preview top-right. Viewers only see the white name pill.

![Live Eye status card beside short and long name pills](images/live-eye-status-card-2026-12.png)

- **On the card:** a blinking red dot, LIVE, the viewer count, and the mic. With the mic off, a hint says which key turns it on.
- **Mic bars:** five bars, each the loudness of 60 ms of your voice, newest on the right (`client/live/audio/VoiceBars`). They are measured before the automatic gain, so quiet and loud speech look different.
- **When space is tight** the card gives things up in order: 12,345 becomes 12k, then LIVE goes, then the eye, then the mic bars. Only then does it drop below the name pill.
- **With a screen open** the mic is a button. After death, End Stream joins it on the death pages.
- **Preview box:** starts at its smallest size while streaming. Click it to resize.
- Code: `client/live/LiveHudLayout` decides where everything goes and has no drawing in it, so `LiveHudLayoutTest` can check every language for overlaps. `LiveRecOverlay` draws it.

## Live Eye stage effects

**Since:** v0.2281.0 ([PR #3186](https://github.com/bh679/dungeon-train-mc/pull/3186); relay [PR #1461](https://github.com/bh679/dp-relay/pull/1461))

While a player streams, their Live effect shows how safe the stream is from a takeover. Only one shows at a time:

| Effect | When | What it means |
|---|---|---|
| **Live** | Protected (first 10 min, plus the Safe Duration perk's holder share) | You're live. Viewers see what you see. |
| **Live: Vote** | Community Vote (to 20 min, plus the perk's whole extra) | If someone else puts on a Live Eye, it opens a vote. |
| **Live: Open** | After that | The next person to put on a Live Eye takes over. |

- The relay's claim reply carries `tenureMs` (on-air time carried across re-wears), `holderVoteMs` and `takeoverMinMs`. The client sends "time until Vote / Open" in the LIVE `LiveClaimResultPacket` (protocol 241), and the server swaps the effect as each deadline passes ([`LiveStage`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/LiveStage.java), [`LiveEffectEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LiveEffectEvents.java)).
- A relay that sends none of the fields: 10 + 20 min counted from going live. The second channel (Two Streams) always shows Live.
- An AFK offer that drops the holder's tenure isn't reflected until their next claim.

## Live Eyes and TVs in train loot

v0.1213.0 ([PR #1915](https://github.com/bh679/dungeon-train-mc/pull/1915)). The Loot, Iron Loot, Starter, Vase and Writing pools carry a **Live Eye slot** (`dungeontrain:random_live_headpiece`) and a **TV** (`vista:television`). Loot is baked with no player present, so the slot bakes a *pending* Live Eye that resolves for the **first player who sees it** — opening the container, breaking it, looking at it with **Jade** (`compat/jade/LiveEyeJadePlugin`, a server data provider that runs ahead of Jade's storage tooltip), or the stack reaching their inventory ([`LiveEyeLootResolver`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LiveEyeLootResolver.java)). It stays a Live Eye unless the player already holds one (inventory, worn or ender chest), saw one in a container in the last **15 minutes** (`live_eye_seen_at` attachment, game ticks), is a Kid with Livestreaming off, or **someone is live on the Live Feed** and the 10% keep roll fails — then it becomes a TV. TVs are never limited. "Someone is live" is the relay's public `/live/status`, polled by the server every 30 s while players are online (`player/ServerLiveStatus`), or a streamer on the same server. Drifting shared carriages resolve only on pickup, so a resolution never syncs to other worlds. Expected rates (Overworld, levels 1–30): ~1.8 Live Eyes and ~0.5 TVs per 100 carriages with no one streaming; ~0.18 and ~2.1 while someone is. Since v0.1221.0 ([PR #1925](https://github.com/bh679/dungeon-train-mc/pull/1925)) the TV is also listed in the **Dungeon Train — Narrative** creative tab, after the Live Eye.

**A free second channel counts as nobody live** ([PR #2344](https://github.com/bh679/dungeon-train-mc/pull/2344), relay [dp-relay #971](https://github.com/bh679/dp-relay/pull/971)). While the Two Streams reward is on and only one stream is on air, the relay's `/live/status` carries `twoStreams: true` and `ServerLiveStatus#isSecondChannelFree` holds (fresh answer, no live second stream, under two streamers on this server). Live Eye slots then skip the 10% keep roll (`isLiveForEyes`). TV-bearing rooms take the nobody-live weight, since they would crowd out rooms carrying Live Eye loot. TV block variant cells keep the live ×2, since none shares a cell with a container (`compat/vista/LiveTvWeighting`). A Challenge close call goes to the train handout, and other close calls still alert the streamer (`LiveCloseCallEvents`). If the relay doesn't send the flag, or its answer is stale, behaviour is as before.

**Boost while nobody is live** ([PR #3232](https://github.com/bh679/dungeon-train-mc/pull/3232)). While nobody is live for eyes (`ServerLiveStatus#isLiveForEyes`), the Live Eye slot's loot weight is ×10 until the first real Live Eye turns up (a loot eye resolving for a player, or the Challenge train hand-out). Then weights are as authored. The boost turns back on at server start and whenever the feed goes from someone live to nobody live; it is per server and not saved. Main loot chest share of rolled items: 2.31% normal, ~19% boosted (starter/iron loot/vase ~8–10%, writing ~31%). Each carriage's answer is fixed the first time it rolls. Eyes baked while boosted carry `dt_live_eye_boosted`; one first seen after the boost ended stays a Live Eye only 1 time in 10 (else a TV), so boosted carriages don't keep the boosted rate. ([`LiveEyeBoost`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LiveEyeBoost.java); dev: `/dungeontrain debug live-eye-boost status | sample <prefab> [rolls] | stream start|stop`.)

**Picking up a second Live Eye swaps it** ([PR #2399](https://github.com/bh679/dungeon-train-mc/pull/2399), v0.1588.0). A player carries at most one Live Eye. A dropped one can be picked up even when they already hold one: once it is in their inventory, every other Live Eye they hold (inventory, ender chest, Edible Backpack, or packed in a shulker box or bundle) becomes a TV, and chat says "You picked up a new Live Eye. Your old one turned into a TV." While they **wear** their eye or are **live**, a dropped one stays on the ground. A full inventory leaves both eyes alone. Eyes that arrive another way (a chest, `/give`) still follow the old rule: the extra becomes a TV, the worn one kept. Creative players are exempt. ([`LiveHeadpieceLootGate`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/LiveHeadpieceLootGate.java): `ItemEntityPickupEvent.Pre` decides and remembers the landing slot, `.Post` swaps.)

## [Prefab library (block-variant + loot)](Feature-Prefab-Library)

**Since:** post-[v0.76.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.76.0) ([PR #108](https://github.com/bh679/dungeon-train-mc/pull/108))

Two named prefab libraries authors curate by hand and browse via two new **left-side tabs** in the creative inventory. **Block-variant prefabs** are saved per-cell `List<VariantState>` snippets (the same shape the [block-variant menu](Feature-Block-Variant-Menu)'s Copy button captures); **loot prefabs** are saved per-container `ContainerContentsPool`s captured from the [container-contents menu](Feature-Container-Contents-Menu). Save buttons added to both world-space menus open a modal name screen; on submit the server writes a JSON sidecar and broadcasts a registry sync. Tab entries are vanilla `BlockItem` stacks (oak_planks, chest, barrel, etc.) with discriminator NBT, so the icon matches the source block exactly and tooltips are decorated with the prefab id. Right-clicking a block-variant prefab pastes the snippet to a target cell (cancels vanilla placement); right-clicking a loot prefab places the actual container block normally and a post-place handler rolls the pool to fill the new BlockEntity. Loot prefabs work anywhere; block-variant prefabs require an editor plot. Protocol bumped 9 → 11. **v0.967.0** ([PR #1558](https://github.com/bh679/dungeon-train-mc/pull/1558)) adds deleting: Cmd-click (Ctrl elsewhere) a prefab you saved to be asked whether to delete it. In dev mode, the dev can also delete bundled prefabs.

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

## [Lights and loot rows in the editor info panel](Editor-Templates#lights-and-loot-at-a-glance)

v0.935.0 ([PR #1495](https://github.com/bh679/dungeon-train-mc/pull/1495)). The editor screen's data sheet gains a **Lights** row (a small icon + count per light-block kind) and a **Loot** row: the build's total loot value, then a small icon + count per loot-bearing block kind, most valuable first, variant-only blocks corner-marked, hover for source / chance / value / best items as icons. Clicking the row opens **Loot pages** at the end of the panel's pager — every item the build can give, as a value-sorted icon grid paged so all show, hover for value and holding blocks. Reads containers-store pools and prefab links, container variant candidates, saved `Items`/`LootTable` NBT, suspicious sand/gravel, and `block_loot_defaults.json`; value reuses `ItemPowerScore`. Client UI only — no packets.

→ [Read more](Editor-Templates#lights-and-loot-at-a-glance)

## [Blocks page in the editor screen](Editor-Templates#blocks-page--swap-a-builds-blocks)

v0.1054.0 ([PR #1694](https://github.com/bh679/dungeon-train-mc/pull/1694)). The X editor screen's detail pane gains a **Blocks page** (opened from the data sheet's Blocks count): every block the build uses — structure blocks and block-variant candidates — as an icon grid with counts. Standing in the build, clicking a cell replaces that cell's blocks with the held block, keeping orientation, as one undo step. A re-skinned cell stays separate from any other cell of the same block until the template is saved, then cells merge one per block (`TemplateBlockGroups`, server-side per player; dropped on editor or builder save). Off-plot the page is a read-only tally of the saved file. Undo/redo hotkeys now also work while the X screen is open. Protocol 105 → 106 (`template_block_groups_edit` / `template_block_groups_sync`).

→ [Read more](Editor-Templates#blocks-page--swap-a-builds-blocks)

## Quick toggles in the editor X menu

v0.1939.0 ([PR #2795](https://github.com/bh679/dungeon-train-mc/pull/2795)), reworked in v0.1945.0 ([PR #2800](https://github.com/bh679/dungeon-train-mc/pull/2800)). A small **▼** arrow just left of the X menu's **Settings** tab drops down a single row of three icon toggles, no labels (green = on, grey = off; hover for the name, state and a tip). The row stays open so several can be flipped; Esc or a click elsewhere closes it.

- **Mirror** pauses live mirroring for every template at once: blocks, block variants, the undo record and the Effortless Building preview. Each template keeps its own X / Y / Z / V axes, so On picks up where it left off; *Rebuild mirror* still works while paused. World setting; `/dt editor mirror live on|off`.
- **Menus** is the Editor Menus mode. It reads On for Auto and On; Off hides the floating editor panels, and switching it back on returns to whichever of Auto / On it was before.
- **Frame** is whether Contents plots stand inside their carriage shell. Off clears the shell (floor, walls, roof) on every standing Contents plot and on Workbench staged contents builds, keeping the interior; On stamps it back. Saves only ever capture the interior, so nothing about the template changes. World setting, also a **Frame On / Off** row in Settings; `/dt editor frame on|off`. Turning Frame off starts every creative player in the editor world flying, so nobody drops out of their build.
- **Auto fly** (Settings row only, not in the icon row; default On): a creative player who falls 2+ blocks below the plots' bedrock frame starts flying. World setting; `/dt editor autofly on|off`. Code: `editor/EditorAutoFly`.

Mirror, Frame and Auto fly persist with the world (`DungeonTrainWorldData`) and sync to clients by `EditorQuickTogglesPacket`; protocol 201 → 202 → 203. Code: `client/menu/editorscreen/EditorQuickMenu`, `editor/EditorQuickToggles`.

### Editor Settings follow the player ([PR #3750](https://github.com/bh679/dungeon-train-mc/pull/3750))

The Train Editor button makes a new world each time, so world-saved Settings used to start on defaults, and Editor Menus (memory only) reset on every rejoin. The client now keeps every editor Settings choice in `dungeontrain-client.toml` → `editorSettings` and sends it at login.

- **Yours anywhere** (any world or server): Editor Menus mode, the mode Menus returns to from Off, and the Welcome Panel.
- **Only in worlds you host** (singleplayer or LAN host): Mirror, Frame, Place by Weight, and Observers, Fluid Flow, Auto Fly, Redstone, TNT and Mobs (editing and test values). On someone else's server the world keeps its own.
- An empty `editorSettings` changes nothing: the first world opened seeds it from that world. Shared rows are recorded only while hosting, so a friend's world never overwrites yours.
- The Welcome Panel is recorded when you open or close it, not seeded from a world.

Flow: `EditorPrefsPacket` (client to server at login) → `editor/EditorPrefsService` applies through the existing setters → `EditorPrefsAckPacket` → `client/EditorPrefsSyncClient` compares the client mirrors with the saved line once a second and writes changes. Format and rules: `editor/EditorPrefs` (`EditorPrefsTest`).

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

Books written and signed by real players, moderated and shared through the mod's relay, then handed back out as vanilla written books in carriage chests. Distinct from [Random Books](Feature-Random-Books) (bundled JSON flavour books): community books are authored by the playerbase and their selection is **personal to each player**, not world-scoped. The loot slot is an editor-only placeholder `dungeontrain:random_playerbook` baked **pending** at container-load and resolved **per player when it first reaches their inventory** (a per-second inventory sweep, so it resolves out of chests, chiseled bookshelves, hoppers, or shift-click). `SharedBookSelector` runs a priority chain over the relay pool snapshot: **eligibility** (no repeat within a life, unless still-unread and two carriage groups behind — the far-behind escape) → **language bucket** (your language + translations drain before other languages; an absent family falls back to English) → **unread-first** (soft, and persists across lives *and* worlds) → **weight tier** (translated books docked one weight) → seeded random. On pool exhaustion the per-life de-dup relaxes and repeats a community book rather than degrading to a built-in; if the relay is unreachable or empty the pending placeholder is already a real built-in book, so the slot is never empty. Read history is **global and client-side** (`dungeontrain-client.toml`, mirrored to the server via `SharedBookReadSyncPacket` → `SharedBookReadMirror`) — because DT death spawns a fresh-seed world, this is what makes a book read in one run stay read in the next; the relay also personalises the pool per account (`/books/pool?uuid=`). Server master switch `discoverSharedBooksEnabled` (no per-player consent needed to read loot). Since v0.608.0 ([PR #1033](https://github.com/bh679/dungeon-train-mc/pull/1033), relay [PR #430](https://github.com/bh679/dp-relay/pull/430)) book text is **sanitized on both sides of the wire** — the relay cleans what it serves (on intake *and* on serve, so books stored before the guard existed are cleaned as they're handed out), and the mod cleans again at `BookFactory.buildPlainBook` rather than trusting the relay. Control characters, lone surrogates, ZWSP/BOM and Zalgo combining stacks go; `§` is stripped from titles and author names (which reach chat and tooltips) but **kept in page bodies**, where styling your own book is a feature. Bidi marks and ZWNJ/ZWJ are deliberately preserved — stripping them would mangle right-to-left writing and break emoji sequences. Every length cap now truncates without splitting a surrogate pair, closing the one purely-structural crash a player could trigger (an emoji landing on the title or page cap). Since v0.1260.0 ([PR #1969](https://github.com/bh679/dungeon-train-mc/pull/1969), relay [PR #759](https://github.com/bh679/dp-relay/pull/759)) books from a **fallback language fade in as a player's own language runs out**: with fewer than 10 unread in-language books by other writers left, a growing share of picks comes from English (or, for English players, the biggest other language per the relay's `/books/languages`), reaching every pick at none left; while it is active the player's own books are capped at 5% of picks (`SharedBookSelector.fallbackShare`, `FallbackBookPool`, `BookLanguages`). It depends only on what is left to read, not on how much the player has written. Since v0.1265.0 ([PR #1975](https://github.com/bh679/dungeon-train-mc/pull/1975), issue [#1970](https://github.com/bh679/dungeon-train-mc/issues/1970)) players can **read in more than one language**: Options → Dungeon Train → General → **Book Languages…** lists the game language plus any added ones (searchable picker of Minecraft's languages, up to 8), each with a **weight 1–5** (default 1) and a live share of books. The settings sync to the server (`ReadingLanguagesSyncPacket` → `ReadingLanguagesMirror`, per player), each extra language gets its own relay window (`FallbackBookPool`, its own session), and `SharedBookSelector.byWeightedFamily` rolls each pick's language by weight among the languages that still have unread books; a used-up language's next page is fetched and waited for so bursts keep the ratio. The fallback fade counts unread books across all reading languages and never falls back to one of them. When signing a book and quill, a player with extra languages gets a **Language** dropdown beside the book and a grey *Language: …* line under the byline; the pick (`BookLanguagePacket`) files the book — and lectern letters — under that language, and the server only honours one of the player's own reading languages. No extra languages → no dropdown and exactly the old picks. No relay change; protocol 126.


Since v0.1231.0 ([PR #1934](https://github.com/bh679/dungeon-train-mc/pull/1934)) the book & quill screen is quieter and tells writers the rules up front. The bundled [Scribble](https://www.curseforge.com/minecraft/mc-mods/scribble) mod's **save-to-file / load-from-file** and **insert-page** buttons are hidden by default; *Book File Buttons* and *Insert Page Button* under Options → Dungeon Train → General bring them back (client config `[scribble] fileButtonsVisible` / `insertPageButtonVisible`). Undo/redo, delete page and the B/I/U/S/k column are untouched. A small **ⓘ** above Bold shows, on hover, what the train won't take — slurs or hate, sexual content, real names / contact info / socials, self promo, threats or gore, bullying, self-harm, illegal stuff, swearing, spam or gibberish — in a tooltip pinned beside the book (right of the button when it fits, otherwise left of the book) and hidden while signing.

→ [Read more](Feature-Community-Books)

## Copy Book button (supporter perk)

**Since:** v0.1363.0 ([PR #2126](https://github.com/bh679/dungeon-train-mc/pull/2126))

A thank-you for supporters: a **Copy** button on the book-reading screen (`BookCopyButton`, every `BookViewScreen`, lecterns included) that puts the book on the clipboard as plain text: title, `by <author>`, then every page separated by blank lines (`BookCopyText`; formatting stripped, trailing empty pages such as the vote page dropped). It sits right of the rightmost bottom button (Done, or a lectern's Take Book), re-measured each frame, and reads *Copied* for 2 s after a click. Shown only when **both** the client config `[books] copyButton` (Options → Dungeon Train → General → *Copy Book Button*, **off by default**) is on **and** `SupporterStatus` says the player has given **$10 AUD or more** in total: the relay's `/donations/summary?name=&uuid=` `you.totalUsd` (a legacy key name; the relay fills it in AUD). The check needs network consent and re-asks at most every 10 minutes. For everyone else the Options row is greyed out with *"For supporters ($10 AUD or more)"*. Client-only: no packet, no protocol bump. Dev builds can force either side with `-Ddungeontrain.supporter=true|false`.

## [Book voting — 👍/👎 on community books, vote-tinted burns, vote-weighted loot](Feature-Book-Voting)

**Since:** [v0.489.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.489.0) ([PR #816](https://github.com/bh679/dungeon-train-mc/pull/816))

Every player-written [community book](Feature-Community-Books) ends with a **virtual vote page from the train itself** — a dimmed page (visibly not the author's parchment) reading *"The train asks,"* plus one of 10 questions (stable per book), with thumbs-up/down sprites labelled **(Y)es**/**(N)o**. Zero mixins: the page is appended via the public `BookViewScreen.setBookAccess` on `Init.Post`, so the vanilla forward arrow and page indicator discover it on their own. Clicking a thumb or pressing **Y**/**N** from *any* page commits instantly — the vote is sent (`BookVotePacket`, PROTOCOL 46 → 47), the book closes, and the train answers with one of 30 gray chat lines (10 yes / 10 no / 10 general). The server re-validates the held stack's identity, stamps `dt_book_vote` (±1) into CUSTOM_DATA — so the vote works fully offline — and consent-gates a POST to the relay's `/books/vote` (durable outbox, last-write-wins on `clientTsMs`, same-vote retries deduped server-side). The stamped vote **tints the burn**: green (👍) or red (👎) flame dust mixed 50:50 with the vanilla orange flame; unvoted books stay orange and Death Notes keep their soul burn (soul takes precedence). Relay-side (dp-relay ≥ 0.52.0), votes become a bounded factor `clamp(1 + 0.5·(up−down)/(up+down+K), 0.5, 1.5)` applied as a weighted sample **within** the operator's curation weight tier in `/books/pool` selection — tiers stay absolute, worst within-tier skew 3:1, and a downvoted book gets rare but never impossible. Dev-authored content (random/starting/narrative books, letters, deathnotes) is not votable — enforced client-side *and* in the packet handler. Kill switch `BOOK_VOTES_ENABLED` relay-side; no votes → selection byte-identical to before. Since [v0.494.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.494.0) ([PR #821](https://github.com/bh679/dungeon-train-mc/pull/821)) the entire vote flow — prompts, (Y)/(N) labels, and all 30 train replies — is localized into all 19 non-English languages (hotkeys stay Y/N everywhere).

→ [Read more](Feature-Book-Voting)

## Replying to books and the mailbox ("Got Mail?")

[PR #3010](https://github.com/bh679/dungeon-train-mc/pull/3010), relay [PR #1405](https://github.com/bh679/dp-relay/pull/1405). The last page of a player-written [community book](Feature-Community-Books) has a **Book and Quill icon button** beside Done (tooltip *Reply*; greyed out without a Book and Quill). Pressing it closes the book and opens the player's Book and Quill with line 1 set to the original author's name and a comma, cursor on line 2 (`client/BookReplyButton`, `narrative/reply/ReplyStart`). Only one book of a stacked Book and Quill becomes the draft, and while it is a draft it is visibly named *Reply to <original>*.

- **Titles:** signing names the book `Re:"<original>"`, then `Re:"<original>" 2`, `3`... for later replies by the same player. A reply to a reply always names the original (`ReplyTitle`). The relay assigns the final number and refuses an unknown parent.
- **Finding replies:** replies never enter the open pool. A reply can turn up in loot (20% share, `ReplyLoot`) only once the reader has read the book just before it in the chain, ordered by relay id (`POST /books/replies/unlocked`).
- **Mail:** replies to books a player wrote are their mail (`GET /books/mail?uuid=`, `ReplyMail`). While they have unheld mail, a copper **mailbox** turns up on the train, in copper, weathered or oxidized finish, with a lamp lit while it holds mail ([PR #3016](https://github.com/bh679/dungeon-train-mc/pull/3016), [PR #3018](https://github.com/bh679/dungeon-train-mc/pull/3018)).
- **Note stories by mail** ([PR #3126](https://github.com/bh679/dungeon-train-mc/pull/3126)): the story of a Death Note or Love Note the player wrote that has landed in someone else's world (`CursedStoryPool`) is mail too, read before replies (`mail/NoteStoryMailSource`, a second slot in `MailSources`). It used to come as a violet lightning strike in place of the welcome book, and once mid-life between carts; both strikes are gone, so the welcome strike always gives a welcome book. Reading the story still burns it and retires it; an unread one comes back next life. A story book is not the life's welcome book, so it never costs The Far Start. Dev: `/dungeontrain debug mailbox mail note [death|love] [outcome]`.
- **Flowers by mail** ([PR #3433](https://github.com/bh679/dungeon-train-mc/pull/3433), relay [dp-relay #1547](https://github.com/bh679/dp-relay/pull/1547)): die while in the Live chat and, if anyone plants you a flower, a book "Flowers for `<name>`" is mail 5 minutes later, read after note stories and replies. It tells how you died, every flower and who planted it, and one of five closing lines. The relay keeps the flowers (`live-chat-tributes.js`, 30 days; a tribute a moderator deletes leaves the book), so it finds you in a new world too. `narrative/FlowerTributePool` asks `GET /live/chat/tributes` once a minute for 12 minutes after a login or death, only with internet consent and never in Kid mode; each book is given once. Test with `/dungeontrain debug mailbox mail flowers <n>`.
- Packets `BookReplyStartPacket`, `OpenReplyEditorPacket`, `MailHeldSyncPacket`, `MailHeldNotifyPacket`; protocol 231.

## Priority Books: the thank-you a donation carries

v0.1361.0 ([PR #2122](https://github.com/bh679/dungeon-train-mc/pull/2122), relay [PR #835](https://github.com/bh679/dp-relay/pull/835)). The Stripe tier gifts ($10 / $30 / $70 AUD) were always sold as the "Dungeon Train Priority Book" unit, and the relay granted `book_credit_grants` per payment; now the mod spends them. A Priority Book makes one of the giver's own community books turn up **far more often** in other players' trains (relay `books.withPriority`, a bounded 10× boost **within** the book's weight tier, never a jump ahead of the free corpus or operator curation).

- **Seeing them:** the Contribute page shows "N Priority Books waiting" (`DonationSummaryClient` → relay `you.bookCredits`, and `BookCredits` → `/books/credits`). Both send the player's uuid + name **only with network consent**; without it every surface hides.
- **At signing:** a yellow star sits beside *Sign and Close* (`PriorityBookSignToggle`). Pressed, it fills, the corner badge counts down to what will be left, rounded gold glows behind the book (`BookEditScreenPriorityGlowMixin`: vanilla's `renderBackground` skips `super`, so `BackgroundRendered` never fires there) and a thank-you note appears under the sign warning. The choice travels as `PriorityBookIntentPacket` ahead of vanilla's sign packet (consume-once `PriorityBookPending`); the upload carries `priority:true` and the relay spends at submit, even while the book is pending review, and **refunds the credit if review rejects it** (`book_credit_spends.released_ts`).
- **On a book already shared:** the vote page of the author's own *approved* copy (author library or loot) offers "Make this a Priority Book (N left)", two taps → `BookPriorityPacket` → relay `/books/credits/spend`. `BookPriorityTag` marks the copy, stamped from `/books/stats`, the own shelf and a confirmed spend.
- **Confirm on your own book** ([PR #2249](https://github.com/bh679/dungeon-train-mc/pull/2249), v0.1464.0): the star on your own book (10 Book Boosts) first opens an in-book panel, "Boosting your own book costs 10 boosts, boosting someone else's costs 1.", with Do it / Cancel and a "Don't show this again" box (`client/BookBoostConfirm`). It's drawn inside the book screen, so the vote page keeps its state, and it swallows every click and key while it's up (Esc cancels, Enter does it). The opt-out is saved on Do it to `dungeontrain-client.toml` `[ownBookBoostConfirm] optedOut`. Boosting someone else's book (1 each) never asks.
- **Claim rules:** credits are keyed by the name the Stripe checkout carried (prefilled with the Minecraft name) and bind to the uuid on the first spend, so a later rename keeps them; a rename or typo before then is fixed by the operator's `reassign` (`#/books/credits`). Community Rewards gifts (`metadata.kind=community_reward`) earn none; Revolut and Patreon gifts are not book units.
- PROTOCOL 150 (two C2S packets). Chat lines report spent / held for review / not used (`PriorityBookResponses`).

## Gifting a donation to a friend: choose what they get

[PR #2750](https://github.com/bh679/dungeon-train-mc/pull/2750), relay [PR #1319](https://github.com/bh679/dp-relay/pull/1319) (0.368.0). After a Stripe payment, the [thank-you page](https://dungeon.training/thanks/) shows **Gift this to a friend**. The giver types the friend's Minecraft name and ticks which parts of the payment go to them. Unticked parts stay the giver's. The name box suggests names seen aboard as you type (`GET /support/gift/names`, 3+ characters, needs the payment's session id, 60 a minute per IP), and offers near misses as one-click chips. It can be changed or taken back ("Keep it all myself") for 24 hours after paying.

| Part | What it moves | Where it lives (relay) |
|---|---|---|
| Book Boosts | the Priority Books the payment bought | the `book_credit_grants` row, renamed in place |
| Supporter perks | the payment's AUD towards the Copy button | `donation_shares` |
| Photo albums | the payment's AUD towards extra albums | `donation_shares` |
| Kept on by | a Community Reward month's credit | `reward_gifts` + the month's `by` |
| Name aboard and leaderboards | the funding credit | the `backers` row's name (`gift_from` = payer) |

- **Default:** every reward goes to the friend, the funding credit stays with the giver. An in-game "on behalf of" gift is stored this way from the start, and the thank-you page can change it.
- **Supporter perks:** the relay sends `you.supporterAud` only to players a split touches. `SupporterStatus` reads it when present, else `you.totalUsd` as before.
- **Refused:** a name that isn't a Minecraft name, the payer's own name, and moving Book Boosts the holder has already used.
- **Gifts asked for in words** (a Stripe message, a Revolut note): the 🎁 button on the explorer's Finances → Backers table sets the same split with no time limit (`/<ADMIN_CAP>/backers/split`).
- Code: relay `donation-shares.js`, `public/dungeontrain/thanks/gift-split.js`; run the page locally with `node scripts/dev-thanks-page.js`.

## Contribute: amounts in your own currency

[PR #2134](https://github.com/bh679/dungeon-train-mc/pull/2134) (merged into the Contribute redesign branch), relay [PR #843](https://github.com/bh679/dp-relay/pull/843). A small **[flag] AUD ▾** button at the top right of Contribute, the death screen's Contribute window and Community Rewards (`client/support/currency/CurrencyPicker`) opens a flag + code list: AUD, USD, EUR, GBP, CAD, NZD, CNY, JPY, KRW, BRL, MXN, PLN, INR (only those the relay sent a rate for; hidden while AUD is the only one).

- **Display only.** Gifts are always charged in AUD. A non-AUD choice shows each amount converted to whole units, no prefix (`CurrencyFormat`, e.g. `$20`, `€18`, `77 zł`) and the footer "<Currency>, approximate. Gifts are made in Australian dollars."; AUD shows the original lang strings. Tooltips and the payment confirm stay in AUD.
- **Default** from the game language (`CurrencyDefaults`; en_us USD, en_au AUD, en_gb GBP, de/fr/es_es/it/nl/pt_pt EUR, zh_cn CNY, pt_br BRL, pl_pl PLN, ja_jp JPY, ko_kr KRW, es_mx MXN, else USD).
- **Saved** in `config/dungeontrain-support-client.toml` (`currency`, empty = follow language) and, with network consent, per account on the relay (`donation/prefs` `currency`); a fresh install with nothing local adopts the relay value once per launch.
- **Rates:** relay `/donations/summary` `fxRates` (what one AUD buys; ECB via Frankfurter, refreshed daily, sanity-checked, never invented), cached in `config/dungeontrain/fx-rates.json` for offline.
- **Flags** are 12x8 PNG sprites (`textures/gui/sprites/flag/`) drawn by `scripts/currency/make-flags.py`, which also writes the website's copies; the support page at dungeon.training/support/ has the same selector (browser language default, localStorage).

## [Shared carriages — community-built carriages that travel between worlds](Feature-Shared-Carriages)

**Status:** in testing — off by default (`sharedCarriagesEnabled`)

Certain carriage slots become community-authored spaces that live on the mod's relay and travel between players' worlds. A shared slot either **leases** an existing player-built carriage from the pool — its blocks placed back verbatim, chests exactly as left — or drops a fresh blank `shared` template that only enters the pool once someone actually builds in it. The build's **furnishings travel with it** — armor stands, item frames, paintings and the animals or villagers standing in it are saved with the blocks (a tamed pet only when it is sitting; see [Pets stay with you](#pets-stay-with-you)), placed back in the receiving world, and ride the moving train there (players, echoes and bosses are never carried). A leased carriage is **locked to one world** until returned or ~1 h of silence, so a build is edited by one player at a time and then carries those changes on to the next world (submit → lease → save → return, a straight NBT round-trip; the relay never parses the blob). Moderation is **serve-now**: an automatic text scan of the carriage's sign/book/named-item text on every upload flags offensive builds out of the pool, backed by an in-game `/reportcarriage` command and a relay admin **Carriages** review page (flag, reports, lease state, scraped text, moderation reason, and a full edit history with Approve / Flag / Reject). The carriage analog of [Community Books](Feature-Community-Books) — books are handed out as loot; shared carriages hand out an editable space that carries your changes back. Sealed (Bedrock) [dimensional carriages](Feature-Dimensional-Carriages) drift the same way: one locked pair in fifteen becomes a drifting room that uploads when built in and can arrive as another traveller's copy of exactly that room, with a per-room **Drift** setting to opt out.

**Photos drift with their carriage** (v0.1837.0, [PR #2673](https://github.com/bh679/dungeon-train-mc/pull/2673), relay [#1259](https://github.com/bh679/dp-relay/pull/1259)). A photo hung in a drifting carriage or room travels with it. Exposure keeps a photo's pixels only in the world that took it, so each upload sends `photos`, the whole build's list of community photos: a found photo by its relay id, the photographer's own print by its upload key (Free Play prints are never listed). The relay records these in `photo_holds`. A held photo still uses up its views and leaves the pool, but its picture is kept and still served by `GET /photos/<id>/image` until no build lists it or the carriage is deleted. Rejected and withdrawn photos are deleted all the same. On lease, `LeaseSnapshots.fold` runs `compat/photo/CarriagePhotos.adopt`: each photo this world has no picture for is pointed at `dt_shared_<hash>_<id>`, tagged as a found photo (credit kept, upload key dropped), and its picture is downloaded. Hanging or taking a photo out of a photo frame block now counts as a build edit, so taking one down releases it on the next upload.

**Drifting effect** (v0.1762.0, [PR #2598](https://github.com/bh679/dungeon-train-mc/pull/2598)). While you stand in a drifting carriage or a drifting room that has fuel, a **Drifting** status effect shows the vanilla minecart icon, with no timer, and the hover tooltip reads *"The train remembers changes you make here"*. It is a marker only, with no gameplay effect. The server checks every 10 ticks (`event/DriftingEffectEvents`), and the effect comes off after about 2 s outside, so a jump does not flicker it. Since [PR #3340](https://github.com/bh679/dungeon-train-mc/pull/3340) it needs fuel: with no coal there is no effect, feeding the engine brings it on, and it comes off about 2 s after the coal is gone. An unknown fuel count still shows it. The icon is mapped from `minecraft:item/minecart` through the `mob_effects` atlas.

→ [Read more](Feature-Shared-Carriages)

## [Drifting Engine Block](Feature-Drifting-Engine-Block)

**Since:** next release ([PR #2604](https://github.com/bh679/dungeon-train-mc/pull/2604))

Every drifting carriage carries a Drifting Engine Block built into its wall. It burns one coal each time the carriage drifts into a new world, and a carriage that leaves a world with none left is retired from the pool for good. Coal or charcoal put in during a world can be taken back out until the carriage leaves; what it arrived with is banked and locked. Anyone can mine one, at obsidian speed, and it always drops itself. Its screen names the carriage it's in by an ID that stays the same in every world ([PR #2647](https://github.com/bh679/dungeon-train-mc/pull/2647)). Under that it names the world the engine came from: "From Steve's world", or "From your world" for one you placed, wherever it travels. The name is only recorded with the placer's network consent; engines with no known placer leave the line blank ([PR #2850](https://github.com/bh679/dungeon-train-mc/pull/2850)).


**A cold engine holds its carriage** (v0.2280.0, [PR #3182](https://github.com/bh679/dungeon-train-mc/pull/3182)). Stepping into a drifting carriage or room picks its chat line by fuel: a fresh build with no coal says it sits cold, one that arrived on its last coal says so, and fuelled builds keep the usual lines. Feeding a cold engine through its screen tells the player feeding it that the engine catches. Edits and gifts left in a drifting build only count toward advancements once it has fuel, since a cold build never reaches another world. When the tracked fuel is unknown, the coal in the build's engines stands in.

→ [Read more](Feature-Drifting-Engine-Block)

## [Whole carriages — rooms and groups you build as one piece](Feature-Whole-Carriages)

**Status:** editor live; spawning off by default (`whole` and `wholegroup` weights `0`)

The editor's new **Whole** section, first in the row, holds templates saved as a single build: a **Room** is one complete carriage, shell and interior together; a **Group** is a whole run of three. Rooms roll into the train the way [shared carriages](Feature-Shared-Carriages) do — the `whole` entry in the carriage weights sets how often a slot draws from the room pool, and the pool's own weights, gates and Stage links pick which — while groups work the same way one size up: the **Whole Group** template in the carriage editor's Groups row sets how often a Group carriage becomes a whole group (portals win). Both are stamped verbatim and then get their Z-menu variant pools and C-menu container prefabs rolled on top. Other creators' carriage or contents builds can be loaded straight into the room pool from *Find a Builder*, and Firefly_on_ytb's `basiccave1` and `jungletemple` ship as the first two whole rooms.

**Test the Carriage** works on both (v0.996.0): the saved room or group is stood up in the basement test band, rolled the way the train rolls it, with Reseed and Back.

→ [Read more](Feature-Whole-Carriages)

## The Workbench — stage relay builds, then commit them as any kind

**Since:** v0.1291.0 — [PR #2009](https://github.com/bh679/dungeon-train-mc/pull/2009), relay [dp-relay #792](https://github.com/bh679/dp-relay/pull/792)

The editor's **Workbench** is a staging category that holds templates of every kind at once. Builds are loaded into it from the relay (`/dungeontrain editor workbench`, or the **Workbench** tab in the templates menu), laid out in free space and never re-laid out, so you can walk through them, edit them and only then decide what each becomes: **Commit** (the Move icon on a staged build) installs it as a chosen kind, sub-kind and parent, and clears it off the bench. Nothing uploads from the Workbench.

- **Workbench tab:** every builder's builds **awaiting review** (submitted or resubmitted), filtered to the category you stand in by default and searchable by player. **Autoload** pulls them all onto the bench in one press, entering the Workbench first if needed. The tab reads the live relay while open; the relay answers with the review queue only (`review=pending`), since the whole pool is far too large to download.
- **Whole Half:** the Whole section gains a **Half** row — a corridor-length whole carriage beside rooms and groups. Editor-only for now; the train does not draw from it yet.
- **Pool moves:** a template can move between the **Carriage**, **Whole** and **Contents** pools at its own size (room, half or group) from the data sheet's **Pool** cells, the Move icon on shells and whole tiles, or `/dungeontrain editor pool-move <carriage|whole|contents> <id> <to> [name]`. A move never reshapes: carriage ↔ whole is the same box; a full box becomes contents by taking its interior; contents are baked onto that size's default shell. Variants, container links, weight, gate, Stage link, label and credit travel; a shell's parts and contents list stay behind and chat says so. Shipped templates, flatbeds and dimensional carriages are refused — save your own copy first.
- **Each build's own tools** *(v0.1293.0, [PR #2011](https://github.com/bh679/dungeon-train-mc/pull/2011))*: a staged build gets what its kind gets in its own editor mode, decided by the kind the relay gave it.
  - **Doors:** a dimensional carriage room shows its amber ghost doors at its own door offsets. A carriage or contents build shows its named entry/exit doorways; contents doors are drawn on the shell around the interior.
  - **Block variants:** the variant menu, the Variant Clipboard, Mirror X/Y/Z/V, lock ids, mob ghosts, the hover icons and the chest (C) menu all work on every staged build.
  - **Rooms:** a staged room gets the full Dimensions toolset: size steppers and typed size, Walls, Copies (with the cell editor), Contents, Exits, Sky (the plot is lit by it), Fog, Drift, Books, Lock, and the door-in-hand pointer. A staged tunnel shows the red train-envelope wash.
  - **Saved with the build:** what you set is written into the staged build's own sidecar document and carried into **Commit**. Room settings already arrive from the relay in that document's `weights` entry.
  - **Resizing:** a staged room's resize carries the live room and is written to the shelf at once. Shrinking crops the far rows for good, and a room that grows into the next build moves along the row.
  - **Not yet:** a staged room's Contents allow-list drill-in.
- **Test the Carriage** *(v0.1294.0, [PR #2012](https://github.com/bh679/dungeon-train-mc/pull/2012))*: works on every staged build, as the kind the relay gave it — a carriage, contents, carriage group, track piece or dimensional carriage stands up in its usual test scene, with Reseed, Shift-Reseed and Back, and Save-and-test for unsaved plot edits. Nothing is committed: the build is installed under a hidden `wbtest_…` id in a scratch folder (`dungeontrain/workbench-test/`) for as long as a test names it, weighs 0 so no train can draw it, and is swept away within a second of Back (the folder is also wiped at server start/stop). Parts and buildings have no test scene and are refused in chat, as is a carriage or contents of a size this world cannot stand up. Loot prefabs the build links that this install lacks are not installed for the test — those chests stay empty and chat says how many.
- **Dev checkouts** lead with the Workbench in the title-screen Train Editor picker, the Nav tab, the editor menu and the category list; releases never list it. Since v0.1430.0 the editor GUI's Workbench tab, the category strip's Workbench cell, the To Workbench button, the command and the stage/autoload packets are dev-only too ([PR #2210](https://github.com/bh679/dungeon-train-mc/pull/2210)).

## Buildings — edit and add the buildings the world places

**Since:** v0.1113.0 — [PR #1769](https://github.com/bh679/dungeon-train-mc/pull/1769), relay [dp-relay #639](https://github.com/bh679/dp-relay/pull/639)

The Train Editor has a **Buildings** tab, last in the nav. It holds DT's own Lost City / WWOO buildings (office tower, civic hall, hotel and the rest) and any you add. Editing a shipped building replaces it on your install; a new one joins the placement roster with a weight of 1–10 and starts appearing in newly generated Lost City chunks. Buildings can be up to **64 × 159 × 64**, the size of the largest Lost City building, so their plots stand lower than the other categories (y = 150). Resize is `/dungeontrain editor buildings size <x|y|z> <inc|dec|n>`; `/dungeontrain editor buildings` lists the rest of the commands.

- **Lost City** is a second type in the same tab: Big Lost City's own buildings, read from that mod at runtime, to look at only. They cannot be edited, saved, copied, uploaded or installed, and breaking or placing blocks in their plots is refused — Big Lost City is All Rights Reserved.
- **Sharing:** a building save uploads to [My Builds](Feature-Build-Profiles) like any other template, can be submitted for review, and can be downloaded and installed by another player. Lost City pieces never go up.
- **Free Play:** custom buildings count as custom content, except a building whose blocks match one an operator has **accepted** on the relay (`POST /<cap>/carriages/accepted`). Changing it ends the exemption until the new version is accepted, and offline nothing is exempt.

Both nav menus (title-screen picker and in-editor nav) were redesigned at the same time: Whole and Dimensional Carriages keep their large tiles, the rest are shorter.

## [Build profiles — your Train Builder creations follow you](Feature-Build-Profiles)

**Status:** in testing — off by default (`builderProfileEnabled`)

Saving in the Train Builder also uploads the build to your own profile on the mod's relay, so what you make travels with you between worlds instead of living on one machine. Every kind the builder authors goes up — carriages, carriage rooms, shell parts, track tiles, tunnels, portal rooms — and a **My Builds** screen off the builder's pause menu lists them as 3D tiles, each labelled *saved* or *on the train*. **Submit to the Train** publishes a carriage of yours into the [shared carriage](Feature-Shared-Carriages) pool so it can be leased into anyone's run; **Take Off the Train** pulls it back. The trash button beside them deletes a build from your profile for good after a confirm step — the local template stays, and saving it again uploads it fresh; a build another world is riding right now is refused with a **Delete anyway** option. The title shows how many builds you have. A build stays private to you until you submit it — saving is not publishing — and the relay enforces that line itself: a lease only ever serves a build that is both published and a carriage. Building from the platform saves the whole parked run as one **carriage group**, because which carriage follows which is part of what you made; groups reopen in the builder and are placed on a train as [whole groups](Feature-Whole-Carriages). Since v0.1097.0 ([PR #1748](https://github.com/bh679/dungeon-train-mc/pull/1748)) a group keeps its Z-menu block variants and C-menu container loot through save, reopen, upload and download — each parked carriage has its own working copy in the builder world, stitched into the group's one `whole_group:<id>` document on save. Groups saved before that carry blocks only and need a re-save. Uploading requires both the server switch and the player's own network consent.

**X menu build pictures** (v0.1895.0, [PR #2744](https://github.com/bh679/dungeon-train-mc/pull/2744)). The editor's X menu draws a builder's relay builds as 3D tiles, fetched by the server and at most three at a time:
- **Order:** every build on screen gets its current picture first; past versions follow round-robin, newest first, and only once all of those are in. The selected build jumps the queue: its picture, the version it is paged to, then its whole history.
- **Download arrow:** a small cyan arrow in a tile's top-right corner marks a build that is downloading.
- **Big builds:** a build too heavy to send whole (portal rooms with their air saved, for instance) gets a picture-only copy. Air, block data and entities are dropped and only the outside is kept, drawn at 1/2 to 1/4 scale if even that is too big. The data sheet still shows the real size and block count, loading one still asks to confirm, and a capture uses the full build.
- **Kept for the session:** pictures stay until you leave the world, menu closes included, within 256 MiB of graphics memory. A build whose listed change count moves on is fetched again.

→ [Read more](Feature-Build-Profiles)

## Save-as for built-in templates

**Since:** v0.946.0 — [PR #1520](https://github.com/bh679/dungeon-train-mc/pull/1520)

Saving a template that ships with the mod, in the Train Editor or the Train Builder with dev mode off, no longer writes over it. A **Save-as** screen asks instead:

- **Save as new `<name>`**: your edits become a new template of your own on its own plot, carrying the source's sidecars (variant pools, parts, contents allow-list, container links, weights). It goes to [My Builds](Feature-Build-Profiles) and can be submitted. The built-in is put back exactly as it was last saved.
- **Keep as local edit**: saves over the built-in on this install only. It is never uploaded, and chat says why.
- **Cancel**: nothing is written.

The server decides when to ask, so every Editor save path prompts: the X menu, the header Save icon, the editor screen, the plot panel, the unsaved-changes list and a typed `/dt save`. The typed answers are `/dt save as <name>` and `/dt save local`. Every template kind is covered: carriages, contents (a sub-variant's copy joins its parent's group), whole rooms and groups, parts, track tiles, pillars, adjuncts, tunnels and dimensional carriages.

"Built-in" means the mod jar ships a template under that name, so shipped customs such as `black` or `cracked`, shipped contents, parts and named tracks and rooms all count. The same check keeps them off My Builds. Dev checkouts (dev mode on) save built-ins in place as before, which is how the mod's own templates are authored.

Note: in carriage templates the inner floor, wall, roof and door cells are drawn by **parts**, so an edit there is saved but covered by the part. Edit the part itself to change those cells.

## `/dtp` — teleport by coordinate or band (OP)

`/dtp <x>` teleports you to world-X `x`, spawns a fresh train there and drops you on its flatbed (difficulty matched to the destination). `/dtp <band> [distance]` does the same for the **next** occurrence of a band ahead of you — `overworld`/`ow`, `nether`, `void`, `end`, `upside_down`/`ud`, `chuncks`, `spheres`, `stacks` — landing `distance` blocks past its entry (default 32; negative lands before it). If you're already inside that band it jumps to the following one. A band disabled in config reports "No <band> band ahead of you". Band entry is found by [`BandLocator`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/command/BandLocator.java) scanning `TrainPhase.phaseAt`. *(v0.948.0, #1522)*

It lands you on the **front flatbed of a carriage group with no portal in it**, so you never drift straight into a dimensional carriage's room on arrival, and if you fall into the void within ~10 s of landing it puts you back on the train (up to 3 times). Under load it waits up to 30 s for the new train; a timeout logs each group's state. Since [PR #2142](https://github.com/bh679/dungeon-train-mc/pull/2142).

## Dimensional carriages tell you who built them

**Since:** [v0.845.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.845.0) — [PR #1368](https://github.com/bh679/dungeon-train-mc/pull/1368)

Walk into the room of a dimensional carriage whose template carries a builder credit (the *Built by* set in the editor, or the download credit of a build pulled from another player's profile) and a quiet gray chat line names them — one of eight phrasings, e.g. *"The train speaks of AntonioMacarely here."* — once per visit, in the same voice as the [drifting carriage](Feature-Shared-Carriages) credit line. Enter one you built yourself and it reads *"You built this one."* Uncredited rooms stay silent. Read from local data, so it needs no network consent, and it is translated into all 21 languages.

## Your own library turns up when you've written something

Some [dimensional carriages](Feature-Dimensional-Carriages) open onto a library stocked from one author, and sometimes that author is you. Since v0.1102.0 ([PR #1757](https://github.com/bh679/dungeon-train-mc/pull/1757)) how often that happens depends on what you have written lately. Ordinarily a library of your own books is about half as likely as the room weights alone would make it. Sign a book and it becomes three times as heavy in the draw, with every other dimension giving up a little in proportion, until you walk into one; then it drops back until you write another. Carriages already rolled keep their rooms. In your own library the lectern's note gains a second page with a short tip saying as much.

Server owners can tune both numbers in `dungeontrain-server.toml`: `ownLibraryChanceScale` (default `0.5`) and `ownLibraryChanceWrittenScale` (default `3.0`). Setting both to `1.0` restores the draw exactly as the room weights state it. Recognising a library as your own needs network access granted, as the library itself does.

Since v0.1206.0 ([PR #1909](https://github.com/bh679/dungeon-train-mc/pull/1909)) any player head in a library wears its author's face, and drops as *"<Name>'s Head"*. The skin comes from the relay's skin cache (dp-relay 0.244.12+); heads a template already gives a face keep it. In your own library your current skin is used until the relay has one.

## [Credits page — Translators, Writers, Builders, Funders and Community](Feature-Credits-Page)

**Since:** [v0.841.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.841.0) — [PR #1363](https://github.com/bh679/dungeon-train-mc/pull/1363)

The title-screen **Credits** page thanks the people whose work rides every train, in three lists under *Made by*: **Translations** (from the build-time credits plus anyone the relay has approved since — those above 1% of a language first), **Writers** (players with 20 or more community books the train loved — a book counts when its up-votes beat its down-votes better than ten to one), and **Builders** (whoever originally built each shipped carriage, dimensional carriage or contents template). Each list opens on its top names with **See more**, then pages of ten with Previous / Next and **See less**; the Writers list ends with how to get on it. Writers and Builders are refreshed from the community relay every time the page opens and cached for offline launches, so a credit set after a release shows before the next one. Two Tallyman leaderboards go with them: **Most Templates Built** and **Most Praised Writers**. Since v0.849.0 your own row on any card carries an **Edit** button: rename yourself (every card follows), be listed as Anonymous, or restore your name. Since v0.872.0 two more cards follow: **Funders** (everyone who has funded the game, by all-time contribution, with the amount beside the name — hideable from the Edit button) and **Community** (the Discord's Value Adders by MEE6 level; link your Discord with `/dtlink <code>` from the card's footer to get the Edit button on your line). Since v0.1182.0 the team is credited too: Brennan Hatton on Builders (uncredited shipped templates), Writers (built-in books) and Funders (what he has spent that support hasn't covered), and Wilson Taylor on Writers for the original game's stories. The Edit form also gains **Show my skin on the website**.

→ [Read more](Feature-Credits-Page)

## Discord reactions and emoji in chat

Since v0.1296.0 ([PR #2018](https://github.com/bh679/dungeon-train-mc/pull/2018)), reactions added in Discord show on the in-game chat line they belong to, as small chips after the text: `[🔥 2]`. Hover a chip to see who reacted. This works for:
- a player's own chat line, which Discord Presence posts to their thread
- Discord replies in that thread
- Developer messages
- Live stream chat lines

If a reaction lands on your own line after it has faded from the closed chat, a short grey note says who reacted and with what.

Emoji draw in colour from a bundled Twemoji font (CC-BY 4.0). That covers ZWJ families, skin tones, flags and keycaps.
- **Text symbols:** ©, ❤, → and similar stay plain unless the text carries the emoji selector (U+FE0F). This matches Discord.
- **Custom server emoji** (`<:name:id>`) are downloaded once from Discord's CDN (only with network consent) and drawn inline. A grey `:name:` stands in until the image arrives.
- **Shortcodes:** `:fire:`, `:+1:` and the like in your outgoing chat become the emoji, in-game and on Discord.
- **Menu chat:** the title-screen menu chat shows colour emoji too.

How it works:
- **Relay:** [dp-relay #797](https://github.com/bh679/dp-relay/pull/797) (0.244.94) forwards reaction snapshots over the game gateway as `{"type":"reactions"}` frames, and adds a `reactions` list to `/live/chat`.
- **Discord Presence 0.69.0** ([#72](https://github.com/bh679/discordpresence-mc/pull/72)) provides the seams: `DiscordChatHooks` (the Discord id of each posted chat line, and delivery of replies) and `DiscordReactionHooks`.
- **Server side:** `compat/DiscordChatSeams` and `discord/chat/DiscordChatLines` remember which Discord message each line is. They send three S2C packets: line bind, Discord line, and reactions.
- **Client side:** `client/chat/ChatReactionTracker` re-draws the line in place through `ChatLineEditor` (`ChatComponentAccessor`). `client/chat/emoji/EmojiText` does the emoji conversion. Custom emoji use the `dungeontrain:discord_emoji` font provider, a NeoForge enum extension of `GlyphProviderType`.
- **Regenerating the font:** `scripts/emoji/build-emoji-font.py`.
- **Limits:**
  - Reaction counts only include reactions the relay has seen since it last restarted.
  - Animated custom emoji show their first frame.
  - With a Discord Presence older than 0.69.0, chat still works but carries no reactions.

## Discord linking and pings — `/discord` and the Account tab

Since v0.1193.0 ([PR #1881](https://github.com/bh679/dungeon-train-mc/pull/1881)) a player can link their Discord account without leaving the game. **`/discord`** (a client command, so it never reaches the server or affects run integrity) gives a one-time code with **Copy code** and **Open Discord**. In the Dungeon Train Discord they type `/dtlink`, pick it from the list and paste the code — Discord won't run a pasted `/dtlink CODE`, so only the code is copied. Chat confirms once the link lands. The Credits page's **Link your Discord** button uses the same code flow.

Once linked, the relay @-mentions them on their own posts: the death report (public manifest), Tributing their own photo, someone Tributing a photo they took, a PlayerMob photographing them, milestone advancement posts, the review thread for a translation they sent, and the story posted when another player meets their echo (**Your echo**, [PR #2659](https://github.com/bh679/dungeon-train-mc/pull/2659); not when they meet their own), and the Book of the Day (or International Book of the Week) post of a book they wrote (**Book of the Day**, [PR #3601](https://github.com/bh679/dungeon-train-mc/pull/3601), relay [#1640](https://github.com/bh679/dp-relay/pull/1640); only the first message of the post, never the English follow-up). **Options → Dungeon Train… → Account** shows the Minecraft and Discord accounts side by side and has **All Discord pings** (same as `/discord pings on|off`) plus one toggle per kind. Pings default on, including for players who linked earlier through Credits.

How it works: each post's hook URL carries a hint (`ping=<uuid>&ping_type=<kind>`, or `ping_photo=<id>&photo_cap=<cap>` for a found photo). The relay ([dp-relay #716](https://github.com/bh679/dp-relay/pull/716), [#717](https://github.com/bh679/dp-relay/pull/717), [#718](https://github.com/bh679/dp-relay/pull/718)) strips the hint, resolves it to linked Discord ids it keeps to itself, and adds the mention — **Discord ids never reach the mod**. Pings are capped at 30 per member per hour. Code: `client/credits/DiscordLinkCommand`, `client/credits/DiscordAccountState`, `discord/DiscordPings`, `discord/PingType`.

## [Starting books — welcome lightning strike + read-and-burn](Feature-Starting-Books)

**Since:** [v0.185.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.185.0) ([PR #231](https://github.com/bh679/dungeon-train-mc/pull/231))

A third narrative-pool track, sibling to [Random Books](Feature-Random-Books) and the [Narrative Lectern](Feature-Narrative-Lectern). On first login and every respawn after death, a cosmetic **colored lightning strike** lands 2 blocks in front of the player — vanilla `LightningBolt` with `setVisualOnly(true)` for the flash + thunder, overlaid by a 25-block vertical column + ground burst of tinted `DustParticleOptions` particles (HSV random hue, full saturation/value — distinct vibrant color every strike). A vanilla `WRITTEN_BOOK` `ItemEntity` lands at the strike point with a 1 s pickup delay, carrying one of the 12 bundled welcome messages (12 books, 19 total variants — Brennan Intro, The Game, Blank Pages, A Paper Algorithm, etc., generated from the original itch.io game's `unused/Welcome Messages/` drafts). The strike defers 10 ticks after `PlayerLoggedInEvent` so [Login spawn placement](Feature-Login-Spawn)'s placement-retry loop finishes teleporting the player first. Closing the book screen sends a client `ScreenEvent.Closing` → server `StartingBookClosedPacket` (PROTOCOL 20 → 21); the server drops the book forward via `Player.drop(stack, false, false)` and registers it for the burn lifecycle. A single `EntityJoinLevelEvent` handler catches every starting-book `ItemEntity` (close-flow drop, Q-throw, death-drop), tags it for 60 ticks of `FLAME` + `SMOKE` particles, sets a vanilla fire block on the supporting surface, then extinguishes + discards on burn-out with a `FIRE_EXTINGUISH` poof. The lightning-spawned welcome book itself is exempt from burn via a per-entity `dt_starting_spawn_book` persistent-data flag set before `addFreshEntity`. Pagination uses a stricter rule than the other narrative loaders — every `\n\n` in the source is exactly one page break (no greedy collapse), so authors can place blank pages between sections via doubled-up breaks; locked down by 11 unit tests in `StartingBookPaginationTest`. Per-player first-login receipt persists in `NarrativeProgressData` (`starting_book_received` root-level UUID list) alongside the world-scoped story + random-book maps. Commands under `/dungeontrain narrative startingbook …`: `list`, `give`, `reload`, `reset`.

**Tiers** ([PR #3141](https://github.com/bh679/dungeon-train-mc/pull/3141)): the 12 top-level welcome books carry a `tier` (T1 Questions, T2 Answers, T3 the eight middle books, T4 The Game and Dungeon Train). Each strike draws only from the lowest tier that still holds a book the player hasn't read, so a tier opens once every book before it is read; with all read it is the old weighted roll. A book counts as read when any variant is closed. Progress is per player per installation (`PlayerPlayedMarker` `welcome_books_read`), so it carries across each life's new world. Context folders (new world, Nether, End…) are unaffected. Dev: `startingbook list` shows tiers and read marks; `reset` clears them.

→ [Read more](Feature-Starting-Books)

## [Auto-generating stone-brick tunnels](Feature-Tunnel-Generation)

**Since:** [v0.23.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.23.0) · latest: [v0.85.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.85.0)

Wherever the train's corridor runs through thick enough rock or dirt, a stone-brick tunnel auto-generates: walls, arched roof, floor extension, and sea-lantern wall lamps every 10 blocks (baked into the section NBT). v0.29.0 turns the tunnel geometry into **editable NBT templates** — `/dungeontrain editor enter tunnel_section|tunnel_portal` lets you redesign the section + portal models in-world the same way you already customise carriages; the v0.23.0 procedural paint remains as the fallback. v0.46.0 brings tunnels into the [unified track-side variant system](Feature-Track-Variants) — both section and portal support multiple named NBTs with weighted random pick per tunnel. v0.85.0 moves placement entirely to **chunk-gen time** (no more runtime drain) and adds an extended qualifier that tolerates soft spots inside an active tunnel run; portals + 20-block approach trench are pulled out for now and will return when worldgen-time portal stamping lands.

v0.1049.0 ([PR #1690](https://github.com/bh679/dungeon-train-mc/pull/1690)) adds **tunnel template groups**:
- **Groups:** tunnel sections and entrances can belong to any number of named groups. A tunnel rolls one group (weighted, among groups with a section *and* an entrance allowed there) and builds every stamp from entrance to exit from it, each member at its own weight inside that group. Templates in no group form the *Ungrouped* pool.
- **Keeping a tunnel one group:** the choice is saved per chunk X (`dungeontrain_tunnel_groups` SavedData), so a tunnel generated a chunk at a time stays one group. Since v0.1058.0 ([PR #1700](https://github.com/bh679/dungeon-train-mc/pull/1700)) a group only changes after at least **5 chunks with no tunnel**: tunnels closer than that share one group, and a new chunk looks up to 5 chunks each way (walking past tunnel-free chunks) for the nearest tunnel's group.
- **Nether fade:** inside the Overworld→Nether crossfade every tunnel is the `stone` group dithering into `blackstone`, whatever group it rolled; a tunnel that starts in the fade rolls `stone`, so it keeps that look on both sides.
- **Bundled groups:** `stone`, `blackstone` (Nether only), `copper`, `mud` and `mossy`. New `copper` and `mud` templates, and `overgrowth`, `brassish` and `fancytunnel` by Pumpkin_P_Patch.
- **Editing:** the X editor's **Groups** tab (Tracks only) lists every group with its block icon, weight and counts. It has pages to add or remove entrances and sections and set their in-group weights, plus Rename, Delete and a **Test** that builds a tunnel from the group alone. The editor world lays tunnel plots out by group, so each group's entrances stand over its sections.
- **Commands:** `/dt editor tracks tunnelgroups list|new|weight|ungrouped|rename|delete|toggle|member` and `/dt editor test tracks tunnelgroup <id>`.
- **Data:** memberships are stored as `groups` / `groupWeights` in the tunnel `weights.json`, and group weights in `tunnels/groups.json`.

v0.1051.0 ([PR #1692](https://github.com/bh679/dungeon-train-mc/pull/1692)) gives groups **spawn filters**:
- **Filters:** each group has the same filters as a template — a Stage link, or its own min/max Diff-Level and bands.
- **Rolling:** a tunnel only rolls a group where the group's filters allow the spot. Its members are still filtered by their own gates.
- **Editing:** the Groups tab's Group page shows the same Stage picker, level steppers and band letters a template's sheet has. Gated groups are marked `◆` in the list, and member icons show their weight inside the group.
- **Commands:** `tunnelgroups minlevel|maxlevel|phase|stage`.
- **Data:** each group in `groups.json` is written in the template weight format, a bare weight until it has a gate or Stage.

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

## Public posts: told when you're featured, and a switch to opt out

**Since:** the release after v0.1769.0 ([PR #2605](https://github.com/bh679/dungeon-train-mc/pull/2605), relay [PR #1141](https://github.com/bh679/dp-relay/pull/1141), Discord Presence [PR #79](https://github.com/bh679/discordpresence-mc/pull/79))

When the relay posts one of a player's photo tributes or passenger-log deaths as an Instagram or Facebook story, the player is told: a chat line `[Dungeon Train] Your death at carriage 412 is on our Instagram story! [View it]` (`client/social/PublicPostNotifier`, polls `GET /public-posts/featured` at join and every 5 minutes, then acks) and an inbox note whose trailing link the menu chat shows as a clickable **[View it]** (`ChatMessageList`). Instagram links the story's permalink; Facebook links the Page, since a Page story has no public link.

A **Public posts** switch (consent card and Options → Account → Socials; on for Adult, off for Kid) opts out. It is synced to the server with the content-mode sync (`ContentModeMirror.isPublicPostsOn`, protocol 182) and to the relay (`POST /public-posts`, every login and on change). Off: the relay never picks the player for a story or the weekly highlights, and withholds their top-level death and photo-tribute posts from Discord, including someone else's tribute of their photo; the mod also skips the public passenger-log post and own-photo tributes. The report in the player's own Discord thread still posts. The consent card moved to version 3 (everyone sees it once more) and to a two-column layout in Discord Presence 0.75.0 with one-line tips, so seven lines fit a small window.

## [Community Videos page — every Dungeon Train video, from the main menu](Feature-Community-Videos)

**Since:** [v0.842.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.842.0) ([PR #1362](https://github.com/bh679/dungeon-train-mc/pull/1362))

A play-button icon in the title screen's icon column (between Credits and Discord) — green-dotted while a streamer is live (v0.878.0) — opens **Dungeon Train Community Videos** — the relay's curated list of every video the community has made about the game on YouTube, Bilibili, Twitch and Instagram. One toolbar row: platform icon toggles, a Twitch streamers toggle, a ★ dev-picks toggle, an uploader search box with a suggestion panel, and a Default / Views / Recent / Dev picks sort. Rows show a YouTube thumbnail or platform tile, uploader, views and how long ago (v0.878.0), and open in the browser; the Default order alternates the newest video with the top dev pick (v0.878.0); Twitch **streamers** are one purple row each, with a pulsing green dot when the relay has verified them live with the game right now. Players can **submit** a video link (it goes to a review queue) or, while live with "Dungeon Train" in their stream title, their own Twitch channel (verified on Twitch and listed at once) and **flag** a video as not about the game or not safe for kids — enough flags remove it from every list or from the kid-mode list, and one adult's "not safe for kids" pulls it from the kid list at once. Brennan's YouTube, Bilibili, Instagram and Discord sit bottom-right; Creator Tools and this page link to each other. Chinese-language clients get the Bilibili mark on the icon instead of a separate title-screen button. While OBS or Streamlabs is running, the icon slides out a "Streaming? Share link!" tag and the Submit button pulses red (v0.924.0). Click a platform icon to see only that platform, Shift-click to toggle just one (v0.1160.0). The same list is on the website at [dungeon.training/videos/](https://dungeon.training/videos/).

→ [Read more](Feature-Community-Videos)

## [Pause menu buttons — Abandon This Run](Feature-Pause-Menu-Buttons)

**Since:** [v0.333.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.333.0) ([PR #492](https://github.com/bh679/dungeon-train-mc/pull/492))

The singleplayer pause menu's vanilla **"Save and Quit to Title"** slot becomes a single **red "Abandon This Run"** button — one click kills the player and opens the [narrative death screen](Feature-Death-Screen-Buttons), ending the run like any in-world death (via a serverbound `AbandonRunPacket` → `player.kill()`). Holding **Shift** swaps the red button in-place for the normal exits: **Exit to Title** (grey) and **Quit Game** (dark grey), both of which save the world and reuse the death screen's Sable-safe teardown (no [#679](https://github.com/ryanhcode/sable/issues/679) "Saving world…" hang). Since [PR #1741](https://github.com/bh679/dungeon-train-mc/pull/1741) (v0.1091.0) the Shift pair works on a server too: the vanilla **Disconnect** button keeps its slot and is swapped for Exit to Title | Quit Game while Shift is held (no Abandon button in multiplayer — there is no run to kill from the client).

→ [Read more](Feature-Pause-Menu-Buttons)

## [Narrative loader — lectern + book per Letter, with world-scoped progression](Feature-Narrative-Loader)

**Since:** [v0.178.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.178.0) ([PR #223](https://github.com/bh679/dungeon-train-mc/pull/223)) · world-scoped + lock-on-first-read: [v0.184.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.184.0) ([PR #230](https://github.com/bh679/dungeon-train-mc/pull/230))

Loads ~50 KB of long-form narrative content from the original itch.io game into Minecraft as signed-book + lectern primitives. Stories (~120 Letters) ship as JSON in `data/dungeontrain/narratives/stories/`, loaded through vanilla's `ResourceManager` datapack channel ([PR #735](https://github.com/bh679/dungeon-train-mc/pull/735) — a translation datapack can override any story/random-book/starting-book/death-lore file, replacing the earlier raw classpath scan which bypassed datapacks entirely). A `narrative_lectern` block always renders with a book on top; its first right-click resolves the world's next-unread Letter via `BookFactory.buildOrRandomForLectern` and **locks that book to the BE** for the lectern's lifetime. Subsequent clicks bypass resolution. Atomic resolve + read-mark on the first click ensures a one-and-done viewer advances the world cursor. **World-scoped progression** persists per-overworld via `SavedData` (`<world>/data/dungeontrain_narratives.dat`) — one cursor for all players, fresh per save. Read detection fires on both lectern right-clicks (`PlayerInteractEvent.RightClickBlock`) and inventory book opens (`PlayerInteractEvent.RightClickItem`), with each book stamped with its `(story, letter)` identity in `DataComponents.CUSTOM_DATA`. Books are paginated to vanilla limits (≤ 256 chars/page, ≤ 100 pages) on the paragraph → sentence → word boundary chain. New `narrative` content cell + `narrative.group.json` ship two themed sub-variants (`dungeonnarrative`, `seatingnarrative`) whitelisted in `black`/`cracked`/`pen`/`windowed` carriage templates. A one-shot Python converter at `scripts/narrative/txt_to_json.py` parses the original Unity-era `.txt` format (`Letter X-` chapters, `Alt`/`Alt 2-` variant blocks, `[bracketed editor notes]` stripped + captured with `(variant, offset, text)` records). First registered block in the codebase — uses `BlockEntityTypeAddBlocksEvent` to reuse vanilla `LecternBlockEntity` instead of registering a custom BE type. Commands: `/dungeontrain narrative {list,book,lectern,spawnlectern,progress,reset,reload}`.

→ [Read more](Feature-Narrative-Loader)

## [Death screen — the narrative recap](Feature-Death-Screen-Buttons)

**Since:** [v0.315.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.315.0) ([PR #427](https://github.com/bh679/dungeon-train-mc/pull/427)) · **current layout** [v0.323.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.323.0)

Replaces the vanilla `DeathScreen` on singleplayer Dungeon Train worlds with **`NarrativeDeathScreen`** — a slow, single-button retrospective the train tells *about you*, one page at a time over a cinematic cross-fade: **the fall** (this-life headline + cause of death) → **the deeds** (combat grid + an animated portrait of the passenger you befriended or killed) → **the cargo** (most-used weapon, worn armour, loot, books) → **all your lives** (cross-world lifetime totals) → **the creator's ledger** (one [feedback-survey](Feature-Feedback-Survey) question per page) → **the platform** (**Board anew** / **Leave the line**). Pages sit over [ride-photo backgrounds](Feature-Death-Screen-Buttons#backgrounds--transitions) captured during the run. Death ends the run — there is no in-world respawn. Stats are tracked server-side per life by [`RunStatsEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/RunStatsEvents.java) / [`PlayerRunState`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java), rolled into a `DeathStatsPacket` (with the server-chosen `DeathNarrative` lore) and pushed to the client on death. **Board anew** launches a fresh random-seed save inheriting the dying world's settings + DT options; the transition mirrors vanilla "Save and Quit to Title" and pre-drains Sable train sub-levels before disconnect to avoid the Sable issue #679 `chunkMap.hasWork()` shutdown spin. Supersedes the pre-#427 two-panel run-recap layout. Since [PR #824](https://github.com/bh679/dungeon-train-mc/pull/824) reboarding also **discards the old world by default** — the run is one world per ride, so the dying world's chunk save is skipped (`ServerLevel.noSave`) and its folder deleted after teardown, keeping the world list and disk clean. A grey **trash chip** left of the top *reboard* chip toggles this (strike-through = world kept; persisted client-side as `world.deleteOnReboard` in `dungeontrain-client.toml`); since [PR #1364](https://github.com/bh679/dungeon-train-mc/pull/1364) the chip is **hidden unless Shift is held**, and stays visible while the toggle is off so an opted-out player can find their way back. Deletion is double-gated: only auto-generated `<prefix><epoch-millis>` saves (`Dungeon Train `, `Dev World `, `World `) ever delete — renamed/hand-made worlds and `train editor N` worlds are always kept. Since [PR #1944](https://github.com/bh679/dungeon-train-mc/pull/1944) (v0.1241.0) a dead run's world also goes when the player **leaves the death screen** for the title or desktop, and the first title screen of every launch **sweeps** leftover auto-named worlds whose saved player is dead (`level.dat` `Data.Player.Health <= 0`) — covering a window closed on the death screen, a crash after death, a failed delete, and worlds left behind by older builds (`client/RunWorldCleanup`). Same toggle and name gate; runs quit alive are kept. While discarding, the teardown screen swaps vanilla's "Saving world" for a randomised **"Leaving the world behind…"** farewell (11 lines, all 21 languages; zh_cn/zh_tw draw from a 21-line pool that adds 10 classical Chinese sayings).

Since [PR #2073](https://github.com/bh679/dungeon-train-mc/pull/2073) (v0.1326.0, relay [dp-relay #822](https://github.com/bh679/dp-relay/pull/822)) a life that went out on the **Live Eye** (any stint, even one that ended long before the death) gets two pages straight after the fall. **The broadcast**: time on air summed over every stint of the life, moments and photos shared, stints, the viewers' delay (`3 x segmentSeconds + 1`, 5 s with Quicker Streams), the death clip strip naming who took the Eye, and a Replays Kept status line with a link to Community Rewards. **The crowd**: one row of skin (the full player model, a never-ticked `RemotePlayer`), player info and a line about the whole crowd, then tiles for peak, chat, votes won, most said and reactions, the final minute's chat, and a community-reward pitch that follows what happened (Quicker Streams ask or thanks, Replays Kept, Two Streams, or nobody watched). The featured viewer is the one most present: relay watch seconds plus **10 s per chat line** (`client/live/life/CrowdRanking`), so Twitch and Discord chatters can be picked. Watch time comes from the relay's `live-crowd.js` (per streamer life, consenting in-game viewers and website viewers, top 10 on presign and stop). Per-life counters live client-side in `client/live/life/` and persist to `dungeontrain/live-life-stats.json`, so stints, takeovers and relogs within one life add up. The same PR removed the mod recommendations page from the death sequence. Dev builds: `/dungeontrain-debug-death-pages <variant|all>` previews every variant and saves screenshots.

Since [PR #2295](https://github.com/bh679/dungeon-train-mc/pull/2295) (v0.1505.0) a streamer still on air after dying (the post-mortem stream, until End Stream, a takeover, a respawn or leaving) can use the **Live chat on every death screen**. With the chat closed, the newest message is a dim one-line ticker under the page footer, without the `[Live]` prefix or source icon. **T** (or **/**) opens the full chat and a typing box without leaving the page. Enter sends the line as normal chat, so the text filter and the relay forward apply, and Esc closes the box. The overlay draws after the stream grabs its frame, so viewers never see the chat or what is typed. Code: `client/live/LiveDeathChat`.

Since [PR #1030](https://github.com/bh679/dungeon-train-mc/pull/1030) (v0.606.0) the vanilla **Immediate Respawn** game rule is honoured in spirit: with the rule on, dying skips the death screen entirely and performs the same reboard as **Board anew** — the world is discarded and a fresh run starts on the spot (`InstantRespawnReboard`, hooked via a `ClientPacketListener` mixin). Holding **Shift** while dying keeps the current game mode, matching the reboard chip. Singleplayer/host only — on a remote server the rule keeps its vanilla respawn-in-place behaviour.

Since [PR #1735](https://github.com/bh679/dungeon-train-mc/pull/1735) (v0.1083.0) a submitted bug report gets an **answer**: once a real report (anything but *No*) is sent, a **"train upgrades"** page joins the flow right after the bug question. It reads the bundled changelog ledger — entries can declare `addresses: lag | train_vanished` (`append-entry.py --addresses`) — and says whether a newer release already fixes the reported issue (listing those releases), explains the known multiplayer issue, offers settings-aware lag tips, or simply thanks the player, with an "N releases behind" note when out of date. Buttons: **See changes** (the [Versions page](Feature-Versions-Page)) and, while a CurseForge build is still in review, **Get vX on Modrinth**. The update itself lives on **the platform** page, where an **Update to vX** button rides beside Board anew whenever this launcher is behind. Editing the report drops the page until it is re-sent. Code: `client/bugresponse/` (`BugIssueClassifier`, `BugResponse`, `BugResponseCard`, `LagTips`, `ReleasesBehind`).

Since [PR #1737](https://github.com/bh679/dungeon-train-mc/pull/1737) (v0.1086.0) a bug reported with **`/bug`** or **`/feedback`** (Discord Presence's survey) gets the same answer **in chat**, prefixed `[Dungeon Train]`: same decision (`BugResponseCard.decideNow`), same strings. It posts once the survey has closed and the version listings have arrived (10 s cap, so an offline report is still answered). The card's buttons become clickable links: **Update to vX** and **Get vX on Modrinth** open the modpack page; **See changes** and each lag tip's button run `/dt-bug-response`, a client-only command that never reaches the server or run integrity. An answer longer than six messages is sent in two parts, the headline first and the details four seconds later. The "Other" comment is read off the survey screen, so *derail* / *two trains* still give the known multiplayer issue on a server. The death screen never fires the survey hook, so it never doubles up. Also since #1737: a lag report with no applicable tip (common on a server) gets a plain "Thanks, your report was sent." on the card and in chat. Code: `BugResponseChat` (lines), `BugResponseChatNotifier` (hook, timing, command).

Since [PR #2208](https://github.com/bh679/dungeon-train-mc/pull/2208) (v0.1428.0) the `/bug` and `/feedback` survey **pauses the run** while it is open: in singleplayer the integrated server stops ticking behind it, and on a server the player is reported paused (`ClientActivityReporter` → `PlayerPausedPacket`) so the train-time clocks stop, exactly as the pause menu does. Opened from the death screen it still does not pause, so the engine keeps sounding there. Code: `mixin/client/SurveyScreenPauseMixin` (makes Discord Presence's `SurveyScreen` a pause screen when its parent is nothing or itself a pause screen).

Since [PR #3561](https://github.com/bh679/dungeon-train-mc/pull/3561) (v0.2634.0) the bug question in `/bug` and `/feedback` has a **chest button** at the end of its text box: it opens the inventory ("Which items is this about?") to tick any number of items, then shows the first one with a count. The report's Discord post gains an **Items** line, and `items.txt.gz` (each item's full data) travels with the logs, so `scripts/relay/bug-report.sh <id>` fetches it. Only slot numbers leave the client; the server reads the stacks. Hidden on *No* and not on the death screen; a *Hack Report* answer carries the picks into that form's picker. Code: `client/bug/`, `client/widget/InventoryPickGrid` (shared with the hack picker), `net/BugReportItemsPacket`, `discord/BugReportItems`.

Since [PR #3765](https://github.com/bh679/dungeon-train-mc/pull/3765) (v0.2839.0) both report item pickers also show the player's **unlocked backpack slots**, in side panels laid out like the inventory screen's. Where the window is too narrow for them, an arrow swaps between the inventory and the backpack. Slots 0 to 40 are the inventory and 41 to 148 the backpack; locked slots give nothing. Code: `compat/CarriedSlots`, `client/widget/PickGridLayout`.

→ [Read more](Feature-Death-Screen-Buttons)

## Crash recovery — salvage a crashed run

**Since:** [PR #1364](https://github.com/bh679/dungeon-train-mc/pull/1364) (v0.842.0)

A run only ends properly through the death screen; a client **crash** (OOM, driver fault, force-quit) leaves the save on disk with no way back to your gear. Now the next launch detects it and, at the title screen, offers to put you back into that world **for salvage only**: reach your Dungeon Chest and stash what you can, as it carries to the next run. (With perks off, the card names the Ender Chest instead.) The card says plainly that a world saved mid-crash will be buggy and should be abandoned for a fresh run once you've stashed. Buttons: **Salvage** / **Not now** (asks again next launch) / **Discard** (forgets the run; the save is left alone).

Detection is a dead-man's-switch file, not crash-log parsing: `<gameDir>/dungeontrain/session/run-state.json` is written on joining a singleplayer Dungeon Train play world (`CrashRunTracker`) and deleted on every clean exit — quit to title / fresh world / Abandon (`LoggingOut`), closing the window (`GameShuttingDownEvent`), and the narrative death screen opening. An exit with no world open never clears it ([PR #3712](https://github.com/bh679/dungeon-train-mc/pull/3712)). Surviving a restart means the last session crashed. The offer is skipped when the save is gone, and when the run was **already Free Play** (`SaveFreePlayProbe` reads `allowCommands`, the `run_cheated` attachment and the game mode from both `playerdata/` and the owner copy embedded in `level.dat`). Salvage pre-answers vanilla's "experimental settings" card (`ExperimentalWarningSeal` sets the same `level.dat` flag as *I know what I'm doing!*) so the reopen goes straight in. Inside a salvage session a top-centre banner keeps the reminder up and the pause menu gains **Start a Fresh Run**, which rolls a new world via `launchWorld` rather than the kill-the-player Abandon path. Train Editor / builder worlds and multiplayer are never tracked. Client-only; no packets, mixins or save-format changes.

## Online backups of your Ender Chest and inventory

**Since:** [PR #3096](https://github.com/bh679/dungeon-train-mc/pull/3096) (v0.2197.0)

With internet features on, your Ender Chest and inventory are backed up to the community relay each time you leave a world, and 30 s after your Ender Chest changes (at most every 2 minutes). If a bug or crash costs you items, support can put them back. Nothing changes in-game. Admin details: [Development → Player backups](Development#player-backups-ender-chest--playerdata-on-the-relay-v021970--relay-03910).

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

## New-version chat notice

**Since:** [v0.984.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.984.0) ([PR #1605](https://github.com/bh679/dungeon-train-mc/pull/1605))

When a new Dungeon Train release drops while you're in a world, a chat line tells you: `[Dungeon Train] Version 0.984.0 is out! [What's new] - it dropped 7 minutes ago`. The gold line names the version, the aqua **[What's new]** link opens the GitHub release, and the grey "dropped … ago" is worked out on your client at the moment the line appears from the release's GitHub `published_at` (seconds → minutes → hours → days, localized in all 21 languages; left off if GitHub can't be reached). Client-only: each client checks the repo's `update.json` (`promos.1.21.1-latest`) every 10 minutes while in a world — no server code or packets, so it behaves the same in singleplayer and on servers. **Live only** — the first check of a session records what's already out, and only a newer release announces, once; joining on an old version relies on the Versions page instead. **Real releases only** — major/minor bumps, never the ~22 auto-release cascade patches. Toggle: Options → Dungeon Train → **New Version Chat** (on by default; `updates.updateNoticeChat` in `dungeontrain-client.toml`). Dev seams: `./gradlew runClient -PupdateFeedUrl=<url> -PupdatePollSeconds=<n> -PreleaseApiUrl=<base>` (also enables the notice on dev builds, which are otherwise silent).

## Outdated-version chat notice (once per game)

**Since:** [v0.1165.0](https://github.com/bh679/dungeon-train-mc/pull/1841) ([PR #1841](https://github.com/bh679/dungeon-train-mc/pull/1841)) + dp-relay [PR #670](https://github.com/bh679/dp-relay/pull/670)

Joining a game on an outdated build prints one line, once per game: `[Dungeon Train] You're 4 releases behind (v0.1137.0 → v0.1161.0). [⬆ Update to v0.1161.0]`. The prefix is gold, the count yellow, and the aqua link opens the [update page](https://dungeon.training/update/) with `?v=<installed>&from=<launcher>`. The count is the same as the title-screen Versions card's (`NewestRelease`): real MAJOR.MINOR releases across both launchers, never cascade patches. The line waits until the player is in the world with no screen open, so it never fires under the "Press Space to Start" loading screen. A game is the save folder plus seed in singleplayer, or the server address in multiplayer, kept in `outdated-notice-seen.json` under the player-data root (newest 200). It reuses already-translated strings, so it renders in every shipped locale. It uses the same toggle as the new-version notice (**New Version Chat**). Dev builds are silent unless run with `-PmockInstalledVersion=<old>`. Code: `client/version/OutdatedVersionNotice`, `OutdatedNoticeSeen`.

**Older builds** (below 0.1165.0) have no such code, so the relay reaches them. On their `/telemetry/world-info` it sends the same message once per `(uuid, worldSeed, trainSeed)` in plain text, translated from the vendored DT strings. Language comes from world-info: English if blank, Chinese if blank on 0.451.0/0.458.0. Two copies go out:
- one to the title-screen inbox;
- one as an in-game `<Dungeon Train> …` chat line, through Discord Presence on the player's thread. It isn't attributed to the dev, so there's no @Dev consent prompt.

On old builds the in-game line lands about 1 s after join, under the loading screen, so players see it if they open chat. Relay env: `OUTDATED_NOTICE_CLIENT_SINCE` (first DT build that prints it itself) and `OUTDATED_NOTICE_ENABLED=false` (kill switch). `/health` → `outdatedNotice`, `releaseMinors`.

## [Difficulty scaling — mob gear & villager trades](Feature-Difficulty-Scaling)

**Since:** [v0.227.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.227.0) ([PR #279](https://github.com/bh679/dungeon-train-mc/pull/279)) · latest: [v0.290.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.290.0) ([PR #358](https://github.com/bh679/dungeon-train-mc/pull/358))

The train gets harder the further you ride. Every hostile mob spawned in a carriage rolls armor / weapon / enchantments / potion effects scaled to a **difficulty tier** = `abs(travelledCarriageIndex) / carriagesPerTier` (default 20 carriages per tier), derived from the furthest-progressed boarded player this life — reset on death, lowered by walking the train backward. v0.230.0 replaced the original 5-rung `tiers.json` ladder with a smooth **procedural curve** ([`ProceduralTiers`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/ProceduralTiers.java)): overlapping leather→chainmail→iron→diamond→netherite material bands, ramping slot/weapon/enchant chances, and potion effects that layer in (Speed @ tier 15, Strength @25, … Slow Fall @90) with `+1` amplifier every 25 tiers. Rolled gear is [AIN](Feature-Item-Naming)-named + AIS-statted, hostile-only, and [PlayerMobs](Feature-Carriage-Contents) scale on the same tier (no effects). **v0.290.0** caps carriage **villager** trade level to the dominant mob weapon stage — none→1, wood→2, stone→3, iron→4, diamond→5 — so merchant strength tracks the mobs you're fighting. **v0.416.0** keeps gear scaling past the netherite / level-50 material cap — a per-tier attack/armor stat bonus so late-game mobs stay dangerous instead of plateauing (`difficultyScaleHostileGearPastCap`, default on). Both default-on; `difficultyEnabled` / `carriagesPerTier` live in `dungeontrain-server.toml`.

**Named monsters** ([PR #2781](https://github.com/bh679/dungeon-train-mc/pull/2781), AIN 0.66.0). Each hostile mob on the train (not bosses, not off-train mobs) has a 3% chance of an always-visible [AIN](Feature-Item-Naming) name, rolled once per mob (`adventureitemnames_name_rolled` tag) by [`HostileTrainNameEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/HostileTrainNameEvents.java) as carriage mobs join the level. The rate is AIN's `mob_hostile` chance (Spawn Chances screen). Names AIN gave a mob standing in the editor are stripped from saved templates.

→ [Read more](Feature-Difficulty-Scaling)

## [Villager trading — Trade Anything + beyond-Master progression](Feature-Villager-Trading)

**Since:** [v0.504.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.504.0) ([PR #828](https://github.com/bh679/dungeon-train-mc/pull/828))

Every villager gains a **Trade Anything** slot at the top of its trade list — insert any item and it exchanges for goods the villager buys, priced by real material worth (recipe + smithing derivation, durability, enchantments), with an emerald → emerald-block payout ladder, purchase-time emerald-block change-making, and 10%-margin stock buy-back. Powered by the new companion mod **Trade Everything** (bundled via jarJar). On top, villager trades now scale with the villager's **own carriage**: levels cap by local mob gear stage, and from carriage 30 sold gear keeps improving past vanilla Master — re-enchanted at powers past the 30-level table, AIS-statted slightly ahead of the local tier, and priced by enchant value. ⚠️ Balancing under active review.

→ [Read more](Feature-Villager-Trading)

## Gear priced by its stats, and extra trade slots

**Since:** [PR #2596](https://github.com/bh679/dungeon-train-mc/pull/2596)

Villagers value swords, tools, armour and enchanted books from each item's own stats, not its recipe (`compat/GearValueFormula`, `GearStats`, `GearValueProvider`).

- **Item price:** scored against the iron item of the same slot, which keeps its old price. The score is a power curve of points ÷ iron's points, straight above the diamond ratio, × √(durability left ÷ iron's maximum), × 1.1 when fire-immune.
- **Points:** weapons use damage × attack speed; tools add 0.3 × mining speed + mining tier; armour uses armour points, × (1 + 0.15 × toughness) and × (1 + 2 × knockback resistance). Rolled [AIS](Feature-Item-Naming) stats and the difficulty bonus count.
- **Enchantments:** stat ones (Sharpness, Smite, Bane, Efficiency, the Protections, Thorns, Feather Falling, Unbreaking) add their stat and go through the same formula. Others are a set price on diamond × a material multiplier (wood/leather 0.15, stone/chainmail/gold 0.3, iron 0.5, diamond 1, netherite 1.5); Silk Touch is 48 on diamond. Mending is 10 × the item's durability worth. Curses take 25% (Binding) or 15% (Vanishing) off. A book is worth the most its enchantments add to a netherite item.
- **Weapons with no iron version** ([PR #3532](https://github.com/bh679/dungeon-train-mc/pull/3532)): a plain bow, crossbow, trident, mace or shield keeps its Trade Everything price, and what it scores above plain on the sword curve is added. Bows and crossbows use a full shot's damage × shots a second (Power adds damage, Quick Charge speed). Shields gain 8 emeralds each time √(durability ÷ plain) goes up by one; a plain one stays cheap because it is one iron ingot to craft. Spears are scored against the iron spear.
- **Examples (emeralds, before the 75% payout):** iron sword 1, diamond 5.4, netherite 11.6; a diamond sword rolled to 8.4 damage 10.8; Silk Touch adds 24 on iron, 72 on netherite.
- **Resale floor:** train villagers' gear and book offers cost at least their resale value (`GearResaleFloor`), so buying from one villager and selling to another can't profit.
- **Extra trade slots:** a trade that needs more than two stacks stores the extra costs on its result stack (`custom_data` → `dungeontrain_extra_costs`) and the trade screen shows them as a grid: 4 to a row, 3 rows, scrolling past 12, up to 32 costs (`trader/ExtraTradeCosts`, `Merchant*ExtraCostsMixin`). The result appears only when every cost is paid; closing the screen returns the grid. Trades with one or two costs are unchanged.
- **Backpacks while trading** ([PR #2813](https://github.com/bh679/dungeon-train-mc/pull/2813), Edible Backpacks 0.25.0): the backpack panels sit beside the trade screen, and picking a trade takes its price (extra costs included) from the inventory first, then the backpack. A closed or locked backpack never pays. Closing the screen returns payment and grid items to the inventory, then the backpack, so nothing drops with a full inventory. The grid's slots are found by type, since Edible Backpacks' 108 panel slots share the menu (`MerchantMenuExtraCostsMixin`; EB `MerchantMenuMixin`).
- **Backpacks at workstations** ([PR #2869](https://github.com/bh679/dungeon-train-mc/pull/2869), Edible Backpacks 0.27.0): the panels also sit beside crafting tables, furnaces, blast furnaces, smokers, anvils, smithing tables and hoppers. Shift-clicking a backpack slot feeds the station the way the inventory does (grid, input or fuel, anvil/smithing inputs, hopper), and a shift-clicked result tops up a matching backpack stack, or lands in the backpack when the inventory is full. Vanilla's own moves always come first (EB `CraftingMenuMixin`, `AbstractFurnaceMenuMixin`, `ItemCombinerMenuMixin`, `HopperMenuMixin`, `WorkstationQuickMove`).
- **Backpacks at every workstation** ([PR #2874](https://github.com/bh679/dungeon-train-mc/pull/2874), Edible Backpacks 0.28.0): the panels also sit beside enchanting tables, grindstones, stonecutters, looms, cartography tables, brewing stands, crafters, dispensers and droppers. A backpack shift-click feeds each station the way the inventory does (the enchanting table takes one item and leaves the rest; the brewing stand fills fuel, then ingredient, then one bottle per slot), and grindstone, stonecutter, loom and cartography results join a matching backpack stack.
- **Backpack beside the End Stone Smelter** ([PR #2878](https://github.com/bh679/dungeon-train-mc/pull/2878), Edible Backpacks 0.30.0): BetterEnd's End Stone Smelter gets the panels too, with furnace-style shift-click (ingredients to the inputs; only the smelter's high fuels, burn time 2000+ such as coal blocks, to the fuel slot; alloy results join a backpack stack). EB applies it through an optional compat mixin (`compat/CompatMixinPlugin`, `@Pseudo`) only when BetterEnd is loaded. Player notes don't name the block or the mod.

## Pigman villagers (Pigman Villagers)

**Since:** v0.973.0 (unreleased) ([PR #1579](https://github.com/bh679/dungeon-train-mc/pull/1579))

About **1 in 100 villagers is a pigman**: an ordinary villager drawn with the player model wearing a pig-headed skin ("EmbeddedPigman"), with pig sounds instead of villager sounds (ambient, trade and "yes" → pig oink; "no" and hurt → pig hurt; death → pig death; job-site work sounds unchanged). It trades, works, breeds and gossips exactly like any villager — it is a flag on the vanilla villager, not a new mob. The roll happens once per villager (on its first tick) and is saved, so a pigman stays a pigman across reloads and when an unloaded carriage comes back. Villagers stamped from a **template** — carriage contents, part decor, dimensional carriages, shared carriages, and vanilla structure templates — each roll their own chance instead of copying the villager the template was captured from. Chance is set in `config/pigmanvillagers.properties` (`chance=0.01`); force one with `/summon minecraft:villager ~ ~ ~ {PigmanVillager:1b}`. Provided by the sibling mod [Pigman Villagers](https://github.com/bh679/pigmanvillagers-mc), built into the Dungeon Train jar. See [Compatibility → Pigman Villagers](Compatibility#pigman-villagers).


## Piglin Proliferation piglins and Buckler brutes

**Since:** v0.1499.0 ([PR #2288](https://github.com/bh679/dungeon-train-mc/pull/2288))

[Piglin Proliferation](https://modrinth.com/mod/piglin-proliferation) is a **required dependency** (2.0.16+, `piglinproliferation`). It adds the **Piglin Alchemist** (bow, throws healing/regen/fire-res/strength potions at other piglins) and the **Piglin Traveler** (only fights back if attacked, barters a Traveler's Compass), and gives Piglin Brutes a **Buckler** charge attack. Its traveler camps, bastion Alchemists and Fire Rings come with it.

- **Carriages:** the Nether shop group gains `piglingtrader` / `piglingtrader2` (Travelers). Alchemists and Buckler brutes join `basitan`, `piglings` and `pinglings2`. The Alchemist's Diff-Level offset is 9 (`MobEffectOffsets`, derived).
- **Buckler Brute spawn egg** `dungeontrain:buckler_piglin_brute_spawn_egg` (Spawn Eggs tab): a brute with a golden axe and the Buckler, set through the egg's `ENTITY_DATA`. The editor captures that NBT into the cell (`editor/SpawnEggMobNbt`, which now reads `ENTITY_DATA` as well as `BLOCK_ENTITY_DATA`). Carriage mobs never fire `FinalizeSpawnEvent`, so this egg is the only way a carriage brute gets a Buckler.
- **Plain brute eggs spawn without a Buckler:** `event/BruteBucklerSpawnRule` takes it back on `SPAWN_EGG` / `DISPENSER` at `LOWEST` priority. Natural, structure and `/summon` brutes keep the mod's Buckler.
- **The Buckler is mob-only:** `DisabledModContent#MOB_ONLY_ITEMS` hides it from loot (including the mod's bastion modifier), recipes, creative and JEI. `DisabledModMobGear` leaves it on mobs, `compat/MobOnlyItems` strips it from every death drop and refuses survival pickup, and the mod's "Obtain Buckler" advancement is disabled by a `neoforge:false` override. Its Turning and Bang! enchantments are already off (every non-vanilla enchantment is).
- **Photos:** the Alchemist is hostile and a Most Wanted criterion. The Traveler counts as a **passenger**, like the wandering trader and pigman villagers (`PhotoSubjectTally#PIGLIN_TRAVELER`).

## The Killer Bunny returns

v0.1033.0 ([PR #1671](https://github.com/bh679/dungeon-train-mc/pull/1671)). About **1 in 250 freshly spawned rabbits** — in a carriage or anywhere in the world — is **The Killer Bunny**: vanilla's hostile rabbit variant (white with red eyes), which hunts players and wolves and hits hard (8 attack, 8 armour). Vanilla still ships the variant but stopped spawning it naturally; [`KillerBunnyEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/KillerBunnyEvents.java) brings it back by calling `Rabbit#setVariant(EVIL)` on `EntityJoinLevelEvent`. Each rabbit rolls **once** (scoreboard tag `dungeontrain_killer_bunny_rolled`), on its fresh spawn only, so reloads never re-roll or stack its goals; a saved killer bunny stays one. Never on Peaceful, and never during the opening no-hostiles stretch. Chance is SERVER config `difficulty.killerBunnyChance` (default `0.004`, `0` disables).

**Monty Python names** — v0.1089.0 ([PR #1740](https://github.com/bh679/dungeon-train-mc/pull/1740)). A fresh Killer Bunny then rolls SERVER config `difficulty.killerBunnyNameChance` (default `0.1`, twice AIN's 5% passive-mob naming rate): a win names it from the 30-name pool in [`KillerBunnyNames`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/narrative/KillerBunnyNames.java) — Rabbit of Caerbannog, Tim's Pet, Run Away, The Holy Hand Grenade of Antioch and friends — replacing any Adventure Item Names fantasy name. A miss leaves the rabbit as it was: AIN's name if it had one, otherwise the plain "The Killer Bunny" that vanilla's `setVariant(EVIL)` applies. The pool is deliberately not localised (proper nouns and quotes). `0` never names it, `1` always does.
## Goats get feistier further down the line

v0.1779.0 ([PR #2616](https://github.com/bh679/dungeon-train-mc/pull/2616)). Goats placed in train carriages headbutt more often and harder the further along the train they spawn ([`GoatRamAggressionEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/GoatRamAggressionEvents.java), curve in [`GoatRamScaling`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/difficulty/GoatRamScaling.java)). They stay vanilla until the first Biomes O' Plenty overworld stretch (X 21,194 with the default order, ~carriage 2,355). From there the average wait between rams is `2 + 163·e^(-3.59·f)` seconds (`f` = progress from that stretch to the start of cycle 2); once it reaches 10 s it eases off as `2 + 8·e^(-d/155,700)` (`d` blocks past that point), so it is 9.4 s at cycle 2, 4 s at cycle 3, ~2.15 s at cycle 4, and never below 2 s. Damage climbs from 1 to 4 hearts across cycle 1 from BoP, then +3 hearts per cycle with no cap (a permanent `dungeontrain:goat_ram_depth` attack-damage modifier). Knockback stays vanilla.

How: at spawn, a goat carrying `DungeonTrainSpawnPIdx` past the BoP stretch stores its average wait in persistent data (`dungeontrain_goat_ram_wait`). Each tick, when vanilla resets its `RAM_COOLDOWN_TICKS` above that goat's range (after a ram or a failed ram prep), the cooldown is resampled to ±25% of the average (min 1.5 s). Real rams come a few seconds slower than the cooldown because each one includes backing off, a 1 s wind-up and the charge. Wild goats, goats before BoP and goats placed before this version stay vanilla; a layout with no BoP overworld stretch leaves every goat vanilla. Gated by `difficultyEnabled`.

## [Advancements](Feature-Advancements)

**Since:** [v0.236.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.236.0) ([PR #292](https://github.com/bh679/dungeon-train-mc/pull/292)) · latest: v0.310.0 ([PR #413](https://github.com/bh679/dungeon-train-mc/pull/413))

Two custom advancement tabs — **Dungeon Train** (player milestones: riding, exploring, chest streaks, narrative reading) and **Editor** (content-authoring milestones). Both persist across worlds via a per-UUID JSON sidecar at `<minecraft>/config/dungeontrain-achievements/`, so earning a milestone in one save unlocks it on every subsequent save — and since v0.310.0 ([PR #413](https://github.com/bh679/dungeon-train-mc/pull/413)) this extends to **every** advancement, vanilla Minecraft and other mods included (the hidden `recipes/*` tree stays per-world). The carts-per-life tier (Dungeon Train Explorer / Long-Haul Passenger / Nearing Infinity) is driven by [`PlayerRunState`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/player/PlayerRunState.java) counters reset on death; time-on-train milestones (Settling In / Enjoying the Ride / I Live Here Now) accumulate cross-world via `GlobalPlayerStats`. v0.245.0 redefines the carts counter as **absolute** (forward + backward both count) and adds **The Long Way Back** — a side-branch goal off Dungeon Train Explorer that requires ≥100 carriages forward AND ≥100 carriages back in a single life, gated by a new `dungeontrain:carts_both_directions` trigger. v0.268.0 adds four **dimension** advancements chained into one lineage — **Inter-Dimensional Passenger** / **Void Passenger** (board the train in the Nether / End) and **Nether Return Again** / **End of the Line** (read every Nether / End starting book) — and promotes **Inter-Reality Passenger** to the grand slam over every book including those dimensions. Book-set membership is now folder-driven (`StartingBookContext.achievementSetId()`), so new sets need no engine code. v0.271.0 adds **Come Along With Me** — the first multiplayer advancement, granted on login when you join a multiplayer world or someone joins yours (every online player is awarded, via the new `dungeontrain:multiplayer_join` trigger). v0.301.0 adds a first-run **keybind hint** — earn a Dungeon Train advancement before you have ever opened the advancements screen and a grey chat line reminds you of your (rebindable) advancements key; it picks from twelve train-flavoured lines and stops for good once you open the tab. v0.502.0 adds **Cover me in ...leather?** ([PR #830](https://github.com/bh679/dungeon-train-mc/pull/830)) — a challenge under Dungeon Train Explorer for wearing a full leather set whose AIS-rolled armor total beats a full vanilla diamond set (>20); realistically earnable around the first Nether band, where loot rolls scale past it.

**Per-difficulty profiles** — v0.1292.0 ([PR #2010](https://github.com/bh679/dungeon-train-mc/pull/2010)). Like the Ender Chest and carried loadout, the cross-world advancement profile is now kept **per vanilla difficulty** ([`AdvancementProfiles`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/AdvancementProfiles.java)). Normal keeps the original `<gameDir>/dungeontrain/achievements/<uuid>.json`, so everything earned before the split lives on Normal; Peaceful/Easy/Hard use `<uuid>.<difficulty>.json` and start empty. The **Editor** tab is shared across all difficulties (`<uuid>.shared.json`). Changing difficulty mid-world banks the current tree and swaps in the new difficulty's silently (no toasts or announcements); tab roots and tab-gateway copies stay put. A per-player `advancement_partition` attachment records which profile a world's tree mirrors, so pre-split worlds and difficulty changes made while offline are reconciled on login. Gated by the same `difficultyIsolatedStash` server config as the Ender Chest split. On the first start of this version, [`AdvancementSplitBackup`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/AdvancementSplitBackup.java) backs up any pre-split profiles first ([PR #2014](https://github.com/bh679/dungeon-train-mc/pull/2014)): a Dungeon Backup restore point (`before-advancement-split`, listed by `/dtrestore`) plus a never-pruned copy in `achievements/pre-split/`; a `.difficulty-split` marker makes it once-per-install.

**One-time promote from the relay**: added in v0.1306.0 ([PR #2031](https://github.com/bh679/dungeon-train-mc/pull/2031), relay [dp-relay #804](https://github.com/bh679/dp-relay/pull/804)). This is for a player who earned most of their pre-split advancements on another difficulty. The developer sends them a promote from the explorer's player page (🏆 *Advancement promote*), choosing a target difficulty and either **Player chooses each** (copy) or **Remove from Normal** (move). At the player's next title screen, [`AdvancementPromotePopupHandler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/promote/AdvancementPromotePopupHandler.java) opens **Promote Advancements**. It lists the pre-split backup (or the Normal profile when there is none), minus the shared Editor tab and anything the target already holds. The player ticks which ones count there and, for a copy promote, picks Copy or Move per row. [`AdvancementPromotion`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/advancement/AdvancementPromotion.java) writes the files at the title screen, where no world is running, and never touches the backup. The promote is single-use. Promote or Decline records the id in `achievements/.promotions-used` and acks the relay through `RelayOutbox` (`POST /advancements/promote/ack`), while Not Now offers it again next launch. The game fetches it with `GET /advancements/promote?uuid=`, and only with network consent. Dedicated servers aren't covered, because the profile lives on the server.

**Changing difficulty mid-run** — v0.1311.0 ([PR #2051](https://github.com/bh679/dungeon-train-mc/pull/2051), relay [dp-relay #810](https://github.com/bh679/dp-relay/pull/810)). A run is a world, so changing difficulty in a singleplayer run (vanilla Options button, `/difficulty`, or the new **Options › Dungeon Train › General › Difficulty** row) opens a prompt with **Save for next run** (the current world keeps its difficulty; the next one starts on the new one) or **Abandon run & restart now** (ends the run the way pause-menu Abandon does and reboards straight into a fresh world on it, with no death screen — [`InstantRespawnReboard.expectRestartRun`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/InstantRespawnReboard.java)). Remote servers and the Train Editor offer **Change difficulty** in place instead; a dedicated server with `difficultyIsolatedStash` off changes instantly. The chosen difficulty is remembered client-side (`dungeontrain-client.toml` → `run.newRunDifficulty`) and read by the death-screen/immediate-respawn reboard, the title screen's New World and vanilla Create New World ([`CreateWorldScreenDifficultyMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/client/CreateWorldScreenDifficultyMixin.java)); empty means the first reboard keeps the dying world's difficulty. Hardcore stays on Hard. A keepInventory carry that lands on another difficulty is banked into the locker of the difficulty it was captured on. The relay now keeps **advancement stats per difficulty**: every clean earn's first-claim carries `difficulty`, tallied in `adv_by_difficulty`, and the explorer's Advancements page shows Peaceful/Easy/Normal/Hard columns (dev builds never record).

**Dots for skipped hidden advancements**: added in v0.1343.0 ([PR #2097](https://github.com/bh679/dungeon-train-mc/pull/2097)). When two or more hidden advancements sit between two you can see, the link between them gets three dots in an empty column.

**Revealed advancements in chat**: added in v0.1377.0 ([PR #2149](https://github.com/bh679/dungeon-train-mc/pull/2149)). Three seconds after an earn, chat lists the advancements it revealed, and a bold aqua line announces any tab that just opened. Only tabs your advancements screen shows count, so by default that means Dungeon Train's.

**Hidden chains are earned in order**: since v0.1384.0 ([PR #2159](https://github.com/bh679/dungeon-train-mc/pull/2159)). A hidden advancement chain that is earned by position along the line can only be earned one step at a time, after the step before it. It is checked only once the world has caught up with where you stand. Flying or teleporting there in creative on a server never earns it.

**Half-finished advancements carry over**: since v0.1439.0 ([PR #2220](https://github.com/bh679/dungeon-train-mc/pull/2220)). Partial progress on multi-criteria advancements (photo collections, Adventuring Time) and the photo tier counts and biome album are banked across worlds and restored on login, so a new world no longer starts them from zero.

**Photo progress in chat**: since v0.1598.0 ([PR #2409](https://github.com/bh679/dungeon-train-mc/pull/2409)). A photo that moves a camera advancement along without earning it prints a gray chat line, one per advancement: `Photo counted toward [Name] (n/max)`. Only advancements already on the player's advancement screen get a line; progress toward a still-hidden one says nothing. The target is shown only where the advancement's photo album shows one (collections and biome tiers); the photo-count tiers show just the count. An advancement the shot earns gets only the usual announcement. Server-side (`compat/photo/PhotoProgressNotice`; visibility read from `PlayerAdvancements.visible` via `mixin/PlayerAdvancementsVisibleAccessor`).

**Permanent biome progress and the biome checklist**: since v0.1560.0 ([PR #2366](https://github.com/bh679/dungeon-train-mc/pull/2366)). One hidden exploration advancement keeps the biomes a player has ridden through for good: a cross-world store (`advancement/GlobalBiomeProgress`, `<gameDir>/dungeontrain/stats/<uuid>-biomes.json`) that only grows. Death, a new world and the data-reset screen leave it alone, and an unreadable file is moved aside rather than written over. Free Play runs add nothing, as with the other cross-world stats. Clicking that advancement opens `client/BiomeChecklistScreen`, a scrollable list of every biome in the registry (less entries a rider can never be in, see `TerraOmnia#EXCLUDED`: the void and TerraBlender placeholders, BetterEnd's underground cave biomes and BetterNether's edge/variant sub-biomes, so 178 biomes since v0.1564.0, [PR #2372](https://github.com/bh679/dungeon-train-mc/pull/2372)), ridden ones ticked and the rest greyed, synced by `RiddenBiomesPacket` (protocol 166). The per-life biome count tiers are unchanged. **Rare biomes, any 4 of 8** (since v0.1781.0, [PR #2617](https://github.com/bh679/dungeon-train-mc/pull/2617); first added in v0.1642.0, [PR #2460](https://github.com/bh679/dungeon-train-mc/pull/2460)): the eight rarest Biomes O' Plenty biomes of the BoP stretch, from a headless census averaged over five seeds (`TerraOmnia.RARE`: wintry origin valley, moor, origin valley, wasteland steppe, tropics, dead forest, old growth dead forest, fungal jungle; 0.02% to 0.1% of the stretch each), count only up to `RARE_NEEDED` = 4, so the advancement needs every other biome plus any four of them. The checklist lists them last under their own heading, counts out of the new total, and dims the rest once four are ridden. The photo collection that asks for a picture in every biome still needs all eight (`TerraOmnia.holdsEvery`). Players already holding everything else get it on next login.

**Progress without a count**: since v0.1635.0 ([PR #2453](https://github.com/bh679/dungeon-train-mc/pull/2453)). One hidden collection advancement is made of one criterion per item it collects, so its tooltip title bar fills as the player goes, but the `x/y` count is never drawn: both the vanilla and Better Advancements widget mixins return no progress text for it ([`HiddenAdvancementCount`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/HiddenAdvancementCount.java)). The old single criterion sits in every requirement group, so players who had already earned it keep it. Partial progress carries across worlds like other multi-criteria advancements.

**Hidden advancements on the train**: since v0.2193.0 ([PR #3090](https://github.com/bh679/dungeon-train-mc/pull/3090)). Hidden advancements whose check depends on blocks near the player also look inside the train's carriages, which Sable keeps in their own space, so a moving train counts like the ground does. New advancements outside The Secrete Menu count towards the Everything Burrito ([guide](https://github.com/bh679/dungeon-train-mc/blob/main/docs/guides/newadvancement.md)).

**Archive Bot leaderboards**: [PR #3352](https://github.com/bh679/dungeon-train-mc/pull/3352). The Leaderboards program shows every board that has loaded, in pages of boxes with as many rows as fit the window (three at the smallest size). Clicking a box opens that board's full top 100 in its own paged list, fetched on request ([`ArchiveBoardRequestPacket`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/net/ArchiveBoardRequestPacket.java)). Equal scores share a place, the player's own row is highlighted, and the "You" line takes its place from that row. Only a player outside the loaded rows is shown the relay's rank, which skips players the boards hide ([dp-relay PR #1515](https://github.com/bh679/dp-relay/pull/1515)).

**Archive Bot world firsts**: [PR #3744](https://github.com/bh679/dungeon-train-mc/pull/3744), relay [dp-relay #1682](https://github.com/bh679/dp-relay/pull/1682). Three boards sit first in the Leaderboards program: **who holds the most world firsts** (players ranked by firsts held), **who earned each advancement first** (earner and date, or "Nobody yet"; an advancement marked hidden that the reader has not earned shows as "???"), and **who found each #1 item** (finder and current holder). The top box of the first two counts how many firsts are still unclaimed. The holder is the last clean-run player the game saw carrying the item (inventory or Ender Chest, checked every 10 seconds); until anyone is seen with it, the finder. The lists come from the relay (`GET /advancements/firsts`, `GET /vault-finds/firsts`), cached on the server for 5 minutes; with the relay unreachable or older than #1682 the three tiles do not appear. Code: `archivebot/archive/WorldFirsts*`, `loot/VaultFindHolders`, `client/archivebot/ArchiveFirstsViews`.

**Archive Bot rare item lists**: [PR #3761](https://github.com/bh679/dungeon-train-mc/pull/3761), relay [dp-relay #1700](https://github.com/bh679/dp-relay/pull/1700). The **who found each #1 item** board has a row for every rare vault item the running game has: mace, heavy core, trident and each spawn egg the bundled vault pools can roll ([`VaultRarity#rareItems`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/VaultRarity.java)). An item nobody has found shows as "????" with "-" for finder and holder, and its name is never sent to the client. The top box counts found items out of the total. Clicking a found item lists every numbered find of it: number, finder, vault and date, with the reader's own finds highlighted. The list is read from the relay's `/vault-finds/item` route when opened and kept for a short time; an older relay leaves it empty.

**Archive Bot advancements**: since v0.2378.0 ([PR #3301](https://github.com/bh679/dungeon-train-mc/pull/3301)). Five Enchiridion advancements, one per Archive Bot program a player can unlock, chained in unlock order: **Filed Away** (Life stats), **Personal Records** (My stats), **Top of the Stacks** (Leaderboards), **Published** (My books), **Well Read** (My reads). All count towards the Everything Burrito. Each is granted when its program unlocks (`gameplay_action` `archive_unlock_<program>`, [`ArchiveAdvancements`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/archivebot/archive/ArchiveAdvancements.java)), and every Archive Bot open grants the advancement of every program already unlocked, so earlier unlocks (and ones a grant missed while AFK) catch up. Held-back programs (Wiki, Archive, Board) have none yet.

**My books and shared copies**: [PR #3624](https://github.com/bh679/dungeon-train-mc/pull/3624). My books unlocks with a book the player wrote: one they signed and kept, or a shared copy they found that the relay has marked as theirs (`BookModerationTag`, stamped by `FamiliarBookGreeter` or on their own library shelves). The author name must match the player's, so a friend's marked copy does not count. Shared copies are never uploaded again.

**Printing advancements**: since v0.2386.0 ([PR #3309](https://github.com/bh679/dungeon-train-mc/pull/3309)). Three Enchiridion advancements after **Well Read** for printing books from My Reads on an Archive Bot, every one a book the player has read: **Second Edition** (1 print), **Small Press** (5, goal) and **Back Catalogue** (20, challenge). They read the archive record's grow-only `printed` count ([`ArchiveAdvancements#grantPrints`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/archivebot/archive/ArchiveAdvancements.java), `gameplay_action` ids `archive_printed_1/5/20`), after each print and on every bot open, so prints from before they existed catch up. All three count towards the Everything Burrito.

**Archive Bot perk reset**: [PR #3577](https://github.com/bh679/dungeon-train-mc/pull/3577). A **Reset perks** program: pay the price, and at your next death every perk locks and all Advancement Points come back. It costs a tenth of the points used in Cosmic Apples and a fortieth in books, both rounded up (60 points = 6 apples and 2 books); that is half the original price ([PR #3639](https://github.com/bh679/dungeon-train-mc/pull/3639)). A list saved at the old price puts its finished and started books first, so they still count. The books are random kinds: any signed book, a story letter, a tally book, a book you wrote, A Note From Faulthurst, a starting book, a Book and Quill, or one whole print request. Progress is saved outside the world (`dungeontrain/stats/<uuid>.archive.json`, `reset`), so it lasts between runs and is the same at every bot. Give a bot a Cosmic Apple once My books is unlocked to unlock it (advancement **Fresh Start**, under My books; [PR #3583](https://github.com/bh679/dungeon-train-mc/pull/3583)). Players who unlocked it earlier, after Life stats, keep it. Free Play and Test mode can neither pay nor reset. Since [PR #3701](https://github.com/bh679/dungeon-train-mc/pull/3701) pressing Reset only **books** the reset: the price is spent, the player keeps every perk for the rest of that life, and at their next real death every perk locks and the points come back, in time for the death screen's perks menu. A totem save, or a death in Free Play or Test mode, leaves it booked, and while one is booked the bot asks for nothing more ([`ArchiveResetEvents#applyBooked`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/archivebot/archive/ArchiveResetEvents.java)).

→ [Read more](Feature-Advancements)

## AIS data integrity — session Free Play on changed settings

**Since:** v0.501.0 ([PR #829](https://github.com/bh679/dungeon-train-mc/pull/829))

Dungeon Train's balance is tuned against [Adventure Item Stats](Compatibility#adventure-item-stats-ais)' standard settings. At every server start, [`AisDataIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/AisDataIntegrity.java) compares `config/adventureitemstats.properties` against the **installed AIS build's own defaults** (read live from AIS's `AisConfig.defaults()` — always consistent with whatever AIS version the release ships, with a guarded built-in fallback). When the settings deviate, the whole session runs in **Free Play** through the existing `RunIntegrity.isCheated` seam: advancements/stats don't persist to the cross-world profile, the Ender Chest swaps to the Free Play slot, and the Free Play effect shows. **Session-only** — restoring the standard settings restores normal play on the next boot; nothing is written to the world or players. (Cheating *during* a tainted session still records the permanent `RUN_CHEATED` flag, quietly.) The join notice explains the cause, lists the exact deviating keys, and ends with a clickable line running **`/fixaisconfig`** — open to everyone (it can only write the known-good defaults, and it's allowlisted so clicking never taints), it backs up the old file to a timestamped `.bak-*` sibling before restoring and reports the backup name in chat.

## DT config integrity — Free Play on changed balance settings

**Since:** mid-run check + bundled siblings in v0.983.0 ([PR #1604](https://github.com/bh679/dungeon-train-mc/pull/1604))

[`DtConfigIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/DtConfigIntegrity.java) holds DT's **balance** settings to their shipped defaults, the DT-side twin of the [AIS check](#ais-data-integrity--session-free-play-on-changed-settings). Performance, visual, privacy and content-restriction settings are deliberately **not** watched: turning off telemetry or restricting content never costs a run.

| What's watched | Where | Takes effect |
|---|---|---|
| Train speed, generation mode, group size; every `[difficulty]` key; Player Mob spawn rates; break-blocks-on-contact | `dungeontrain-server.toml`, `dungeontrain-common.toml` | Live |
| Edible Backpacks `resetOnDeath`, `maxSlots` | `ediblebackpacks-server.toml` | Live |
| PlayerMob combat and scavenging (TNT/End crystal/fire combat, arrows, engage ranges, container/armor-stand/floor looting, hunting, dig-through, natural spawns, extra pickups, modded ranged weapons) | `playermob.properties`, via [`PlayerMobConfigCheck`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/PlayerMobConfigCheck.java) comparing PlayerMob's live getters against its `DEFAULT_*` constants | Next game launch |

**Two ways it trips:**
- **At world start**, deviations make the whole session Free Play (**session-only**): restore the defaults and the next boot is clean. The join notice lists the changed keys and links **`/fixconfig`**, and the title-screen prompt offers the same reset. It moves every governed file aside to `.bak-<stamp>` (DT's two, AIS, Edible Backpacks, PlayerMob).
- **Mid-run**, a deviation the session did not start with **permanently** marks every online player's run Free Play (`RunIntegrity.markCheated`), the same as the `/dungeontrain` tuning commands. This closes the "change it, play, change it back before quitting" hole that in-game config editors such as Configured, or DT's own settings screen, would otherwise open. It's detected by DT's `ModConfigEvent.Reloading` plus a 5 s sweep that only re-parses a file whose modification time changed; the sweep also catches Edible Backpacks, whose reload event fires on its own mod bus. No confirmation prompt: the change is already live when DT sees it. Choices made on the Create World screen are rebaselined in `WorldLifecycleEvents` so they never taint the creator.

Deliberately unchecked siblings: Ender Chest Persistence `store-location` (a storage choice; `off` only removes cross-world persistence), Pigman Villagers `chance` (cosmetic), DiscordPresence, Dungeon Backup and Edible Backpacks' client UI settings.

## Mod whitelist — session Free Play for unsupported mods

**Since:** v0.980.0 ([PR #1594](https://github.com/bh679/dungeon-train-mc/pull/1594)) · relay [bh679/dp-relay#606](https://github.com/bh679/dp-relay/pull/606)

Free Play's mod check works from an **approved list** (whitelist) instead of a list of banned mods. At every server start [`UnapprovedModIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/UnapprovedModIntegrity.java) scans the installed mods against [`ApprovedModList`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/ApprovedModList.java) — the baked list (generated at build time from Dungeon Train's own dependencies, its siblings and the modpack roster, plus the hand-curated `src/main/whitelist/approved_mods.curated.json`), plus approvals and revocations served by the relay (`GET /<cap>/approved-mods`). Any mod that is neither approved nor a known cheat mod makes the session **Free Play** (cause `unapproved_mod`, session-only like the AIS check). Known cheat mods keep their own "known cheat mod" notice ([`CheatModIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/CheatModIntegrity.java)).

**Enforcement** ships ON in the jar; the relay can switch it off with an explicit `enforce:false` (the kill switch, cached for offline boots). A payload that doesn't mention `enforce` keeps the current value. ⚠ The prod relay's enforce override must be **true** when a release that includes this ships, or every online player's first fetch turns enforcement off.

**Unsupported Mods screen** ([`client/modcheck/`](https://github.com/bh679/dungeon-train-mc/tree/main/src/main/java/games/brennan/dungeontrain/client/modcheck)). Once per launch, on the title screen (it waits up to 5 s for the whitelist fetch and never covers another screen), players with unsupported mods see them in a two-column list, the Free Play effect icon and what Free Play means, "To play a normal / live run, quit and disable these mods.", and a link to the public list. **Continue** (red) carries on in Free Play; **Quit and Disable** renames each unsupported mod's jar in `mods/` to `.jar.disabled` — the CurseForge/Modrinth convention, so the launcher shows it disabled — then quits. Only jars whose every mod is unsupported are renamed, and only in-process — nothing is spawned or scheduled to run after exit (CurseForge moderation rejects that). On Windows the running game holds its jars open, so the rename usually fails there; whenever nothing can be disabled from in-game, the screen says so and the button becomes a blue **Quit Game** pointing players to their launcher.

**In-game votes.** Each mod has a **+** button: pick what it is — **Whitelist** (doesn't impact gameplay unfairly), **Modpack** (should be in the modpack) or **Cheat** (gives unfair advantages) — and say why (required). It goes to the relay (`POST /<cap>/mods/suggest`) under the player's own name; a Microsoft-signed-in client also proves itself through the owner-proof handshake, which marks the vote verified. Whitelist starts or joins a suggestion, Modpack is a modpack vote, Cheat is a Rejected vote with reason *helps cheat*.

**Public list and votes** — [dungeon.training/mods](https://dungeon.training/mods/): Discord members vote any mod **Whitelist / Modpack / Rejected** (with a comment; Rejected picks *helps cheat / unrelated / other*). Undecided mods with votes sit on the **Voting** tab; the operator's Approve / Reject / Modpack suggestion in the explorer's Mod requests queue moves them to the list, Rejected or Modpack suggestions.

**Approval notes in the title-screen inbox** (relay 0.285.0, DT [PR #2445](https://github.com/bh679/dungeon-train-mc/pull/2445)). When a mod is approved, by either the public page's owner buttons or the admin queue, everyone who voted or commented on it gets an inbox note on the main menu: "<mod> was approved for the whitelist. You can use it in Dungeon Train without entering Free Play.", plus the operator's public note when one was given. In-game suggesters are reached by their uuid on the cap they voted from (`mod_votes.cap`, older rows assume `live`). Web voters are reached only when their Discord account is `/dtlink`ed. The note id is `mod-approved-<id>`, so a reopen and re-approve never notifies twice. Rejects and modpack calls send nothing. On the DT side, `client/chat/MenuChatMerge` folds drained inbox rows that never reach the Discord thread into the window's history, so a relay-only note shows in the chat window instead of "Couldn't reach Discord".

## Free Play confirm on world settings (cheats, world game mode, difficulty)

**Since:** v0.1479.0 ([PR #2265](https://github.com/bh679/dungeon-train-mc/pull/2265))

Screens that write world settings straight to the server never went through DT's command or packet prompts: [Essential](https://essential.gg)'s world panel (Cheats, Game Mode, Difficulty, Host) and vanilla **Open to LAN**. A player hosting through Essential with cheats on was dropped into Free Play with no prompt, because the operator sweep only noticed afterwards. [`WorldSettingGate`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/WorldSettingGate.java) now gates the setters themselves, so nothing changes until the host answers:

| Setting | Hook | Prompt |
|---|---|---|
| Cheats on | `PlayerList#setAllowCommandsForAllPlayers` (`PlayerListCheatsMixin`) | Free Play confirm, "Turning on cheats" |
| World game mode → Creative/Spectator | `MinecraftServer#setDefaultGameType` (`MinecraftServerWorldSettingsMixin`) and the mode passed to `IntegratedServer#publishServer` (`IntegratedServerPublishGameModeMixin`) | Free Play confirm, "Changing the world's game mode" |
| Difficulty | `MinecraftServer#setDifficulty` (`MinecraftServerWorldSettingsMixin`) | DT's [difficulty confirm](Feature-Difficulty-Scaling) |

- **Cancel** leaves the setting and the run untouched. **Continue** marks Free Play, locks the Ender Chest, then applies the held change (`CheatDetectionEvents#requestFreePlayConfirm` with a replay).
- Client-thread callers are re-queued to the server thread before deciding. Opening to LAN still opens the world straight away, with cheats off and its current mode; cheats + Creative/Spectator in the same publish fold into **one** prompt. Anything held is dropped on logout.
- Only an integrated server's host is ever asked. On a dedicated server every hook passes through (its players reach these only via already-gated commands).
- Still caught after the fact, with nothing to hold: a world created with *Allow Cheats*, `/op` from the console, `ops.json`, and a mod switching a player's own game mode directly.

## Free Play is world-wide (one player in Free Play puts the whole world in Free Play)

*Since v0.1484.0, [PR #2272](https://github.com/bh679/dungeon-train-mc/pull/2272).*

Items move between players, so a per-player taint leaked: whoever confirmed `/give` could hand the loot to a friend whose run still counted. Now the first permanent Free Play taint on **any** player (`RunIntegrity.markCheated`, which every route goes through: commands, creative mods, world settings, game mode, the operator stamp, DT config) also marks the **world**.

- **Stored on the world, one-way.** `DungeonTrainWorldData` gains `playerFreePlay` plus who and why (`playerFreePlayName`, `playerFreePlayCause` as component JSON). It holds after that player logs off, through restarts, and for anyone who joins later. A new run is a new world, so it starts clean. [`PlayerFreePlayIntegrity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/cheat/PlayerFreePlayIntegrity.java) mirrors the flag into a static for the hot-path `isCheated` gates, the same shape as the keepInventory and portal-rate taints.
- **Everyone is told.** At the moment it trips, every other online player gets the Free Play effect, the Ender Chest lock and a chat line naming who and what ("Alice used /give, so everyone on this world is in Free Play too."). Later joiners get the same line on login, and the effect tooltip lists it. Other players are told, not asked.
- **Prompt wording.** The confirm screen (shared by the command, creative-mod and world-setting prompts) opens with "This changes the run for everyone on this world, including anyone who joins later."
- **No second prompt.** Once the world is Free Play, another player's cheat records quietly and runs: there is nothing left to confirm.
- **Operators spread too.** An operator's permanent stamp marks the world, so a world where an operator was ever online stays Free Play for everyone.
- **Old saves.** On the first load after the update, `SaveFreePlayProbe.anyPlayerRunCheated` scans every saved player (`playerdata/*.dat` and the owner embedded in `level.dat`) for the `run_cheated` attachment, once per world (`freePlayBackfillDone`). Any hit marks the world, with a generic "Someone on this world went into Free Play" cause.

Tested on a dedicated server and on a LAN world (a guest's confirmed `/give` put the host into Free Play).

**Dedicated servers (since v0.2797.0):** Free Play there follows each player's own run instead of the whole world. Singleplayer and LAN worlds work as described above.

## Free Play Ender Chest — Expand to 114 slots

**Since:** v0.883.0 ([PR #1412](https://github.com/bh679/dungeon-train-mc/pull/1412))

In Free Play the Ender Chest — already locked onto [Ender Chest Persistence](Compatibility#ender-chest-persistence-ecp)'s separate Free Play slot so cheated items never reach a legit stash — gains an **Expand** button. Pressing it grows the chest from 27 to **114 slots**, `(5 + 9 + 5) × (3 + 3)`: the vanilla 9×3 stays where it is at the bottom-centre, three rows are added above it inside the (now double-chest-sized) window, and a **five-column wing** spanning all six rows hangs on each side, drawn the way Edible Backpacks draws its panels. Existing items don't move: slot indices 0–26 are the vanilla 27 in both sizes. A **Shrink** button replaces Expand once expanded and is enabled only while every extra slot is empty (the server re-checks), so nothing can ever be orphaned. The expansion follows the player to every Free Play world; legit runs keep the vanilla chest and never see a button.

How: the Free Play chest opens through DT's own menu type `dungeontrain:ender_chest` (`FreePlayEnderChestMenu` / `FreePlayEnderChestScreen`, slot geometry in the pure, unit-tested `EnderChestLayout`). Capacity is changed by swapping the player's live `PlayerEnderChestContainer` for one built at the wanted size — the class hard-codes `super(27)`, so `PlayerEnderChestContainerSizeMixin` swaps that constant for a thread-local that `EnderChestExpansion` raises only around its own construction, and `PlayerEnderChestAccessor` installs the result. A per-player flag lives at `<instance>/dungeontrain/enderchest/<uuid>.dat`; see the Compatibility note for how it is restored at login relative to ECP.

## [Feedback survey — death-screen NPS + difficulty poll](Feature-Feedback-Survey)

**Since:** v0.309.0 ([PR #411](https://github.com/bh679/dungeon-train-mc/pull/411)) — via [Discord Presence](Compatibility#discord-presence) 0.19.0

A **Give Feedback** button on the [death screen](Feature-Death-Screen-Buttons) opens a short survey that walks the player through one question at a time — a 0–10 rating + optional comment each — posting every answer to the community Discord. DT ships one question ("How would you rate the difficulty progression?") after Discord Presence's built-in NPS question; an answered question is never re-asked, and the button hides once everything's answered. The survey system lives in Discord Presence and loads questions from `data/<ns>/dp_surveys/*.json` data files, so any mod or datapack can add more with no code.

→ [Read more](Feature-Feedback-Survey)

## CurseForge Mod of the Year ask

**Since:** v0.1613.0 ([PR #2428](https://github.com/bh679/dungeon-train-mc/pull/2428))

Players who answer the "how likely are you to recommend" survey question with **8, 9 or 10** are asked to nominate Dungeon Train in CurseForge's Mod of the Year 2026: first the **modpack** for Modpack of the Year, then, once that is done, the **mod** for Mod of the Year. Answers given before this release count (read from `lastNpsScore`).

The ask is the same centred card as the update prompt, titled "🥇 CurseForge's Mod of the Year 🥇", with **Nominate** (opens the nomination form behind vanilla's link confirmation), **Already did** (both mark that ask done and bring up the next one) and **Not now**. It appears about half a second after a high rating is submitted, over the death screen or the `/feedback` survey and returning to it when closed, and on main-menu launch (after the loading overlay and any other title card) until each ask is done.

- **Nominations:** Oct 26 to Nov 9, 2026 (UTC).
- **Voting:** Dec 7 to 17, built but off. Flip `ModOfTheYear.MODPACK_IS_FINALIST` / `MOD_IS_FINALIST` in a release for whichever category DT reaches the finalists in; the card then asks for a vote, modpack first.
- **Client config** (`deathScreen` block of `dungeontrain-client.toml`): `npsRecommendedHigh`, `motyNominated`, `motyModNominated`, `motyVoted`, `motyModVoted`. The Video Tools first-run reset clears them.
- **Code:** `client/moty/ModOfTheYear` (dates, order, finalist flags), `ModOfTheYearPopupHandler` (when), `ModOfTheYearPopupScreen` (the card). `/feedback` ratings now also update `lastNpsScore`, which the death-screen donation page reads.

## [Mod recommendations — tell the creator what you play with](Feature-Death-Screen-Buttons#6--the-recommendations)

**Since:** v0.544.0 ([PR #889](https://github.com/bh679/dungeon-train-mc/pull/889))

If you run mods beyond Dungeon Train and its modpack, the [death screen](Feature-Death-Screen-Buttons) gains a page asking which of them you'd recommend **to the creator** — a scrollable grid of exactly those mods, ordered by how many other Dungeon Train players run each (from the relay's `/mods/popular` aggregate; the counts themselves are never shown). Pick a tile, say why in a line, send; the tile sinks to the bottom and you can go again as often as you like. A pinned tile takes the name of a mod you *don't* have but wish the train supported, and each request leaves its own card. A comment is required — a bare tile click isn't a recommendation — and the page never appears at all on a clean modpack install. Comments reach the private Discord survey channel only; the relay stores the modId and nothing you typed.

→ [Read more](Feature-Death-Screen-Buttons#6--the-recommendations)

## [Photo page — the view from the line](Feature-Death-Screen-Buttons)

Since [PR #1787](https://github.com/bh679/dungeon-train-mc/pull/1787) (v0.1123.0) the [death screen](Feature-Death-Screen-Buttons) has a page just before the final one that shows off the life's photos: the player's own [disposable-camera](#disposable-camera-v011060) shots first, then the run's ride photos, in one horizontally scrolling strip (mouse wheel, or the ‹ › end arrows — each click centres the next photo). Clicking a photo opens it fullscreen with a **save** icon top-right that writes a PNG to `screenshots/`; ‹ › or the arrow keys step through, Esc / right-click / clicking off the photo closes. The page is absent when the life has no photos. Camera frames are recorded server-side per life (`PlayerRunState`, cap 24, in memory) and ride to the client in `DeathStatsPacket`; the client pulls each image through Exposure and caches it as its own texture. The top-bar **photos** chip on the final page still opens the older ride-photo grid. Code: `client/deathphotos/`.

Since [PR #2076](https://github.com/bh679/dungeon-train-mc/pull/2076) (v0.1326.0) the page opens with four tiles for the life: **photos taken** (every frame with any camera, Polaroid instant camera or disposable, counted at Exposure's `FrameAddedEvent`), **photos viewed** (other players' found photos, tributed ones included, and found albums), **tributes made** (found photos and own prints, uploaded or not) and **emeralds spent** on those Tributes. The strip sits below them. The page now appears whenever there are photos **or** any of the four is above zero. The counters are per life and in memory (`PlayerRunState`, reset on respawn; a relog mid-life resets them) and ride in `DeathStatsPacket` (protocol 144). They are wider than the leaderboard twins `photosTaken` / `photosTributed`, which count only what the relay is told and stay as they were.

## [World disintegration — repeating Void & End bands](Feature-World-Disintegration)

**Since:** v0.347.0 ([PR #533](https://github.com/bh679/dungeon-train-mc/pull/533))

As the train travels, the world periodically breaks apart into a repeating cycle — **Overworld → Void → End islands → Void → (repeat forever)** — anchored to a fixed block distance from spawn. The void stretches show the floating track suspended in empty space with the sky and fog turned to the End; the island stretches are **real End world-gen** (islands generated from the actual End noise router and trilinearly interpolated like the End's own `NoiseChunk`, with vanilla chorus plants clustered in `end_highlands` patches). Only endermen spawn in the broken bands, and the [train](Feature-Train) rides level through the whole thing on its preserved bed + rails. Phase lengths are config-driven (default 500 blocks each).

→ [Read more](Feature-World-Disintegration)

## [Nether structures — fortresses and bastions in the Nether band](Feature-Nether-Structures)

**Since:** v0.577.0 ([PR #997](https://github.com/bh679/dungeon-train-mc/pull/997))

The Nether crossing has looked like the Nether since v0.354.0, but generated no structures — you rode through empty country. It now grows all four vanilla Nether structures: **fortresses** (with their blaze spawners, wither skeleton halls and loot), **bastion remnants** (piglin brutes, treasure rooms, Pigstep, the netherite upgrade template), **nether fossils** in soul sand valleys, and **ruined portals**. These are the real vanilla structures re-sited in place, not copies, so `/locate structure minecraft:fortress` finds them and their loot and spawns are vanilla's. Fortresses stand on their own bridge supports over the lava; where one lands across the line, the train tunnels straight through it. Deliberately rarer than the real Nether — a straight corridor samples structures far more densely than wandering does. Toggle with `netherStructures`.

→ [Read more](Feature-Nether-Structures)

## Netherrack face on the Nether band's walls

**Since:** v0.951.0 ([PR #1531](https://github.com/bh679/dungeon-train-mc/pull/1531))

The real-Nether core carves its caverns right up against the transition mountain, whose body is overworld stone. From inside the Nether that used to show as grey stone cliffs. Now the **one-block face** of rock next to open core space (air or lava), plus the single block past any open top or bottom row of the core's Y band, is repainted netherrack. The mountain behind the face, and the train tunnel through it, stay stone right up to the edge. Openness is read from the same `NetherCoreGeometry` density the core is stamped with, so the face is exact across chunk borders. Code: [`NetherRockCover`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/NetherRockCover.java), `NetherTransitionFeature.coverCoreFacingFace` / `coverCoreCaps`. Only newly generated chunks are affected.

## Caverns, deepslate and an ancient city in the Nether transition

**Since:** v0.1029.0 ([PR #1665](https://github.com/bh679/dungeon-train-mc/pull/1665))

The transition mountains used to be solid rock under the ridge (the density raise filled every natural cave) and were forced to highland biomes above sea level, so no cave biome could appear there. Now **big open caverns** run through the mountain interior — [`CavernNoise`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/CavernNoise.java), a 3D field carved out of the `finalDensity` wrapper in the window `[seaLevel+4, min(top−24, 250)]`, evaluated at noise-cell corners so the per-block wrapper stays cheap. Where a cavern crosses the corridor the stone-brick tunnel stops and the track runs through on pillars. The caverns keep a jittered ~10-block solid margin before the real-Nether core and pinch shut over the next 8 blocks (`WorldGenCycle.netherCoreGap`). The interior under that window is labelled a cave biome (`BandBiomeDecision.caveWindowTop`, carried on the memoised biome column): **lush caves / dripstone caves** on the way in, and after the core **mostly deep dark** (three quarters of 512-block regions) with lush / dripstone blending in the rest. The aquifer's floodedness noise is forced to −1 in raised columns ([`NetherBandFloodednessDensityFunction`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/NetherBandFloodednessDensityFunction.java)), so caverns and the rails through them never flood.

Over the core-ward half of the approach, stone and stone ores become their deepslate forms behind a wavy ±48-block front ([`DeepslateFront`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/DeepslateFront.java)). The netherrack crossfade skin gets one block of **obsidian** under every netherrack cell that sits on rock, and the core wall now reads stone → exactly one obsidian → netherrack on open and solid faces alike. DT's Nether mob spawner never places a mob in a `deep_dark` quart (wardens still come from shriekers). One **ancient city** per Nether pass — `dungeontrain:ancient_city`, vanilla's `city_center` pool anchored 20 blocks above the track bed — stands in a fall-side deep-dark region chosen by [`AncientCitySite`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/structure/AncientCitySite.java): the first pass has a 50 % chance, every later pass always has one, and the chosen region is forced to deep dark. Gated by `netherStructures`. Always on otherwise; only newly generated chunks are affected. `/dungeontrain debug nether-passes` gives each pass's core X range; the rise-side mountains are the ~1000 blocks before it.

## Clocks and compasses spin in the otherworldly stretches

**Since:** v0.1008.0 ([PR #1636](https://github.com/bh679/dungeon-train-mc/pull/1636))

The bands are overworld, so clocks used to keep showing the time of day and compasses kept pointing to spawn. Now both spin at random, as they do in the real End and Nether:

- inside the **End and Nether bands**, from about where the band's music takes over (intensity ≥ 0.5);
- from the **Far Lands** (halfway into the Beta → Far Lands crossfade) to the **end of that run**. Every run restarts at the overworld, so they work again there.

**Lodestone and recovery compasses** keep their targets. The check reads the holder's position, so a clock in an item frame inside a band spins whoever is looking at it. The change is client-side only and off on non-train worlds. Code: [`OtherworldBand`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/OtherworldBand.java), `ClockBandSpinMixin`, `CompassBandSpinMixin`, `WorldGenCycle#isAtOrPastFarLands`.

## BetterNether in alternating Nether bands

**Since:** v0.936.0 ([PR #1501](https://github.com/bh679/dungeon-train-mc/pull/1501))

Every **second** Nether band (the 2nd, 4th, 6th… crossing, i.e. odd cycle passes) generates its core from **[BetterNether: New Dawn](https://modrinth.com/mod/betternether-neoforge)** biomes; the 1st, 3rd, 5th crossings stay vanilla. The core is cut into 300-block cells along X, each taking the next biome from a world-seeded shuffle of BetterNether's standalone biomes (edge/terrace/cleared sub-biomes excluded), with cell borders waved along Z — a 5000-block core visits every biome, never the same one twice in a row. BetterNether's own placed features (trees, vines, plants, ores) run through the normal core decoration pass; floors get a per-biome skin mirroring BetterNether's WorldWeaver surface rules ([`BetterNetherSurfaceSkins`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/BetterNetherSurfaceSkins.java)); ground mobs come from the biome's own MONSTER spawn list (naga, skulls, jungle skeletons…); fog uses each biome's colour. Vanilla passes sample a **private vanilla-only** Nether source built from `MultiNoiseBiomeSourceParameterList.knownPresets()` — WorldWeaver injects BetterNether into both the live Nether source and the registered Nether preset, so neither can be sampled directly. `/dungeontrain debug nether-passes` prints each band's core X range and biomes. BetterNether (+ BCLib, WorldWeaver, WunderLib) is a **required** dependency — see [Compatibility](Compatibility#betternether-new-dawn--required-worldgen-dependency-v09360).

**BetterNether ores, cincinnasite and the Respawner Statue** — since [PR #3237](https://github.com/bh679/dungeon-train-mc/pull/3237). Most biome-mod ores and gear metals are off in DT ([`DisabledModContent`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/compat/DisabledModContent.java)). BetterNether is the exception (`ORE_KEPT_NAMESPACES`):
- **Ores:** its cincinnasite, nether ruby (all variants), lapis and redstone ores generate in its own biomes. The vanilla-style Nether pass still places only `minecraft:` features (`NetherCoreFeatureFilter`). The real Nether dimension gets them in every biome, as the mod ships it.
- **Cincinnasite:** the ore items and `cincinnasite_ingot` are kept, so every cincinnasite building block crafts, the Cincinnasite Anvil and Forge included. Cincinnasite armour, swords and tools stay disabled by item class. The ingot also unlocks cincinnasite shears and BetterNether's ingot recipes for rails, pistons and shields.
- **Respawner Statue:** the statue in BetterNether cities drops when broken and works as shipped: right-click sets the spawn point. BetterEnd's ores, metals, Respawn Obelisk, pedestal, anvils and smelter stay off.

## BetterEnd in alternating End-islands bands

**Since:** v0.937.0 ([PR #1503](https://github.com/bh679/dungeon-train-mc/pull/1503))

Every **second** End-islands band (the 2nd, 4th, 6th… crossing, i.e. odd cycle passes) is **[BetterEnd: New Dawn](https://modrinth.com/mod/betterend-neoforge)** instead of stamped end stone; the 1st, 3rd, 5th stay vanilla (end stone islands, chorus, End cities). For those passes the band copies **real End chunks**: dedicated sampler threads run the End's own generator (noise → carvers → full biome decoration, so BetterEnd's trees, moss, lakes and crystals all come through) in the outer End at `x + 16000 + pass × 4000`, and the End's island Y band is shifted onto track level (End Y 56 → bed Y). Finished samples are written into the live chunk with raw section writes, only into air, clear of the track lane and train airspace, thinned across the band's fade edges. Band chunks just past each player's view distance are prefetched, so terrain is usually there on arrival. Column biome labels on those passes are the matching BetterEnd biome (fog/particles). Code: [`EndBandStyle`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/EndBandStyle.java), [`EndBandSampler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/EndBandSampler.java), [`WorldEndBandEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldEndBandEvents.java). BetterEnd is a **required** dependency — see [Compatibility](Compatibility#betterend-new-dawn--required-worldgen-dependency-v09370).

## WWOO and Biomes O' Plenty in the second-lap overworld

**Since:** [v0.938.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.938.0) ([PR #1506](https://github.com/bh679/dungeon-train-mc/pull/1506))

On every **odd** lap of the world-gen cycle (cycle index 1, 3, 5… — the same parity as the BetterNether and BetterEnd bands above) the overworld gap **before** the Nether band takes its look from **[William Wythers' Overhauled Overworld](https://modrinth.com/mod/wwoo)** and the gap **after** it from **[Biomes O' Plenty](https://modrinth.com/mod/biomes-o-plenty)**. Lap 0, even laps and every other stretch stay vanilla. At default config, lap 1 is WWOO over X 99,908–109,908 and BoP over X 117,036–127,036 (period 104,908). `/dungeontrain debug overworld-laps` prints each lap's ranges, a biome census sampled from the overworld source, Nether/End-core spot checks and the confinement counters. Rule: [`SecondLapOverworld`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SecondLapOverworld.java) + `WorldGenCycle.overworldGapAt`.

The two mods are confined in different ways because they work differently:

- **BoP adds its own biomes** (through TerraBlender), so it is confined at **biome choice**: DT picks every overworld biome from its own climate tables — vanilla's preset table outside the BoP stretch (identical to a pre-BoP world, so existing saves keep their layout) and per-BoP-region tables inside it, laid out by TerraBlender's own region noise, with BoP's "deferred" points falling through to vanilla. Code: [`OverworldStretchBiomes`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/OverworldStretchBiomes.java). BoP's Nether and End biomes are re-sampled to vanilla inside DT's Nether/End bands (the real Nether and End dimensions do get them). From v0.1642.0 to v0.1780.0 the rare biomes got a "second look" that roughly doubled their share; it was removed in v0.1781.0 ([PR #2617](https://github.com/bh679/dungeon-train-mc/pull/2617)), so every BoP biome generates at its natural rate.
- **WWOO is a pure datapack** that rewrites 53 vanilla biome files in place (features, colours, climate, spawns) and overrides a few vanilla features (lava lakes; its auto-loaded `remove_ores` pack), so choosing biomes can't confine it. Instead, outside its stretch: (1) its placed features are vetoed during decoration and the **vanilla feature lists** — rebuilt from code by [`VanillaWorldgenLookup`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaWorldgenLookup.java), plus whatever NeoForge biome modifiers added — are placed step by step with a `BiomeFilter` override ([`VanillaBiomeFeatures`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaBiomeFeatures.java), [`WwooDecorationPass`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/WwooDecorationPass.java)); (2) each rewritten biome answers as its **vanilla twin** for grass/foliage/water/sky/fog colour, rain/snow/ice climate, ambient sound, music, particles and mob spawns — position-gated where the call has a position, camera-gated otherwise ([`VanillaBiomeTwins`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaBiomeTwins.java), `BiomeMixin`, `ChunkGeneratorSpawnsMixin` for ongoing spawning, `NaturalSpawnerChunkGenSpawnsMixin` for the animals a fresh chunk generates with — which reads the biome's list directly and never asks `getMobsAt` — and the same gate for a dimensional carriage room's natives, v0.955.0). Both layers are scoped to the files WWOO's jar ships ([`WwooDatapack`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/WwooDatapack.java)) so other mods' edits to vanilla biomes (BetterNether, BetterEnd) stay everywhere. Still global: WWOO's five `minecraft:` block-tag edits and its stray `pale_garden` biome entry.

**Transitions wear the neighbouring look** (v0.960.0, [PR #1555](https://github.com/bh679/dungeon-train-mc/pull/1555)). The overworld-looking part of a band transition takes the look of the modded stretch it borders, so the look doesn't stop at a hard line:

| Transition | Carries the look of |
|---|---|
| Upside-down Reassembly + exit gap (the mirror section stays as it is) | the overworld gap after it |
| Nether beach, mountain stages and core crossfade, on each side | the overworld gap on that side |
| End overworld→void erosion fade, on each side | the overworld gap on that side |

In the default order that means WWOO carries through the Reassembly and up the Nether climb, and BoP carries down the Nether descent and into the End erosion. Nether mountain stages that border BoP climb through a BoP highland palette (`NetherBandBiomes.BOP_ZONES`: seasonal/maple/woodland → coniferous/highland/fir clearing → snowy coniferous/fir/maple; the bare peaks stay vanilla). `SecondLapOverworld.lookAt` is the look a column wears and drives decoration, twins and the biome pick. `SecondLapOverworld.at` stays the stretch itself (`/dtp wwoo|bop`, debug, dimensional-carriage sample sites). The rule is `WorldGenCycle.bleedingOverworldStyleAt`, which needs an ordered layout; classic single-period cycles get no bleed. The last line of `/dungeontrain debug overworld-laps` lists the transition ranges that carry a modded look.

Both mods (+ Cristel Lib, TerraBlender, GlitchCore) are **required** dependencies — see [Compatibility](Compatibility#wwoo--biomes-o-plenty--required-worldgen-dependencies-v09380).

## No spawner structures in the upside-down band

The upside-down band (with its entry lead-in and exit fade) generates no **dungeons** (`monster_room`, `monster_room_deep`), **trial chambers** or **mineshafts** (`mineshaft`, `mineshaft_mesa`). Mirrored into the ceiling, their spawners dropped mobs past the train, and `BandMobSpawnEvents` can't cancel them because spawner spawns aren't natural spawns. **Strongholds are kept**, since the End portal and the stronghold rings depend on them. [`UpsideDownSpawnerStructures`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/UpsideDownSpawnerStructures.java) holds the ids and a per-chunk band gate, wired through the same seams as `LegacyUnderground`: `StructureBasementMixin` declines the start and `ChunkGeneratorDecorationMixin` vetoes the features and clips pieces reaching in from outside the band. Only newly generated chunks are affected. *(v0.976.0, [#1590](https://github.com/bh679/dungeon-train-mc/pull/1590))*

- **A margin past the edges.** The veto also covers chunks within 128 blocks of the stretch on either side (`UpsideDownSpawnerStructures.MARGIN_BLOCKS`), so a mineshaft can't start right where the flip stops. Both sides, because the reversed run meets the Reassembly from −X.
- **No containers in the Reassembly.** The exit crossfade used to keep every native block entity except beds in place, whatever the island reveal did around it, so village, shipwreck and ruined-portal chests floated, and stood upright above the plane among model-flipped blocks (block-entity renderers never see the flip). `UpsideDownMirror.keepsNativeBlockEntity` now drops chests, trapped and ender chests, barrels and shulker boxes as well as beds. *([#2138](https://github.com/bh679/dungeon-train-mc/pull/2138))*

## Upside-down gravity

Inside the upside-down band and its entry lead-in (the zone that renders flipped), gravity points **up**. Sand, gravel, concrete powder, anvils and suspicious sand/gravel fall up (+Y) and settle against the ceiling. A falling block's gravity is negated, it lands when it hits something above, and it rests on the cell above. This runs on both sides, so the client animates the rise too. Blocks inside Sable ship plots keep normal gravity. [`UpsideDownGravity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/UpsideDownGravity.java) holds the rules. `FallingBlockUpsideDownMixin`, `BrushableBlockUpsideDownMixin` and `FallingBlockEntityUpsideDownMixin` apply them.

- **Held until the flip.** The mirror is applied on a deferred drain, so a band chunk is live before it flips. While a chunk still carries `NEEDS_UPSIDE_DOWN_MIRROR`, gravity ticks are held and recorded instead of dropping blocks through the un-flipped terrain. When the flip lands, each one is replayed at the block's mirrored position (`UpsideDownMirror.armFallUp`). Only blocks that actually tried to fall are replayed. Gravel blobs in cave ceilings stay put, as they do in vanilla.
- **Real sand in the ceiling.** In band columns the reflected ceiling keeps real sand and gravel. The hanging hills below the train and the lead-in/exit dithers are still anchored to sandstone and stone (`FallingBlockAnchor`), so nothing rises across the track.
- **Suspicious blocks come along.** Suspicious sand and gravel are mirrored into the ceiling with their loot data. Before this they were deleted.
- **Debug.** `[DT-UDGravity]` lines in `debug.log` show how many held ticks each chunk replayed after its flip.

Only chunks mirrored from now on are affected. *(v0.977.0, [#1589](https://github.com/bh679/dungeon-train-mc/pull/1589))*

## Mountains kept off the upside-down track

The band mirrors ordinary overworld terrain about the train plane, so any source terrain that rises above the train turns into a solid hang beneath it, and the train tunnels through it. Near the track, the band now weights the overworld's **erosion** climate input up toward a lowland floor (0.25). In 1.21 terrain height and biome both come from that climate noise, so the ground drops and the biome follows (snowy slopes and grove become snowy plains and taiga). Mountains further out stay as they are.

- **Noisy edge.** Each side of the track has its own seeded edge that wanders along X. At its tightest, the ground is flat within 6 blocks and fully natural by 16, so mountains can stand one chunk from the line. At its widest it is flat to 32 blocks and fades out by 160.
- **Where.** Across the entry lead-in, the band and the exit crossfade, ramping in and out over 160 blocks past each end.
- **How.** [`UpsideDownTrackFlatten`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/UpsideDownTrackFlatten.java) holds the weight maths. [`TrackErosionDensityFunction`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/TrackErosionDensityFunction.java) wraps every copy of the erosion noise node in the overworld router (`RandomStateMixin`), covering the terrain splines as well as the climate field.
- **Side effect.** Flattening uncovers the river valleys the mountains sat on, so there is more water and ice near the track.
- **Config.** `upsideDownTrackFlatten` (common config, default `true`).
- **Unflipped chunks fixed.** NeoForge fires `ChunkEvent.Load` before the chunk is published FULL, so the 3×3 neighbour check behind the deferred mirror never saw the loading chunk. Band chunks beside the track could unload before they flipped. `WorldUpsideDownEvents.promoteNeighbourhood` now counts the loading chunk as loaded.

Only newly generated chunks are affected. *(v0.981.0, [#1596](https://github.com/bh679/dungeon-train-mc/pull/1596))*

## Chuncks — a mostly-void band of scattered floating chunks

**Since:** [v0.485.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.485.0) ([PR #810](https://github.com/bh679/dungeon-train-mc/pull/810))

A late-cycle world-gen band (after the upside-down band, alongside the [void & End bands](Feature-World-Disintegration)) that the train crosses: mostly open void, sprinkled with the occasional real overworld chunk — some full-height islands, others just a floating slab of surface with a flat cut-off bottom. The void thickens gradually on approach (with an overworld buffer before the band) and the train keeps rolling across on its floating track. Fully configurable: band length, void density, slice ratio, entry fade, and lead-in gap.

**Mix zone.** The order's `mix:<core>` slot (default 4000 blocks after the second chuncks stretch) is as sparse as the chuncks core, but every kept chunk generates as one of the bands the run has already passed — an overworld style, Nether, BetterNether, the Deeper Dark (`nether_otherside`, since PR #2389), End, BetterEnd, upside-down, spheres or a legacy era — picked per chunk, seed-stable ([`MixBand`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/MixBand.java)). `mixExclude` drops candidates by token; `/dungeontrain debug mix-pick` shows the picks around you.

Since PR #2599 the pool has 25 candidates, each equally likely. Changes:
- **New candidates:** the Biomes O' Plenty Nether (`nether_bop`, the BoP half of the first Nether slot), the BoP End (`end_bop`) and the Lost City (`lost_city`).
- **Biomes:**
  - Overworld picks wear their own stretch's biomes ([`MixBand#biomeCycleFor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/MixBand.java)), so `ow_bop` chunks carry real BoP biome ids and count toward biome advancements.
  - `ow_wwoo` and `lost_city` chunks wear the WWOO look, which uses vanilla biome ids.
  - Nether, End, spheres, upside-down and legacy picks keep the base biome, so the sky and fog don't change chunk by chunk.
- **Lost City buildings:**
  - Every `lost_city` pick holds a Lost City building ([`LostCityMixStarts`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/LostCityMixStarts.java)), never a street prop.
  - The building is centred on its chunk before Lost City Terrain Fit seats it. The void chunks around it skip structure pieces, so only its middle stands.
  - The zone's rule against structure starts (`StructureBandBiomeFilterMixin`) still applies to every other structure.
- **Nether picks:** these generate their own Nether look. The core stamp and band structures read the column's look on the chunk's pick ([`NetherBandContext#netherLookAt`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/density/NetherBandContext.java)). Before #2599 they generated as the Deeper Dark.

## Spheres — floating spheres of lifted natural terrain over void

**Since:** v0.930.0 ([PR #1484](https://github.com/bh679/dungeon-train-mc/pull/1484))

After [Chuncks](#chuncks--a-mostly-void-band-of-scattered-floating-chunks) behind a plain-overworld lead gap (and before [Stacks](#stacks--a-void-of-towers-each-one-vanilla-structure-piece-repeated-to-the-sky)). On the way in the ground crumbles away from below until only the track is left; then the train rolls out into open sky scattered with **spheres of the natural world** — each one cut from the vanilla terrain at its own X/Z and *lifted* to its own height, so a grassy cap, a beach, a pond or a stretch of ocean floats with the rock beneath it, some far above the track, some passing right under it. The bed cuts a clean slot through any sphere that crosses the line; tunnel shells, pillars and lane terrain dissolve with the ground they belonged to. The band is a 750-block entry fade (`spheresFadeBlocks`) plus 6 550 blocks of core, and runs as a **progression** ([PR #1494](https://github.com/bh679/dungeon-train-mc/pull/1494), building on [PR #1492](https://github.com/bh679/dungeon-train-mc/pull/1492); shortened and re-staged in [PR #1581](https://github.com/bh679/dungeon-train-mc/pull/1581), v0.974.0 — it was 1 500 + 15 000). Offsets count from the end of the entry fade:

| Offset | Sky | Spheres cut from | Structures |
|---|---|---|---|
| 0–1000 | Overworld | Overworld | base (`spheresStructureChance` 0.08) |
| 1000–1750 | End | Overworld | base |
| 1750–2500 | End | Overworld / Nether | base |
| 2500–3250 | End | Overworld / Nether / End | base |
| 3250–6250 | End | Overworld / Nether / End / Otherside | ramps ×5 → ×20 at the midpoint (4750) → ×5 (capped at every sphere) |
| 5900–6450 | End → Overworld | thinning out: rarer and smaller spheres, down to none | the boost still applies until 6250 |
| 6450–6550 | Overworld | none — a closing stretch of empty void | — |

The **End sky** (End dome, dark fog, flat End lighting, no clouds, End music) fades in over `spheresEndSkyFadeBlocks` (150) at `spheresEndSkyStartBlocks` (1000) and fades back to the overworld sky over `spheresEndSkyExitFadeBlocks` (550), finishing where the spheres run out, so the closing void is under an overworld sky. (The band used to end under a Nether sky; that stretch was removed in PR #1581.) Client-side only, through `ClientVoidBand.endSkyIntensityAt`; toggle `spheresEndSky`.

**Thinning out.** Over `spheresExitTaperBlocks` (550) before the closing `spheresExitVoidBlocks` (100), each placement cell's chance of holding a sphere and the sphere's radius both scale down linearly with `SpheresSegments.exitTaper` (radius floor 3), so the field thins and shrinks to nothing rather than ending at a wall. Spheres before the taper are byte-identical to an untapered band. **The client reads its own COMMON config** for these offsets.

**Other-dimension spheres.** Past `spheresNetherMixStartBlocks` (1750) a sphere may be cut from the Nether, past `spheresEndMixStartBlocks` (2500) from the End, and past `spheresOthersideMixStartBlocks` (3250) from Deeper Darker's **Otherside** (PR #2389), weighted by `spheresMix{Overworld,Nether,End,Otherside}Weight` (1:1:1:1). A Nether sphere is cut around a hashed height in Y 40–100 (cavern floors, walls, sometimes the lava sea); an Otherside sphere the same way in Y 24–100 of its 0–127 slab (sculk stone, gloomslate, echo trees, its ores) from the live `deeperdarker:otherside` level; an End sphere is anchored to the End generator's island surface, and falls back to Nether over the End void. Spheres of any dimension may also be **built around a structure** (fortress, bastion, End city, stronghold, outpost, trail ruins…); `spheresStructureBoost{Start,End}Blocks` bound the ramp and `spheresStructureBoost{,Peak}Multiplier` set its ends and peak.

Those spheres are generated **off the server thread** ([`ForeignSphereSampler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/ForeignSphereSampler.java), `spheresSamplerThreads` 2) with the source dimension's real generator into a throwaway chunk — noise, surface rules, carvers, the structure, then full biome decoration — via [`OfflineChunkSampler`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/OfflineChunkSampler.java) (shared with the chunk-dimension portal rooms). The carve leaves their cells empty; [`WorldSpheresForeignEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldSpheresForeignEvents.java) writes each finished sample into its chunk (`spheresForeignApplyPerTick` 4 per tick), only into cells still air, with block-entity NBT (structure chests keep their loot tables). A chunk attachment `dungeontrain:sphere_pending` records what a chunk is still owed, so a chunk that unloads before its fill is filled on its next load; entries clear once written. Expect a few seconds of pop-in after a teleport; decoration is per chunk, so trees and glowstone can be cut at chunk borders. `[gen.timing]` reports `sphSample` / `sphApply`. Every carved chunk is lit as open sky (the raw section writes the carve uses never reach the light engine, so the sky light is stamped to full daylight instead of recomputed). Ambient mobs don't spawn in the band — there is nothing for them to stay on. Water and lava inside a sphere stay put; nothing pours off its underside into the void. Fully configurable under `[worldgen]` `spheres*`: band length, entry fade, lead-in gap, placement cell size, density, radius range, how high the spheres float, and how much of each sphere sits below its natural surface (`spheresSurfaceBias`, default 0.65 — a surface cap with rock beneath). Disabling the band restores the previous cycle exactly.

Under the hood: a pure, seed-stable 3-D cell field ([`SphereField`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SphereField.java)) that any chunk can rebuild from its own coordinates, with the natural surface sampled from the chunk generator's noise (`getBaseHeight`) rather than from neighbour chunks; a carve-and-lift pass on new-chunk load ([`WorldSpheresEvents`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/event/WorldSpheresEvents.java)) that gather-writes each column from a snapshot the way the upside-down mirror does; chunks no sphere touches skip terrain fill, surface rules and decoration entirely. Cost is about half a millisecond per carved chunk (`[gen.timing] spheres=`).

### Sphere gravity — every sphere pulls you in

Every sphere in the band has gravity of its own ([PR #2193](https://github.com/bh679/dungeon-train-mc/pull/2193), v0.1414.0): players, mobs, dropped items, XP and projectiles are pulled toward its centre, on top of normal gravity, like a small planet. Step off the train near a big one and you drift onto it; jump and the pull takes hold again; arrows and thrown items curve in. Riders out on a roof, flatbed or coupling pad feel a fraction of it (`spheresGravityRiderFactor`, 0.3); anyone inside a carriage, under its roof or between its walls, feels nothing. The train wind is off over the band's void: it fades out as the ground dissolves across the entry fade and fades back in over the closing empty void, so it is fully back where the world returns.

The pull ([`SphereGravity`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SphereGravity.java), pure and unit-tested) at a sphere's surface is `spheresGravityStrength` (0.6) times normal gravity for the largest radius (40), scaling down with radius so a small sphere only nudges. Inside the sphere it holds at the surface value, never stronger. Outside, with `t` running from 0 at the surface to 1 at the reach (`spheresGravityReachRadii`, 4 radii from the centre), the pull is `surface × (1 − t^hold)` with `spheresGravityHold` (3): slow to drop off at first, then fast at the end, and 0 at the reach. At most three spheres (the strongest at that spot) act on one entity. Each pull eases to nothing as the entity closes on the centre faster than 0.6 blocks a tick, so nothing builds runaway speed; standing or swimming on a sphere (within 3 blocks of its surface) releases that sphere, and projectiles take half. The server pulls everything but players ([`SphereGravityServer`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/SphereGravityServer.java), only near the band, only in entity-ticking chunks); each client pulls its own player ([`SphereGravityClient`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/SphereGravityClient.java)) from its own seed-stable copy of the sphere field, so no per-tick packet is needed (`VoidBandSyncPacket` carries the generation seed at login). A player held hovering over the void is not kicked for flying. Projectiles share the wind's handling ([`ProjectilePush`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/util/ProjectilePush.java)): one stuck in a block is left alone, and a pulled one has its velocity sent to clients the same tick so its curve reads smoothly. `/dungeontrain debug sphere-gravity [on|off]` reports the spheres in range, the pull on you and your exposure (free / rider / sheltered). All keys are COMMON config and hot-reload: `spheresGravityEnabled`, `spheresGravityStrength`, `spheresGravityHold`, `spheresGravityReachRadii`, `spheresGravityRiderFactor`.

**Gravity Well effect** (v0.2614.0, [PR #3539](https://github.com/bh679/dungeon-train-mc/pull/3539)). While a sphere is pulling you, a **Gravity Well** effect shows, with the Heart of the Sea as its icon. It goes 2 seconds after the pull stops: standing on that sphere, swimming, flying, or inside a carriage. A second sphere in reach keeps it on. It works the same way as [Windswept](#windswept-effect), on the player's own client only.

## Stacks — a void of towers, each one vanilla structure piece repeated to the sky

**Added:** v0.931.0 — [PR #1487](https://github.com/bh679/dungeon-train-mc/pull/1487)

The last band of the world-gen cycle, after [Spheres](#spheres--floating-spheres-of-lifted-natural-terrain-over-void) behind a long (10 000-block) stretch of plain overworld. The ground dissolves into void on the way in; then the train rolls out among **towers** — in scattered chunks, one vanilla structure piece (a village house, a bastion stair, an ancient-city wall, a trail-ruins hall, a mansion room, a fossil, a shipwreck, an End-city purpur tower…) is stamped straight up from the world floor to just under the build height, the same piece and rotation on every layer. Every tower is a different piece; ~8 % of chunks carry one; the two rows of chunks around the track corridor never do, so the floating track bed always passes between them. No bedrock plane under the void, and water or lava inside a tower stays put. The **Stack Overflow** advancement is granted 500 blocks into the band; *Re-Over-World* now waits until the towers are behind you (the true end of the cycle), and the second Nether band is the one after them. Fully configurable under `[worldgen]` `stacks*`: band length (`stacksHoldBlocks`, 5000), entry fade (`stacksFadeBlocks`, 1500), lead-in gap (`stacksLeadGapBlocks`, 10000) and tower density (`stacksDensity`, 0.08). Disabling the band restores the previous cycle exactly.

Under the hood: a chuncks-style seed-stable per-chunk classifier ([`StacksBand`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/StacksBand.java) — `TERRAIN / VOID / STACK`, corridor rows excluded, memoised per chunk); a catalogue of every `minecraft:` and `deeperdarker:` structure NBT the server can load ([`VanillaTemplateCatalogue`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/VanillaTemplateCatalogue.java) — `StructureTemplateManager#listTemplates()`, ~1080 pieces, trial chambers excluded, sorted for determinism; Deeper Darker's ancient-temple rooms and gloomaze cells joined in PR #2389); and a `top_layer_modification` feature on the worldgen worker ([`StacksFeature`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/feature/StacksFeature.java)) that picks a piece per chunk (rerolling deterministically when it does not fit a one-chunk footprint) and stamps it layer after layer with jigsaw/structure-block processors and the position-pure `StampRandom` for loot. Void and tower chunks take the all-air fast path and skip vanilla decoration; the bedrock floor is skipped in-band; a `FlowingFluid` veto keeps liquid from pouring into empty chunks. Cost is about 27 ms per tower on the worker thread (`[gen.timing] stacks=`).

## Legacy eras — the third leg's run through old Minecraft generators

**Added:** v0.949.0 — [PR #1524](https://github.com/bh679/dungeon-train-mc/pull/1524) · **Reordered, Superflat added:** v0.951.0 — [PR #1533](https://github.com/bh679/dungeon-train-mc/pull/1533)

One slot of the cycle (after Spheres) in which ports of old world generators crossfade straight into one another. Each crossfade is the incoming era's own `legacy<Era>FadeBlocks` (480 for every era except Lost City's 750-block run-in, since v0.981.0). The default run, as core lengths in blocks:

| Era | Core | Notes |
|---|---|---|
| Amplified | 5000 | vanilla preset, **sunk 80 blocks** (see below); since v0.998.0 crossfades straight into Beta — Lost City moved to its own run on Lap 2 (see below) |
| Beta 1.7.3 | 3500 | |
| Far Lands | 4320 | Beta read ~12.55M blocks out |
| Caves of Chaos | 4000 | void below |
| Skylands | 5000 | void below |
| Indev floating | 2000 | void below |
| Alpha 1.1.2 | 2000 | back half is winter |
| Infdev | 2000 | plays newest first: 20100611 20% → 0420 20% → 0415 20% → 0227 40% |
| Classic 0.30 | 2000 | 256 × 256 levels tiled |
| Superflat | 1000 | grass, dirt, dirt, bedrock just under the track, void below, plains; **one chunk (16 blocks) lower on each later loop**, clamped at the world floor |
| Void | 200 | nothing at all |

### The sunk zone — Amplified rides high (v0.974.0, [PR #1584](https://github.com/bh679/dungeon-train-mc/pull/1584))

The train used to spend most of Amplified inside its mountains. Amplified's terrain, and a short **500-block overworld approach** right after Spheres (`ow:sunk:500` in `worldgenCycleOrder`), are generated **80 blocks lower**. That depth is the whole stock basement, so the train rides high over the valleys. Every ordinary chunk in Amplified's fades is sunk too, so the entry has no 80-block steps and no ocean pouring off chunk edges.

- **How:** `PresetTerrain` builds the Amplified preset and a *sunk overworld* preset with the depth gradient, noise window and sea level shifted by `AmplifiedDrop` (sea 63 → −17). The window is capped under the lid, so there's no extra noise work. `SunkZone` says which columns are sunk. Surface, carvers and structure `getBaseHeight` run on the sunk preset, so bedrock, lava pools and villages sit at the sunk height.
- **Twins move up:** the sunk terrain fills the basement, so dimensional-carriage twins in the zone go to an **attic** above an invisible **barrier lid** (`AmplifiedDrop.lidY`, y224 at stock height). The lid is stamped in air only. From train height the rooms sit above the clouds.
- **Floor-aware systems:** `WorldFloor.terrainFloorY` / `seaLevelAt` feed the bedrock stamp, the worldgen write clip, structure starts, and the track's pillar and stairs probes, so pillars and stairs reach the valley floor.
- **No deep underground set in legacy:** ancient cities, trial chambers, mineshafts, amethyst geodes, monster rooms and fossils are skipped in every legacy band and the sunk zone (`LegacyUnderground`). They sit at vanilla's absolute depths and would surface in the open. Strongholds stay.

Existing worlds keep chunks already generated, so there's a seam where new ones begin. Config v7 moves an unedited shipped order to the new default.

### Lost City — ruined cities between Amplified and Beta (v0.981.0, [PR #1599](https://github.com/bh679/dungeon-train-mc/pull/1599))

An era of ordinary modern overworld terrain, crowded with the ruins of the [Big Lost City](https://modrinth.com/mod/big-lost-city) mod (a required dependency, see [Compatibility](Compatibility#big-lost-city--required-worldgen-dependency-v09810)).

- **Terrain is vanilla.** `LegacyBandKind.LOST_CITY` answers `usesVanillaTerrain()`, so every terrain hook (`NoiseBasedChunkGeneratorMixin`, `LegacyBiomes`, `LegacyDecorateFeature`, `ChunkGeneratorDecorationMixin`) treats its chunks as plain overworld: no port, no preset generator, vanilla multinoise biomes. It stands at stock height, so there's a step against the sunk Amplified chunks in the run-in.
- **Cities only here.** DT's `dungeontrain:lost_city` structure set (spacing 8, separation 4) places the mod's 42 structures densely. `StructureBasementMixin` drops every `big_lost_city` start that isn't on a chunk the era owns ([`LostCityStructures`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/LostCityStructures.java)), which also silences the mod's own 42 sets everywhere else: other bands, other dimensions, worlds without a train.
- **Run-in and exit.** Amplified → Lost City crossfades over 750 blocks (`legacyLostCityFadeBlocks`). A city may start on any crossfade chunk already rolled to Lost City, so cities thicken in across the run-in. On the way out a start must keep 128 blocks short of the core's end, because Beta's old generator drops structure pieces in its chunks and would cut a city in half.
- **Big buildings beside the track.** The mod lets its skyscrapers, power plant, houses, store, warehouse and ferris wheel start almost only in plains. DT ships copies of those 13 (`dungeontrain:lost_city/<name>`, identical but for `biomes: #dungeontrain:lost_city_trackside`, i.e. vanilla land biomes) in the same set at the same weights, allowed only within 160 blocks of the track centre. Away from the track the mod's own biome rules stand.
- **Flat along the line.** The upside-down band's erosion weighting (`UpsideDownTrackFlatten`) also covers the whole Lost City slot, so the ground settles low beside the track.
- **Not a mix-zone pick** (plain terrain; its cities can't live in a lone mix chunk).
- `TrainPhase.LOST_CITY` (protocol 96), `/dtp lost_city`, and a band advancement. Config v11 moves an unedited shipped order to the new default.

### The journey's new route — Lost City on Lap 2, seated into WWOO (v0.998.0, [PR #1613](https://github.com/bh679/dungeon-train-mc/pull/1613))

The default `worldgenCycleOrder` was reordered. **Lap 1:** overworld → Nether (`vanilla>bop`) → WWOO (4500) → one End band made of two joined pieces (vanilla 1200, then BoP 2000, one void fade, a ±200-block seed-stable crossfade at the seam — `WorldGenCycle#endSourcePassAt`) → upside-down. **Lap 2:** BoP overworld → BetterNether → **Lost City as its own legacy run** (`legacy:wwoo:lost_city=4000`) → BetterEnd. Then spheres → sunk → the legacy run (Amplified now crossfades straight into Beta) → chuncks → mix → stacks. The hidden "Plenty at the End" advancement is gone. Config v12 and v13 move an unedited order to the new default (v13 also catches an interim dev order without the WWOO style).

An order may hold several `legacy:` runs; eras live per run and each era belongs to exactly one. A legacy run can carry a style (`legacy:wwoo:`), and a run opening with a vanilla-terrain era gets a **lead-in** on the preceding Nether's exit mountains (`CycleLayout#legacyLeadIn` = mega-hold + rise).

The Lost City itself changed:

- **WWOO look** over its whole run, lead-in included (`WorldGenCycle#stretchStyleAt` → `SecondLapOverworld`).
- **Flat only through mountains.** The track's erosion flattening (`UpsideDownTrackFlatten#mountainGate`, also in the upside-down band) samples the untouched erosion on the track line and opens a valley only where the line would cut a mountain; the Lost City zone ramps in inside its slot and never reaches the Nether's mountains.
- **Buildings sit in the ground** ([`LostCityGroundProcessor`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/LostCityGroundProcessor.java), attached to every `big_lost_city` template by `SinglePoolElementMixin`). Every template has a one-block pad: its natural ground (grass, dirt, moss, stone, sand, water…) and plant cover yield to the world wherever the world has ground or water there; roads, pavements, walls and props are placed as authored. Template air yields to the world's water at any height and to a contiguous column of natural ground (a shape test: dry solid full cube, not foliage, no block entity), so hills climb over the lower floors and rooms below the water line flood. Vanilla adaptation is off for these structures (`StructureTerrainAdaptationMixin`); `BeardifierMixin` adds the beard's **fill** without its carve ([`LostCitySeating#fillContribution`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/LostCitySeating.java)), so ground slopes up to the pad within 12 blocks and fills under it; a footing column (dirt under ground pads, stone under paving, up to 24 deep) covers deeper drops.
- **Seated on the footprint.** `LostCitySeating#seat` (from `StructureBasementMixin`) samples `OCEAN_FLOOR_WG` on an 8-block grid across the start's footprint and drops the pad to the 30th percentile, so ~70% of the footprint is at or under the natural ground; in water the pad sits on the seabed.
- **Every biome, everywhere in the era.** DT's copies of the big buildings use `#minecraft:is_overworld` and start in any chunk the era owns (the trackside strip is gone); set spacing is 6.
- **Fades in** (`LostCityStructures#density`): a deterministic per-chunk roll. Nothing on the Nether's exit range; from the foot of its fall (`#fallFoot` = mega-hold + the two tallest stages) half the placement grid, rising to full 2900 blocks on. Lap 1's WWOO stretch keeps 4% of its starts — a few ruins as a foretaste. The exit margin before BetterEnd stays 128 blocks.

### Dungeon Train's own Lost City buildings (v0.1032.0, [PR #1669](https://github.com/bh679/dungeon-train-mc/pull/1669))

Big Lost City is All Rights Reserved, so DT never modifies one of its templates (`LostCityStructuresTest#noDtPoolNamesBigLostCity` pins it). The Lost City's variety now comes from **sixteen original buildings of DT's own**, generated and shipped as `data/dungeontrain/structure/lost_city/<name>.nbt`: office tower, apartment block, hotel, hospital, civic hall (stage with a lectern, side offices), shopping strip, railway station (ticket office, seating), petrol station (shelving), radio mast, water tower, fallen overpass, cooling tower, silos, a leaning tower (sheared one block per four layers, crushed east foot, lifted west foot), a fallen block (an apartment slab toppled beyond a ragged stub, pancaked in places) and a snapped tower (top half hanging over the stub's lip on a slope of rubble, rebar at the break, chunks dangling on bars, facade pieces dug into the mound).

- **Generated, not hand-built.** `scripts/lost-city/build-templates.py` renders each recipe in `scripts/lost-city/lostcity/archetypes/` to NBT; the finish pass resolves every canonical block through a noise-patched stone mix (`materials.py`), punches holes, shears a corner, heaps rubble skirts and smooth mounds (`damage.py`), grows moss, vines, roof gardens, roots and weeds (`weather.py`), then drops loose rubble and grounds carpets, pots and torches (`gravity.py`) so nothing floats or falls on placement. Vanilla blocks and vanilla loot tables only; the datagen refuses to write any DT file that names a Big Lost City resource.
- **Ruined interiors.** Furnishing kits per building type (`furnish.py`), then every room broken in with cobwebs, moss, rubble, vines and roots; mob spawners and tiered loot chests (mineshaft → dungeon → stronghold → outpost) are the only block entities. `StructureTemplateClearMixin` fixes the unattached-block-entity crash those re-open.
- **A different look each placement.** `scripts/lost-city/generate-variants.py` emits a template pool and ~105 processor lists (weighted designs) per building: `lost_city_stretch` (taller/shorter/wider/podium/setback — the manifest declares exact floor and bay periods and the stretch finds them), `lost_city_swap` (recolour/decay), `lost_city_bite`, `lost_city_facade`, `lost_city_truncate`. `LostCityFootprint` resizes a stretched start's box from `StructureBasementMixin`.
- **Placement.** All sixteen join `structure_set/lost_city.json` (weights 3–6) on the same random-spread grid and era rule as Big Lost City's buildings and DT's copies of them, so they roll in the Lost City run and the WWOO foretaste; the three wrecks weigh 4 each.
- **Tests.** `LostCityTemplatesTest` (headers, pad, margin, the declared periods really stretch, nothing falls, no valuables, block entities only for spawners/loot), one JUnit class per processor, `test_lostcity.py`; CI runs the generator tests and both `--check` modes.
- **Known gap.** Lost City Terrain Fit (v0.1031.0) seats and ground-processes only `big_lost_city` templates, so DT's own currently take vanilla heightmap placement until the sibling is widened to `dungeontrain:lost_city/`.

### Shorter bands, a blended first Nether, no dead upside-down tail (v0.1030.0, [PR #1668](https://github.com/bh679/dungeon-train-mc/pull/1668))

The default `worldgenCycleOrder` is shorter. The run-1 cycle drops from 116,028 to 97,428 blocks. Core lengths:

| Band | Before | After |
|---|---|---|
| Lap 1 Nether | 3000 | 2750 |
| WWOO overworld | 4500 | 3250 |
| Upside-down Reassembly | 5000 | 3000 |
| BoP overworld | 8000 | 4500 |
| BetterNether | 8000 | 4500 |
| Lost City run | 4000 | 3000 |
| BetterEnd | 8000 | 5000 |
| Legacy: amplified / beta / caves_of_chaos / skylands | 5000 / 3500 / 4000 / 5000 | 4000 / 2500 / 3500 / 4000 |

- **Lap 1 Nether split** (`nether:vanilla=1000~400+bop>bop:2750`).
  - **Syntax:** `a=N~M+b` means look `a` for the first `N` core blocks, a mix over the next `M`, then look `b`. It applies on the first cycle only and is Nether slots only. `~M` is optional; without it the switch is hard.
  - **Cycle 1:** 1000 vanilla, 400 mixed, 1350 BoP. **Cycle 2 onward:** all BoP.
  - **How the mix works:** in the mix, BoP's share rises 0 → 1, and a seed-stable coherent noise picks each column's look, so the two interleave in clumps roughly 9–24 blocks across. The core's terrain comes from the Nether density router whatever the look, so the ground stays continuous.
  - **Code:** the column-aware look is `WorldGenCycle#netherLookAt(x, z, seed)`, and every Nether biome consumer calls it. `/dungeontrain debug nether-passes` labels the pass `vanilla→BoP`.
- **BoP Nether is all BoP.** `NetherCoreBiomes#resolveBopRegions` now picks only BoP's TerraBlender Nether regions, not vanilla's own region. BoP's regions still hold some vanilla biomes.
  - **Superseded in v0.1564.0 ([PR #2372](https://github.com/bh679/dungeon-train-mc/pull/2372)):** vanilla's own region joins BoP's two as one 300-block cell in three. Without it, warped forest, soul sand valley and basalt deltas only ever appeared in a world's first, vanilla-look Nether pass.
- **No trailing fade before a Reassembly.**
  - **Before:** the 600-block trailing fade after the upside-down core was held at full strength whenever a Reassembly followed, so it was just more upside-down.
  - **Now:** `CycleLayout#udTrailingFade` drops it in that case, and the band is entry fade → core → Reassembly → exit gap. A band with no Reassembly keeps it.
  - **Still to know:** the Reassembly's first ~20% still reads as mostly mirrored. The mirror-disperse gate compares a centre-heavy noise against a linear ramp, so mirror loss is S-shaped: about 2% gone at 20%, 50% at 50%, 98% at 80%.
- **Config v15** moves an unedited v14 order to the new default.

From Alpha on, the run goes back in time. The order comes from the `legacy:` token of `worldgenCycleOrder`, e.g. `legacy:amplified=5000:beta=5000:…:superflat=1000:void=200`. Named eras run **in the order written** (an era named twice keeps its first place); a bare `legacy` takes every enabled era in declaration order. Each era also has `legacy<Era>{Enabled,HoldBlocks,FadeBlocks,LeadGapBlocks}` keys. Superflat has no `TrainPhase` of its own, so its carriages use overworld styling and it has no `/dtp` target. Find its X with `/dungeontrain debug cycle-layout`.

Under the hood: [`CycleLayout.parseEras`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/CycleLayout.java), [`LegacyChunkWriter`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/legacy/LegacyChunkWriter.java) (per-era fill; Superflat's sheet in `writeSuperflat`), [`LegacyBands`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/legacy/LegacyBands.java) (Y offsets, `superflatGrassY`), [`InfdevVersion`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/worldgen/legacy/infdev/InfdevVersion.java).

## [Chunk dimensions — a portal room made of real world generation](Feature-Chunk-Dimensions)

**Since:** [v0.797.0](https://github.com/bh679/dungeon-train-mc/releases/tag/v0.797.0) ([PR #1301](https://github.com/bh679/dungeon-train-mc/pull/1301))

A dimensional carriage whose pocket room is one chunk of genuine world generation — 16 × 16 across and two chunk sections tall — with real terrain, caves, decoration, a guaranteed structure and the mobs that live there, sealed in a box of sky-rendering skybox blocks and entered through doorways that stand on its ground. Seven variants, each pinned to one look: plain vanilla Overworld, the WWOO and Biomes O' Plenty overworld stretches, vanilla and BetterNether Nether, and vanilla and BetterEnd End (since v0.958.0, [PR #1547](https://github.com/bh679/dungeon-train-mc/pull/1547)). One room in ten borrows another dimension's structure — an End city in a meadow, a bastion in a birch forest. The vanilla Nether and End rooms show only vanilla content, and the vanilla End room has an End city six times in ten (since v0.964.0, [PR #1559](https://github.com/bh679/dungeon-train-mc/pull/1559)). Nothing is ever loaded or generated in the live world to build one: the chunk is sampled into a throwaway `ProtoChunk` and decorated in a `WorldGenRegion` built over it, which is what keeps heightmap-relative features landing in the room instead of on the train's surface, and what stops a tree at the sample's edge spilling into the sealed basement.

→ [Read more](Feature-Chunk-Dimensions)

## Dimensional carriage chests roll their own loot

**Since:** v0.1311.0 ([PR #2050](https://github.com/bh679/dungeon-train-mc/pull/2050))

A container built into a dimensional carriage's own room template, rather than placed as a block-variant cell, now fills from the loot pool its author set up in the editor's C menu. Before, nothing rolled those cells, so they kept the items saved into the room's `.nbt`: the same chest in every copy of the room and every pair on the train, and the same loot on every **Test the Carriage → Reseed** (Cmd/Ctrl+R). [`PortalRoomPools`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/portal/PortalRoomPools.java) rolls them on the same frames as the room's variant cells: seeded by the copy's identity (salted by a test's reseed, so Reseed shows a fresh roll), with the difficulty taken from the entry corridor's carriage index. A live copy re-stamped by the tiling window still shows the chest the player left. A variant cell still has the last word over its own chest. Containers an author filled by hand with **no** loot pool are unchanged, because there is nothing to roll them from.

## Dimensional carriages match their stage, and doors come whole

**Since:** v0.954.0 ([PR #1537](https://github.com/bh679/dungeon-train-mc/pull/1537))

The cart between a dimensional carriage's two corridors is built from the `stage_stone_bricks` placeholder, so it takes the current stage's bricks (cut sandstone in the desert, deepslate bricks in the deep dark, …) instead of plain stone bricks everywhere; the editor's `portal_middle` plot keeps the placeholder itself. The two cells behind each dummy door are always black concrete — now on short corridors too, not only long ones. The short corridor (`portal_short`) and the `woodwooddoor` door part also use stage blocks.

Stored templates now always stamp doors, beds and tall plants whole: [`DoubleBlockTemplateRepair`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/DoubleBlockTemplateRepair.java) completes a missing partner half (or makes a mismatched one match its lower half / bed foot) when any carriage, part, contents, group, whole-carriage or track/room template is loaded, and again before an editor save. A half door — lower with nothing above — had shipped in `portal_short` and `fire`, mismatched halves in the copper door part and `twoway`, and lone tall-grass lowers in several contents templates. Variant-rolled doors were already completed at placement by [block variants' multi-space span](Editor-Block-Variants).

## Dimensional carriages tile exactly as their author built them

**Since:** v0.799.0 ([PR #1305](https://github.com/bh679/dungeon-train-mc/pull/1305))

An Endless Repetition room's **Room Walls** setting now defaults to **Kept**: every copy is the room as drawn — no seam carved between neighbours, no outer face bricked up with mirrored blocks, and the corridor mouth's plane is the copy's own end wall rather than a plane of the room's floor block the game invented for open-sided rooms. **Merged** (the previous behaviour) is still available per room in the editor and is stored as an explicit `sealed` segment; rooms already standing in a world take the new look on their next re-stamp. The same PR makes the editor's *Test the Carriage* stamp a room at its template's true size (it read a plot-layout cache and could clip an edge off a freshly resized room), restores the Book room's floor and walls, and adds player-built rooms — Outside the Box, Foundation and Chess by Firefly_on_ytb, Suspicious Furniture Store and Nostalgia by Lil Detective Crunch, Peatear Griffin by Dot — plus Bigger, Smallpat, a second Single Pillar and an Ender room. See [Editor → Portal rooms → Room Walls](Editor-Templates#room-walls-kept--merged).

## Dimensional carriages draw the whole room, and nothing vanishes while you're through the door

**Since:** v0.875.0 ([PR #1402](https://github.com/bh679/dungeon-train-mc/pull/1402))

A dimensional carriage is two copies of one corridor — the carriage on the train and a twin at the world floor — and what you see of the *other* copy's occupants are **puppets**: per-tick stand-ins drawn on the client, not entities. A player clearing a horde reported the zombies going invisible while still hitting them and the frame rate collapsing over a few minutes; the room held 64 mobs but only 16 puppets could be drawn, the 16 were open to loot and XP orbs, and which 16 won was re-rolled by the level's scan order every tick. Now the budget is spent by tier (players, then living things, then scenery) and nearest-first with a stable tiebreak, and the snapshot is **delta-encoded** — a puppet is described once and thereafter costs a pose or a single key — so the cap is **96**, enough for an authored room. Puppets move in the client tick at vanilla's own `lerpTo(…, 3)` pacing (no stutter), sit on the carriage's pose rather than its lagging bounding box (no shimmer on a moving train), stand at their own height on stairs and trapdoors, and flinch and fall over in step with the mob they stand for. Two behaviours came with it: **XP orbs** dropped in the other copy drift toward your mirrored position, cross the midpoint and are collected as normal; and **mobs on the carriage side no longer despawn** the moment you step into the twin — vanilla's 128-block rule saw you 140 blocks below them. Log floods fixed on the way: the "puppets capped" line fires only when the count changes, and the whole-train roster (`[trains]`) is behind `/dungeontrain debug trains-trace`. `/dungeontrain debug puppet-trace` logs per-tick puppet coordinates for chasing shimmer.

## Dimensional carriages take you in only from inside, and a broken shell disconnects them

**Since:** [PR #2323](https://github.com/bh679/dungeon-train-mc/pull/2323)

- **Only from inside.** The swap zone stops 0.25 blocks inside each side wall (`PortalCarriageLayout.insideSwapZone`). A player hugging the inside of a wall still crosses; one standing against the outside, or bridging along it, never does. Corridor frames anchor on the carriage shell (`PortalGroupOrigin`) rather than the Sable bounding box, which a block placed against the train used to grow by a block, sliding the whole frame outward.
- **Breaking the shell disconnects the pair.** Any side-wall, roof or floor block of either corridor (the crossing-lantern floor included), in either half, broken from the train or from the room, severs the pair and plays the break effect (`PortalSever.isSeveringBreak`, twin side via `PortalEditMirror.onTwinBlockChanged`). End planes, baffles and doorways don't. The sever is one way: nobody is moved, the way out to the train stays open, and the way in is closed until the group is re-stamped.
- **Swaps keep your height.** A swap lands you at your carried-across height, lifted to the floor surface only if that would put you under it (it used to snap anyone the server thought was on the ground, which is unreliable for a Sable rider). Swapping into the room cancels the client deck hold left from the last swap onto the train, and the hold never lifts a player from more than 8 blocks below the deck; spinning in place used to re-enter within the hold and get lifted 140 blocks onto the train behind the corridor.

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

## Human translations only

**Since:** v0.1161.0 ([PR #1837](https://github.com/bh679/dungeon-train-mc/pull/1837))

A person icon at the right end of the Language screen's header row (next to the search box) switches **Human translations only** on or off. It's off by default. When it's on, every Dungeon Train line that is still machine-translated and not reviewed by a person shows in **English**. Lines a person wrote or reviewed stay in your language, and so do relay-approved translations and your own translation-editor edits. It applies straight away with no restart, and is saved as `translations.humanOnly` in `dungeontrain-client.toml`. What counts as unreviewed comes from the shipped `localization_provenance/<locale>.json` manifests (`HumanOnlyTranslations` builds the English layer under `TranslationOverrides`). In single-player and as LAN host, unreviewed books, stories and death lore fall back to English too (`narrative/HumanOnlyProse`), as do AIN item names when that language's item names are entirely AI. On a dedicated server only the UI text follows the switch, because prose belongs to the server.

## Translation editor — character cards and the Characters filter

**Since:** v0.1082.0 ([PR #1734](https://github.com/bh679/dungeon-train-mc/pull/1734))

Many languages cannot write a sentence about a character without knowing their gender or age, and most stories are first person, so the English never says. `assets/dungeontrain/translation_characters.json` is a hand-written card per character (pronouns, gender, rough age, about, translator notes) for the 15 story narrators, Faulthurst, the Librarian, Nell Ardwick, the Conductor and Brennan/the Creator. In the in-game translation editor, a line tied to a character shows an **About <name>** link beside *View source*, which opens the card. The card's **Show their lines** button jumps to the list filtered to that character.

In the list, **From** has a **Characters** option. Under it, a third cycle picks one character ("All" = every character's lines). A character's lines are their own book, every book whose English names them, and their mapped lang keys (e.g. the Conductor's chat lines, Brennan's death-screen text). Book ownership comes from `books`, lang lines from `keys` / `key_prefixes`, and mentions from a per-character `mentions` list matched as whole, case-sensitive words, so Della's letters show under Pip. State **All** is offered under Characters even before a first approved translation, because in an already-reviewed language every other State would hide a character's lines. Search also matches character names. `TranslationCharactersTest` checks that every referenced book and key still exists, every story narrator has a card, and every character has lines.

## Translation editor — previews (v0.1084.0)

*[PR #1736](https://github.com/bh679/dungeon-train-mc/pull/1736)*

The edit screen's **Preview** button (a square item icon) shows the text in the box — saved or not — where the game shows it, so a translator sees fit and context before saving. A view is offered only when it is certain: the code or data fixes where the string goes, or this install has seen the game show it there. Views:

| View | Offered for | Shows |
|---|---|---|
| Book | book prose, stat-book and leaderboard lines | the page; **Full Context** rebuilds the whole page/book (stat page, leaderboard with real relay rows, narrative cover, starting books paged on `%PAGE%`), **Refresh** re-rolls sampled parts |
| Death screen | death lore, `death.attack.*` | the death-screen layout, drawn by the screen's own `DeathScreenText` |
| Item | item/block names, recorded tooltip lines | the item in a slot with its real tooltip |
| Advancement popup | titles with `show_toast` | the vanilla toast (off when Advancement Plaques is loaded) |
| Button | labels seen on buttons | sample widths, or the recorded screen (Full Context); long labels scroll as in game |
| Tooltip | widget tooltips seen on screens | the tooltip over its control on the recorded screen |
| Chat / Action bar | death messages; messages seen in chat / above the hotbar | the recorded message with the typed text swapped in |

Non-book previews open full-window; Back, the view switch (only places the string is used), Full Context and Refresh sit along the bottom. The list's **From** filter has one option per view.

**Where strings are shown** comes from `assets/dungeontrain/translation_contexts.json`, traced from the code (3,600+ keys), plus recorders that add what is seen in play (`ButtonKeyRecorder`, `ButtonScreenLayouts`, `ChatKeyRecorder`, `ItemTooltipRecorder`, files under `dungeontrain/translations/`). Keys tagged `unused` (76 dead strings) are hidden from the editor; keys that could not be placed with certainty are listed with the reason in `localization/translation-contexts-unsure.json`.

## [Client Options Screen](Feature-Client-Options-Screen)

**Since:** v0.684.0 ([PR #1137](https://github.com/bh679/dungeon-train-mc/pull/1137))

The "Dungeon Train…" screen off vanilla's Options menu is rebuilt on Minecraft's own `OptionsSubScreen`, replacing a single hand-laid-out column that ran off the bottom of the window (and the Done button with it) at small window sizes or high GUI Scale. Settings are now split across three tabs — **General**, **Train**, **Editor** — each with its own scrolling list and Done pinned in the footer. Rows pair two-to-a-row where their caption fits, full width where it doesn't. The Editor tab absorbs the former "Editor Settings…" sub-screen's display-scale steppers (now sliders) plus the four per-menu worldspace/screenspace choices. The Internet Connection row is temporarily removed — it could be turned off but not back on. Since v0.1150.0 ([PR #1817](https://github.com/bh679/dungeon-train-mc/pull/1817)) a **Performance** tab lists every lag tip from the death screen's bug-report answer, checked against the player's setup, each with a button to its setting.

Since v0.1235.0 ([PR #1938](https://github.com/bh679/dungeon-train-mc/pull/1938)) every row is a settings-list line — icon, name, grey hint, value-only control — with the explanation on hover over the name. See [Settings list](Feature-Client-Options-Screen#settings-list-v012350).

→ [Read more](Feature-Client-Options-Screen#performance-tab)

## Double-tap forward to sprint while flying

Vanilla 1.21.1 only starts a sprint from a double-tapped forward key on the ground or underwater, so a player already in creative flight had to hold the sprint key. Dungeon Train applies the same rule in the air: two fresh forward presses within 7 ticks start sprint-flying, which also triggers the `/dt flyspeed` boost. Client-side only (`LocalPlayerFlyDoubleTapSprintMixin`, timing in `player/FlyDoubleTapSprint`); ground double-tap and stopping the sprint are untouched vanilla ([PR #1546](https://github.com/bh679/dungeon-train-mc/pull/1546)).

## [Low-memory warning — "give Minecraft more memory"](Memory)

**Since:** v0.1023.0 ([PR #1655](https://github.com/bh679/dungeon-train-mc/pull/1655))

When Minecraft has less than 5 GB of heap on a computer with about 8 GB of RAM or more, Dungeon Train says so once per launch:
- a full-screen card over the title screen (**How to do it** / **Got it** / **Don't show again**);
- one chat line on the first world join.

**How to do it** opens the [memory guide](Memory) page for the player's own launcher (CurseForge, Modrinth App, the Minecraft Launcher, Prism, MultiMC or ATLauncher), falling back to the hub when the launcher can't be told. Players can turn it off with **Don't show again** or in **Options → Dungeon Train → General → Low Memory Warning** (`lowMemoryNoticeChat` in the client config). The CurseForge modpack also recommends 6 GB (`recommendedRam`).

The warning and its link live in [`LowMemoryNotice`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/LowMemoryNotice.java), the card in [`LowMemoryPromptScreen`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/LowMemoryPromptScreen.java). Launcher detection is `LauncherDetector.launcher()`.

## Open template files from the editor

**Since:** v0.1042.0 ([PR #1679](https://github.com/bh679/dungeon-train-mc/pull/1679))

The X editor screen's icon row has a folder button (between Redo and Reset) that opens your file manager on the folder holding the selected template's `.nbt` and its sidecars — the copy the game actually loads (the active package, or whichever enabled package supplies it). For a built-in you have never saved, it opens the active package's folder for that kind, which is where your first save lands. Hover it to see the file's path inside the package, e.g. `wholecarriages/<id>.nbt`. Works for any selection, not only the plot you stand in. Greyed out on a multiplayer server (the files are on the server) and for Architecture. See [Packaging](Editor-Packaging#finding-a-templates-files) for the folder layout.

The folder mapping lives in [`TemplateFileLocator`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/editor/TemplateFileLocator.java); the button is `EditorScreenActions.openFilesIcon`.

## Reroll the carriage around a contents template

**Since:** v0.1317.0 ([PR #2061](https://github.com/bh679/dungeon-train-mc/pull/2061))

With a contents template selected, the X editor screen's icon row has a dice button (between Open template files and Reset). It stands the contents' plot in another carriage that would carry them on the train: one of their size, with a weight above 0 and the contents switched on in its Contents list, drawn by weight and never the one already shown. Only the carriage is swapped; the inside is copied and put back, so unsaved edits stay. It works from anywhere: if the plot isn't standing right now, the choice is used the next time it is. Chat names the new carriage, or says no other carriage carries the contents. The choice lasts for the session; reloading the world goes back to the usual carriage. Portal corridor contents always stand in their corridor. Test the Carriage still rolls its own carriage.

Command: `/dungeontrain editor contents reshell <id>`. The draw is `ContentsShellPicker.pickOther`, the swap is `CarriageContentsEditor.rerollShell`, and the session choice lives in `ContentsShellOverrides`.

## Creative inventory — mod block tabs hidden (v0.1100.0)

The creative tabs added by the biome mods Dungeon Train depends on — BetterNether (Blocks, Items, Nature), BetterEnd (Blocks, Items, Plants), Biomes O' Plenty and VanillaBackport — are hidden by default, and their entries are left out of the creative search, so the inventory stays on the vanilla and Dungeon Train tabs. Two buttons on **Options → Dungeon Train → Editor** bring each half back independently: **Mod Block Tabs** and **Mod Blocks in Search** (`[creative] modBlockTabs` / `modBlocksInSearch` in `dungeontrain-client.toml`, both off by default). A change applies at once, with no relog. VanillaBackport blocks that the vanilla tabs also list stay in those tabs and in search either way; the disabled gear and ores of those mods stay hidden whatever the settings say ([PR #1756](https://github.com/bh679/dungeon-train-mc/pull/1756)).

## Creaking hearts work by day (v0.1325.0)

Creaking hearts (VanillaBackport's Pale Garden) wake and spawn their Creaking at any time of day, not only at night. VanillaBackport gates every heart behaviour on `do_creaking_hearts_work_on_day || CreakingHeartBlock.isNaturalNight(level)`. Its config option defaults off and players can edit it, so DT forces the second half instead: [`CreakingHeartAlwaysNightMixin`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/mixin/vanillabackport/CreakingHeartAlwaysNightMixin.java) makes `isNaturalNight` return true. Only the creaking heart reads that method (Eyeblossoms and firefly bushes ask `LevelUtils` directly), so nothing else changes. The mixin config `dungeontrain.vanillabackport.mixins.json` is hard-required, so a VanillaBackport update that renames the method fails at load rather than silently going back to nights only ([PR #2075](https://github.com/bh679/dungeon-train-mc/pull/2075)).

## Consent card — Livestreaming and Developer chat switches (v0.1197.0)

The first-launch "Connect to the internet?" card (drawn by Discord Presence, lines supplied by DT) gains a **Livestreaming** line with an ON/OFF pill: on by default under Adult, off under Kid, switchable either way. **Developer chat** becomes a pill under Adult; under Kid it stays a fixed off line, because the Kid block in `RelayChatClient.canConnect` and the server mirror is a safety rule rather than a preference ([PR #1903](https://github.com/bh679/dungeon-train-mc/pull/1903), Discord Presence 0.66.0's `ConsentBullet.toggle`). `config/ConsentDraft` resolves each switch when the card closes as *last click wins, else the confirmed mode's default*, so the defaults land for players who never click; `CONSENT_VERSION` 2 re-shows the card once to existing players. Both switches also live under Options → Dungeon Train → General.

What the Livestreaming switch does: with it off (or the master consent denied), putting the broadcast headpiece on **burns it** and chat says "Live-streaming is disabled, turn it on in Options / Dungeon Train / General / Livestreaming", the path a clickable link that opens that page (`/dungeontrain-options` client command, `LiveStreamEndedPacket.Reason.DISABLED`). A Kid with it off never finds the headpiece in loot: a rolled headpiece is stamped `LiveHeadpiecePendingTag` and `event/LiveHeadpieceLootGate` swaps it for the slot's random book the first time it reaches that player, reading the switch from `ContentModeMirror` (synced with the content mode, protocol 121). The Developer chat switch gates the menu-chat envelope outbound and the inbound dev-message consent sync.

Same PR: the Dungeon Train Options tab bar no longer stacks a copy on every reopen — a cached relay answer had been rebuilding the screen from inside its own `init()`; `rebuildIfShown` now defers a tick.

## Live Feed and Free Play (v0.1212.0)

**Free Play can't go live.** On a release build, putting the Live Eye on in a Free Play run (`RunIntegrity.isCheated`) burns it with "Free Play runs can't go live.", and a running stream ends — and burns — within a second of the run turning Free Play (`event/LiveFeedEvents#streamBlocked`, `Exit.FREE_PLAY`, `LiveStreamPacket.Action.STOP_FREE_PLAY`). Dev builds are exempt so streaming can be tested in creative ([PR #1914](https://github.com/bh679/dungeon-train-mc/pull/1914)).

**Which feed a TV shows.** Everyone watches the public feed. A Free Play run's TVs switch to the **dev channel** only while a dev is streaming: each poll asks the dev cap uncounted whether it is live, then polls (and is counted on) the channel it shows (`client/live/LiveStatusPoller`, `LiveFeedClient#viewerChannel`, `DungeonTrain#devRelayBaseUrl`). Free Play is read from the client's Free Play badge; when it flips the status is dropped and re-polled at once. Dev builds stream to the dev channel, so a dev stream never reaches the public feed. The dev channel is also on the web at the unlisted [dungeon.training/livedev](https://dungeon.training/livedev/) (`/live/public-status?channel=dev`, dp-relay #737, v0.244.13).

## Live chat from Discord (v0.1257.0)

While a stream is on air, the **streamer and anyone wearing a Vista TV** see the stream's Discord channel (#👁️-live-eye) in their in-game chat as `[Live] Name: text`, and every non-command line they type is posted back into that channel as them (Minecraft name, head avatar, no @mentions) ([PR #1964](https://github.com/bh679/dungeon-train-mc/pull/1964), relay [dp-relay #753](https://github.com/bh679/dp-relay/pull/753)). The switch is **Options → Stream → Live chat** (default on; Kid mode keeps it off and greyed, like Show chat to viewers). A "Live chat connected to Discord" line with a link to that row appears when the bridge joins. (Until v0.1537.0 a TV with nobody live was silent; see [TV chat with nobody live](#tv-chat-with-nobody-live-and-chat-off-for-the-streamer-only-v015370).)

How: `client/live/LiveChatBridge` polls the relay's `GET /live/chat?since=<seq>` every 3 s (single-flight; the first poll takes the head seq, so joining never replays history) and sends through `POST /live/chat/send`, at most one line a second. The streamer reads its own relay; a viewer reads whichever channel its TVs show (`LiveStatusPoller.channel()`). Lines from a player in the same world are skipped (matched on the tab list by uuid or name) because vanilla chat already showed them. Rules are pure in `LiveChatRules` (`LiveChatRulesTest`). Relay side: `live-chat.js` keeps real-person posts from the gateway in a 200-line / 2 h in-memory ring (nothing persisted) and posts game lines through the channel webhook with the word-list guard and a per-player token bucket; env `LIVE_CHAT_CHANNEL_ID` + `LIVE_CHAT_WEBHOOK_URL` (a `_DEV_` pair for the dev cap), `/health.liveChat`.

### The same room on the website (relay 0.244.52)

The Live page at https://dungeon.training/live/ (and the unlisted dev feed page) shows the stream's chat room beside the picture, Twitch-style ([dp-relay #757](https://github.com/bh679/dp-relay/pull/757)). Anyone can read it — Discord posts, in-game lines (green names) and lines typed on the site (yellow) — while someone is on air; off air it says chat opens when someone is live. Typing needs **Log in with Discord** (community members only, the same login as the mod-feedback and item-values pages on its own `/live/chat` cookie), and a sent line lands in #👁️-live-eye as that member (name + avatar, no @mentions) and in the streamer's and TV wearers' chat as `[Live] Name: text`. The input row is always there: Send once logged in, a **Log in with Discord** button in its place otherwise ([dp-relay #760](https://github.com/bh679/dp-relay/pull/760)). The panel can be hidden (a 💬 Chat pill in the bottom row beside Fit brings it back; remembered per browser) and docks at the bottom on a phone. Relay side: cap-less `GET /live/chat?channel=&since=`, `POST /live/chat/send`, per-IP and per-member rate limits, the word-list guard; `LIVE_CHAT_RETURN_URL` + a third OAuth redirect switch the login on, otherwise the panel is read-only. No mod change — `source: web` lines render like Discord lines.

### Stream and mic mutes on the website (relay 0.289.15)

The Live page has two round icon buttons beside Fit ([dp-relay #1023](https://github.com/bh679/dp-relay/pull/1023)). The speaker mutes the whole stream and keeps its hover volume slider. The mic button plays the game alone, without the streamer's voice, for this visit and per stream. It fades while the whole stream is muted and can still be switched then; unmuting plays whatever it was set to. It is hidden when the stream has no second audio track.

How: a mic stream carries two AAC tracks, game plus voice and then game alone. hls.js only plays the first, so `live-audio-track.js` swaps the two tracks' PIDs in each segment as it loads, and setting `currentLevel` to auto flushes what was already buffered. The sound changes about 1 to 2 seconds after the click. Safari's own player is meant to switch through `video.audioTracks`, not yet verified. No mod change.


## TV chat with nobody live, and chat off for the streamer only (v0.1537.0)

The Live chat room never closes now ([PR #2338](https://github.com/bh679/dungeon-train-mc/pull/2338), relay [dp-relay #964](https://github.com/bh679/dp-relay/pull/964)):

- **With nobody live**, a worn TV still joins the room (`LiveChatRules.granted` no longer needs someone on air). TV wearers, #👁️-live-eye and the website Live page all talk to each other, **but only while someone in game wears a TV** (relay [dp-relay #968](https://github.com/bh679/dp-relay/pull/968)). Off air the relay reads a game chat poll in the last 60 s as a TV wearer (`chatOpenFor` = `discordAudience`, the tracker from #970). With none, game, web and reaction sends get 409 `no_tv`, the website disables its input ("Chat opens when someone in game puts on a TV."), and `live-chat-lock.js` locks #👁️-live-eye after the 2 min grace. Twitch is absent, because its IRC socket is only open while a stream is on air. Off air the room is the main one; a client still naming `second` lands there too (`live-chat.js roomFor`).
- **A streamer with Live chat off** (Kid mode included) only stops reading the room. TV wearers, Discord, the website and Twitch keep talking. The streamer's own moments stay blocked, and reads still carry `chat:false`, so the website says "<name> has chat hidden. Everyone else can still talk."
- **Live chat off also hides the streamer's chat from the stream.** `StreamCapture.chatShown(streamChat, liveChat, kid)` drops the chat layer. Options → Stream → **Show chat to viewers** shows greyed Off with its own tip, and the stored choice returns when Live chat is switched back on.
- **Moderation:** a TV wearer's masked words count as strikes off air too. The server checks the head slot (`LiveModerationScope.clientStrikeActive`).
- **Turning it off:** TV wearers have always been able to leave the room with Options → Stream → **Live chat**.

## Live chat by looking at a TV

A player with no TV on their head is in the Live chat while their crosshair is on a placed TV that is switched on and tuned to the Live Feed, out to 32 blocks ([PR #3720](https://github.com/bh679/dungeon-train-mc/pull/3720)). Code: [`LiveTvLook`](https://github.com/bh679/dungeon-train-mc/blob/main/src/main/java/games/brennan/dungeontrain/client/live/LiveTvLook.java), wired into `LiveChatBridge` through `LiveChatRules.granted`.

- **Leaving:** looking away leaves at once. While the chat box is open the player stays in, so a line being typed is not cut off.
- **Which room:** with two streams on air, the stream that TV is tuned to. The Stream 1 / Stream 2 picker stays hidden.
- **Quiet glances:** the "Live chat connected" line and the relay join (`POST /live/chat/join`) go out once per session for looks, not at every glance.
- **The tip:** the first line sent this way at each TV is followed by `[Live] Put a TV on your head to stay in Live chat wherever you go.` Once the player has ever worn a TV it never shows again (`wornTvOnce` in the live client config).
- **Off switches:** Options → Stream → **Live chat**, and Kid mode. A switched-off TV or a tribute room's own TV does nothing.
- **Not the same as a worn TV:** Part Of the Community still needs a TV on the head, and the server counts word-filter strikes only for a worn TV (the words are still masked for a looker).

## Twitch chat in the live chat (v0.1259.0)

The same live chat now carries the Twitch channel's chat too ([PR #1968](https://github.com/bh679/dungeon-train-mc/pull/1968), relay [dp-relay #756](https://github.com/bh679/dp-relay/pull/756)). While a stream is on air, Twitch viewers' lines appear in the streamer's and TV wearers' chat as `[Live] Name: text` and are mirrored into #👁️-live-eye as `Name (Twitch)`; every non-command line typed in game is posted into Twitch chat by the **dungeontrainbot** account (a moderator of twitch.tv/brennanhattongames) as `Name: text`. Discord lines are not forwarded to Twitch. Names are coloured by room — Discord aqua, Twitch light purple, another world green — and the connected line and the Options → Stream → Live chat hint now say "Discord and Twitch". Relay side: `live-twitch-chat.js` keeps one IRC socket open only while the cap `TWITCH_SOURCE_CAP_LABEL` is on air (closed 30 s after it goes dark), posts through Helix "Send Chat Message" with a per-30 s send window, and skips the bot's own lines; `twitch-user-token.js` refreshes the bot's user token. `/health.liveChat.twitch` shows the socket, counts and token freshness.

**Twitch moderation follows the line (v0.1271.0).** When a Twitch moderator deletes a message, times out or bans a viewer, or runs `/clear`, the copied Twitch lines go too ([PR #1983](https://github.com/bh679/dungeon-train-mc/pull/1983), relay [dp-relay #767](https://github.com/bh679/dp-relay/pull/767)): the #👁️-live-eye mirror is deleted through the webhook, the Live page drops the line, and in game it turns into vanilla's grey "This chat message has been deleted by the server." (a few seconds later — vanilla holds back very new lines). Discord, website and in-game lines are never touched. Relay side: IRC `CLEARMSG` / `CLEARCHAT` remove ring lines as a seq-advancing tombstone, and `GET /live/chat` lists them as `deleted: [seq…]`; the mod signs each printed line with a client-only `MessageSignature` so vanilla `deleteMessage` can find it.

## Kick chat and source icons in the live chat (v0.1728.0)

The live chat now carries the Kick channel's chat (kick.com/dungeontrain) as well ([PR #2559](https://github.com/bh679/dungeon-train-mc/pull/2559), relay [dp-relay #1071](https://github.com/bh679/dp-relay/pull/1071)). Kick viewers' lines reach the game, the website and #👁️-live-eye like Twitch lines, through the same word list and screening, and in-game lines are posted back into Kick chat. A Kick ban removes that viewer's lines. Relay side: `live-kick-chat.js` takes Kick's signed webhooks at the cap-less `POST /kick/webhook` (RSA signature checked against Kick's public key, `kick-api.js`) and keeps the `chat.message.sent` / `moderation.banned` subscriptions while the cap `KICK_SOURCE_CAP_LABEL` is on air; outbound lines use the account connected on the Socials page (**Connect chat** on the Kick row). `/health.liveChat.kick` shows its state. Off switch: `LIVE_CHAT_KICK=0`.

**Every line shows where it came from.** In game a pixel icon sits before each name: the Live Eye (the streamer), a TV, the website globe, Discord, Twitch, Kick, YouTube, TikTok, Facebook and Instagram (font `dungeontrain:live_chat_icons`, drawn by `scripts/live-chat-icons/build-icons.py`). Kick names are dark green. YouTube, TikTok, Facebook and Instagram are built in ahead of their chat bridges, so they look right the day one lands.

**New platforms need no mod update.** The relay publishes its chat sources at `GET /live/chat/sources` (label, `#rrggbb` name colour, 16x16 icon at `/live/chat/sources/<id>.png`; `live-chat-sources.js`, icons drawn by the relay's `scripts/chat-sources/build-icons.py`). The mod reads it when the live chat connects and every 30 minutes (`client/live/LiveChatSources`); a source it has no built-in entry for gets that colour and icon, the icon fetched only from the relay it reads chat from and only with network consent, through the Discord custom-emoji glyph cache. Until the icon loads, or for a source the list doesn't name, the line shows a grey chat bubble. The website's Live page uses the same list. Adding a platform: a relay bridge, a catalog entry and an icon design, then a relay deploy.

## Twitch account link — `/twitch`, the Account tab and the chat shout-out (v0.1308.0)

Players connect their Twitch account to Dungeon Train so that wearing the Live Eye names them on the official stream ([PR #2036](https://github.com/bh679/dungeon-train-mc/pull/2036), relay [dp-relay #806](https://github.com/bh679/dp-relay/pull/806)). `/twitch` asks the relay for a six-letter code and opens the Connect page at dungeon.training/link/twitch/ (the same shape as `/dtlink`): **Connect Twitch** runs Twitch's OAuth sign-in (`channel:read:stream_key channel:manage:broadcast`, always re-confirmed) and the page returns to the game-facing status. While a linked player wears the Live Eye: the official channel's title becomes `Dungeon Train · Live Eye: Name (twitch.tv/login)` (back to the idle title a minute after the feed goes dark), the chat bot posts "Now playing: Name — twitch.tv/login" in twitch.tv/brennanhattongames chat (an announcement band when the bot token carries `moderator:manage:announcements`, a plain line otherwise, repeated every 15 min), the website Live page's streamer name and the Discord go-live post link to the channel, the in-game "watching" line carries the link, and the burned-in stream name tag reads `Name · twitch.tv/login`. `/twitch` on a linked account prints the state and a fresh code for re-linking a different channel; `/twitch unlink` forgets the link and revokes the Twitch grant.

**Opt-in restream.** Options → Account (next to the Discord link) shows `Twitch: name` with two switches, also reachable as `/twitch restream on|off` and `/twitch title on|off`: **Also stream to my channel** pushes the same picture to the player's own Twitch channel while they wear the Live Eye (a second ffmpeg on the relay box reading the same playlist), and **Set my title & category while live** sets their title to "Dungeon Train Live Eye" / Minecraft for the session. The stream key is never stored: the relay fetches it from Helix per session with the player's refresh token (AES-256-GCM at rest, `TWITCH_LINK_KEY`), hands it to the worker over a loopback-only `/internal/live/restream` call guarded by `LIVE_WORKER_SECRET`, and redacts it from logs. Raiding the player's channel when their session ends is built but off (`TWITCH_RAID_ON_END=false`), with no player-facing wording.

**Drop your Twitch in chat.** Going live with no Twitch saved prints "Drop your Twitch in chat for a shout-out." (grey, with a [Turn this reminder off] click → `/twitch hint off`; Options → Stream → **Twitch shout-out reminder**; never in Kid mode) and opens a ten-minute window in which a `twitch.tv/x` URL, `@x`, or a lone name typed in chat yields "Connect twitch.tv/x to your account? [Yes] [No]". Yes runs `/twitch save x`: the relay checks the channel exists on Twitch (5 saves per hour, never overwriting a verified link; a channel someone else has verified, or one in the relay's `TWITCH_PROTECTED_LOGINS` list (default `brennanhatton`, `brennanhattongames`, `dungeontrainmc`, plus `TWITCH_CHANNEL_LOGIN`), is refused with `channel_taken` and can only be claimed through `/twitch` sign-in; verifying a channel deletes anyone else's typed claim on it, and typed claims on a protected or verified channel never show publicly) and stores an **unverified** handle that gets every mention surface but no restream or title until the player verifies with `/twitch` — the Account tab says "(shout-out only)" and keeps the switches disabled. Relay side: `twitch-links.js`, `twitch-oauth.js`, `twitch-link-web.js` (server-side nonce store so a lost state cookie does not block the callback), `twitch-channel.js` (owner-token title sweep), `live-twitch-chat.js` shout-out, `twitch-push.js` restream pair under the `dt-twitch` worker; `/health` rows `twitchLinks`, `twitchChannel`, `twitch.restream`.

**Type it in settings, no sign-in (v0.2705.0, [PR #3632](https://github.com/bh679/dungeon-train-mc/pull/3632)).** Options → Dungeon Train → Account has an **Add Twitch link** row: `twitch.tv/`, a box for the name after it, and Save. It makes the same typed, shout-out-only link as `/twitch save` (relay `POST /twitch/link/claim`), so streaming to the channel and setting its title stay off and locked until the player signs in with **Get link**. A pasted full link or `@name` works too; links to other sites are refused (`TwitchHandle.fromField`). A protected channel, or one its owner has already signed in with, answers "That channel needs sign-in." The row is hidden for players who have signed in, and in Kid mode. Code: `TwitchLinkRow`.

## Relay restart warnings in the live chat (v0.1385.0)

When the relay (brennan.games) restarts for a deploy, everyone in the live chat is told first and the stream comes back with the same streamer ([PR #2161](https://github.com/bh679/dungeon-train-mc/pull/2161), relay [dp-relay #864](https://github.com/bh679/dp-relay/pull/864)). `scripts/deploy-relay.sh` calls the admin route `POST /<ADMIN_CAP>/live/restart/announce {minutes}` just before `pm2 restart` (`--restart-minutes=N`, default 5; `--no-notice` skips it). The relay posts, a second apart, as `info` lines that reach the game, the website chatroom, #👁️-live-eye and Twitch:

1. "The server is restarting. The chat and stream will resume in roughly N min"
2. "Your game will be largely unaffected. Data will be saved locally."
3. "Restarting in 3", "2", "1"

and after the reboot, "The chat and stream are back." Each line carries a `restart` tag (`resumeBy`, `local`, `countdown`, `resumed`), so the mod shows it in the player's language (`chat.dungeontrain.live_chat.restart.*`); an older mod shows the relay's English.

**The stream is held for its streamer.** The announce sets `live_channels.holdUntil` (the estimate plus 5 min) on each on-air channel (`live.js#holdForRestart`). Until then the channel counts as on air even though the streamer's heartbeat lapses during the outage, and anyone else's claim is refused with `too_soon`; the streamer's first presign after the restart, a reclaim or a stop clears it. The streamer's client needs no change: its presign retry resumes with the same token. A `restart-notice` marker next to relay.db is read at boot, before the relay serves anything, and drives the "back" line.

**Client side** (`client/live/LiveRelayRestart`). From the notice until the estimate plus 5 min, a failed relay request is the restart, not the stream ending: `LiveStatusPoller` keeps the last status (same streamer and playlist) instead of reading offline, so TVs and the pinned viewer stay on that streamer and TV wearers stay in the chat without a second "Live chat connected" line. After the reboot the chat reads the relay's new ring from the start (so "back" shows) and a TV wearer re-joins the room. Chat polls every second through the countdown, and a batch of restart lines from one 3 s poll is printed at the relay's own gaps, so the lines still arrive a second apart. The first deploy of relay v0.260.0 itself can't announce (the route isn't live until it restarts); the deploy logs a warning and carries on.

## Developer log requests — `/bug` from Discord or the live chat (v0.1276.0)

Brennan can ask a player for their game logs without waiting for a death-screen bug report ([PR #1987](https://github.com/bh679/dungeon-train-mc/pull/1987), relay [dp-relay #771](https://github.com/bh679/dp-relay/pull/771)).

- **Where:** `/bug` in the player's private Discord thread, or in the live chat (#👁️-live-eye, the website chatroom or Twitch). In the live chat `/bug` asks whoever is streaming and `/bug <name>` asks that player (they must be in the live chat: streaming or wearing a TV). Only Brennan's accounts count: his Discord id in the thread, and the relay's `LIVE_ADMIN_DISCORD_IDS` / `LIVE_ADMIN_TWITCH_LOGINS` in the live chat. Anyone else's `/bug` is ordinary chat.
- **What the player sees:** a developer line, *"The developer is requesting your dev logs to assess something."*, with clickable **[Send logs]** / **[No thanks]**. Typing `@Dev` also sends.
- **On Send:** the same capped, home-redacted log set as a bug report (latest.log, debug.log tails, newest crash report) plus a system-spec summary is posted to their thread as "🐛 Bug report — Developer request" and archived by the relay. A "📎 Logs sent at your request" post then @-mentions Brennan. The server only accepts that upload for a request it issued.
- **"Message didn't land — why":** any developer message or log request that can't reach the player is answered in the thread (or in the player's thread for live-chat requests): Kid mode is on, Developer chat is switched off, they declined, they didn't answer within 10 minutes, they aren't in a world, or a request is already waiting. With Developer chat off, developer messages are now blocked in game too (before, the player still saw the `@Dev` consent prompt).
- **Too old for log requests (relay 0.244.68, [dp-relay #772](https://github.com/bh679/dp-relay/pull/772)):** before a `/bug` goes out, the relay checks the player's last known mod version: the live claim, then world-info, then the newest join event. Below v0.1276.0 (`LOG_REQUEST_MIN_VERSION`) nothing is sent and you get *"Message didn't land (Name) — they're on v0.1269.0; log requests need v0.1276.0+"*: as a bot reply in their thread (the `/bug` is not relayed, so an old mod never shows it as a dev message) or in #👁️-live-eye and the website chat. An unknown version never blocks.

How: `logrequest/LogRequestManager` (server: one pending request per player, server-issued id, expiry, block reasons, the ping), `LogRequestClient` (prompt, the `/dtlogs send|decline <id>` client command the buttons run, upload), `DeliveryFailureReport`. Packets `LogRequestPrompt` / `LogRequestAnswer` / `LogRequestFromLive`; `ConsentSyncPacket` now carries the Developer chat switch (protocol 128). The thread path hooks `DiscordCommandHooks` in `compat/DiscordInboundBridge`. On the relay, `live-admin-commands.js` turns an admin `/bug` into a `source: 'admin'` ring line with `cmd: 'log_request'`, `target` and `reqId`, which `LiveChatBridge` acts on. It is never mirrored to Discord or Twitch.

## Developer `/version` lookup — private, from the relay's records (relay 0.244.89)

`/version` shows which Dungeon Train version a player runs. `/version full` adds their launcher, language, single or multiplayer, and every installed mod as `id@version`. The game is **never asked**. The relay answers from what it already records on every world join ([dp-relay #794](https://github.com/bh679/dp-relay/pull/794)):

1. the newest world-info row;
2. else the newest join event;
3. the streamer's live claim when that is fresher.

So it's instant, works whether or not the player is in a world, and shows nothing in game.

Example: `**Steve** — Dungeon Train 0.1288.0 · joined 3h ago`. The streamer's line ends `· live now` instead. The `full` answer is labelled *as of their last world join*. On a dedicated server the mod list is the server's.

**Only you see the answer:**

| Where | How | Answer |
|---|---|---|
| A player's Discord thread | `/version [full]` slash command | ephemeral, in place |
| #👁️-live-eye | `/version [full] [player]` slash command (default: the streamer) | ephemeral, in place |
| Explorer Chat page | type `/version [full]` in the compose box | panel under the box (not posted or put in the inbox) |
| Live website chat | type `/version [full] [name]` | an "Only you" line in your browser |
| Twitch | type `/version [full] [name]` | Discord DM to the first `LIVE_ADMIN_DISCORD_IDS` id (your line stays in Twitch chat) |

- **Who can use it:** the slash command is admin-only (`default_member_permissions: 0`) and checks `LIVE_ADMIN_DISCORD_IDS`. To hide it from other server admins, use Server Settings → Integrations.
- **Typed messages:** a typed "/version" in Discord is ordinary chat, because Discord can only show a reply to one person through a slash command. The mod swallows it (`LogRequestManager.isVersionCommand` in `compat/DiscordInboundBridge`), so a player never sees it.
- **History:** a first version that asked the game over two new packets ([PR #2007](https://github.com/bh679/dungeon-train-mc/pull/2007)) was reverted before release ([PR #2008](https://github.com/bh679/dungeon-train-mc/pull/2008)), so the protocol stays at 129.

## Live Eye streams only while worn; typed text never broadcast (v0.1284.0, menus v0.1289.0)

The streamer's client no longer trusts the server's START on its own ([PR #1998](https://github.com/bh679/dungeon-train-mc/pull/1998), Live Eye review P0-5). **No frame is read and no relay claim is made unless `dungeontrain:live_headpiece` is in the client's own head slot.** A stream without it ends after a 20-tick grace (`client/live/LiveHeadpieceGuard`). The grace exists because at login the server sends START before the inventory sync may land. A start that never saw the Live Eye is refused silently with a log line; one that loses it ends with the *Live Eye taken off* pop-up. Either way the client reports `LiveStreamEndedPacket.Reason.FAILED`, the no-burn exit. A real take-off has already been burned and cleared by the server, so that report is a no-op; a desync only hands the Live Eye back.

**Open screens are never broadcast.** With any screen open (the chat box, a sign or book being written, an inventory, another mod's menu), the frame is read before the screen draws, under the same rule as the Options preview (`StreamCapture.point` → `previewPoint`). It is read after the GUI with Show chat on, and before the chat layer with it off. **Show chat to viewers** therefore only governs the chat lines on the HUD, which include whispers; what is being typed never goes out. The consent card's Livestreaming line and the Livestreaming / Show chat tooltips say so.

**Since v0.1289.0 ([PR #2006](https://github.com/bh679/dungeon-train-mc/pull/2006)) listed menus stream again while Show GUI to viewers is on.** The blanket rule above meant Show GUI covered only the HUD, and players reported that their inventory, Esc menu and advancements never reached viewers. `client/live/StreamableScreens` now allowlists screens by class lineage:
- every `AbstractContainerScreen` except `AnvilScreen` (inventories, chests, furnaces, villagers, modded containers);
- `PauseScreen`;
- `AdvancementsScreen`, plus Better Advancements' screen, matched by name.

A listed screen is still withheld while the player is typing into it: a focused `EditBox`, a creative tab with a search bar, or an open recipe book whose search box is focused or holds text (read by reflection, failing closed). The chat box, signs, books, command blocks and unknown mod screens keep the pre-screen read.

`StreamCapture.point` gains a `screenShown` input:
- A listed screen with chat on sends the finished frame.
- With chat off it sends `FRAME_END_HIDE_CHAT`, which cancels the chat layer for that frame. Container screens dim the HUD rather than cover it, so chat lines would otherwise show through.
- Show GUI off is unchanged: world and hand only.

Known gap: JEI's search overlay is not a screen child, so terms typed into it can show on an inventory.

**Since v0.1301.0 ([PR #2024](https://github.com/bh679/dungeon-train-mc/pull/2024)) books, photos and albums stream too.** The list adds `BookViewScreen` (and `LecternScreen`), `BookEditScreen`, Exposure's `PhotographScreen` (and `ChildPhotographScreen`) and `AlbumViewScreen` (and `LecternAlbumScreen`); the album itself (`AlbumScreen`) is a container, so it was already listed. Writing streams only where the Live Eye word filter masks it as it is typed:
- a `BookEditScreen` is withheld when `LiveTextCensorClient.bookFiltered()` is false (an editor plot, where prop books are authored content and go unfiltered);
- an album note being edited (an Exposure `TextBox` focused on the screen — its own widget, not an `EditBox`) is withheld, since album notes are not filtered;
- `AlbumSigningScreen` stays off the list for the same reason.

## Live effect; status icons below the Live box (v0.1765.0)

[PR #2600](https://github.com/bh679/dungeon-train-mc/pull/2600). While a player is streaming, meaning the relay granted their channel (`LiveStreamers.isStreamer`) rather than a claim still pending, they carry a **Live** status effect. It shows the Live Eye's own icon (`item/live_headpiece_icon`, mapped through the `mob_effects` atlas), has no timer, and its tooltip reads *"You're live. Viewers see what you see"*. The server polls every 10 ticks (`event/LiveEffectEvents`) and removes the effect as soon as the stream ends. It is a marker only. Drifting and Live share the untimed display (`client/UntimedEffectClient`, `client/UntimedEffectTooltip`): the inventory row shows the name alone, and the hover tooltip drops the duration line.

**Status icons sit below the Live box.** The box pinned top-right (streaming or watching) used to hide every status-effect icon. While the box is on screen, `client/live/HudEffectsBelowViewer` draws vanilla's effects layer 2 px under it, double the icons' own 1 px spacing (`LiveHeadViewer.hudBottom`). The position is worked out every frame, so the icons follow the box through all four sizes. The shift also applies in the broadcast, where the box is never drawn.

## Live viewer on/off, and a hint while it is hidden (PR #3510)

[PR #3510](https://github.com/bh679/dungeon-train-mc/pull/3510). The box pinned top-right while you wear a Live Eye or a TV can be hidden with the **Toggle Live Viewer** key (O). That choice is remembered in every world, so a player who pressed O once saw nothing on a TV later and took it for a fault.

- **Option:** Options / Dungeon Train / Stream / **Live viewer**, On or Off. It is the same saved setting the key flips (`headViewerEnabled` in the live client config).
- **Hint:** with the box hidden, putting on a TV or Live Eye, or joining a world with one on, posts one chat line: "Live viewer hidden. Press O to show it, or turn it on in Options / Dungeon Train / Stream / Live viewer." It names the player's own key, leaves the key out when none is set, and the path is a link to the option.
- It waits until no screen is open, and stays silent while the box is on or **Watch live feeds** is off.
- A head that is bare for under a second (respawn, a Live Eye turning into a TV) does not repeat it (`client/live/LiveHeadViewerHint`).

## Passing the Live Eye on: `/offereye` (v0.1500.0)

[PR #2286](https://github.com/bh679/dungeon-train-mc/pull/2286), relay [dp-relay #929](https://github.com/bh679/dp-relay/pull/929). While live with the Live Eye, the streamer can offer it to **any** viewer watching through a TV. The 12-minute auto-prompt ("X joins via a TV, they have never had the Live Eye") only offers never-streamed viewers.

- **`/offereye`** lists the eligible TV viewers (relay `POST /live/gift/viewers {token}`, newest first, max 20, names only), each with **[Offer]**. When two or more are listed, a final **All [Offer]** row follows.
- **`/offereye <viewer>`** offers it to one viewer (`POST /live/gift/offer {token, name}`; 404 `not_watching`, 409 `already_offered`). `<viewer>` tab-completes from the last list.
- **`/offereye all`** (or the All row) offers it to everyone at once (`{token, all: true}`, 200 `{count}`). Each viewer sees "X offers the Live Eye to everyone watching. Accept first to get it."
- **First to accept wins, for every gift.** Once one gift from a stream is redeemed, every other open gift from that stream answers 409 `taken` ("Someone else accepted the Live Eye first."), and new offers answer 409 `already_given`. This also stops a prompted gift and a second offer from both minting a Live Eye.
- **Eligible** means: joined through a TV in the last 60 min, not Kid mode, Livestreaming on, no Live Eye held, not Free Play, and not banned from the Live Eye. Hand-over, Pass It On and the Most Live Eyes Gifted credit reuse the existing gift path (`client/live/LiveGiftClient`, `event/LiveGiftServer`).
- The command is client side (`client/live/OfferEyeCommand`), because the stream token lives there. It is always in tab completion: NeoForge judges a client command's `requires` once at login, so it can't follow the worn Live Eye. Off air it says "Go live with the Live Eye first." `offereye` is in `CommandAllowlist.CLIENT_ONLY_ROOTS`, so an incomplete form never prompts Free Play.

**Away offer** ([PR #2731](https://github.com/bh679/dungeon-train-mc/pull/2731), relay [dp-relay #1308](https://github.com/bh679/dp-relay/pull/1308)). A holder who sits idle for 2 minutes (5 with a book or chest open; the pause menu counts as the world) offers the eye to everyone watching, like `/offereye all` (`client/live/LiveEyeAfkOffer`, idle time from `AfkAutoPause#idleMs`). It re-offers every 2 minutes while still away, reaching viewers who joined since. These offers carry `auto: true`, and the first input afterwards sends `POST /live/gift/withdraw {token}`, which deletes the stream's unclaimed auto offers; hand-made and accepted offers stay. The holder sees one chat line (`chat.dungeontrain.live_gift.afk_offered`). An auto offer does not count as gifting (`gifted_live_eye`). Against a relay without withdraw, the offer just expires after 30 minutes.

**Admin `/offereye` on the Live page** (relay [dp-relay #1312](https://github.com/bh679/dp-relay/pull/1312)). A Developer (`LIVE_ADMIN_DISCORD_IDS`) can type `/offereye`, `/offereye all` or `/offereye <name>` in the [Live page](https://dungeon.training/live/) chat. It acts as the streamer on air in that room (main or Stream 2) through the same gift path (`live-gift.js` `adminOffer`, `live-offer-command.js`). Answers are private ("Only you") and never posted. Admin gifts are marked `admin`, so the away withdraw never cancels them. The chat box suggests `all` and the current viewers after `/offereye ` (from `/live/chat/me` `options`), and Tab completes.

## Live Eye streams on through death; viewers can take the Live Eye (v0.1304.0)

**Dying live no longer ends the stream** ([PR #2028](https://github.com/bh679/dungeon-train-mc/pull/2028), relay [dp-relay #802](https://github.com/bh679/dp-relay/pull/802)).
- The server still burns the Live Eye and sends `STOP_DIED`. A client already on air keeps its relay claim and streams the death moment and the recap pages (`client/live/LivePostMortem`).
- Those screens go out even with *Show GUI to viewers* off; they are listed in `StreamableScreens`.
- **End Stream**, right of LIVE in the viewfinder (`LiveRecOverlay`), ends it. It is drawn after the frame grab, so only the streamer sees it.
- The stream also ends on leaving the world, a server respawn, a takeover, or when no DT death screen appears within 2 s (Train Builder, other servers).

**The moment of death loops behind the first death page** (`client/live/LiveDeathClip`, `DeathClipBackground`):
- At death the client notes stream time (frames written ÷ fps). It waits for the segment holding the death to finish, copies the segments out, and cuts the last 5 s plus 0.5 s after.
- The cut is 640×360, silent, with the top 22% cropped to drop the broadcast's own name pill. It is saved to `dungeontrain/live-clips/death.mp4`.
- It loops in colour behind the opening page, under its dip-to-black and vignette (`LiveHlsSession.localLoop`, file-only ffmpeg). Until it is ready, the page shows the ride photo.
- The clip is uploaded as the session's `death.mp4`. The relay turns it into the GIF on the #live-eye "has gone offline — died" post, ahead of the death photo.

**Death takeover:**
- The dying client calls `POST /live/died`, which opens a 90 s offer (`LIVE_DEATH_TAKEOVER_MS`). It waits until viewers have seen the death (v0.1316.0, `LiveDeathHandover`): the call goes out once the uploader has published segment floor((deathS + 2 s) / S) + 2. Viewers join at the newest listed segment and trail it by up to one segment, so by then every TV has shown the death. At the default 10 s segments that is about 20–30 s after death. If uploads stall it goes out 60 s after death anyway.
- Viewers wearing a TV on their head are offered it, through the status poll (every 3 s while an offer is open). They get a chat line, "<name> died live. Their stream is up for grabs: [Take the Live Eye]", plus a button under the TV box (`LiveTakeoverOffer`, `LiveTakeoverButton`).
- Not offered to Free Play runs on release builds, nor without internet consent, ffmpeg or Livestreaming.
- The first to accept gets a one-use relay ticket. `LiveTakeoverPacket` (PROTOCOL 134) sends it to their server, which checks `GET /live/takeover/verify` and swaps the worn TV for a Live Eye.
- The normal equip path starts the stream, and the claim carries the ticket past tenure. The dead streamer's next upload is refused, which cuts them off (toast *Someone else went live*).
- Later clickers hear "Someone else took over first."
- **Taking the Live Eye off opens the same offer** (v0.1566.0, [PR #2375](https://github.com/bh679/dungeon-train-mc/pull/2375), relay [dp-relay #976](https://github.com/bh679/dp-relay/pull/976)). A `/live/stop` with reason `removed` opens the same 90 s window, after the final upload, so viewers have seen the end. The window records its `reason` (`died` / `removed`), and the offer carries it. The chat line becomes "<name> took off their Live Eye. Their stream is up for grabs: [Take the Live Eye]" (`chat.dungeontrain.live.takeover.offer.removed`). The relay shows removed offers only to status polls sending `removedOffer=1`, so older clients never word a removal as a death. `markDied` stays death-only.

## Live Eye takeover request — vote, prompt and Eye-to-TV (v0.1305.0)

Putting on a Live Eye while someone else is live no longer takes the stream straight away ([PR #2029](https://github.com/bh679/dungeon-train-mc/pull/2029), relay [dp-relay #803](https://github.com/bh679/dp-relay/pull/803)).

**Tenure.** A streamer's on-air time is protected for **10 minutes** (`LIVE_TAKEOVER_MIN_MS`, was 60 s). It carries across re-wears and relogs when nobody else streamed in between and they are back within **30 minutes** (`LIVE_TENURE_GAP_MS`; relay `live.js` `tenureMs` / `carriedTenure`).

**The prompt.** The new mod claims with `confirmFlow:true`. Against an on-air holder the relay answers 409 with `holder`, `tenureMs`, `takeoverMinMs`, `streamCount` (`livestats.streamRuns`) and, while another vote runs, `pollEndsTs`. The Live Eye then works as a TV (`LiveStreamController` state `BLOCKED`) and `client/live/TakeoverRequestScreen` shows *"X has been streaming for Y, this is their Nth time streaming."*
- Inside X's protected minutes: **Request takeover** opens a vote.
- After them: **Take over** — the wearer's own call; it claims with `takeover:true`.
- **Stay a viewer**, or Esc: the Live Eye becomes a switched-on TV.
- Taking the Live Eye off while undecided still burns it. One request per Live Eye.
- While another player's vote is running no prompt is shown; the Live Eye waits for it to close and claims again (`LiveTakeoverFlow#blocked`).

**The vote** (relay `live-takeover.js`, 20 s, one per cap). The request closes the prompt; a countdown strip — "The viewers are voting… N s" — draws over the live box for the requester, the streamer and TV viewers (`LiveHeadViewer#voteBanner`, after the frame grab so it never goes on air).
- A poll line goes into the Live chat ring (`source:'poll'`), Discord and Twitch. In game it has clickable **[Yes] [No]** (`/dungeontrain-live-vote`); the requester gets the line without buttons, and the streamer is told their vote's weight.
- Votes are chat lines — `yes`, `no`, `!yes`, `!no` — on every surface. `live-chat.js` `setVoteHook` counts them and keeps them out of the room; the mod also keeps a typed vote out of vanilla chat, and the bot deletes a Discord vote post (needs Manage Messages).
- One vote each, last one counts; the streamer's weighs `ceil(20% × viewers)`; the requester can't vote. More Yes wins; more No loses; a tie goes the streamer's way (rejected if they didn't vote). Void if the streamer left the air.
- The result prints as the verdict and the tally: "Takeover approved. Bob takes the Live Eye." / "5 - Yes | 2 - No". Approved → the requester gets a one-use ticket their next claim carries past tenure (`ticket`; a dead streamer's `takeoverTicket` from the death takeover above works the same way).

**Server.** A wearer is *pending* (`LiveStreamers.addPending`) until their client reports the relay's answer with `net/LiveClaimResultPacket` (`LIVE`, `REJECTED`, `STAYED_VIEWER`; PROTOCOL 135). `LIVE` makes them the streamer; the previous one on the same server is told `STOP_REPLACED`. **Losing the stream to someone else — on the same server or by a cut-off from another world (`Exit.REPLACED` / `CUT_OFF`) — now turns the Live Eye into a switched-on TV** (`LiveFeedEvents#toTv`, "The Live Eye moves on and leaves you a TV") instead of burning it; taking it off, death, Free Play and moderation still burn it.

## Live Eye hand-offs to a player near a rare challenge (v0.1451.0)

[PR #2233](https://github.com/bh679/dungeon-train-mc/pull/2233), relay [dp-relay #904](https://github.com/bh679/dp-relay/pull/904) (0.273.3). When someone is on air with the Live Eye and another player is estimated to be close to **The Challenge**, **Nearing Infinity** or **The Long Run**, the streamer sees "Steve is approaching a rare challenge. **[Hand them the Live Eye]**". The advancement is never named in game, since all three are hidden. Clicking it is the ordinary Live Eye gift: the player sees "Alex offers you their Live Eye, take it?" with [Accept] / [No thanks], and accepting puts the Live Eye on their head. Their claim then takes the channel inside the streamer's tenure, with no vote.

- **Estimate** (`advancement/CloseCallPace`, server side, per player). While riding, one reading a minute of carriages and metres travelled this life, keeping 10 minutes. The ETA is the remaining distance divided by the rate across that window. There is no estimate under 5 minutes of readings, with no forward progress, or after a death or teleport-sized jump, which restarts the window.
- **Alerts** (`advancement/CloseCallRules`). Twice per advancement per life: at an ETA of **20 minutes or less** and again at **5 or less**. Reaching 5 first skips the 20-minute alert. When several are close at once, one alert goes out (rarest first: The Challenge, Nearing Infinity, The Long Run) and all of them are marked. Marks live in the per-life attachment `close_calls_sent_this_life` (`id@early` / `id@final`), cleared on respawn.
- **Gates** (`event/LiveCloseCallEvents`, hooked from `AchievementEvents#notifyRunDistance`):
  - someone else is on air (`ServerLiveStatus#isSomeoneElseLive`);
  - the player isn't AFK (`PlayerActivityTracker#isAfk`);
  - the player could take a Live Eye (`LiveGiftServer#refusalFor`: not Kid mode, Livestreaming on, consent given, not banned, not Free Play, none held);
  - the advancement isn't earned;
  - for The Challenge, every rule is still held (`AllAtOnceAdvancement#anyRuleBroken`).

  Thresholds follow relay requirement overrides.
- **Delivery.** The server posts `POST /live/closecall {uuid, name, etaMinutes}`. The relay appends a `join` with `reason: "close_call"` (game read only, never a chat line). Its cooldown is 30 minutes per player **per stage** (an ETA of 5 or less is the final stage). The relay always answers 200 `{notified}`. When notified, the server sends `LiveCloseCallPacket`, and the player's client (`client/live/LiveCloseCallWatch`) polls `/live/chat` for 10 minutes for a gift made out to it, so the offer arrives even without a TV on. Network protocol 160.

## Live Eye moments in Live chat: advancements, photos and books (v0.1312.0)

While a player streams with the Live Eye, three kinds of moment are shared into the stream's Live chat: the Discord channel, Twitch chat and the website Live page ([PR #2053](https://github.com/bh679/dungeon-train-mc/pull/2053), relay [dp-relay #812](https://github.com/bh679/dp-relay/pull/812) + [#813](https://github.com/bh679/dp-relay/pull/813)).

| Moment | Discord (as the player) | Website / Twitch |
|---|---|---|
| Advancement earned | `🏆 earned **[Title]**` | `👁️ Name 🏆 earned [Title]` |
| Photo taken | `📷 took a photo` + the photo on its paper | the line, with the photo under it on the website |
| Book signed | `📖 wrote **"Title"**` + the first lines quoted | `📖 wrote "Title": first lines…` |

- **What counts.**
  - Advancements: only ones vanilla announces in chat (`DisplayInfo#shouldAnnounceChat`), never `dungeontrain:editor/*`, never a login replay.
  - Photos: any Exposure frame except projected ones. The shot is encoded on regular photograph paper (`PhotoPaperTextures`), the same framing the tribute-photos channel uses.
  - Books: every signed book outside editor plots, after the Live Eye word filter. The excerpt is the first written page, cut at a word near 200 characters, ending in `…` whenever the book holds more.
- **In game nothing new renders.** Players see only the original vanilla message. The relay keeps moment lines out of the game's chat read, and `LiveChatRules.shouldShow` drops them too.
- **Settings.** Options → Dungeon Train → Stream has **Share advancements / Share photos / Share books**, after Live chat. They are on by default, and Kid mode keeps them off and greyed. They are stored client-side in `dungeontrain-live-client.toml` (`liveMomentAdvancements`, `liveMomentPhotos`, `liveMomentBooks`).
- **How it flows.**
  - The server (`event/LiveMomentEvents`, `compat/photo/LiveMomentPhotos`) spots a moment for the player in `LiveStreamers` and sends `LiveMomentPacket` (PROTOCOL 139) to that player only.
  - The client (`client/live/LiveMoments`) checks the toggle, then posts `POST /<CAP>/live/chat/moment {token, kind, title?, excerpt?, image?}` with the stream token.
  - The relay (`live-chat.js#sendMoment`) names the poster from the live claim. It masks the text like typed lines, gives moments their own rate bucket (burst 6, then one per 10 s), and posts a photo to Discord as an attachment. The website shows only Discord CDN images.
  - An older relay answers 404; the client logs it once and drops the moment.

## Live Eye stream sound (v0.1269.0)

Live Eye streams carry **in-game sounds**: everything the streamer hears from Minecraft and Dungeon Train, music included. They **never** carry the microphone, voice chat or other apps ([PR #1981](https://github.com/bh679/dungeon-train-mc/pull/1981), relay [dp-relay #764](https://github.com/bh679/dp-relay/pull/764)). It's on by default. Turn it off under Options → Dungeon Train → Stream → **Stream game sound** (`liveFeed.streamAudio`); the change takes effect from the next stream.

**How it works: the mirror mixer** (`client/live/audio/`)
- While a stream with sound is live, every OpenAL call the sound engine makes on a `Channel`, `SoundBuffer` or `Listener` is replayed onto a twin in a second, speaker-less **OpenAL Soft loopback** context.
- That context is made current per thread, so the streamer's own sound path is never touched: no rerouting and no added latency.
- `LiveAudioPump` renders the mix at 48 kHz stereo, paced by the encoder's written-frame count, with 60 ms of leading silence for sync (measured offset: +13 ms average).
- ffmpeg reads the mix from a loopback-only TCP port and muxes it as AAC into the same HLS segments.
- Sounds decoded before go-live are re-decoded in the background (`MirrorPredecoder`).
- If ffmpeg dies before the first upload with sound on, the stream carries on without sound.

**Full volume**
- The stream is a full-volume mix whatever the streamer's sliders: the listener gain stays at 1 and each source's category slider is undone (`StreamVolume`).
- DT's own music fades are kept.
- While streaming with sound, a sound whose slider is at 0 still plays: silent on the speakers, heard on the stream.

**Only allowed sounds** (`StreamSoundPolicy`)
- Only files served from `vanilla` or an approved mod's `mod/<id>` pack reach the stream.
- Resource-pack and server-pack overrides are refused, and so is anything that never came through the sound cache (e.g. Vista TVs).
- With an unapproved mod loaded on the client (which covers client-only mods on multiplayer servers), the stream goes out silent and the streamer gets a chat line. In single-player, Free Play already stops the stream.

**Where viewers hear it**
- **Twitch:** the push copies the AAC track; streams without sound still get a silent track.
- **Live page:** each rendition carries the sound. The page starts muted and shows a **Sound on / Mute** pill.
- **Homepage background and in-game TVs:** stay silent.

Perf line fields: `audio renderMs / calls / twins / twinMB / decodes / stalls / blocked`.

## Save upload bandwidth (v0.1362.0)

Options → Dungeon Train → Stream → **Save upload bandwidth** (`liveFeed.saveBandwidth`, off by default; also on the Performance tab) trades the streamer's CPU for upload ([PR #2124](https://github.com/bh679/dungeon-train-mc/pull/2124)). The Live Eye already encodes on the player's own machine; with this on, `client/live/LiveEncoder` runs x264 `medium` instead of `veryfast`, drops `-tune zerolatency` (B-frames and lookahead do most of the saving), uses 4 threads instead of 2 and sends 55% of `bitrateKbps` (never under 500). Keyframe cadence, HLS segments, codec and audio are unchanged, so the relay's Twitch `-c:v copy` restream and TV decoding take it as before. Read when a stream starts; a restart without sound keeps the mode, and the start log line ends `saving bandwidth`. Measured on 30 s of 720p20 game footage: 55% of the upload (9.69 to 5.36 MB), SSIM 0.9907 to 0.9874, about 2.7x the encoder CPU.

### TVs that switch themselves on (v0.1440.0)

Some TVs on the train now come already switched on ([PR #2221](https://github.com/bh679/dungeon-train-mc/pull/2221)). After a carriage's TVs are joined into screens (`TvTemplateJoin`), each screen rolls **25%** (`compat/vista/TvSpawnPower#SPAWN_ON_CHANCE`), seeded by world seed, carriage index and the screen's position in the carriage, so a rebuilt carriage comes back the same. A hit switches the screen's master on through `TvPowerToggle.toggle`, the same path as a click, so Vista's power propagation runs and the TV tunes itself to the Live Feed Cassette. Editor plots are skipped. `debug.log` gets `[DT-TvSpawn] carriage N: X of Y screens switched on`.

Options → Dungeon Train → Stream (and Performance) → **Watch live feeds** is now a three-way cycle: **On** / **TVs start off** / **Off** (`liveFeed.viewingEnabled` + new `liveFeed.tvsSpawnOn`; Off also means TVs start off). The client sends the choice to the server on login and on change (`net/TvSpawnPrefPacket`, PROTOCOL 158, `client/TvSpawnPrefSyncClient`). A TV's power is a block state everyone shares, so while **any** online player has picked TVs start off or Off, every newly built TV starts off.

## Live Eye text filter — masked chat and books while live, strikes, bans and appeals (v0.1286.0)

The Live Feed is mirrored to Brennan's Twitch channel, so player-written text on a stream is a ban risk for the channel. **While anyone is live, listed words in chat and book & quill text become `****` and the writer is warned** ([PR #2003](https://github.com/bh679/dungeon-train-mc/pull/2003), relay [dp-relay #789](https://github.com/bh679/dp-relay/pull/789)).

**Where it runs.** All matching is local and synchronous (`moderation/TextCensor`: fold → whole-word → phrase → collapsed-substring → CJK passes), so the stream never waits on it. The streamer's own client masks a word in the chat box or book page the moment it is completed (`client/live/LiveTextCensorClient`, as-you-type via `ScreenEvent.CharacterTyped/KeyPressed.Post`) and again as a chat line leaves (`ClientChatEvent` at HIGHEST, ahead of `LiveChatBridge`, so the relay's Twitch/Discord chat and the signed packet both carry the clean line). The server masks every player's chat while anyone on the server or the relay is live (`event/LiveChatCensorEvents`, `ServerChatEvent` at LOWEST — Discord Presence rebuilds the message from raw at NORMAL) and signed books (`ServerGamePacketListenerImplSignBookMixin`, the kept book is rewritten). Scope is `moderation/LiveModerationScope`: server = `ServerLiveStatus.isAnyoneLive`; client = streaming or in the live chat room; books on the client only on the writer's own stream. A client that masked a word reports it with `LiveModerationStrikePacket` (source, the line as typed, the terms), since the server only ever sees `****`.

**The word list** (`moderation/LiveWordList`) is a small baked floor (`assets/dungeontrain/moderation/live_words.json`, hand-curated, no CC-BY source) plus the relay's overlay `GET /live/moderation/words` — a projection of the relay's `moderation-wordlist.js` (slur, sexual and profanity categories; `LIVE_MOD_CATEGORIES`, `LIVE_MOD_EXCLUDE` for words Twitch allows such as bollocks/prick/twat/nsfw) with an allow-list of innocent words (Nigeria, Scunthorpe, raccoon…). Fetched once per session at the title screen / server start, cached to `config/dungeontrain-live-words.json`; offline the baked list applies. Operator overrides on the relay word list flow through on the next launch — no mod release.

**The ladder** lives on the relay (`livestrikes.js`, cap-scoped): strikes 1–3 → "The Live Eye rejects that word. Warning N of 3." · 4th strike → "The Live Eye has no warnings left and burns away." — the Live Eye burns, the stream ends (`LiveFeedEvents.Exit.MODERATED`, `STOP_MODERATED`, toast *Broadcast rules broken*), strikes reset, removals +1 · 3rd removal → **banned** from the Live Eye for **1 week, then 1 month, then permanently** (`Exit.BANNED`). Strikes decay after 30 clean days; two reports within 10 s count once. Banned players loot TVs instead of Live Eyes (`LiveEyeLootResolver`), equipping one burns it, and the relay refuses `/live/claim` with 403 `banned`. `event/LiveModeration` mirrors the verdict (fetched at login and on every refused Live Eye) and reports strikes through the durable `RelayOutbox` to `POST /live/moderation/strike`; a relay outage never bans anyone and never clears a cached ban.

**Evidence and appeals.** Every strike is logged on the relay with the line as typed and the matched terms (`live_strike_log`). The ban message lists the lines that earned it (masked), each with a clickable **[Appeal]**; `/liveappeal` lists them, `/liveappeal <n> [why]` appeals one line (one appeal per ban; `command/LiveAppealCommand`, on `CommandAllowlist`). The relay posts a notice to `OPS_ALERT_WEBHOOK_URL` (falls back to `DEV_WEBHOOK_URL`) and the explorer's **Appeals** page (`dt.brennan.games/#/live-appeals`) shows the appeal beside every logged strike with the appealed line highlighted. Approve lifts the ban and forgives one removal and one ban; deny blocks another appeal until the ban lapses.

**Dev:** `/dungeontrain debug live-moderation force on|off` makes the filter act as if someone were live; `… strike` walks the ladder. New packet + two appended enum constants ⇒ `PROTOCOL_VERSION` 129. No config switch — enforcement is relay-side.

**Links and phone numbers (v0.1288.0).** A second, pattern-based pass (`moderation/PatternCensor`, [PR #2005](https://github.com/bh679/dungeon-train-mc/pull/2005), relay [dp-relay #790](https://github.com/bh679/dp-relay/pull/790)) runs after the word pass on every surface: URLs (scheme or `www.`), bare domains with a known TLD, Discord invites, IPv4 addresses and phone numbers (7–15 digits in up to five groups; two-group numbers need a `+`, a `(` or a 7-digit run) become `****`. **Never a strike** — a grey "Links and phone numbers are hidden while the Live Feed is on air." at most once per 10 s per player (`LiveModeration.warnLinkHidden`). Same scope as the word filter, so off-stream chat keeps its invites. Version strings, coordinates, dates, times and scores are left alone (pinned in `PatternCensorTest`). The relay masks the same patterns in on-air chat before Twitch/Discord (`livemoderation-words.censorPatterns`).

## Livestream leaderboards — Longest Stream and Longest Viewer (v0.1274.0)

Four Tallyman boards rank time on the Live Feed, each as **All Lives** and **One Life** ([PR #1986](https://github.com/bh679/dungeon-train-mc/pull/1986), relay [dp-relay #769](https://github.com/bh679/dp-relay/pull/769)):

| Board | Cover | Heading |
|---|---|---|
| `live_stream_time` / `live_stream_run` | Longest Stream | Who's worn the Live Eye longest? |
| `live_view_time` / `live_view_run` | Longest Viewer | The longest TV stream viewer? |

**The relay measures both from traffic it already sees** (`livetime.js`). Stream time is the gaps between a claimed session's presign heartbeats (one per ~10 s segment), counted once the first playlist is up. Watch time is the gaps between a viewer's `/live/status` polls (every 15 s while a TV block, a held TV or a worn TV shows the feed). It counts only while the channel is on air, never for the streamer watching themselves, and only when the poll carries `lb=1`. The mod sends that only behind the master internet consent. A gap over 30 s is a break and earns nothing. Beats live in memory and flush every 60 s into `live_time` / `live_life_time`, then onto the boards.

**One life.** The server sends each client its life id at login and every respawn (`net/LiveLifePacket`, the same `PHOTO_LIFE_ID` the photo boards use, via `player/LifeKey`). Stream claims carry `lifeId`/`freePlay`, and ranked polls carry `life`/`fp`/`v`. A life scores one-life only when it is not Free Play and states its version; it lands in that version's and year's eras. Free Play still counts all-lives. Mods older than v0.1274.0 earn all-lives stream time only.

**Faulthurst stat book.** Two subjects match the one-life boards: "You've worn the Live Eye for %s." and "You've watched TV streams for %s." Stream seconds are counted server-side while the player is the server's streamer. Watch seconds come from the client (`net/LiveWatchedPacket`) after each ranked live poll, credited no faster than real time (`player/LiveWatchTally`, 30 s cap).

## Livestream ended pop-up (v0.1254.0)

Every end of a stream that went live raises a **top-right pop-up** on the streamer's screen: red "Livestream ended" with the reason under it — *You died*, *You left the world* (save & quit, disconnect), *Live Eye taken off*, *Someone else went live* (takeover or relay cut-off), *Free Play run*, *The recording stopped* ([PR #1960](https://github.com/bh679/dungeon-train-mc/pull/1960), `client/live/LiveStreamEndedToast`). It replaces the old "You are no longer live" and death chat lines; the Live Eye's burn lines stay in chat. A start that never went live (no ffmpeg, relay unreachable, Livestreaming off) still explains itself in chat only. The pop-up is raised once the stream is idle, so it never appears in the broadcast. On save & quit it is held until the world is gone (`LiveStreamController#endedAfterLeave`) — vanilla's `Gui.onDisconnected` clears every toast after `LoggingOut` fires — so it shows over the title/server-list screen.

## Carrying a TV (v0.1224.0)

A Vista TV in the hand is a portable set ([PR #1926](https://github.com/bh679/dungeon-train-mc/pull/1926)). **Left-click with the crosshair on nothing switches it on or off** — aimed at a block or an entity in reach the click stays an ordinary attack, and there is no swing either way. The main hand toggles when it holds a TV; the offhand toggles when the main hand is empty (a sword in the main hand keeps swinging). The state is the `dungeontrain:tv_on` data component (`registry/ModDataComponents`, helpers in `compat/vista/TvItems`); the client flips it at once and sends `net/TvHeldTogglePacket`, the server re-checks the hand and sets the real stack (protocol 122 → 123). The on/off change is excluded from the hand re-equip animation (`mixin/vista/TVItemMixin`), and **F swaps a TV between hands instantly**: `client/live/HeldTvToggleClient` takes the key before vanilla, swaps the client stacks and sends vanilla's own swap packet, so the server echo matches.

**While on, the Live Feed plays on the screen** in first and third person: `mixin/vista/TvItemRendererMixin` wraps Vista's `TvItemRenderer.renderTvHead`, turns and lifts the set so the screen faces the viewer (`client/live/HeldTvScreen` — main hand yaw 105°, offhand yaw 120°, both lifted; picked from a ten-pose sheet) and draws the same shared decode every TV block shows through Vista's CRT vertex consumers (`LiveFeedSource#screenConsumer`: snow, download bars, waiting pattern or the picture). Off, on the ground, in the GUI or on the head nothing changes — Vista's smile hat stays. **Placing a TV that is on puts the block down switched on** (`TVBlockMixin#setPlacedBy` through the latch in `TvPowerToggle`), so it tunes itself like any TV that comes on.

Dev tooling: `./gradlew runClient -PquickWorld="<save>" -PtvPoseShots` opens the save and `client/live/HeldTvPosePuppet` photographs the held set in its candidate poses to `run/screenshots/tvpose-NN.png`; `-PtvPoseSwap` instead presses F and logs both hands per tick. Both are property-gated and inert in production.

## Switching a placed TV (v0.1310.0)

A placed Vista TV is a latch (`compat/vista/TvPowerToggle`): a redstone pulse or a **right-click flips it on or off, whatever is in hand** ([PR #2046](https://github.com/bh679/dungeon-train-mc/pull/2046); before it only an empty hand did). The held item is not used or placed — a clock no longer shows Vista's time overlay and a TV no longer extends the wall on a plain click. **Sneak + item** uses the item as normal (vanilla skips the block), which is how a block or another TV is placed against one; **sneak + empty hand** keeps Vista's pause/eject, and a Live Feed Cassette never ejects. A TV that comes on with an empty slot tunes itself to the Live Feed. Code: `mixin/vista/TVBlockMixin#dungeontrain$clickToggles`.

**A TV's slot is its tuner, never storage** ([PR #2211](https://github.com/bh679/dungeon-train-mc/pull/2211)). Vista's TV block entity is a one-slot container, so the TV rooms once rolled hidden loot into 26 TVs: the item spilled when the TV broke, and the TV never tuned because its slot was taken. Now the loot roller treats a TV as non-container (`compat/vista/TvBlocks`, gated in `ContainerContentsRoller.containerSlotsFor`, so the editor loot menu won't open on one either), a TV that loads holding anything but a cassette has it cleared and is tuned if switched on (`mixin/vista/TVBlockEntityMixin`, which also repairs carriages already in saves), and a broken TV drops only itself (Vista's `onRemove` spill is skipped in `TVBlockMixin`; Sable break-off skips it in `PlayerBlockBreakOff`). `TvLootPoolsTest` keeps any shipped pool off a TV.

## Live Feed headpiece — camera helmet with a target-sensing aerial (v0.1197.0)

The headpiece that broadcasts the Live Feed (`dungeontrain:live_headpiece`, worn in the head slot) is a full-face camera helmet: Exposure Polaroid's instant camera scaled to the head, dark base as the jaw, cream block as face and crown, a square lens on the eye line, the eject wedge at the nape, and a short aerial on the back right of the crown ([PR #1893](https://github.com/bh679/dungeon-train-mc/pull/1893)). The aerial tip shows what the wearer is looking at, to everyone nearby: **red** for a hostile mob, **green** for any other living thing (players, villagers, animals, neutral mobs), **blue** for a block, unlit for nothing within 32 blocks. In a hand, on the ground or in a slot it stays unlit.

No networking is involved: vanilla's `CustomHeadLayer` resolves a head item's model with the *wearer* as the item-property entity, so a client item property (`dungeontrain:antenna_target`, `client/live/LiveHeadpieceAntenna`) ray-casts for each wearer once per client tick and the model's overrides (`models/item/live_headpiece.json` → `_red` / `_green` / `_blue`) swap the tip texture. Classification lives in `client/live/AntennaTarget`. Body faces sample Polaroid's own camera texture; the aerial and tip textures are DT's. The Blockbench source and the design alternatives it was chosen from are under `design/blockbench/helmet-cam/`.

**Live Eye (v0.1202.0).** The item is named **Live Eye** in English (the chat lines and the viewer keybind label follow), and its inventory icon is a hand-drawn 16×16 sprite rather than the 3D helmet: front-on, turned on the Y axis, white faces with a dark lens, a red rec pip and the aerial on the crown, so it sits with vanilla's icons beside the Polaroid ([PR #1902](https://github.com/bh679/dungeon-train-mc/pull/1902)). The four item models are `neoforge:separate_transforms` wrappers: the 3D `live_headpiece_base` still renders on the head and in hands, the sprite in the GUI, item frames and on the ground, and the sprite's aerial tip recolours with the same overrides (`live_headpiece_icon{,_red,_green,_blue}.png`). The wrappers declare `gui_light: front`; without it a parentless wrapper is side-lit and the sprite renders at half brightness (`LiveHeadpieceModelTest` pins this).

**Ender lens (v0.1208.0).** The lens window inside the Polaroid bezel shows a zoomed-in **Ender Pearl** while the Live Eye is idle and an **Eye of Ender** while it is worn, which is when it is live ([PR #1910](https://github.com/bh679/dungeon-train-mc/pull/1910)). The glass face samples vanilla's own `minecraft:item/ender_pearl` / `ender_eye` sprites at uv `[4,4,13,13]`, their largest centred square with no transparent pixel, so resource packs carry through. A second client item property, `dungeontrain:live` (1 while the stack is on its wearer's head, `LiveHeadpieceAntenna#isWorn`), selects `live_headpiece_live`; it is the first override, so the red/green/blue tip variants (which also carry the eye) still win when lit. The inventory icon's lens is the pearl. **v0.1211.0** grew the lens to 10×10 of the 16-unit face (bezel `[3,2]–[13,12]`, window 5.5×5.5) and dropped the Polaroid's cream photo-exit strip from the lower front — that face now samples the sprite's plain black body and the `photo_slot` overlay is gone ([PR #1913](https://github.com/bh679/dungeon-train-mc/pull/1913)); the inventory icon was left as it was.

**Chat lines (v0.1226.0).** The Live Eye tells the wearer what it is doing in plain lines ([PR #1929](https://github.com/bh679/dungeon-train-mc/pull/1929)). Once the stream is up and the relay's first viewer count arrives, the client says **"You are now live, N people watching"** (green; it falls back to 0 after 10 s with no count). After that it says **"You have N viewers"** (grey) each time the count settles in a new band — 0 · 1–10 · 11–100 · 101–1000 … — up or down. A new band must hold for 10 s before it is announced, so a count wobbling across a boundary stays quiet (`client/live/LiveViewerBands`). Each burn says why (`LiveFeedEvents#burnLineKey`): **"The Live Eye burns away as you take it off"**, **"The Live Eye moves onto the next streamer"** (another player on the server, or a claim from another world cutting it off at the relay), or the old generic flare line for death and Free Play. When the burn ended a broadcast, a red **"You are no longer live"** follows (`#wasLiveOn`: not when Livestreaming was switched off, and not for a Free Play burn on the way on). The tooltip reads "Livestream the wearer's perspective." / "Destroyed when removed, or next person equips." Counts are pluralised per locale through `PluralRules.clause`.

**Streamer's own pinned feed (v0.1232.0).** While you stream, the pinned box showing your own broadcast decodes at the box's real pixel size (box GUI width × GUI scale, even, at least 160, never above `viewerWidth`) instead of the 640 px viewer width — unless a TV block has shown the feed in the last 15 s, which keeps the shared decode at full width. A size change swaps decoders behind the current picture, so the box never blanks ([PR #1935](https://github.com/bh679/dungeon-train-mc/pull/1935); `client/live/LiveDecodeWidth`, `LiveStatusPoller#tvWanted`).

**Stream settings cog (v0.1236.0).** While you stream, the inventory (survival or creative — the E menu, not chat) shows a 20×20 cog button directly under the pinned box, flush with its right edge; it follows the box when you click the box to change its size. Hovering shows "Stream settings"; clicking opens **Options → Dungeon Train → Stream**, and Done returns to the inventory ([PR #1939](https://github.com/bh679/dungeon-train-mc/pull/1939); `client/live/LiveStreamSettingsButton`). Like the streamer's box it is drawn in the post-frame pass after the frame grab, so it never appears in the broadcast; the click is caught in `LiveHeadViewer#onMousePressed`. The icon is a hand-drawn 16×16 sprite, `textures/gui/sprites/icon/stream_settings.png`.

**Name on stream (v0.1253.0).** The streamer's name sits top-middle of the broadcast picture as a pill — white with a black outline, a pulsing green dot (35%↔100% every 1.2 s), then **Name** in bold and a translated "is live" (`gui.dungeontrain.live.name_tag`, in the streamer's language; [PR #1971](https://github.com/bh679/dungeon-train-mc/pull/1971), v0.1261.0; it was white text with a black outline before). With **Live chat** off (or in Kid mode) it reads "… is live with chat disabled" instead (`gui.dungeontrain.live.name_tag.chat_off`; [PR #1973](https://github.com/bh679/dungeon-train-mc/pull/1973)), so viewers know the streamer won't see their messages — on every frame — HUD, menus, GUI off — until the player turns it off ([PR #1959](https://github.com/bh679/dungeon-train-mc/pull/1959); `client/live/StreamNameTag`). It is drawn into the capture target after the blit and before read-back (`LiveFrameGrabber`), and into the Options preview (`StreamPreview`), so viewers see it and the streamer's own screen never does. **Options → Dungeon Train → Stream → Name on stream** picks Minecraft (default), Discord or None (`streamNameTag` in `dungeontrain-live-client.toml`). Discord shows the linked Discord name (refreshed at stream start) and shows nothing, never the Minecraft name, if the account isn't linked. Kid mode forces None and greys out the row.

## Disposable Camera (v0.1106.0)

A one-shot camera built on Exposure: Polaroid's instant camera ([PR #1762](https://github.com/bh679/dungeon-train-mc/pull/1762)). It needs no slides and takes 320 × 320 photos.

- Take the photo: the viewfinder closes by itself so the print animation plays in your hand.
- When the print finishes, the photo takes the camera's inventory slot and the camera drops and burns, like a book.
- The photo burns after you have looked at it (opened from your hand and closed). Stacked with other photos, only the disposable-camera ones burn.
- The photo also burns whenever it is dropped — thrown, dragged out of the inventory, lost on death or spilled from a container — like a DT book ([PR #1765](https://github.com/bh679/dungeon-train-mc/pull/1765), v0.1109.0).
- An unused camera does not burn when dropped; it is an ordinary item until it has taken its photo.
- Its slide can't be taken out or topped up.
- Creative: the Narrative tab. It is not in any loot pool yet.
- **Selfie hint** ([PR #1886](https://github.com/bh679/dungeon-train-mc/pull/1886), v0.1196.0): a dark key cap under the viewfinder reads **[F5] Selfie**, or **[F5] Front** in selfie mode. It shows the player's Toggle Perspective binding, moves with the viewfinder, and hides with F1, with the camera controls open, or when the key is unbound. Drawn from `ViewfinderOverlaySelfieHintMixin` → `client/ViewfinderSelfieHint`, inside Exposure's own overlay pose, because Exposure hides the rest of the HUD in the viewfinder.

Code: `compat/DisposableCamera` (the stack and its markers), `compat/DisposableCameraEvents` (shot → close viewfinder → print → burn), `client/DisposablePhotoClientEvents` + `net/PhotographViewClosedPacket` (photo viewed → burn), `event/StartingBookEvents#dropAndBurn` (the shared burn). Known gaps: a flagged photo placed in a photograph frame or album is shown without burning; a disposable camera on a camera stand does not close or burn.

## Photo frames on the train (v0.1182.0)

Exposure's photo frames hung on a wall now stay visible on a moving carriage ([PR #1864](https://github.com/bh679/dungeon-train-mc/pull/1864)). Hanging one places DT's `photograph_frame` block, sized like Exposure's: the largest of 1×1, 2×2 or 3×3 that fits. It works just like the entity:
- Use a photo on it to put the photo in.
- Use glow ink to make it glow.
- Right-click to turn the picture.
- Left-click to take the photo out.
- Breaking it drops the frame and the photo.

Frames saved in a build come back on the right wall when the carriage spawns mirrored. Floor and ceiling frames are still Exposure's entity. Details: [Compatibility](Compatibility#exposure--exposure-polaroid--required-photography-dependencies-v011060).

### Random community photos in frames (v0.1390.0)

Hang `dungeontrain:random_playerphoto` in a photo frame in a contents template, and every time the template is stamped on the train that frame shows a community photo ([PR #2166](https://github.com/bh679/dungeon-train-mc/pull/2166)). It draws from the same relay pool as chests (`SharedPhotos.rollFound`), seeded per carriage and authored cell, so neighbouring frames and carriages differ. A frame stamped before the pool has a photo (the first seconds of a server, or the relay off) waits empty and fills in once one arrives (`pendingRandomPhoto`, server ticker). Code: `compat/photo/RandomFramePhotos`.

- **In the editor** the placeholder frame shows a drawn test picture (`compat/photo/TestFramePhoto`), so authors can see which frames take a photo. Editor plots always keep the placeholder.
- **Test the Carriage** shows a dev-relay pool photo without using it up (`SharedPhotos.previewFound`), or the test picture when the pool is empty.
- Works in contents templates and portal-room furnishings, including frames placed as block variants. Carriage parts templates and shared carriages are not covered.
- Same release: variant frames re-face on a flipped stamp (`PaintingPass.mirror`); a frame cell that stops being a master drops the old block entity and only masters draw (no stale photos after a restamp); and the plot erasers hold `CarriageStampGuard`, so frames no longer break and drop items when editor plots reload.
- Bundled contents using it: `pictureframe`, `pictureframe2`, `picturelarge` (books group).

## Photo albums (v0.1185.0)

Exposure's photo albums circulate on the train ([PR #1868](https://github.com/bh679/dungeon-train-mc/pull/1868), relay [dp-relay#713](https://github.com/bh679/dp-relay/pull/713)). There are two loot items:

- **`dungeontrain:your_photoalbum`** becomes the holder's own album when it is taken in hand. A crafted `exposure:album` becomes its crafter's album too.
- **`dungeontrain:random_playerphotoalbum`** becomes another player's album, read-only. With none available, it becomes the finder's own album instead.

They are placed in the `writing` barrel (random 2, yours 1, against the other items ×5), `pot` (1 each), and `bookshelf` and `starter` (random only, 1).

**Your album** is one album per player (more for supporters, see below). Every copy of it is a window onto the same album: its pages are filled from the store when it opens, so editing one edits them all.
- Opening it to look costs nothing.
- **Putting a photo in it burns it at once.** It drifts off down the train, to be found again with that photo in it.
- Taking a photo out or changing a note is saved when it closes.
- It can't be signed, and it always carries its owner's name.

A player has **two** albums, chosen by the run:
- the **Live** album, kept on the relay, which follows the player between computers and can be found by others;
- the **Free Play** album, which never leaves the player's computer.

Both are stored in the game folder (`dungeontrain/albums/<uuid>/live.json` and `free_play.json`, plus `images/`), so they follow the player into every world.

**Someone else's album** is an Exposure signed album. It burns as soon as its view closes and never expires on the relay; each opening is only counted. It can't be put on a lectern.

**The album owns its pictures.** Each page is stored by picture hash: sha256 of the unfiltered PNG scanlines, the same hash the relay's community photos use. The picture itself is copied into the album's store, so a loose [community photo](#disposable-camera-v011060) expiring never empties an album page. On the relay the pictures are reference-counted, and a file is deleted only when no album names it. Rejecting a community photo blanks the same picture in every album.

**Privacy:**
- Only pictures others may see reach the relay: the owner's own photos, community photos, and pictures that already came from albums.
- Anyone else's picture stays a private page.
- The Live album uploads only with the player's sharing consent.

**More albums for supporters** (v0.1632.0, [PR #2448](https://github.com/bh679/dungeon-train-mc/pull/2448), relay [dp-relay#1000](https://github.com/bh679/dp-relay/pull/1000) 0.285.1). A player who has donated keeps more Live albums:

| Donated (A$, all linked donations summed) | Live albums |
|---|---|
| nothing | 1 |
| under 10 | 2 |
| each full 10 | 10 per 10 (10 → 10, 25 → 20) |

- The relay decides the limit (`playeralbums.albumLimit`), reading every donation the ledger links to the player's uuid (book-credit or name match), under both uuid spellings. It answers `albumLimit` on `GET /albums/mine` and refuses a save past it with `403 over_limit`.
- Each album stack carries which album it shows (`dt_album_index` in custom data; missing = the first). Extra albums are stored as `live_2.json`, `live_3.json`, … beside `live.json`, and are named "Alex's Album 2", "Alex's Album 3", ….
- The **unfinished album** is the lowest-numbered one that isn't full (16 pictures). If all are full, it's a new one past the last, unless the player is at their limit (then the last album).
- A `your_photoalbum` taken in hand is the unfinished album if none is full. Otherwise it's the unfinished album 50% of the time, and the other 50% is split evenly over the full albums (`AlbumPicker`). A crafted or blank album is always the unfinished one.
- Free Play keeps one album. Before the relay answers, or with no relay, everyone has one.
- Extra albums can be found by other players. The pool hands out one album per owner per answer, and a found album keeps its index for the view count.

**Relay ask happens on the consent sync.** The relay album pull, and with it the album limit, runs once per session when the client's `NetworkConsentSyncPacket` arrives (`PlayerAlbums.onConsentSynced`). Before v0.1632.0 it ran only at login. Login fires before the client sends its consent, so it never ran, and a Live album never actually synced between computers.

**Performance:** pictures are decoded in the background and lent to a world's Exposure store (`dt_album_<hash>`) once per world. Album work is logged as `[DT-Album] … took N ms` when it reaches 20 ms.

Code: `compat/photo/album/`, the mixins `AlbumMenuMixin`, `AlbumItemOpenMixin` and `AlbumSignC2SPMixin`, `client/FoundAlbumClientEvents`, and `net/AlbumViewClosedPacket` (Exposure shows signed albums on a client-only screen, so the client reports the close).

## PlayerMobs and cameras (v0.1146.0)

PlayerMobs treat a dropped Disposable Camera as something worth picking up, and a camera **gifted** to one — thrown to it as a player, not in Creative — asks it for a photo of you ([PR #1813](https://github.com/bh679/dungeon-train-mc/pull/1813), requires [PlayerMob 0.106.0](https://github.com/bh679/playermob-mc/pull/220)).

- **Who takes the picture.** A PlayerMob that feels neutral or better toward you (its feeling is read as it stood when you gave the camera, before the gift itself warms it) and is not fighting, fleeing, climbing back onto the train or on fire. A mob that dislikes you keeps the camera and takes no photo.
- **What you see.** It puts the camera straight into its hand, raises it to its face (Exposure's own camera pose, viewfinder-open click), turns to you, fires the shutter, lowers the camera, and a few seconds later tosses you the print; the spent camera drops and burns as yours does. A pending photo outranks greeting and gift-giving, so it happens at once.
- **The photo.** Rendered by *your* client from the mob's eyes (so you must be within 64 blocks), credited to the mob by name, 640 × 640. It is a disposable-camera print like any other: it burns after you have looked at it and whenever **you** drop it. A PlayerMob's own drop never ignites a photo — its hand-over, a gift, a backpack spill or its death loot land intact. A **found photo** also burns when a player drops it.
- **Discord.** Each PlayerMob photo is posted top-level to the passenger log ("📸 *mob* took a photo of *player*") once your client has delivered the pixels, under the same network consent as shared books. It is never added to the found-photo pool.
- A second gifted camera means a second photo. Nobody is awarded Exposure's frame stats or advancements for a mob's shot.

Code: `mixin/PlayerMobCameraHolderMixin` (the mob as Exposure `CameraHolder` + `CameraOperator`), `compat/PlayerMobCameraBridge` (pickup predicate, gift reaction, equip-on-credit), `compat/PlayerMobPhotoGoal` (viewfinder → shot → print → hand-over → burn; priority 0), `compat/PhotoRequestPolicy`, `discord/PlayerMobPhotoReporter` + `SharedPhotos#queueMobPhotoPost`, `compat/PlayerMobDrops` + `event/StartingBookEvents` (the burn-on-drop exemption).

## PlayerMobs and totems (PR #2982)

PlayerMobs keep their best totem in the offhand, and every Dungeon Totem works on them as on a player: the save, then the curse, Morphing and Zombification included ([PR #2982](https://github.com/bh679/dungeon-train-mc/pull/2982), requires [Dungeon Totems 0.28.0](https://github.com/bh679/dungeontotems-mc/pull/39) and [PlayerMob 0.136.0](https://github.com/bh679/playermob-mc/pull/281)).

- **Hands only.** Only a held totem saves the mob. A mob with a shield keeps blocking until it is below half health, then swaps in its totem, and takes the shield back once above three quarters.
- **Kindest first.** Tier 1 Totem of Undying; 2 Hunger, Melon Diet, Restraint, Blindness, Morphing, Zombification; 3 Void, Feather, Boom, Fire, Slowness, Pacifism; 4 Lonely, Heartbreak, Rage, Weakness, Mining Fatigue, Insomnia; 5 Breathlessness. Totems are never sold; a loving mob gifts a spare, never its best.
- **Breathlessness.** Held only while the mob has air left; once its air runs out it puts the totem away until fully recovered.
- **Rules kept.** Melon Diet: eats only melon. Restraint: opens no chests or barrels. Pacifism: takes no new target.
- **Void Totem.** Lands the mob on the nearest front pad of the train.

Code: `compat/PlayerMobTotemTiers` (tier map), `compat/PlayerMobTotemBridge` (rank, hold rule, observer, rule keeper, mob rescue target). Dungeon Totems' `#dungeontotems:uses_totems` entity tag lists the mobs that use totems; PlayerMob's seam is `compat/PlayerMobTotemHooks`.

## Shared player photos (v0.1128.0)

A photo printed by the Disposable Camera is sent to the relay (losslessly, 640 × 640) and can turn up for other players as a **found photograph** in train loot. Projected (outside-image) photos are never sent, and nothing is sent without the same network consent shared books use.

- **Life of a photo.** A photo can be opened ten times across all players (the photographer's first look does not count), then it is gone. Paying **Tribute** gives it ten more from wherever it is. The relay keeps 10,000 photos; the least recently added or tributed drop off first.
- **Viewer.** Under a found photo: your place among its viewers (`3 / 10`), the Tribute button with its cost, and `X`. Space also closes. Closing burns the photo; paying Tribute burns it in green flames.
- **Your own photo.** Under a photo you just took: Tribute (when offered), `X` and a trash icon. Hovering shows Tribute, Close and Trash. **Trash** burns the photo and takes it back from the pool so no other passenger finds it ([PR #1859](https://github.com/bh679/dungeon-train-mc/pull/1859), v0.1180.0). If it hasn't been sent yet it never is; if it has, the relay retires it (`POST /photos/withdraw`, flag `withdrawn`, [dp-relay #697](https://github.com/bh679/dp-relay/pull/697)), even when the withdraw arrives before the upload. A Free Play photo was never shared, so Trash just burns it.
- **Tribute** costs emeralds: 1 for a photo's first Tribute, one more each time after. Emerald blocks are broken down to pay, with change returned. A Tribute that is the most the player has ever paid (across every world, clean runs only — `stats/<uuid>-tribute.json`) also posts the photo to the passenger log, drawn on the worn paper it had when tributed (tears transparent) with a line saying how many passengers have held it and how close it came to fading ([PR #1798](https://github.com/bh679/dungeon-train-mc/pull/1798)).
- **Wear.** A found photo's paper gets more torn and stained as its views run out; tears cut into the picture.
- **No repeats.** A player is not given a photo they have already opened unless someone else has paid Tribute since. A photographer whose photo was tributed finds it first.
- **For builders.** Put `dungeontrain:random_playerphoto` in a container's contents; it becomes a found photograph when the carriage spawns (the slot is empty if none is available). A `playerphotos` loot prefab (a barrel of photos) is included for testing.
- **Advancements in the viewer.** Opening a photo shows the advancements it earned its photographer as a column of advancement badges down the photo's left side (found photos from the pool, and your own fresh prints; [PR #1930](https://github.com/bh679/dungeon-train-mc/pull/1930), pool field from [dp-relay #744](https://github.com/bh679/dp-relay/pull/744)). Hidden advancements keep their secrets: earned ones show their description, ones you can see but haven't earned show their hint, and ones you haven't found yet show only the icon with `?`. Stored on the photograph as `dt_photo_advancements` (`compat/photo/PhotoAdvancementBadges`; icons resolved on the server). The Tribute / X / trash row sits just below the photo.
- **Live Gallery (website).** [dungeon.training/tributes/](https://dungeon.training/tributes/) hangs every live, tributed photo as a polaroid on three drifting washing lines; scrolling pushes them along and keeps bringing in photos not yet shown. Each print shows the photographer, its total Tribute value in emeralds and the advancements the shot earned its photographer (uploads carry `meta.advancements` since [PR #1923](https://github.com/bh679/dungeon-train-mc/pull/1923); older photos show none). A new Tribute drops into the middle line with a card naming who paid and how much. Relay: cap-less `/tributes/*` routes ([dp-relay #742](https://github.com/bh679/dp-relay/pull/742)); Reject in the explorer removes a photo within a minute.

Code: `compat/photo/` (`SharedPhotos`, `OwnPhotoTribute`, `OwnPhotoTrash`, `PhotoPngCodec`, `TributePayment`, `WornPhotographs`, `PhotoPaperTextures`), `client/PhotoTributeButtons`, `net/OwnPhotoTrashPacket`, `discord/TributePhotoReporter` + `PhotoPaperComposite`, `advancement/GlobalTributeStats`. Relay: `playerphotos.js` in dp-relay.

## Versioning

`mod_version` lives in `gradle.properties`. Follows [SemVer](https://semver.org):

| Change | Example |
|---|---|
| Dev commits on a branch | PATCH (`0.3.1`, `0.3.2`, …) |
| Feature merged via Gate 3 | MINOR, reset PATCH (`0.3.x` → `0.4.0`) |
| Breaking save format | MAJOR (`0.x.x` → `1.0.0`) |

Every MINOR/MAJOR bump gets a `v<version>` tag on the merge commit.

## Books and photos advancement tab (v0.1164.0)

Books and photos have their own advancement tab ([PR #1839](https://github.com/bh679/dungeon-train-mc/pull/1839)). Like the rest of Dungeon Train's advancements, its entries are hidden until you get close, so this section describes how the tab behaves rather than what is on it.

- **What moved.** The book advancements moved here from the Dungeon Train tab. They kept their ids, so progress you already earned (in a world, or banked across worlds) carries over. Nothing on this tab counts toward the Dungeon Train capstone, and the start-again reset leaves it all earned.
- **Camera advancements.** These are earned by what a photo shows and where it was taken, by paying Tribute to photos (your own or someone else's), and by catching a photo a passenger took of you. Exposure's and Exposure: Polaroid's own advancement tabs are removed, though their recipe unlocks are kept.
- **Your photos are kept.** The photo that earns a camera advancement is saved on your computer, on the paper it was printed on, under `dungeontrain/user/advancement-photos/`. Because it is saved locally, it follows the advancement into later worlds.
  - Hovering the earned advancement shows a small print.
  - Clicking it opens the full photo over the advancements screen. A click anywhere puts it away.
- **Collections.** Collections show an album with a slot for everything they ask for. Each slot holds the photo logged for it, or a `???` frame while it is still missing. The album only shows photos that count in the current life: a photo from another world, or from a Free Play run, stays hidden until you take that subject again.
- **Which tab opens.** The advancements screen opens on this tab when a camera, photo or book is in your hand, or you used one in the last 30 seconds. Otherwise it opens on Dungeon Train. Since v0.1164.0 one click always switches tabs; before, a tab could ignore clicks until another tab had been clicked.
- **Biome riding advancements.** These now count every biome the train passes through and ask for more. They were re-issued, so everyone earns them again.
- **Livestream and TV advancements (v0.1256.0).** Going live with the Live Eye, keeping a stream running, and handling the TVs (placed, held and worn) now earn advancements here. So do two photos that need good timing ([PR #1962](https://github.com/bh679/dungeon-train-mc/pull/1962)). The timed ones count unbroken stretches. The lifetime streaming total is kept per player (`livestream_ticks`), and every threshold comes from the advancement JSON, so the advancement editor can retune it. Code: `event/LiveTvAdvancements`, `player/ServerLiveStatus#isSomeoneElseLive`, `compat/photo/PhotoScene` (the emerging-Warden window).

Code:
- `advancement/EnchiridionAdvancements` (tab membership and albums)
- `compat/photo/PhotoAdvancementEvents` and `PhotoSubjects` (what a photo shows)
- `compat/photo/AdvancementPhotoCapture` with `net/EarnedPhotoPacket` (which photo earned what)
- `client/EarnedPhotos`, `EarnedPhotoScreen`, `EarnedPhotoAlbumScreen` and `EarnedPhotoThumbnails`
- `client/DefaultAdvancementsTab`

## Advancement tabs (v0.1195.0)

Dungeon Train's advancements are split into themed tabs: Dungeon Train, Train Explorer, Challenges, Others, The Enchiridion and The Darkroom. They are always in that order, and each has a final advancement. Clicking a final advancement rings in aqua everything it still needs. A finished tab turns gold, and so does the window border while it is selected. Other mods' tabs are hidden by default ([PR #1883](https://github.com/bh679/dungeon-train-mc/pull/1883)). Since v0.1468.0 only Dungeon Train's advancements pop up a card when earned; others still show in chat, and **Other advancement cards** in Options brings their cards back ([PR #2254](https://github.com/bh679/dungeon-train-mc/pull/2254)).

→ [Read more](Feature-Advancements#advancement-tabs-v011950-pr-1883)

## All at Once / The Challenge (v0.1270.0)

Two Challenges-tab advancements for keeping every "do without" challenge at once for a whole life: no apples, melon only, no armor, no broken blocks, no chests, no damage dealt, no ender chest. All at Once is at 100 carriages and The Challenge at 1,000. Breaking any one rule loses both for that life; the individual challenges are unchanged. Clicking either one highlights its rules, in game and in the advancement editor ([PR #1982](https://github.com/bh679/dungeon-train-mc/pull/1982)).

From v0.1311.0, a player still holding every rule gets one melon slice on every 5th flatbed once they are 10 carriages into the life. It drops as they reach the room next to that flatbed, on that flatbed's near half only, once per flatbed per life ([PR #2052](https://github.com/bh679/dungeon-train-mc/pull/2052)).

→ [Read more](Feature-Advancements#all-at-once--the-challenge-v012700-pr-1982)

## Gift your Live Eye to a first-time TV viewer (v0.1303.0)

[PR #2026](https://github.com/bh679/dungeon-train-mc/pull/2026), relay [dp-relay #801](https://github.com/bh679/dp-relay/pull/801).

### The streamer's prompt
When a viewer joins the stream's chat by wearing a TV, their client posts `POST /live/chat/join {uuid, name, eligible}`.
- **`eligible`** means not in Kid mode, Livestreaming on, and no Live Eye carried or worn (`LiveGiftClient#canReceive`).
- **The relay passes a game-only `joins[]` notice to the streamer** only when all of these hold:
  - the viewer is eligible;
  - the viewer isn't banned;
  - the viewer has never streamed (`live_sessions`);
  - the viewer hasn't joined in the last 12 minutes.
- **The streamer sees** "X joins via a TV, they have never had the Live Eye. **[Gift it to them]**". This shows at most once every 12 minutes (`LiveGiftClient.PROMPT_GAP_MS`).

### The offer
Clicking **[Gift it to them]** offers the streamer's own Live Eye (`POST /live/gift`, proved by the stream token).
- The viewer sees "X offers you the livestream. Take the Live Eye? **[Accept] [No]**".
- The offer is silently skipped if the viewer is no longer eligible.

### Accepting
**[Accept]** sends `LiveGiftAcceptPacket` (protocol 133). The viewer's own server then:
- redeems the gift with the relay (`POST /live/gift/claim`, which works once and only for that uuid);
- puts the Live Eye on their head, which starts their stream;
- moves the TV to their inventory.

### A donation, not a copy
- **Redeeming ends the giver's stream.** The stop reason is `gifted`, so the giver's next upload is refused and their Live Eye burns ("The Live Eye moves onto the next streamer").
- **The recipient takes the channel at once.** The minimum time a streamer must hold the channel before anyone can take it over doesn't apply.
- **A void gift expires.** If the giver has already stopped or been replaced, the gift expires.

### Server-side checks
The server repeats the eligibility checks only as a logged anti-cheat backstop; they never show a chat line. Joins and gifts are seq steps beside the chat ring's lines (`ring.events`), so Discord, Twitch and the website never see them.

## `/streamer` in Live chat (v0.1315.0)

Anyone in the Live chat can type `/streamer` (or `!streamer`) to ask who is on air: on the website Live page, in #👁️-live-eye, on Twitch, or in game while connected (streaming, or wearing a TV while someone is live) ([PR #2059](https://github.com/bh679/dungeon-train-mc/pull/2059), relay [dp-relay #815](https://github.com/bh679/dp-relay/pull/815)). The relay answers once, for the whole room, from records it already holds:

> Streamer: Steve · Twitch: steve_plays · Discord: SteveTheBuilder · Live for 1h 23m · Streamed 4 times before · Language: Deutsch (German)

- **Fields:** MC name and on-air time (`live.tenureMs`, so a relog doesn't reset it); Twitch from the claim or the linked account; Discord only if linked with `/dtlink`; past streams from `livestats.streamRuns` (a relog is not a new stream); language from the claim's locale. Missing fields are left out. Nobody live → "Nobody is live right now".
- **Throttle (relay, in memory, per channel):** one answer per 2 min for the room, one per 15 min per person per streamer (website + Discord share the Discord id; Twitch keys on user id; game on uuid). A different streamer clears both; a relog does not. Developers (`LIVE_ADMIN_DISCORD_IDS`, `LIVE_ADMIN_TWITCH_LOGINS`, `LIVE_ADMIN_GAME_UUIDS`) are exempt and start no timer. A throttled ask stays ordinary chat; only the website sender gets a private "Try /streamer again in …".
- **Plumbing:** relay `streamer-command.js` via `live-chat.js` `setCommandHook` (runs after the line joins the ring), answering with an `info` ring line (game read, website, Twitch) plus the Discord webhook. In game it is a client command (`client/live/StreamerCommand`) that sends `/streamer` through `LiveChatBridge.sendCommand`; out of Live chat it does nothing. Old clients render the `info` line as `[Live] Dungeon Train: …`.

## Everything Burrito time and the Fastest Everything Burrito board (v0.1353.0)

Earning **Everything Burrito** records how much play it took, and a Tallyman board ranks the quickest ([PR #2113](https://github.com/bh679/dungeon-train-mc/pull/2113), relay [dp-relay #834](https://github.com/bh679/dp-relay/pull/834)).

| Board | Cover | Heading |
|---|---|---|
| `burrito_fastest` | Fastest Everything Burrito | Who earned Everything Burrito in the least time aboard? |

**The clock is time aboard** (`GlobalPlayerStats.trainTicks`, the "Longest Aboard" counter, already frozen in Free Play, while dead and while AFK). A burrito's time is that counter at the earn minus its value at the last reset. With no reset the baseline is 0, so it counts from the first ride, and players who were already playing get their full history without a backfill. `advancement/BurritoClock` keeps one clock per advancement profile (each difficulty earns its own burrito) and every completion (`ticks`, `earnedAt`, `attempt`, `difficulty`, `modVersion`) in `dungeontrain/stats/<uuid>-burrito.json`.

**Resets.** The "It's Not That Simple" wipe (`/advancement revoke @s everything`) starts a new attempt on the current profile. The Video Tools advancements reset restarts every profile, and the stats reset deletes the file. Known limit: `trainTicks` is not split by difficulty, so a profile that has never been reset also counts time aboard on other difficulties; a reset makes it exact.

**Relay.** A clean burrito earn sends `burritoTicks` and `burritoAttempt` on the existing `/advancements/first-claim`. `burrito-times.js` keeps every completion in `burrito_times`, and the resident board ranks each player's best time, **lowest first** (the one board where lower wins, which is why it is resident rather than a MAX-folded score). Both the in-game book and the website render rows in the order served. The board adds one book to the Stat Room's full set.

## The Fastest Challenge board (v0.1442.0)

A Tallyman board ranks how quickly players earned **The Challenge** ([PR #2223](https://github.com/bh679/dungeon-train-mc/pull/2223), relay [dp-relay #903](https://github.com/bh679/dp-relay/pull/903)).

| Board | Cover | Heading |
|---|---|---|
| `challenge_fastest` | Fastest Challenge | Who earned The Challenge fastest? |

**The clock is that life's time aboard.** The Challenge is a one-life feat, so its time is `PlayerRunState.trainTimeTicks` at the earn: time boarded since the last spawn, frozen while AFK, dead or in Free Play. Unlike the burrito there is no clock file and no attempt number, because the life is the attempt.

**Relay.** A clean earn of The Challenge sends `challengeTicks` on the existing `/advancements/first-claim`. Free Play earns send no claim, and the dev cap is never recorded. `challenge-times.js` keeps every earn in `challenge_times`, and the resident board ranks each player's best time, **lowest first**, like the burrito board. A player earns it once per advancement profile, so a time can only improve on another difficulty or after a profile reset. The board adds one book to the Stat Room's full set (78).

## Luminous Monsters on the train (PR #2520)

15 of the mod's zombie and skeleton variants stand in enemy rooms built for them: `cherry`, `swamp`, `dark`, `savanaledge`, `sav`, `icey`, `minger`, `crimszomb` and `reverent`. Sunken Skeleton is in no room, so it does not appear.

- **Natural spawns follow the train.** A Luminous mob spawns naturally only once the Diff-Level reaches the lowest level a room places it (`event/NaturalSpawnLevelGate`, read from the generated `difficulty/MobEffectOffsets`). A mob in no room never spawns naturally.
- **Miners dig.** A Miner holding a digging tool can break what that tool can harvest, from its first room level, not DT's usual level 50 (`combat/MobDigGoal`, `ToolTiers#minerMayBreak`). No floors, no block entities, no digging with `mobGriefing` off. A Miner with no tool does not dig.

## Digging mobs: what they break (PR #2852)

**Since:** v0.1991.0 ([PR #2852](https://github.com/bh679/dungeon-train-mc/pull/2852))

PlayerMobs, Miners and mobs with a rolled dig tier dig through to a target they have seen (`combat/MobDigGoal`). They no longer mine carpet they could step over or doors they could walk through.

- **Only when there is no way round.** "Stuck" means 2 s with no progress toward the target. Once stuck, the mob asks its navigator for a path. If one reaches the target, the mob is circling or holding range, not stuck, and nothing is dug. The log line is `MobDigGoal walkable path, no dig`.
- **In the way means across the mob's lane.** A cell blocks only if its collision crosses the mob-wide lane down the middle of the cell (`MobDigGoal#blocksLane`). So open doors and trapdoors, and doors passed side-on, are left alone.
- **Wooden doors are opened.** A closed door that opens by hand is opened like a player would (`DoorBlock#setOpen`, inside `MobBreakContext` on carriages). Iron doors are still mined.
- **Carpeted steps are jumped.** A one-block rise with carpet on top and headroom above is a step, so the mob walks at the target and jumps it.
- **Carpet that really blocks is mined.** There are two cases:
  - **Fit check:** standing on the carpet, the mob would not fit under the ceiling over it, but on the bare block it would. A typical case is carpet in a 2-high doorway, which stops a 1.95-tall zombie but not a 1.8-tall PlayerMob. This check runs before the path check, because the navigator plans over carpet as if it were not there.
  - **Fallback:** two stuck windows in a row where the mob did not move (wedged, not circling), or where walking at the gap timed out. Then a carpet in front is mined.
- **Floor is never dug.** Floor is judged by height, so a carriage deck reads correctly on a moving train. The `MobDigGoal start` debug line carries `mobY`, `cellTop` and `targetY` to check this.
- **Known limit:** a mob coming at a door diagonally may still mine the wall beside it, because the travel direction is the main axis only.
- **Drops follow the tool (v0.2138.0, [PR #3012](https://github.com/bh679/dungeon-train-mc/pull/3012)).** A dug block drops only when the mob's tool could harvest it, as for a player, so stone dug bare-handed drops nothing. The drop is rolled with that tool, so Silk Touch and Fortune count. This holds on carriages (`PlayerBlockBreakOff.breakOff` with breaker, tool and drop flag) and off the train. A container's contents still spill. PlayerMob's own train dig of soft fill (`playermob-mc`, `DungeonTrainEnvironment`) is separate and still always drops.

## Creeper Overhaul creepers on the train (PR #2581)

**Since:** v0.1747.0 ([PR #2581](https://github.com/bh679/dungeon-train-mc/pull/2581))

The mod's biome creepers live in their own rooms, which only the grass-floored `pen` carriage draws.

- **Biome Creepers group.** 16 rooms (`contents/biome_creepers.group.json`): one per biome creeper plus a desert temple. Each has one creeper always, a 1:1 creeper cell from its room level +6 and a 1:10 cell from +15. The group is `optIn` with weight 1, included only by `pen`, from level 4, in every band; snowy stays out of the Nether. About 1 room carriage in 72 shows one.
- **Natural spawns follow the train.** A biome creeper spawns naturally only once the Diff-Level reaches its room level (`event/NaturalSpawnLevelGate`), and a biome keeps the vanilla creeper until one of its own unlocks. The vanilla creeper keeps its vanilla model.
- **Enemy groups.** The old `enemies` group is now 7 themed groups (Zombies & Skeletons, Pillagers, Nether, End, Deeper Dark, Spiders & Slimes, Odd ones) sharing one slot of weight 8 (`contents/pools.json`, `train/CarriageContentsPools`). Each group's weight is how common it is with every room open, and locked rooms take their share with them, so adding rooms to a group never makes the group more common. Seeded from each group's room total, every enemy room kept its exact chance (checked over every level and band). A carriage that excludes some groups keeps every other enemy room's chance. The original `creeper` and `creeperdrop` rooms are in Odd ones.
- **Editor.** The in-world Contents menu shows the Enemies slot as a foldable header with its groups indented under it, each showing its share. Plot panels add a line naming the slot or group a template shares, and its share.
- **Miner room.** `minerzombs` joins the enemy box group (full-size rooms). It has no level gate, so miner zombies now start at level 0 and miner skeletons at 3.

## Test controls in the editor

**Since:** v0.1318.0 ([PR #2063](https://github.com/bh679/dungeon-train-mc/pull/2063))

While a test is running (the bottom button reads **Exit Test Mode**), the X editor screen's template pane gets controls for the test itself. None of them change the template.

**Test toolbar.** A second icon row sits under the editing one, above the preview:

| Button | What it does | Command |
|---|---|---|
| Reload | Stands the test up again on the same rolls, re-reading the saved templates, so an edit saved elsewhere shows in place | `/dungeontrain portal test reload` |
| Re-roll the rest | Keeps the template under test as it is and rolls everything around it again (the carriage around contents, the contents in a carriage, the line around a track piece, the frame and ground around a room) | `/dungeontrain portal test reroll others` |
| Re-roll this template | Rolls only the template under test (the old Shift+Reseed) | `/dungeontrain portal test reseed focus` |
| Re-roll everything | Rolls the whole test again (Reseed) | `/dungeontrain portal test reseed` |

**Test settings.** While testing, the data sheet gives way to three rows. Changing one stands the test up again on the same rolls, so the setting is the only thing that differs:

- **Stage**: Auto, or any stage. Auto keeps the old behaviour (the editor's focused stage, or the default palette for a dimensional carriage) until the level or band is moved, then uses the stage play would pick there.
- **Diff level**: Auto (the level a test has always used) or any level. It drives template level gates, contents, loot and mob gear in the test copy. Click +1, Shift/right-click -1, Cmd/Ctrl-click to type, and a blank value means Auto.
- **Band**: Auto or any band of the route, for template phase gates and stage choice.

Each player's settings are kept in memory between tests until the server stops: `/dungeontrain portal test set stage|level|band <value|auto>`. The carriage test commands take `reload` and `reroll others` too (`/dungeontrain editor test reload`). Overrides only apply inside a test stamp (`template/TestGate`), so a live train never sees them.

## Live chat translations

Live chat lines reach players and website viewers in their own language for free, shared by the browsers watching on the [Live page](https://dungeon.training/live/) (relay [PR #1040](https://github.com/bh679/dp-relay/pull/1040), mod [PR #2528](https://github.com/bh679/dungeon-train-mc/pull/2528)).

- **Sharing:** each browser holds at most one language. A language goes to its longest-connected reader, and a spare same-language browser takes a language nobody covers, so a line is translated into a language once. With no browser reading or spare for a language, that language waits.
- **Reading:** a translated line shows only its translation, with a small flag of the language it came from. Hovering the flag shows the original, and clicking the text flips between original and translation, in chat and on the website. Options / Dungeon Train / Stream / Chat translations still offers "Under the original" and "Translation first" ([PR #2535](https://github.com/bh679/dungeon-train-mc/pull/2535)).
- **Your own lines:** a line you sent shows up to 3 flags, then `+N`, for the languages it was translated into. Hovering one shows your line in that language (relay [PR #1045](https://github.com/bh679/dp-relay/pull/1045)).
- **The Live Translations reward:** while it is on, the relay's own translator covers the room instead, and its text replaces any browser's.

The relay's switches and checks are in its README, under Live Translations.

## Translated label in Live Eye chat

A small label shows while translated Live Eye chat lines are on screen, whichever service made the translation.

- **Wording:** "Translated", in the reader's language. A line from Google shows Google's own badge instead, because its rules require the credit: "translated by Google" in game, and "powered by Google Translate" linked to translate.google.com on the website.
- **In game:** just above the top visible chat line (`client/live/LiveChatTranslatedPill`). It fades with a closed chat and follows the scroll position in an open one.
- **Website:** in its own row under the Live page's chat title. It also covers translations made in the reader's browser.
- **Relay:** chat reads carry an optional `translatedBy` for 15 minutes after a room's last translation. Older mods ignore it.

Translators are tried in the relay's `LIVE_TRANSLATE_PROVIDERS` order, each stopping at 90% of its free monthly allowance. Production uses Azure only for now.

Translations can be powered by [Google Translate](https://cloud.google.com/translate): the browser's fallback uses it, and the relay can, though it's off there for now.

THIS SERVICE MAY CONTAIN TRANSLATIONS POWERED BY GOOGLE. GOOGLE DISCLAIMS ALL WARRANTIES RELATED TO THE TRANSLATIONS, EXPRESS OR IMPLIED, INCLUDING ANY WARRANTIES OF ACCURACY, RELIABILITY, AND ANY IMPLIED WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.

## Low storage warning (PR #2592)
Warns before a full drive crashes the game mid-run. Dungeon Train worlds keep growing as the train rides into new terrain.

- **Client** (`client/LowDiskSpaceWarning`): every 30 s, off the render thread, reads free space on the drive holding the game folder. It waits for the loading screen and intro, plus 10 s, so the toast isn't hidden.
  - Under 5 GB: toast + gold chat line, once per drop (re-arms above 6 GB).
  - Under 1 GB: red toast + red chat line, repeated every 2 minutes (clears above 1.5 GB).
- **Dedicated server** (`event/ServerLowDiskSpaceWarning`): same limits on the world's drive; logs a WARN and messages ops (permission 2+).
- Thresholds and cadence live in `util/DiskSpace`. Every warning is also logged, so `/bug` reports carry it.
- **Testing:** `./gradlew runClient -PfakeFreeMB=4000` (low) or `=800` (critical); `runServer` takes the same flag. Dev builds only.

## Smaller saves (PR #2634)
Options → Dungeon Train → Performance → **Smaller saves** (`dropUntouchedWorldGen`, off by default) stops writing overworld terrain no player has changed. Riding back regenerates it from the seed. Measured on one seed and area: 2,643 chunks (17 MB) written with it off, none with it on.

- **Decision** (`worldgen/UntouchedChunkSaves`, called from `mixin/ChunkMapUntouchedSaveSkipMixin` at the head of `ChunkMap#save`). A chunk is still written when:
  - a player changed it (`world/TouchedChunks`: break, place, use a block, explosions, DT-built exit portals and End gateways). The flag is the `CHUNK_TOUCHED` chunk attachment, so it survives restarts.
  - the server is shutting down and a player stood within view distance + 4 chunks when it began to (`ServerStoppingEvent`; players are removed before the worlds save). Autosaves never write untouched terrain, since vanilla writes 20 nearby chunks a tick; after a crash the area regenerates.
  - it is behind spawn, where the cycle is mirrored (`ReverseSlide` grows over time), or it has End islands (End-band terrain is not deterministic inline).
- **Entities** follow the same decision (`mixin/EntityStorageUntouchedSkipMixin`): only tamed and named mobs are written for a dropped chunk, so a regenerated chunk's mobs are not doubled.
- Nothing on disk is deleted; an older saved copy of a chunk is what loads. A regenerated chunk gets its track painted again (`event/TrackChunkEvents`).
- **Debug:** `/dungeontrain debug chunk-saves` shows chunks dropped this session; `chunk-saves touch` marks the current chunk changed.

## Event reminders in chat (PR #2653)
Community events on the [update page](https://dungeon.training/update/) are counted down in chat for every online player: **24 hours, 1 hour and 10 minutes before, and as they start**. Each line has a **Join** link (the event's own `url` and `joinLabel`) and a **Details** link to the update page. The 10-minute and starting-now lines play a soft chime.

- **Source** (`event/upcoming/UpcomingEventsClient`): the server reads `https://dungeon.training/update/events.json` every 15 minutes, the same file the update page and the socials announcer use. It is an anonymous static file, so no consent gate applies. If a read fails, the last good list is kept.
- **Timing** (`event/upcoming/EventCountdown`): each stage is sent once, and only within a short window after its moment (24 h: 30 min, 1 h: 5 min, 10 min: 2 min, now: 10 min). Missed stages are skipped, never sent late. A world that opens 20 hours before an event never says "in 24 hours".
- **Who** (`event/upcoming/EventCountdownTicker`): all online players except Kid mode and anyone who turned off **Options → General → Event reminders** (on by default, PR #2654; synced to the server in `ContentModeSyncPacket`). Nothing is sent while nobody is online, so a world that is still loading keeps its line for the first player in.
- **Older clients:** every line carries its English text as a fallback, so a client on an older Dungeon Train that joins a newer server reads English instead of raw keys. Players whose whole game is older than 0.1817.0 get a plain-text version from the relay through Discord Presence (dp-relay PR #1223, off until switched on).
- **Adding an event** is an `events.json` edit in dp-relay plus `deploy-public-pages.sh`. It then reaches the socials and in-game chat, so check the text first.
- **Testing:** `/dungeontrain debug event-countdown` sends you all four lines for the next event. `./gradlew runClient -PeventsUrl=http://127.0.0.1:<port>/events.json` reads a local file instead (dev builds only).

## Lover perks (PR #2913)

Perks are still test-world only (`PerksGate`). The Lover class's last four perks are built; code lives in `perks/effects/lover/`.

- **Share Hearts** (`share-hearts`): shift + right-click a friend with no food in hand to give them some of your health. A rank costs 1 or 2 health and gives more as it rises. You never go below one heart, and a friend only gets what they are missing. 2-second cooldown per friend.
- **Aura** (`aura`): friends near you get the buffs you choose from a pool of 10. Strength is on to begin with. Points set how many can be on at once (1 at 1 point, 2 at 5, 3 at 8, then one more every 3, all 10 at 29), then add range, then levels. Never applies to you. See [Choosing aura effects](#choosing-aura-effects-pr-3630).
- **Spare Enemies** (`spare-enemies`): a hostile mob you hit below its flee line stops fighting, runs off and vanishes; you get its XP once. Bosses, Wardens, Elder Guardians and player mobs are never spared.
- **Save Ally** (`save-ally`): a friend who dies within range of you is saved like a totem would, once every N minutes. Defers to Tank's totem perk. `/kill` and void deaths are not saved.

"Friend" = another player, a pet owned by a player, or a player mob that likes you (`LoverFriends`).

**Shared aura machinery** (`perks/aura/`): `AuraDef` + `Auras.register` lets another perk (Knight's Debuff Aura) declare its own pool, starting effect, level order, ladder, targets, timings and lang group. What the player has on is kept in `PERK_AURA_PICKS` and in their perk file, so it outlives the life and the world.

## Bonus Blocks perk ([PR #3576](https://github.com/bh679/dungeon-train-mc/pull/3576))

A Builder perk: each drifting carriage gets one Bonus Blocks chest by its door, once per carriage per life. Code lives in `trainperks/builder/BonusBlocks*`.

- **What's in it** ([PR #3796](https://github.com/bh679/dungeon-train-mc/pull/3796)): random full building blocks the carriage does not have, read when the chest fills. Overworld blocks always; Nether and End blocks once you are past the whole first Nether or End band (`BonusBlocksPool`). The lists are the block tags `dungeontrain:bonus_blocks/overworld`, `nether` and `end`.
- **How many:** 3 kinds plus 1 per point. The kinds are fixed per carriage and player, so rejoining does not reroll them.
- **Pays out in:** other players' carriages, newly spawned ones, and your own when they come back.
- **Not in:** a carriage you made this life by placing a Drifting Engine (`BonusBlocksEvents.markMade`). It pays out in your next life.
- **The engine's coal does not matter.**
- **Remembered by name id** (`BonusBlocks.carriageKey`), which a carriage keeps from first spawn through upload and return. Older saves hold relay ids, and those still count.
- **Used on first touch:** `BonusBlocksLedger` holds the shares still waiting. Quitting rebuilds the train, so a chest nobody touched is put out again. One taken from or broken is not.

## Alchemist perks (PR #2917)

Perks are still test-world only (`PerksGate`). Alchemist is a new class (`calchemist`, cyan, between Lover and Warlock); code lives in `perks/effects/alchemist/`, designs in `docs/design/perks-alchemist.md`.

- **Stack Potions** (`stack-potions`): drinkable, splash and lingering potions stack 5 per point (5, 10 ... 50 at 10, 99 from 20), the same rule as Stack Stew and Stackable Book and Quill (Dungeon Perks `StackStamp#sizeForRank`, [PR #3790](https://github.com/bh679/dungeon-train-mc/pull/3790)). Only identical potions stack. A stack-size stamp (as Stackable Book and Quill), plus `ItemStackPotionStackingMixin` so a stamped stack still takes an identical unstamped potion.
- **Standless Brewing** (`standless-brewing`, moved from Warlock): a Brew button beside the recipe book opens your own brewing stand; a chest button goes back. Bottle slots 1 + floor(points / 5) in centred rows of nine; brew time 20 s × 0.9^points; refuel (one fuel) every 5 min × 0.9 per point after the first, up to a full bar. Brews on the server with the screen closed; saved with you (`POCKET_BREWING` attachment); drops on death unless keepInventory. Packet `pocket_brewing_open`, protocol 222.
- **Brewmaster** (`brewmaster`): potions you brew gain levels on the overflow curve at 33⅓% × points (+1 certain at 3), rolled per bottle, at your pocket stand or any brewing stand you last opened. `PotionContentsMergeMixin` folds a repeated effect into its strongest copy, so the potion reads and acts as "Strength II".

Chips can preview their next step several points ahead ("Bottle slots 1 → 2 at 5 points"): `PerkStats.registerStepped`.

## Chest Sense, Debuff Aura and Reroll Trades (PR #2920)

Perks are still test-world only (`PerksGate`). Built to the confirmed designs in `docs/design/perks-unbuilt-designs.md`.

- **Chest Sense** (Hoarder, `chest-sense`): on a timer, every unopened, non-empty chest, trapped chest, barrel, shulker box and vase (vanilla and Deeper Darker's gloomslate pot) within range glows through walls for 15 s, with a chime and a ring of particles out to the range. Range 6 blocks at 1 point, +1 a point (Dungeon Perks 0.33.0, PR #3795); interval 180 s at 1 point, 40 s at 10, 10 s at 40, linear between, then 10 s. Right-clicking a container stamps `dungeontrain:opened` on its block entity (both halves of a double chest), and stamped containers never glow again. Carriage containers are found in Sable plots and their outlines follow the train's render pose. Packet `chest_sense`.
- **Debuff Aura** (Knight, `debuff-aura`): runs on the shared aura machinery (`perks/aura/`, see Lover perks). The player chooses from 4: Weakness, Slowness, Harm (Poison, Wither or Healing, whichever hurts the mob) and Glowing, each with its own range. Weakness is on to begin with. See [Choosing aura effects](#choosing-aura-effects-pr-3630). Each new space enters at 2 blocks and grows a block a point until it matches the others, then +1 to all, then the next space; with all four, +1 to all alternates with a level round. Hits hostile mobs and PlayerMobs that don't like the Knight; neutral mobs only while angry at them; never bosses (Wither, Ender Dragon, Warden, `c:bosses`). Its Weakness also lowers ranged hits (projectiles and their blasts, evoker fangs, guardian beams) by the same 4 damage a level as melee, which vanilla Weakness does not; Weakness from potions stays vanilla (`WeakenedRangedHits`, Dungeon Perks 0.34.0, PR #3798). Aura Wither stops at half a heart (vanilla Poison already does).
- **Reroll Trades** (Trader, `reroll-trades`): a die button on the villager trade screen rolls the villager's trades again at its level, with full stock. Points = rerolls per villager per life; floor(points / 10) are free and used first; paid rerolls cost 1 emerald, doubling each time for that villager. The button shows rerolls left and the price (or FREE) and greys out when you can't pay. Rolls go through `difficulty/VillagerOfferRoll`, the same roll train villagers get at spawn (carriage gear scaling, no Mending). Packets `reroll_trades_status` / `reroll_trades_request`, protocol 223.

When both Restock Villager and Reroll Trades are active, their buttons replace the trade screen's "Trades" heading (`MerchantScreenTradesTitleMixin`).

## Favourite Author (PR #2926, relay #1391)

Perks are still test-world only (`PerksGate`). Archivist tier 2 (`fav-author`), built to its confirmed design in `docs/design/perks-unbuilt-designs.md`. Code in `perks/effects/archivist/follow/`.

- **Following:** players follow other players by name (the Followed Authors menu, opened from the perk card's "Following N (M active)" button), from a community book's vote page, or with the Follow button beside Tribute on a found photo. Follows live on the relay against the player's account (`/follows`), mirrored into a `copyOnDeath` attachment, so they survive deaths and worlds. Following from a book or photo follows the account behind it, not the signature.
- **Slots:** r = active follows; the newest are active, the rest show greyed "Inactive. Needs a point."
- **Share:** a spawned community book is an unread book by an active followed author `15% + 2% × active` of the time (`SharedBookSelector.selectFollowed`, from `AuthorBookPool` catalogues; kid/political filters and per-life dedup still apply). The same share applies to framed photos drawn for the nearest player (`FollowedPhotos`, relay `/photos/followed`). Author-locked library rooms prefer active followed authors within their directory page.
- **Menu rows:** face, name, "K found this life" (per-life attachment `PERK_FOLLOW_FINDS`) or "No more books" (relay `exhausted`), Unfollow. The Follow box autocompletes from players whose books and photos this life found; an unknown name shows in red with Remove. Book counts are never shown.
- **Relay:** follows are read at login and again when the client's network consent arrives (it lands after login), every 5 min, and when the menu opens; no relay traffic while perks are off. Pool rows carry an opaque `authorToken`, never a uuid. Packets `follows_sync` / `follow_request`, protocol 226.

## Enchant Max at the enchanting table (PR #3021)

Perks are still test-world only (`PerksGate`). The table can't reach every enchantment's vanilla max (a book tops out at power 36; Sharpness V needs 45, Thorns III 50), so Enchant Max used to lift Protection but never Sharpness or Thorns. Now a roll on the **highest level the table can reach for that item** climbs by the perk's group bonus (`perks/effects/crafter/EnchantTableReach`).

- **Bookshelves gate it.** Shelf power is summed like vanilla but without vanilla's cap of 15. 16 allows +1, then +1 per 4 more (20 +2, 24 +3, 28 +4, a full 32-shelf ring +5), capped by the perk's bonus. Higher-power modded shelves count by their enchant power.
- **Hint.** While the shelves hold the perk back, the table shows a small bookshelf icon at the top right; hovering says "Add more bookshelves to get perk max enchants" (`gui.dungeontrain.enchant.more_shelves`). The flag rides one extra menu data slot (protocol 230).
- **Groups.** Sculk Smite and Reverberation (melee damage), Lunge (knockback) and Catalysis (Unbreaking) joined the perk groups; they were the only multi-level enchantments in none.
- The anvil cap (vanilla max + bonus) needs no shelves.

## Perks grant command (PR #2932)

Perks are still test-world only (`PerksGate`).

- **Command:** `/dungeontrain perks grant|revoke <targets> everything|only <perk>|class <class> [levels]`, shaped like `/advancement grant`. A grant raises built perks to at least `levels` (default 1) and never lowers one; a revoke locks them. Coming soon perks are never covered. Code: `command/PerkGrantCommand`, rules in `perks/PerkGrants`.
- **Free Play only:** each target goes Free Play before anything changes (cause "Perks were unlocked with a command."). Needs permission 2, and tab completion only shows it once the run is Free Play (`command/PerksCommandVisibility` + `mixin/CommandsSendTreeMixin`; trees are re-sent when Free Play starts).
- **Free Play perk save:** Free Play unlocks save to their own partition beside the profile (`<key>_freeplay` in the perk profile file), never to the real one. A Free Play run starts from the higher of the two, and going Free Play mid-run loads it within a second (`PerkLifecycle` 1 s check). A revoke in Free Play only lasts in that world for perks the real save holds.
- **P key:** opens the perks menu even in a world opened to LAN, where vanilla's Social Interactions (also P) used to win.

## Engine Star layouts and the 3D editor (PR #2990)

Perks are still test-world only (`PerksGate`). The 3D Engine Star (the cosmic apple's perk view) now has a chosen shape and alternatives.

- **Default layout:** tree.json holds "bands by playstyle": thinkers and talkers up top, makers round the middle, fighters below. It is linked, so the 2D perks menu, the sky constellation and the nap sky follow it.
- **Star layout option:** Options > Dungeon Train > Train > Star layout, shown only where perks are on. Default, Petals, Even sphere, Dome, Steps or Wave, with a small turning preview (the ▼ button). Saved per client (`ClientDisplayConfig` `perks.starLayout`); only the player's own 3D view changes. Alternatives: `assets/dungeontrain/engine_star/layouts.json`, read by `client/enginestar/EngineStarLayouts`.
- **Lift and own 3D place:** a perk may carry `lift` (height on top of its class tilt) and `at3d` (`[east, up, south]`, its 3D place outright). Only the Engine Star reads them; the 2D editor's Save and site drafts keep them.
- **Lines:** the Engine Star draws dashed (cross) links like solid ones, since both carry cosmic points; the dash only matters to unlock points, which the 2D menu shows.
- **3D editor:** `python3 scripts/perks/editor/serve.py`, then `/dungeontrain/perks/3d/`. Draws the star exactly as the game does (`layout.js` is held to `EngineStarLayout` by a shared golden), with a Unity-style move gizmo, move without children (Shift), move relative to centre (Cmd), a Tier 1 ring tool, and the six layouts (alternatives view-only). Save writes only the moved stars and regenerates the nap sky. Layout designs: `scripts/perks/editor/engine-star/gen-presets.mjs` (`--check` in CI).

## Look inside shulkers at the Riding Trader (PR #3205, relay #1467)

At a Riding Trader, any shulker box or bundle on offer can be opened and looked through, read-only.

- **Listings (Buy pane):** in a listing's detail view, click the shulker in the result slot. The pane becomes a 3×9 grid in the box's true slot order (empty slots stay empty). Every item shows its full tooltip: enchantments, attack damage and speed, durability, AIS stats.
- **Offers made to you (Sell pane):** click an offer row on one of your listings to open it. The view shows the buyer's card, every offered stack as the real item, Accept/Reject (for offers shown this visit, as before) and Back. Any shulker in the offer opens in the same grid.
- **Nested boxes:** a shulker inside a shulker opens with a click. A breadcrumb ("Red Shulker Box > Purple…") and Back/Done step out; Esc steps out one level at a time.
- **Nothing can be taken:** the grid is drawn, not made of slots, so clicks, drags and number keys do nothing. While it covers the Buy pane, the payment slots are hidden and shift-clicks from the inventory are ignored.
- **How offers reach the client:** the `SELECT_OFFER` action makes the server read the relay's `/market/offer-items`, which answers only the listing's seller (anyone else gets `not_yours`; held offers stay hidden). The stacks travel in the trader window's state as `offerSel` (`ConsignmentView.OfferDetail`). If the state would be too large, or the relay is older, the detail view falls back to icons. Protocol 242.
- Code: `client/consign/ContainerPreview`, `trader/consign/PeekContents`, `SellPane#drawOfferDetail`.

## Riding Trader deliveries use the backpack (PR #3236)

Items a Riding Trader deal hands over on the spot (your purchase, an accepted offer's payment, a withdrawn offer, a cancelled listing) go into the inventory first, then into empty **unlocked** Edible Backpack slots (a closed panel still counts), and only then fall at the player's feet.

- **Room:** `MarketGive.freeSlots` counts empty main-inventory slots plus empty unlocked backpack slots, so a lot is claimed from the relay only when one of those has space.
- **No room anywhere:** the lot stays in the Collect box as before, and a gray chat line says so (`chat.dungeontrain.broker.left_with_trader`). The Collect button keeps its in-window "Make room" message instead.
- **Creative:** deliveries fill the inventory directly, not through `Inventory.add`, which in creative deletes a stack that doesn't fit.
- Refunds and emerald change overflow into the backpack the same way.
- Code: `compat/BackpackRoom`, `market/MarketGive`, `market/MarketDelivery#leftForLackOfRoom`, `market/MarketService#tellLeft`.

## Persuade Enemy and perk second screens (PR #3354)

Perks are still test-world only (`PerksGate`).

- **Persuade Enemy** (`persuade-enemy`, Trader tier 2): right click an enemy with something it likes and it stops targeting and hurting that player for (10 + 5 × points) s × √(10 ÷ hearts left). One item is used up. Hitting it ends it, another gift restarts it, and other players aren't covered. Never the Ender Dragon, the Wither, PlayerMobs or Echoes.
- **Gifts are tags:** `dungeontrain:persuade/<group>` as an entity type tag (who) and an item tag (what they take). A new group also needs a name in `PersuadeGifts.GROUP_NAMES` and a face in `client/perks/MobFaces`.
- **A lit creeper** that takes a gift puts its fuse out.
- **Second screens:** a perk can have a button at the right end of its card's stat row that swaps the details for a fuller screen. Back, Esc or picking another perk returns. Persuade Enemy shows a face per kind of enemy (hover for its gifts); Throwables shows a large icon per throwable with what it does and how much.
- **Adding one:** implement `client/perks/PerkPane` and list it in `PerkPane.Panes`.
- Code: `perks/effects/trader/PersuadeEnemy*`, `PersuadeGifts`, `client/perks/PerkPaneHost`, `PersuadeGiftsPane`, `ThrowablesPane`.

### More second screens and aura icons (PR #3369)

[PR #3369](https://github.com/bh679/dungeon-train-mc/pull/3369) adds five more screens:

- **Enchant Max, Enchant Bonus:** the 11 groups of enchantments and the levels each one gains. Point at a group to list its enchantments; Enchant Max shows each one's old and new maximum.
- **Good Gifter:** the chance to tame a cat with each kind of offer. Offers that aren't open yet say at how many points they open. Friendliness adds its own separate roll, which isn't counted here.
- **Aura, Debuff Aura:** these screens were removed in PR #3630, as the card itself now shows every effect. Aura keeps its Helps screen.

**Aura cards** show every effect the aura has. See [Choosing aura effects](#choosing-aura-effects-pr-3630).

- Code: `client/perks/EnchantGroupsPane`, `GoodGifterPane`, `AuraChips`, and `PaneCells` (the drawing they share). Hover boxes go through `HoverBox`.

### Choosing aura effects (PR #3630)

Aura (Lover) and Debuff Aura (Knight) no longer draw effects at random. Every effect is on the perk's card, and the player clicks the ones they want.

- **On and off:** an effect that is on has a green background. One that is off has none, and its icon is dark. The count at the right ("2 of 3") is gold while there is room for more.
- **How many:** the points decide. Debuff Aura has 1, 2, 3 and all 4 at 1, 3, 6 and 10 points; Aura's steps are listed under Lover perks.
- **When full:** turning one on turns the oldest off. Pointing at one that is off fades the one that would go.
- **Range:** follows the order they were turned on. The longest on reaches furthest. Glowing grows like the others.
- **Levels:** go round in a fixed order, whether an effect is on or not. Debuff Aura: Weakness, Slowness, Harm. Aura: Strength, Resistance, Absorption, Regeneration, Speed, Haste, Jump Boost, Slow Falling. Glowing, Fire Resistance and Water Breathing never gain levels.
- **Kept:** choices carry over to the next life and to new worlds, and can be changed on the death menu. Echoes carry the choices of the player they came from. Lives and echoes from before this keep the effects they had on.
- **Small windows:** boxes show the icon alone; point at one for its name and range.

Code (Dungeon Perks 0.26.0): `perks/aura/AuraPicks` (the click rules), `AuraTicker` (gives the effects), `client/perks/AuraChips` (the card). The server checks each click and works out the limit itself.

## Dungeon Chest slot labels (PR #3350)

[PR #3350](https://github.com/bh679/dungeon-train-mc/pull/3350). Hovering an empty slot in the Dungeon Chest shows a one or two word label for what goes there: Helmet, Chestplate, Leggings, Boots, Weapon, Pickaxe, Shovel, Hoe, one for each key, and Emeralds.

- A filled slot keeps its normal item tooltip.
- No label shows while the cursor is carrying an item, or over the player's own inventory slots.

Code: `DungeonChestSlots#labelKey` and `DungeonChestScreen#renderTooltip`. Text keys: `gui.dungeontrain.dungeon_chest.slot.*`, in every locale.

## Throwables: clay, nether bricks and wither skulls (PR #3365)

Perks are still test-world only (`PerksGate`). Three more throws for Warlock's Throwables perk, each on top of its usual damage.

- **Clay ball:** Mining Fatigue II for the perk's effect time.
- **Nether brick** (the item): Blindness for the effect time. A blinded mob drops its target and can't take one more than 3 blocks away, then chases again after. Bosses are hurt but not blinded. Only this perk's blindness does it (`BlindedMobs`).
- **Wither skeleton skull:** explodes like the fire charge, breaks blocks (train carriages too), and gives Wither II for 10 s to everything the blast reaches, the thrower included (`BlastReach`). Used on a block, it is placed as normal.
- **Card icons:** `PerkStats.registerStatIcon` swaps a stat's word for an item on one perk's card; pointing at the chip names it. `PerkPane#detailsIcons` gives each of the card's leading icons its own hover (`HoverBox`).

## Dungeon Chest is always in its place (PR #3367)

[PR #3367](https://github.com/bh679/dungeon-train-mc/pull/3367). Each time a saved room that should have a Dungeon Chest appears, a missing chest is put back in its usual place.

- **Something in the way:** the block moves to the nearest good spot in the room with its contents intact. Doors, beds and tall plants move whole.
- **Chest already elsewhere in the room:** it stays there, and no second one is added.
- **No empty space to move a block to:** nothing is moved, the chest is not added, and the log gets a warning.

## Eating Speed replaces Sprint Hunger (PR #3371)

[PR #3371](https://github.com/bh679/dungeon-train-mc/pull/3371). Perks are still test-world only (`PerksGate`).

- **Eating Speed** is now a Speedster tier 2 perk, on Sprint Hunger's old star. Its id (`cooking-time`), numbers and any points in it are unchanged. Code: `perks/effects/speedster/EatingSpeed`.
- **Sprint Hunger** is removed. Points spent on it come back when the player next joins (`PerkRetired`).
- **Cooking Time** (`cook-time`) now opens from Healing or Craft Level Stats. Its line to Eating Speed is dashed.

## Summon Mob and the Convert Mob swap (PR #3370)

Perks are still test-world only (`PerksGate`). Summon Mob (Warlock, `summon-mob`, tier 3) replaces Teleport Player; points spent there come back. Convert Mob moved to tier 2. Code lives in `minion/`.

- **Summoning:** place a mob or player head without sneaking. A player head with a profile gives a minion with that skin and name; every other minion gets a generated name. Sneak to place the head as a block. Dragon heads, Peaceful and a skull on soul sand also stay blocks.
- **Limit:** one minion per active point. Past that, or when points are lost, the oldest goes. One second between summons. All go when the owner dies.
- **Following:** `MinionKeeper` tracks each live minion directly, brings them along the train, through dimensions and long teleports, and saves them over logout. Distances are in `MinionFollowMath` (Convert Mob has its own, without teleporting).
- **Fighting:** minions join the owner's fights. Owner and minions can't hurt each other, and the owner's shots and throws pass through them. Gear is rolled for the train level and never drops.
- **Network:** `PROTOCOL_VERSION` 255, so client and server must match.

## Flower tributes in Live chat (v0.2476.0)

When the Live chat tells of a viewer's death, the in-game line ends with an invitation, such as "Plant a flower to honour them" ([PR #3398](https://github.com/bh679/dungeon-train-mc/pull/3398), relay [dp-relay #1529](https://github.com/bh679/dp-relay/pull/1529)).

1. Plant a flower with a TV or Live Eye on and the Live chat connected.
2. Chat asks "Who do you plant this for?", with everyone whose death it told in the last 5 minutes as a clickable name (newest first, at most 8, never yourself).
3. Click a name. Everyone in the room sees one line, such as "Alice offered an Allium to pay respects to Steve". It also goes to the website, Discord and Twitch.

- **What counts:** any small or tall flower, modded ones included, planted or potted (block tag `dungeontrain:tribute_flowers`). Saplings, leaves and flowers grown with bone meal don't.
- **Limits:** a new flower replaces the last question, names stay clickable for 2 minutes, and each death can be honoured once per player.
- **Words:** the relay picks them at random, and each game shows the sentence in its own language. Older versions show it in English.
- **Off switch:** the relay's death-lines switch on the Socials page turns tributes off too.
- **Ride photo (v0.2517.0, [PR #3439](https://github.com/bh679/dungeon-train-mc/pull/3439)):** once the relay confirms the tribute and you close chat, the game takes a ride photo of you and the flower, tagged `tribute` in the gallery. The usual rules apply: one per cooldown, enough light, and only within about 15 seconds. The death screen's lives and community pages prefer these photos. Code: `SnapshotTag.TRIBUTE`, `SnapshotCamera`, `RideSnapshotDirector.cue`.

Code: `event/FlowerTributeEvents`, `client/live/LiveHonourChat`, `client/live/LiveRecentDeaths`, and `live-chat-honour.js` on the relay.

## Community event reminders: 12 hours, Kid mode, kids/adults tag (v0.2534.0)

[PR #3455](https://github.com/bh679/dungeon-train-mc/pull/3455). The game reads the update page's `events.json` and says each event in chat 24 hours, **12 hours**, 1 hour and 10 minutes before, and when it starts. Each line is said once, and only during its own window.

- **Who hears them:** everyone, Kid mode included, except players who turn off **Options > Dungeon Train > Event reminders**.
- **Tag an event:** `"audience": "kids"` or `"audience": "adults"` in `events.json`. No tag means both. A word the game doesn't know counts as adults, so a typo never reaches a kid. The tag covers in-game lines only; the update page, Discord and socials show every event.
- **Older versions:** the relay sends the same lines through the player's Discord thread to builds that can't say them (`event-countdown.js`, cutoff `AUDIENCE_SINCE` = 0.2534.0). Builds 0.1817.0 to 0.2533.0 ignore the tag and leave Kid players out, so the relay tells those Kid players itself.
- **Login report:** the world-info report now waits up to 10 seconds for the player's own Adult/Kid setting instead of sending the fallback (`discord/PendingWorldInfo`). Before this, nearly every report read "kid".

Code: `event/upcoming/UpcomingEvent` (`Audience`), `event/upcoming/EventCountdownTicker`, `discord/WorldInfoReporter`.

## Riding Traders hide at night (PR #3492)

Riding Traders use the wandering trader's night cover: at night they drink a Potion of Invisibility (held in their crossed arms, with the vanilla drinking and disappearing sounds), and at dawn they drink a bucket of milk and reappear. Their coat, kit and Edible Backpack are hidden while they're invisible, and the market screen still opens if you right-click them. They don't swap their held item (idle book and emerald, or a waiting market item) while drinking, so the drink is never cut short. As with vanilla, there is no night in the Nether or the End.

## Socials: choose which platforms you appear on (PR #3495)

[PR #3495](https://github.com/bh679/dungeon-train-mc/pull/3495), relay [dp-relay #1605](https://github.com/bh679/dp-relay/pull/1605) and [#1606](https://github.com/bh679/dp-relay/pull/1606). **Options → Dungeon Train... → Account → Socials** has a switch per platform, all on by default.

| Platform | Streams | Posts |
|---|---|---|
| Twitch, Kick | yes | |
| YouTube, Facebook, Instagram, TikTok | yes | yes |
| Threads, Bluesky, Discord | | yes |

- **Streams** is our live broadcast there. **Posts** is everything else: stories, Reels, photos, deaths, Discord live alerts, and clips cut from a stream later.
- **Public posts** is the master switch for Posts only. Streams keep their own switches.
- A platform with everything off fades. Its icon still opens our page there.
- The Stream tab's **Where you stream** line lists where the stream goes; **Choose...** opens Socials.
- Switching a platform off mid-stream applies within about a minute, and every platform's stream drops for a few seconds.
- **Off wins across computers.** The relay holds the choices, and the game takes over any that are off there. Turning one back on needs proof of the Minecraft account (`SwitchSync`); without it the switch goes back to OFF with a message.
- **Two streamers live:** one video feeds every platform, so if one of them is off somewhere we send to, our channels show only the other.
- **Daily Reel:** anyone with a Reel platform off is left out. If that leaves under 5 good shots, the day becomes one cut per group of platforms.
- Not covered: posts already up, dungeon.training, and in-game TVs.

Code: `client/social/SocialPlatform`, `SocialSwitches`, `SwitchSync`, `PublicPostsRelay`, `client/SocialPlatformRow`; relay `public-posts.js`, `daily-reel-cuts.js`.

## Dungeon Chest sets and gear prices (PR #3524)

[PR #3524](https://github.com/bh679/dungeon-train-mc/pull/3524). Perks are still test-world only (`PerksGate`).

- **Sets:** the Dungeon Chest holds sets of 9 gear slots, one per page. Emeralds and keys are shared by every set. You start with one; the rest cost 250, 1,000, 15,000 and 150,000 banked emeralds, in order.
- **Next set:** only one locked set shows at a time, once your last set is full or the bank covers its price.
- **Free level:** goes by what a villager values the gear at undamaged, never where it was found: `20 × ln(1 + emeralds / 10)`. Worth 25 is free at level 25, 1,000 at 92, 10,000 at 138 ([PR #3555](https://github.com/bh679/dungeon-train-mc/pull/3555)).
- **Taking it early** costs that value less the material's discount at level 0, times the share of the levels still to go to the power of 4: about a third of the starting price a quarter of the way there, a sixteenth halfway. At least 1 emerald until it is free ([PR #3570](https://github.com/bh679/dungeon-train-mc/pull/3570)).
- **Discounts** ([PR #3578](https://github.com/bh679/dungeon-train-mc/pull/3578)): wood and leather 80%; stone, copper and turtle helmets 70%; gold and chainmail 65%; iron, bows and crossbows 60%; diamond and tridents 50%; netherite, maces, shields and anything else 40%. The free level ignores them (`DungeonChestDiscounts`).
- **Elytra** can't be stored. One already in a chest can be taken out.
- **Always free:** arrows, totems, keys, emeralds, and anything put in during this life, something paid for included. So putting it back does not return the payment ([PR #3528](https://github.com/bh679/dungeon-train-mc/pull/3528)).
- **Short numbers:** a price or emerald count over 999 is drawn short on its slot (4k) and in full in its tooltip.
- **Confirmation:** a price over 5% of the bank is asked about first.
- **Bows, crossbows, spears, tridents, maces and shields** cost more the stronger they are, since [PR #3532](https://github.com/bh679/dungeon-train-mc/pull/3532) (see "Gear priced by its stats").

Code: `block/dungeonchest/DungeonChestLevels`, `DungeonChestMenu`, `client/dungeonchest/DungeonChestScreen`.

## Tribute rooms you find on the train

A dimensional carriage that rolls a tribute room can stand another player's (since v0.2649.0). Look, don't touch: nothing in it can be taken, and its chests are always empty.

- **Whose rooms:** players signed in to their Minecraft account, with internet features on. A player on their own meets a stranger's room 3 times in 4. On a server, each room saved there counts one share against the strangers' three.
- **Same difficulty:** a room built on Hard is met on Hard, and a Free Play room in Free Play.
- **Checked first:** signs, books and item names are read, and each photo is approved, before anyone sees them.
- **Keep yours private:** Options > Dungeon Train > General > **Share My Tribute Room** (on by default).
- **Explosions do nothing to a tribute room**, yours or anyone's: its blocks, chests and decorations stay ([PR #3776](https://github.com/bh679/dungeon-train-mc/pull/3776)).
- **Building past the edge:** only the room's own box is saved, 8 blocks up from the grass. Blocks still go down past it, and the room's borders turn red for the builder until 3 seconds after the last one ([PR #3794](https://github.com/bh679/dungeon-train-mc/pull/3794)).

Code: `event/TributeRoomGuard`, `portal/tribute/FoundTributeRooms`, `FoundRoomLock`, `TributeRoomPlacement`, `TributeRecap`; relay `tribute-rooms.js`, `tribute-room-clean.js`.

## Tribute Chest: "Available from carriage X"

Hovering an item in the Tribute Chest shows, under its name, the first carriage whose Tribute Vault pays it out without a Trial Key. A vault's keyless cap is 50 emeralds plus 2 per 5 carriages from spawn, so the line shows the first 5-carriage step whose cap covers one of that item (a shulker box or bundle counts its contents). Items worth 50 emeralds or less get no line: every vault pays them.

- **Server side:** `tribute/TributeChestMenu#broadcastChanges` works out each slot with `TributeVaultPayout.keylessCarriage(TributeChests.unitValue(stack))` whenever the chest's items change and sends `TributeChestAvailabilityPacket` (protocol 269). The chest uses vanilla's 9x3 screen, so it can't carry the numbers as menu data slots.
- **Client side:** `client/TributeChestAvailabilityTooltip` adds the grey line on the Tribute Chest screen (matched by title) for the chest's own slots.

Added in PR #3582 (v0.2654.0).

## Tribute Vault: how much comes out

[PR #3786](https://github.com/bh679/dungeon-train-mc/pull/3786). An empty hand gets 1 or 2 stacks, a Trial Key 3 or 4, each a different item and never two stacks of the same one. The value cap still applies, so fewer can come out.

- **A key always pays an item that needed it**, and is refused when nothing in the chest does.
- **Code:** `tribute/TributeVaultPayout.draw` picks the stacks first, then fills them up to the cap.

## Empty chest note: your items are on another difficulty (PR #3757)

[PR #3757](https://github.com/bh679/dungeon-train-mc/pull/3757). Each difficulty keeps its own Dungeon Chest and Tribute Chest, so they look wiped after a switch. An empty one now shows a note above it naming the difficulties where that same chest holds something.

- **When:** only while the chest's own slots are empty; it goes as soon as an item goes in. Banked emeralds count as something in the Dungeon Chest. No note in Free Play or test worlds.
- **Server side:** `tribute/OtherDifficultyChestHint` reads the other difficulties' files when the chest opens and never writes them. A file it can't read counts as empty.
- **Client side:** `client/OtherDifficultyChestHintClient` draws it in `ContainerScreenEvent.Render.Background`. Chest screens do not fire `ScreenEvent.BackgroundRendered`.
