# Rags: game design document

Dec 17, 2026 · @Mr.Salmi

## Pitch and drive

Rags is a top-down pixel-art stealth and settlement game for mobile: a ruined smith sneaks through five towns in disguise to break the Ledger, a debt guild that owns his children and half the valley, while his hidden camp in the woods grows into a free town of its own.

**What the player wants, in order of time:**

- **This trip:** get in, steal or rescue, get out without being caught.
- **This week:** feed, house and protect the people you freed, and grow your settlement.
- **This playthrough:** free your two children, break the Ledger in all five towns, and reach one of three endings.
- **Across playthroughs:** a different valley each new game, new starting characters and unlocks.

**The Ledger** is a guild of debt collectors run by **Varro the Collector**. Anyone written in its books, for a debt real or invented, can be made to work for it until the debt is paid, and the debt never shrinks. Each town has a Ledger House holding that town’s book. Burn the book and the town is free.

**The one core mechanic** is sneaking in disguise past people who see in cones. Everything else (family skills, the Hermit, the settlement, seasons, events) gives you different ways to use it.

## Story

**Setting:** Ashvale, a fictional river valley, a sun-warmed land of walled towns and date groves, with a coast to the north, mountains to the south and forest in between. Every town has its market, bathhouse and town hall. The Ledger has slowly bought the officials of all five towns.

### Characters

| Name | Who | Role in play |
| --- | --- | --- |
| Bram | The father, a blacksmith, 45. Fell into debt when the Ledger raised his forge rent tenfold. | First playable character |
| Lina | His daughter, 17. Taken to work in the Ledger House of their home town. Taught herself to read there. | Freed in Act 1, playable after |
| Teo | His son, 14. Sold on to work in another town. Talks his way out of anything. | Freed in Act 3, playable after |
| Varro the Collector | Head of the Ledger. Never seen in public. Lives in Highseat. | The villain |
| Judge Aldous | An old judge exiled for ruling against the Ledger. Lives hidden in a cave in your woods. | Your secret helper (the Hermit) |
| Old Mags | Widow who runs the beggars’ camp outside Palmbrook and fences stolen goods. | Your first trader and quest giver |

### Prologue: the animated intro

A 2 to 3 minute scene before Act 1 shows how Bram lost everything. It plays in the game’s own pixel art: characters walk, gesture and react on their own, the camera pans, and speech appears in dialogue boxes. The player only taps to move to the next line. It can be skipped, and replayed from the menu.

**New character: Reeve Halden**, the ruler of Bram’s home town. Once fair, now bought by the Ledger. He enforces its debts in exchange for a share. Appears again in Act 1 as the official you must get past.

**Backstory in the scene:** two winters ago Bram’s wife fell ill. He borrowed from the Ledger to pay for medicine. She died anyway, and the debt kept growing.

| Scene | What happens on screen | Key lines (tap to continue) |
| --- | --- | --- |
| 1. Morning at the forge | The home town at sunrise. Bram hammers a horseshoe, sparks fly. Lina sweeps the yard, Teo plays with their dog Pip. Warm colours, birds, a quiet tune of hammer strikes. | Teo: “Father, can Pip have the scraps?” Bram: “After the work is done.” |
| 2. The Reeve arrives | The music stops. Reeve Halden walks up the street with four guards and a Ledger clerk carrying a big book. Neighbours close their shutters. | Halden: “Bram the smith. The Ledger says you owe it 400 silver.” Bram: “I borrowed 40, for her medicine.” |
| 3. The debt | The clerk opens the book and runs a finger down the page. Halden shrugs. | Clerk: “Interest, and the cost of collecting it.” Halden: “Pay today, or the Ledger takes what you have.” |
| 4. Bram resists | Bram steps between the guards and his children, hammer still in hand. Two guards grab him, a third knocks the hammer away. Bram is forced to his knees. | Bram: “You will not touch them.” Halden: “I will not. The Ledger will.” |
| 5. Taken | The guards lead Lina towards the Ledger House and put Teo on a cart bound for another town, sold on as a worker. The clerk nails a notice on the forge door. Pip barks, then runs off into the alleys. | Lina: “Father!” Teo: “I’ll come back, I promise!” Clerk: “The forge now belongs to the Ledger.” |
| 6. Thrown out | Night, rain. Guards drag Bram through the town gate and leave him in the mud outside the walls. The gate shuts. He lies still, then gets up. | Guard: “Debtors with nothing sleep outside.” |
| 7. The beggars’ camp | Dawn. Bram stumbles into the beggars’ camp, the edge of the Warren. Thieves and beggars watch him. An old woman by a fire looks up: Old Mags. | Old Mags: “Lost everything to the Ledger, did you? Sit. Eat. Then we talk.” |
| 8. Title | The camera pulls back over the valley. The title appears: **RAGS**. Act 1 begins with control handed to the player. | none |

**Hooks planted for later:**

- Pip the dog can be found again as a stray in a road encounter, and becomes your first guard dog.
- The notice on the forge door is the first Ledger paper Lina reads once freed, and it reveals that the debt was forged (a reason to steal “The Ledger’s Code”).
- Bram’s forge can be bought back after the home town is freed, as a second workshop.

**Bram’s home town is picked at random** each new game, from Palmbrook, Saltreach, Ironcrag and Gildmere (never Highseat, the capital). It becomes the Act 1 town: the Ledger’s grip there is lowered to light, Lina is held in its Ledger House, and Teo has been sent to the neighbouring town that attacks you at the end of Act 2. When Act 1 starts, its map is already partly uncovered: only the places a working smith would have known.

| Already known at the start | Still unknown (fog) |
| --- | --- |
| Forge Street and his old forge (now sealed by the Ledger) | Inside the Ledger House |
| The market square and the well | Reeve Halden’s residence and the upper quarter |
| The main gate and the road to the woods | The drains and cellars (Lina’s routes) |
| The bathhouse and the baker’s lane | Rooftop routes and climbing spots |
| Neighbours’ houses on his street | The guard barracks and the back alleys behind it |

Knowing the town is an advantage, but it cuts both ways: on Forge Street everyone knows Bram’s face, so his recognition starts high there.

### Five acts

1. **Act 1, the Warren (tutorial).** Bram lives in the beggars’ camp with Old Mags and the mentors. Through small Warren jobs in the home town he learns disguise, sneaking, crafting and selling. He cannot free anyone yet. The act ends when Mags sends him into the woods to find the one man who knows how the Ledger House works.
2. **Act 2, the home town.** Bram finds Judge Aldous in the woods, and with his help rescues Lina first. Nobody comes after them: to the Ledger she was a nobody who helped the maids. The Judge gives them his old cabin in the woods as a base. Father and daughter then plan the real blow: they free the home town’s prisoners and burn its book, the first town freed. At the end of the act, the Ledger of a neighbouring town hears what happened and its enforcers attack the cabin at night and burn it. Everyone flees to **Hollowford**, a coastal town the Ledger ruined and emptied years ago.
3. **Act 3, Hollowford rising.** The family, the Judge and the freed villagers rebuild Hollowford: the town builder starts here. The neighbouring town that burned the cabin keeps sending raiders, and it is also where Teo has been held since the prologue; his letters, read by Lina, bring clues. Burning its book stops the raids and frees Teo, so it is the act’s goal. The act ends when it is free (two towns free) and Teo is home.
4. **Act 4, the strike back.** The last two towns open, in any order, now with all three family members playable. When the third town falls, Varro himself takes notice: a large raid hits Hollowford and Auntie Rosa is kidnapped, the one raid in the game that takes a main villager. There is no time limit: the kitchen keeps running without her bonus and morale dips a little, and getting her back is the act’s main thread, done whenever you are ready. The act ends when all four towns are free.
5. **Act 5, Highseat.** The capital and Ledger headquarters. The final heist needs all three family members at once: Lina reads the master ledger, Teo keeps the clerks talking, Bram breaks the vault. What happens to Varro depends on how you played (Endings).

## Game loops

The game runs on one loop at three speeds: a trip takes 5 to 15 minutes, a settlement week about an hour, the whole story 15 to 25 hours.

*Diagram: Each trip feeds the settlement, and the settlement makes the next trip possible (the main game loop · 6 steps)*

The trip (top row and the drop on the right) is the stealth game; the bottom row is the settlement game. Each feeds the other: loot and people from trips build the settlement, and the settlement’s tools, disguises, food and family skills make harder trips possible.

## The family and villagers

Each family member opens a whole kind of route that tools cannot replace, and setbacks regularly take one of them out of play so you must use the others.

### Family skills

| Character | Signature skill (only they can) | Other strengths | Weakness |
| --- | --- | --- | --- |
| Bram | **Carry** a person or a strongbox. Most prisoners are beaten or sick and cannot walk. | Break chains and rusted grates, force a lock (loud), forge tools, move heavy carts and crates to open or block a path | Slow, loud footsteps, recognised fastest |
| Lina | **Crawl** through drains, vents and gaps, a hidden route network in every town. **Read** Ledger papers, coded notes and maps. | Pickpocket keys and coins, silent steps, climbs ladders and low roofs | Cannot carry, panics in the dark without a lantern |
| Teo | **Calm dogs.** Guard dogs smell through any disguise. | Bluff past a guard once per area, reset one NPC’s suspicion, better prices with traders, distract with chatter | Small, cannot force anything, gets lost in big crowds (moves slower in festivals) |

### Taking them along

- You control one character. One companion can come, toggled between **Follow** and **Wait here**. Tap the portrait to switch control.
- The third family member stays at the settlement and gives a bonus there (Bram: forge works twice as fast; Lina: teaches reading, +morale; Teo: trade prices +10%).
- Two-person plays: one waits as a lookout (shows cones through walls nearby), one distracts while the other steals, one opens a door from the inside.

### Setbacks

- **Recognition per character, per town.** If Bram is well known in Saltreach, send Lina.
- **Jailed.** The first two times you are caught in a town you are thrown out. After that, that character is jailed in that town’s Ledger House. Freeing them becomes the next job.
- **Sickness.** From bad water, spoiled food, cold rain nights or raid injuries. A sick character stays at the settlement for 2 to 4 days, or 1 day with medicine.
- **Tired.** Energy is per character, so rotating the team matters.

### Villagers

People you free or recruit live in your settlement. Each has one trade and gives a skill to the family through **teaching**.

| Villager | Where you find them | Job | Teaches |
| --- | --- | --- | --- |
| Auntie Rosa, cook | Palmbrook | Kitchen: meals give +energy | Cooking recipes |
| Fenn, tailor | Palmbrook | Loom: makes disguises from cloth | Quick change (−50% change time) |
| Old Garrick, hunter | Saltreach road | Hunting lodge, traps | Snares, silent walking |
| Ivy, herbalist | Saltreach | Clinic: medicine | Herbal remedies |
| Joss, carpenter | Ironcrag | Builds faster, carts | Ladders, barricades |
| Marin, fisher | Saltreach | Fishing hut, boats | Better fishing |
| Elian the scholar | Visits your settlement (see Faith) | Mosque: morale and teaching | Patience (suspicion fills slower) |
| Rook, ex-guard | Ironcrag | Trains your guards and dogs | Guard routines (see patrol paths) |
| Corin, merchant | Gildmere | Market, trade routes | Haggling |

Beyond these named people, every freed town sends ordinary recruits (farmers, labourers, porters) who do the grind jobs.

## The Warren: underworld mentors

The beggars’ camp outside the home town’s walls is part of **the Warren**, the valley’s underworld of beggars, thieves, forgers and fixers. Old Mags takes Bram in and introduces him to five specialists. Each teaches one core mechanic during Act 1 and stays important for the whole game.

### The mentors

| Mentor | Who they are | Teaches in Act 1 | Long-term role |
| --- | --- | --- | --- |
| Old Mags | Fence and head of the Warren, sharp and motherly | Selling loot, swapping clothes, how the Ledger works | Buys your loot in every town through her network; gives the main heist contracts; runs a **safe house** in each town once you earn her trust |
| Hob the tinker | Scrap collector who builds anything from junk | Crafting at a workbench, tier 1 tools, the camp’s first buildings | Sells rare parts; gives **mastery jobs** that unlock tool upgrades; later moves to your settlement as quartermaster (cheaper crafting) |
| Quiet Nell | Pickpocket who never gets caught | Sneaking, vision cones, hiding spots, throwing pebbles, pickpocketing | Trains Lina once she is free (her skills improve faster); gives timed stealth challenges with rewards; can be hired as a lookout on hard heists |
| Sim the ratcatcher | Knows every drain and every dog | Drains, dogs, sleeping meat, night routes | Sells drain maps of each town; helps Teo train dogs at the kennel; warns you of Ledger raids coming through the sewers |
| Brack the deserter | Former Ledger enforcer who walked away | Escaping a chase, palisades and traps, defending camp | Trains your settlement’s guards; leads the defense in big raids; knows Ledger House layouts from the inside (reveals one floor plan per town) |
| Wren the forger | Ink-stained scribe, Mags’s oldest friend | Passes and permits (bought, since Bram cannot read) | Forges papers that get you past checkpoints for one visit; with Lina, forges **release orders** for prisoners; key to the final heist |

### Warren trust

- Doing jobs for the Warren raises **Warren trust** through five ranks: Stranger, Friend, Crew, Trusted, Warren’s.
- Each rank unlocks more from every mentor: new items to buy, upgrades, safe houses, and new kinds of jobs.
- Trust can also drop: slowly if you stop working with them for a long time, and faster if you turn down many of their requests for help.

### Each town’s Warren, and going straight

Every Ledger town has its own branch of the Warren, with its **own trust score** with you.

- **Going straight:** when a town’s Ledger book is burned **and** that town’s Warren trusts you (Trusted or higher), its people leave crime behind. The order does not matter: earn their trust before or after burning the book. They open honest shops and workshops, the slum becomes a proper neighbourhood, unrest in that town drops, and some move to your settlement as recruits.
- **It is permanent:** once a town’s Warren has gone straight, they stay straight even if your trust with them drops later. A lower trust only reduces what they offer you (fewer jobs, worse prices, no safe house).
- **If they never trusted you:** after the book burns, they stay a criminal gang. They keep fencing and offering jobs, but the town’s unrest stays higher and no honest shops open.
- **Winning them over:** a side quest chain, **One of the Warren**, lets you earn their trust by proving yourself as one of them: get a Warren member out of jail, share a big haul, protect their hideout during a Ledger raid, and settle a dispute between two crews. Finishing it raises that town’s Warren to the top rank, and if the book is already burned, they go straight at once.

### Why they stay relevant

- **A network in every town:** each Ledger town has its own slum, linked to the Warren. A contact there gives you a safe house, rumours and a place to change clothes unseen.
- **Mastery jobs:** each mentor has a chain of three jobs spread across the whole game. Finishing a chain unlocks something you cannot get elsewhere (Hob: silk rope; Nell: shadow cloak that halves recognition; Sim: the master drain map of Highseat; Brack: the Ledger enforcers’ patrol schedule; Wren: the Collector’s own seal).
- **The final heist:** each mentor plays a part in Highseat (Nell keeps watch, Sim opens the sewer route, Brack holds the escape gate, Wren swaps the papers, Hob builds the vault tools, Mags handles the getaway).
- **The endings:** in the free valley ending, they go straight and run honest trades; in the new Collector ending, they become your enforcers; in the thieves’ peace ending, they rule the valley’s underworld openly; in the Judge’s shadow ending, they work for the Judge’s network; in the open sea ending, they say goodbye at the harbour.

## The Hermit: Judge Aldous’s cave

The Hermit is a secret ally. Bram first finds him in a cave in the woods in Act 2; after the cabin burns he moves with the family to Hollowford and lives in its old courthouse. He gives permanent passive skills and sells paid services that work on whole towns, through his old network of clerks, scribes and judges who still owe him favours. No magic is involved: everything he does is people quietly doing him favours.

### Passive skills (bought once, kept forever)

Paid for with **Ledger pages** (stolen from Ledger Houses) and coins.

| Skill | Effect | Cost |
| --- | --- | --- |
| Ordinary face | Recognition rises 25% slower in every town | 3 pages, 200 coins |
| Light step | Footstep noise radius −30% | 2 pages, 150 coins |
| Steady hands | Lockpicking and pickpocketing 30% faster | 3 pages, 200 coins |
| Many coats | Change clothes in 1 second instead of 3 | 2 pages, 150 coins |
| Friends at the gate | One free pass through any town gate per visit | 5 pages, 400 coins |
| Night eyes | See cones through walls within 3 tiles | 4 pages, 300 coins |

### Paid services (one-off, tribute in coins or goods)

| Service | Effect | Price |
| --- | --- | --- |
| Fade my face | One character’s recognition in one town drops to zero | 100 coins × recognition level |
| Lost record | A named prisoner’s record goes missing. Guards no longer know why he is held: Teo can talk him out, or the cell is left unguarded for one night | 250 coins |
| Rumour | Spreads a rumour in a town: guards move to a chosen district for one day | 80 coins |
| Closed eyes | One district’s guards are bribed: cones 40% shorter for one visit | 150 coins |
| Warning | Tells you the day and size of the next raid on your settlement | 60 coins |
| Pardon letter | Clears a jailed family member immediately | 500 coins, 2 pages |

### Upgrading the Hermit

The Hermit has **four tiers**. Each tier unlocks stronger skills and services. A tier opens when you bring him a **Seal**, the official seal of a freed town’s judge (one per town, taken from its Ledger House vault). More of his old network trusts him with each seal.

## Books and knowledge

Books are how your settlement learns: Lina reads them over time at the settlement, and each finished book unlocks a tool, a building, or an upgrade to one.

### Finding books

- **Stolen** from Ledger offices, nobles’ houses and scholars’ rooms (Gildmere and Highseat have the best).
- **Bought** from travelling traders at the Crossroads caravanserai, or from Corin once he joins.
- **Found** in the ruined fort, hidden caches and side-mission rewards.
- **Given** by Elian if your community accepted the faith (a few books on farming, medicine and building).

### Reading

- Only Lina can read at first. Put a book on her reading desk at the settlement and she reads it while you play other characters: **1 to 4 in-game days** per book, depending on its length.
- She reads only while she is at the settlement, so taking her on a trip pauses reading. That is a real choice: bring Lina for the drains, or leave her home to finish the book.
- Once the **madrasa** is built, villagers who studied there can read too, so up to 3 books are read at the same time.
- A **library** upgrade to the madrasa makes reading 50% faster.

### What books unlock

| Book | Length | Unlocks |
| --- | --- | --- |
| The Smith’s Notebook | 1 day | Tier 2 tools at the forge |
| On Locks and Keys | 2 days | Master lockpicks (tier 3) |
| Herbs of the Valley | 2 days | Clinic, sleeping meat, smoke pots |
| The Farmer’s Almanac | 2 days | Irrigation canals: fields twice as large |
| On Water Wheels | 3 days | Water wheel: grinds grain and powers the sawpit, no workers needed |
| The Builder’s Manual | 3 days | Stone buildings and stone roads |
| Book of Medicine | 3 days | Sickness lasts half as long; clinic treats 2 people at once |
| Stars and Navigation | 4 days | Longer, safer sea trade routes |
| A Mapmaker’s Atlas | 2 days | Reveals 3 hidden places on the world map |
| The Ledger’s Code | 2 days | Lina can read Ledger papers 2× faster and spot forged debts (free people for half the price) |
| On Dogs and Their Training | 1 day | Kennel upgrade: trained dogs |
| The Art of Disguise | 2 days | Fenn sews outfits that wear down half as fast |

### Faith and learning

If your community accepted the faith, the mosque opens the way to the **madrasa**, the settlement’s school. Building it is what lets villagers learn to read, and its **library** upgrade is the fastest way through the book list. Elian also brings scholar’s books (irrigation, medicine, navigation) that are rare elsewhere. Communities that declined can still find these books, only more slowly.

## Visitors and discoveries

Books are one of three ways to unlock new things. The other two are **visitors** who come to your settlement and **discoveries** you make while exploring. Each new game mixes which visitors come and where discoveries lie, so the order of unlocks differs every time.

### Visitors

Travellers arrive on the road at random, a few times per season. Each stays 2 to 3 days. You can **pay them to teach** (a one-off unlock) or **invite them to stay** (they become a villager and run their own building, if you have a free house and morale is good).

- Visitors come more often with a **guest house** built, roads connected to the world map, and a good reputation.
- Some only come in certain seasons (the beekeeper in spring, the shipwright once you have a harbour).

| Visitor | Teaches (pay) | If they stay |
| --- | --- | --- |
| Travelling engineer | Windmill: grinds grain with no workers | Builds 50% faster |
| Glassblower | Glassworks: glass windows (warm houses, no winter sickness), shuttered lantern | Sells glass for coins |
| Beekeeper | Apiary: honey (food, medicine, trade) | Hives produce twice as much |
| Potter | Pottery: storage jars (food spoils 2× slower) | Clay goods to sell |
| Dyer | Dyehouse: outfit colours (each recognised outfit can be re-dyed to reset its wear) | Fenn’s disguises take half the cloth |
| Perfumer | Scent oils: dogs lose your trail for 20 seconds | A rare trade good |
| Falconer | Falcon: scouts a town district before a trip (shows guards for one visit) | Message birds: raid warnings without the Hermit |
| Stonemason | Watchtower and wall upgrades | Stone buildings 30% cheaper |
| Shipwright | Fishing boats, faster trade ships | Opens a new trade route |
| Animal trader | Donkey and camel breeding at the stable | Animals 30% cheaper |
| Storyteller | Storyteller’s fire: +morale every evening | Tells rumours that point to a hidden place |
| Wandering cook | Two new recipes | Auntie Rosa’s kitchen feeds 2× the people |

### Visitors bring income

Every visitor, specialist or ordinary traveller, spends coins while they stay. It is a steady side income, not a main one.

- **Where they spend:** a bed at the guest house, meals from the kitchen, goods at the market, a visit to the bathhouse, and any running shop (tailor, potter, apiary).
- **How many come** depends on how pleasant your settlement is: a guest house to stay in, businesses that are open and staffed, and villagers with good morale. Gardens, a fountain and connected roads help a little.
- **Rough scale:** a small settlement with a guest house earns 10 to 20 coins a day from visitors; a pleasant, busy town 60 to 100. A good heist still pays more.

### Discoveries while exploring

Every area hides things off the main path. Some are one-off finds; others are permanent boosts once found.

| Discovery | Where it can be | What it gives |
| --- | --- | --- |
| Old blueprints | Ruined fort, Ledger vaults, abandoned mine | A building plan: cistern (stores rain water for summer), aqueduct (water across the settlement), smokehouse (fish and meat keep a season), granary |
| New seeds | Caravans, gardens in towns, the oasis | New crops: saffron (very valuable), olives (olive press: oil for lanterns and cooking), figs, mint |
| Wild beehive | Woods, cliffs | A free apiary spot, even without the beekeeper |
| Hot spring | Hidden valley in the mountains | A healing pool: sick characters recover in 1 day |
| Rich ore vein | Old quarry, abandoned mine | A mine outpost that produces 2× |
| Old master’s hammer | Abandoned forge in the ruined fort | Bram forges 50% faster |
| Smugglers’ tunnel | Under Saltreach, behind a cove | A permanent secret way into that town |
| Stray dogs, wild donkeys | Road encounters, the woods | Free animals for the kennel and stable |
| Scattered map pages | Everywhere | Every 5 pages reveal a hidden place |
| Lost letters | Ruins, bandit camps | Lead to a villager in debt you did not know about, or a hidden cache |

### How the three sources fit together

- **Books** are reliable but slow (reading takes days, and Lina must be home).
- **Visitors** are random and cost coins, but are fast.
- **Discoveries** are free but you have to go out and look.

The same thing can often come from more than one source (the shuttered lantern from a book or the glassblower), so a missed visitor never blocks progress.

## World map and exploration

The valley is a hand-drawn map of separate places joined by routes. It starts almost blank: you uncover it by exploring, so there is no open world and no menu of every location.

### The map starts dark

- At the start you know three places: the beggars’ camp, Palmbrook and the woods. Everything else is fog on a parchment map.
- **Routes appear when you find them:** walk to the edge of an area and follow a trail out, and a new route is drawn onto your map in ink.
- **Places are found, not given:** through rumours overheard in towns, Lina reading a stolen map, a side mission’s reward, a villager who knows the land (Old Garrick reveals the hunting trails), or by exploring a route to its end.
- **Hidden places** only appear by exploring off the main path: a smugglers’ cove behind Saltreach, a cave behind a waterfall in the woods, an abandoned silver mine, the Hermit’s cave itself.

### Travelling

- Tap a known place, then choose a known route. The beggar walks the route on the map (a few seconds); travel takes in-game time (2 to 8 hours) depending on the distance.
- **Routes have types:** road (safe, slow, checkpoints for wanted characters), trail (faster, needs to be discovered, wolves or bandits), river or sea (needs a boat).
- **Road encounters** can stop you on the way: a merchant with a broken cart, a Ledger patrol checking papers, bandits, a stray dog to adopt, a pilgrim with news. Each is a small scene, choice or short stealth moment.
- You arrive at an area’s **entrance** (a town gate, the edge of the woods, a beach) and explore from there on foot.

### Exploring inside each area

- Every area (town, woods, quarry, oasis) is a walkable map with its own **fog of war**: streets, alleys and rooms reveal as you see them, and stay revealed.
- Each area has **secrets to find**: hidden caches, drain entrances, climbing spots, side paths, notes. A counter shows how much of the area you have uncovered, without saying where the rest is.
- **Shortcuts you open stay open** (a drain grate Bram forced, a ladder you placed), so places get faster to cross the more you know them.

## The five Ledger towns

Each town is a real street map, not boxes joined by doors: winding streets and alleys, open squares, rooftops, a drain network under it, and walls only around the places that truly have walls (the citadel, a palace, a barracks). Districts blend into each other along streets; who belongs where is shown by who walks there and by checkpoints at a few key streets.

### How a town is built

- **Streets and alleys:** the main way around. Crowds in markets help you blend in.
- **Checkpoints:** a guard post across a key street (2 to 4 per town). Same disguise rules as before, but there is always another way: an alley, a roof, a drain.
- **Interiors:** you can enter some buildings (Ledger House, warehouses, homes, the bathhouse). Inside, rules can differ from the street.
- **Under the town:** drains and cellars, Lina only, connecting 4 to 8 points.
- **Rooftops:** reached by ladders or climbing spots. Fast, but guards on towers can see you up there.

### The towns

| Town | Feel | Disguises used | Special obstacle | Who you free | Ledger grip |
| --- | --- | --- | --- | --- | --- |
| Palmbrook | Farming town, date groves, mill, small market | Farmer, porter, Ledger clerk | Locked records room (needs reading) | Lina, Auntie Rosa, Fenn | Medium |
| Saltreach | Port, fish market, shipyards, smugglers | Fisher, dockhand, sailor, merchant | Tides: the lower docks flood twice a day, opening and closing routes | Marin, Ivy, Garrick (on the road) | Medium |
| Ironcrag | Mining town in a mountain fortress, forges, barracks | Miner, soldier, smith | Dogs everywhere, mine tunnels in the dark | Teo, Joss, Rook | Heavy |
| Gildmere | Rich bazaar city, nobles’ quarter, caravans | Merchant, servant, noble, scholar | Crowds and gossip: recognition spreads between districts twice as fast | Corin | Heavy |
| Highseat | Capital, the Ledger headquarters, palace | Clerk, guard, noble, servant | Everything at once, plus Ledger agents who check papers | Final act | Total |

Whichever of the first four towns is Bram’s home (picked at random each new game) has its grip lowered to light for Acts 1 and 2 and holds Lina. Teo is held in the neighbouring town that attacks at the end of Act 2 (one of the other three, picked at random). The named villagers listed above stay in their towns.

### Inside every Ledger House

- The **town’s book** (burn it to free the town), kept in a vault.
- **Ledger pages** in offices (for the Hermit’s skills).
- The **judge’s Seal** (for the Hermit’s tiers).
- Cells holding the people you came for.

### Securing a freed town

- Burn the book and the town becomes **Free**: no disguise needed in its streets, friendly prices, a safe house to rest in.
- Assign a villager as **Warden** and the town stays Free with no further effort.
- Without a Warden, **unrest** slowly builds over about 20 in-game days. At half, you get a warning and a short job to fix it (expose a corrupt official, return stolen grain). It never flips back on its own while a Warden is assigned.

## Neutral areas and side missions

Neutral areas are outside the Ledger’s control: no disguise rules, but each has its own dangers and its own jobs that pay in goods, coins or people.

| Area | What is there | Side missions (examples) | Rewards |
| --- | --- | --- | --- |
| Your woods | Settlement site, Hermit’s cave, stream, berries, herbs, wood | Clear a wolf den, find a lost child, gather rare herbs | Wood, food, recruits |
| Bluewater Lake | Fishing spots, reeds, a hermit fisherman | Fishing contest, retrieve a sunken chest (Lina dives), net repair | Fish, rare fish to sell, a boat |
| Old quarry | Stone, iron ore, clay, abandoned tunnels | Escort miners, clear a cave-in, find a lost vein | Stone, ore, clay |
| Crossroads caravanserai | Travelling traders, a notice board, rumours | Escort a caravan, recover stolen cargo, deliver a letter | Coins, rare goods, trade contacts |
| Herders’ oasis | Camels, donkeys, goats, sheepdogs | Find runaway animals, protect the herd from jackals | Animals, dogs, milk, hides |
| Bandit ridge | The Red Scarf bandits’ camp | Raid their stash, free their captives, or strike a deal | Loot, recruits, fewer raids on your settlement |
| Ruined fort | An old fort full of salvage | Salvage runs, map fragments, hidden storeroom | Iron, tools, treasures |

**Side missions are generated** from a set of templates (escort, retrieve, rescue, deliver, protect, gather) with different places, people and twists, so the board always has something. Each takes 2 to 8 minutes.

## Stealth and disguise rules

You are only in trouble when someone who cares **sees** you **out of place**, or **hears** you somewhere you should not be.

- **Vision cones:** 4 to 6 tiles, about 80° wide, blocked by walls, crates and crowds. Shorter at night, in rain and fog.
- **Out of place:** wrong clothes for where you stand, doing something suspicious (climbing, lockpicking, running, carrying a person), or being recognised.
- **Suspicion meter:** fills while seen out of place, faster when close. At full, guards chase you. Escape the chase (break line of sight for 6 seconds, hide) or be caught.
- **Noise:** running and Bram’s footsteps make a noise circle. Guards facing away hear it and turn. Sneaking makes almost none.
- **Recognition:** each time you are seen out of place in a town, that character’s recognition rises. High recognition means guards see through your disguise from further away.
- **Hiding spots:** haystacks, barrels, dark doorways, crowds, bushes. Hidden means invisible unless someone walks into you.
- **Distractions:** throw a pebble (free, picked up anywhere) or a coin (guards walk over and pick it up). Teo’s chatter holds one guard’s attention for 8 seconds.
- **Guards who search:** after losing you, a guard walks to where he last saw you and looks around for 10 seconds before returning.
- **Pickpocketing:** sneak up behind an NPC who is standing still and hold the action button. Steals keys, coins or ingredients.
- **Dogs:** smell you within 3 tiles whatever you wear. Only Teo calms them, or meat with sleeping herbs.
- **Getting caught:** thrown out of town and lose everything picked up in that town this trip. Third time in the same town: jailed.

## Items, tools and resources

Items fall into five groups: raw resources (gathered, the grind), materials (processed), food, tools (crafted, tiered) and loot (stolen, sold).

### Raw resources

| Resource | Where | Gathered by |
| --- | --- | --- |
| Wood | Woods | Woodcutter’s hut, or by hand |
| Stone | Old quarry, riverbed | Quarry outpost |
| Iron ore | Old quarry, ruined fort | Mine outpost |
| Clay | Riverbanks, quarry | Clay pit |
| Flax and wool | Farm fields, herders’ oasis | Farm, sheep pen |
| Hides | Hunting, herders | Hunting lodge |
| Herbs | Woods, lake shore | Herbalist’s garden, foraging |
| Water | Stream, well, rain barrel | Well, rain barrel |
| Fish | Bluewater Lake, coast | Fishing hut, or by hand |
| Grain, vegetables, dates | Farm fields, date palms | Farm |

### Materials (made at stations)

| Material | From | Station |
| --- | --- | --- |
| Planks | 2 wood | Sawpit |
| Iron bar | 2 iron ore + 1 wood (fuel) | Forge |
| Cloth | 2 flax or wool | Loom |
| Leather | 1 hide | Tannery |
| Rope | 2 flax | Workbench |
| Bricks | 2 clay | Kiln |
| Glass | 1 stone + 2 wood | Kiln |

### Tools (crafted, three tiers)

| Tool | Tier 1 (workbench) | Tier 2 (forge) | Tier 3 (forge + Hermit tier 2) | Who uses it |
| --- | --- | --- | --- | --- |
| Grappling hook | Rope + bent nail + stick: climbs low walls | Iron hook: climbs any wall, quieter | Silk rope: climbs in 1 second, silent | Anyone (Lina climbs low walls without it) |
| Lockpick | Nail + wire: simple locks | Iron picks: doors and chests | Master picks: vaults | Anyone, Bram and Lina faster |
| Lantern | Jar + oil + rag | Shuttered lantern: can be dimmed | — | Anyone |
| Crowbar | — | Iron bar × 2: forces grates and crates (loud) | — | Bram only |
| Bolt cutters | — | Iron bar × 3: cuts chains | — | Bram only |
| Sleeping meat | Meat + sleep herb: puts a dog to sleep | — | — | Anyone (Teo does not need it) |
| Smoke pot | Clay pot + herbs + oil: a cloud that blocks cones for 8 seconds | — | — | Anyone |
| Fishing rod | Stick + string | Bamboo rod: bigger fish | — | Anyone |

### Disguises

Found in towns, bought from traders, or **sewn by Fenn** at the loom from cloth, leather and dye (2 cloth + 1 extra per outfit). Each outfit has a **wear** value: being seen in it while recognised wears it down; worn outfits work from shorter range until mended.

### Loot

Sold to Old Mags (fair prices, no questions) or traders (better prices, but stolen goods from the same town raise recognition). Examples: silver rings, spice purses, ledger-stamped coins, brass compasses, silk, books, judges’ seals (keep these for the Hermit).

## Survival, food, fishing and farming

Survival adds texture, never punishment: low stats make you slower and sloppier, and nobody ever dies of hunger.

### Three bars per character

| Bar | Drops by | Low effect (below 25%) | Empty effect | Refill |
| --- | --- | --- | --- | --- |
| Food | 1 meal per in-game day | Move 15% slower | Cannot run | Eat a meal |
| Water | 2 drinks per day (3 in summer) | Suspicion fills 20% faster (sweating, shaky) | Cannot sneak | Drink from a waterskin, well or stream |
| Energy | Activity, carrying, climbing | Noise radius +30% | Collapse: wake up at the settlement, drop half the loot you carry | Sleep, or eat a cooked meal (+20) |

A filled **waterskin** (leather) holds 4 drinks; a **food pouch** holds 2 meals. Take them on trips.

### Food

| Meal | Ingredients | Station | Effect |
| --- | --- | --- | --- |
| Bread | 2 grain | Oven | Food +50 |
| Grilled fish | 1 fish | Campfire | Food +40 |
| Fish stew | 2 fish + 1 vegetable | Kitchen | Food +70, energy +15 |
| Couscous with vegetables | 2 grain + 2 vegetables | Kitchen | Food +80, energy +20 |
| Dates and milk | 2 dates + 1 milk | none | Food +30, energy +10, eaten on the move |
| Mint tea | Herbs + water | Campfire | Energy +25, cures mild sickness |

Raw food spoils after 3 days; dried fish and dates last a season. Auntie Rosa’s kitchen cooks for everyone overnight if stocked.

### Fishing

A short timing mini-game: cast, wait for the float to dip, tap at the right moment, then hold to reel while the line tension stays in the green.

- Spots: Bluewater Lake, the stream, Saltreach’s piers, the coast once you have a port.
- Catches: small fish (food), big fish (sell), rare fish (one per season, worth a lot), junk (old boots, sometimes a ring).
- Rain and dawn give better catches. Marin’s fishing hut catches 4 fish a day by itself.

### Farming

Plant fields of grain, vegetables, flax and herbs; date palms take a full year but then give dates every autumn. Fields need water (a well or canal nearby) and a farmer assigned. Crops grow in 6 to 12 in-game days. You can plant and harvest yourself early on, then hand it to villagers.

## Seasons and weather

Seasons change flavour and small numbers, never block anything: every town can be visited in every season. A season lasts 12 in-game days (one day is about 12 real minutes), so a year is about 10 hours of play.

| Season | Look | Stealth | Settlement | Events |
| --- | --- | --- | --- | --- |
| Spring | Green fields, blossom | Normal | Planting season, crops grow fastest | Caravans return to the Crossroads |
| Summer | Golden, heat haze | Longer days; at midday streets are emptier (fewer NPCs, but you stand out more) | Water use +50%, wells matter | Harvest festival in Palmbrook |
| Autumn | Orange, windy | Wind covers footsteps (noise −20%) | Date harvest, best trade prices | Herders move through, cheap animals |
| Winter rains | Grey, wet streets, puddles | Rain: cones −15%, noise −30%, footprints in mud for a few seconds | Crops grow slowly, fishing is best, cold nights can cause sickness without a warm house | Bandit raids more common (they are hungry too) |

**Weather within a season:** clear, cloudy, fog (cones −40%, short), rain, or a sandstorm in summer (everyone indoors, streets empty, only one per season).

**Day and night:** day has more people and longer cones; night has fewer people, shorter cones, but more patrols with torches (a torch is a moving light circle you must avoid). Some jobs are only possible at night (the Ledger House vault is guarded lightly after the clerks leave).

## Your settlement: a light town builder

After the cabin is burned at the end of Act 2, you rebuild an abandoned town, Hollowford, as your own. Placing buildings is the only thing you do by hand: roads draw themselves, people assign themselves to jobs, and there is never a supply chain to manage.

### Before the town: the Warren and the cabin

- **Act 1, the Warren:** Bram lives in the beggars’ camp and crafts at Hob’s workbench there: tier 1 tools, nothing more.
- **Act 2, the Judge’s cabin:** a small cabin in the woods. Bram builds the basics himself, with no villagers needed: campfire, workbench, rain barrel, stash box, a garden plot, a wooden palisade, spike traps and snares. The people he frees shelter around it, but there is no town building yet.

### Rebuilding Hollowford (Act 3)

- After the cabin burns, everyone arrives at Hollowford, an abandoned town on the coast. Its old **town hall** is the first thing restored.
- The **main road** from the town hall to the town’s exit (towards the world map) is restored automatically.
- **Ruins** of old houses, a mill, a market hall and a harbour stand around the town. Restoring a ruin costs less than building new; new buildings can also go on any free spot.
- The old **harbour** lies on the side opposite the exit. It can be restored as the port once Corin and Marin are both freed, and its road connects automatically to the town hall.

### Placing buildings

- Choose a building, then tap a free spot. Spots along existing roads are highlighted.
- The building’s own road to the main road is **drawn automatically** along the shortest path. You never draw roads.
- Houses for your people appear by themselves around the town as it grows.
- Moving a building is free; removing one refunds half its cost.

### Growth stages

| Stage | Unlocked by | New buildings |
| --- | --- | --- |
| Village | Founding the town | Town hall, kitchen, well, farm, woodcutter, loom, guest house |
| Town | 2 Ledger towns free | Market, forge, clinic, kennel, guard post, walls, mosque (if faith accepted) |
| Large town | 4 Ledger towns free | Madrasa, stone walls, watchtowers, stable, bathhouse |
| Port town | Corin and Marin freed | Port, shipyard |

### People: a workforce, not a puzzle

- **Main villagers** are the named people you rescue or recruit (Auntie Rosa, Fenn, Ivy and the rest). Freeing one **unlocks their building type**: no Auntie Rosa, no kitchen.
- While a main villager lives in your town, they give a **bonus to every building of their type** (all kitchens, all looms). You never assign them; they simply walk around town, chat, and go about their day where you can see them.
- **Workers** are the ordinary recruits. They are a number, not people on the map: you never see them in town. They fill building slots automatically.
- Each building has a number of worker slots that grows when you upgrade it (for example the kitchen: 4 workers at level 1, up to 10 at level 3).
- **Nobody is ever idle:** you can only recruit as many workers as there are open slots. Your population limit is the total of all slots. Unlocking or upgrading buildings raises it.
- **Needs are simple:** a staffed kitchen feeds the whole town; a staffed well gives water to everyone. If a building has fewer workers than it needs, it works more slowly, but nothing ever runs out completely.

### Buildings

| Building | Unlocked by | Main villager’s bonus | Workers (max) | What it gives |
| --- | --- | --- | --- | --- |
| Town hall | Founding the town | none | 0 | Sets the growth stage |
| Well | Founding the town | none | 2 | Water for the whole town |
| Farm | Founding the town | none | 6 | Grain, vegetables, flax, herbs |
| Woodcutter | Founding the town | none | 4 | Wood |
| Guest house | Founding the town | none | 3 | Beds for visitors (income) |
| Kitchen | Auntie Rosa | All kitchens +50% food, better trip meals | 10 | Food for the whole town |
| Loom | Fenn | Disguises take half the cloth | 4 | Cloth, disguises |
| Clinic | Ivy | Sickness heals twice as fast | 3 | Medicine |
| Fishing hut | Marin | +50% fish | 4 | Fish |
| Hunting lodge | Old Garrick | +50% hides and meat | 4 | Hides, meat |
| Forge | Bram (always) | Joss in town: forge 30% faster | 4 | Iron bars, tier 2 and 3 tools, guard weapons and armour |
| Quarry / mine outpost | Joss | +30% stone and ore | 4 | Stone, iron ore |
| Market | Corin | Merchants visit twice as often | 4 | Sells surplus (income) |
| Port | Corin and Marin | +25% ship income | 8 | Ships and trade (income) |
| Kennel | Rook | Dogs train twice as fast | 3 | Trained guard dogs |
| Guard post / watchtower | Rook | Guards twice as effective | 6 | Defense |
| Mosque | Elian (faith accepted) | Morale +20% | 2 | Morale, Friday gathering |
| Madrasa | Elian (faith accepted) | Reading 50% faster | 3 | Reading and second trades |
| Walls | Town stage | none | 0 | Defense |
| Stable | Town stage | none | 2 | Donkeys and camels (faster world-map travel) |

## Economy, income and trade

Trade is purely a source of income, and mostly passive: once the right buildings are staffed, coins come in on their own. There is no buying, selling screen or carrying of goods to manage.

### Resources

Production buildings (farm, woodcutter, quarry, mine, fishing hut) put what they make into one shared **town store**. Resources are spent on building, upgrading and crafting. Whatever piles up beyond the store’s limit is surplus, sold automatically (see the market below).

### Where coins come from

| Source | Active or passive | How it works | Rough amount |
| --- | --- | --- | --- |
| Selling loot | Active | Sell stolen goods to Old Mags or the Warren in any town | The biggest single payouts |
| Side missions | Active | Rewards from jobs at neutral areas and the Warren | 50 to 300 per job |
| Visitors | Passive | Travellers spend at the guest house, kitchen, bathhouse and shops | 10 to 100 a day |
| Market | Passive | Travelling merchants stop at your market and buy surplus automatically | 20 to 80 a day |
| Port | Passive | Ships from distant ports trade with your town on their own | 60 to 200 a day |
| Freed towns | Passive | Each freed town sends a thank-you each season | 100 per town per season |

### The market

- With a market built and staffed (Corin as master), travelling merchants visit every few days.
- They buy whatever surplus is in the town store and leave coins. You never choose what to sell.
- More workers and a market upgrade bring merchants more often.

### The port

- Once Corin and Marin are freed, Hollowford’s old harbour (opposite the town exit) is restored as the port, linked to the town hall by its own road.
- With workers assigned, ships arrive on their own and trade with your town. Each ship is income, no choices needed.
- **Upgrades** add docks (more ships at once) and a shipyard (bigger ships, more income).
- The book “Stars and Navigation” and the shipwright visitor open **distant routes**: ships come from further away and pay more.

### Where coins go

Buying people’s freedom, Hermit services and skills, bribes in towns, building upgrades, books, and paying visitors to teach.

## Faith and community (optional)

Faith is a choice: a travelling scholar named Elian brings the message of Islam to your settlement, and you decide whether your community accepts it. Declining costs nothing; accepting unlocks the mosque and the community features below.

### How it arrives

- When your camp becomes a **Hamlet**, Elian arrives on the road, stays a few days, and speaks with you and your villagers about Islam.
- You choose: **Accept**, and he stays on as your community’s imam and the mosque can be built; or **Not now**, and he moves on, returning each spring so you can accept later.
- Elian is a teacher, not a prophet. Prophets are never shown in the game.

### What accepting unlocks

- **Mosque:** raises morale for everyone within its area and becomes where villagers gather.
- **Friday gathering:** once a week the community meets at the mosque. Morale rises for the following days, and villagers bring up news and small requests afterwards (new jobs).
- **Madrasa:** children and adults learn to read and learn a second trade.
- **Zakat:** a fund at the mosque collects a small share of the settlement’s savings each year and spends it on **paying off the debts of the poor** in Ledger towns. It is the honest way of freeing people, alongside rescues: the Ledger enslaves through debt, your community frees through paying it. People freed this way arrive with higher morale and are never recaptured.
- **Ramadan and Eid:** once a year villagers fast during the day; work slows a little in the afternoon, and evenings bring a community iftar that raises morale. Eid ends it with a festival, visitors, gifts and recruits who want to join.

### If you decline( imam/scholar) comes back. Ever season)

Morale comes from other places: good food, the bathhouse, the storyteller’s fire, and seasonal festivals. No buildings or story steps are locked behind faith except the mosque, madrasa and zakat themselves.

### Design rules

- Prayer, the mosque and religious occasions are never used as a stealth advantage or a gameplay trick.
- Quranic text does not appear on items that are stolen, sold or thrown.
- Religious figures are respected characters: some help you, none are villains.

## Defense: guards, dogs, walls and raids

Raids are what make the settlement more than a spreadsheet: what you built and stored is worth protecting, and the threat grows as you hurt the Ledger.

### Who raids

| Raider | When | Wants | Strength |
| --- | --- | --- | --- |
| Wolves, jackals and bears | Nights, more in winter | Food stores | Weak, from the forest edge |
| Red Scarf bandits | Every 6 to 10 days unless you made a deal | Loot, coins, food | Medium, grows with your wealth |
| Ledger enforcers | After each town you free | Villagers (to take back), your stash | Strong, grows with towns freed |
| Bounty hunters | When a family member’s recognition is high everywhere | That family member | Small group, clever |

The Hermit’s **Warning** service, a watchtower, or a dog’s bark gives advance notice.

### Your defenders

- **Guards:** any recruit can be assigned to a guard post. Rook trains them: trained guards are twice as effective. Guards need food, and fight better with gear from the forge: spears, shields and leather or iron armour. Weapons and armour are only ever for guards: the playable family never carries a weapon and never fights.
- **Dogs:** bought at the herders’ oasis, adopted on the road (stray dogs in road encounters), or bred at the kennel. Dogs patrol, bark at intruders and slow them down. Teo can train them faster.
- **Walls:** palisade (wood) then stone walls, with gates on your roads. Walls slow raiders; gates can be closed.
- **Watchtowers:** see raiders coming, give guards a bonus.
- **Traps:** snares and pits (Old Garrick) on paths into the settlement.

### How a raid plays

**The player never fights.** Guards, dogs, walls and traps do the fighting on their own. The family never attacks anyone at any point in the game.

- **Who wins:** your defense score against the raid’s strength.
  - Defense: guards +1 each (+1 more if trained by Rook, +1 more with forge weapons and armour), dogs +1, palisade +3, stone walls +6, watchtower +2 each, traps +1 each, each family member at home +3 (they warn, organise and keep people calm).
  - Raid strength: set by who attacks (wolves weak, Ledger enforcers strong) and grows with every town freed and with your wealth.
  - A warning beforehand (the Judge, a watchtower, a barking dog) adds +25% defense.
- **Small raids** (wolves, jackals, bears, a few bandits) never interrupt you. They are settled on their own from the two scores, and the result shows as a one-line note in the town log.
- **Ledger raids are the only ones that need your attention:**
  - **If you are home:** a prompt appears: “Ledger men at the gate! Defend.” Tapping it plays a short cinematic (20 to 40 seconds) of your guards, dogs and walls holding them off. It can be skipped; the result is the same either way.
  - **If you are away:** one of the mentors’ apprentices (a Warren runner) finds you wherever you are and warns you that the Ledger is gathering men to hit Hollowford. There is no timer: the raid happens **the next time you return home**, with the same prompt and cinematic. You have time to prepare, buy a dog, or bring more of the family home first.
- **The family is never taken prisoner.** When raiders come, Brack’s crew always guards Bram, Lina and Teo first. Main villagers are never taken either: only ordinary workers can be. The one exception is Varro’s story raid in Act 4, which takes Auntie Rosa.

### Results

| Result | When | What you lose |
| --- | --- | --- |
| Win | Defense higher than the raid | Nothing; you keep anything the raiders dropped |
| Narrow loss | Raid slightly stronger | 10 to 20% of the town store; one building damaged (half speed until repaired) |
| Heavy loss | Raid much stronger | Up to 30% of the store; two buildings damaged; one villager injured for a few days |
| Heavy loss to the Ledger | As above, against Ledger enforcers | Also, a few ordinary workers are taken prisoner (see below) |

Animals are never hurt: guard dogs run off when a fight turns against them and come back once things settle, and raiders leave all other animals alone. The one exception is wild animals that raid the town: guards can kill wolves, jackals and bears that attack. Nobody ever dies, buildings are never destroyed, coins you carry are never taken, and a raid never blocks the story.

### Rescuing prisoners after a raid

Rescuing workers taken in a raid is optional: a short side job that lifts the town’s spirits after a defeat. The raiders spent their strength on the attack, so they are holding the prisoners lightly: in a **raid camp** on the road back to their town, with only a few tired guards. It takes 2 to 5 minutes and can be done any way you like:

| Approach | How |
| --- | --- |
| Sneak | Lina slips in at night and cuts the ropes |
| Talk | Teo walks in with a forged release order from Wren |
| Pay | Bribe the camp’s sergeant through Old Mags |
| The Judge | A Lost record: the guards no longer know why they hold them, and let them go |
| Carry | Bram carries out an injured prisoner while the guards sleep |

**Rescue them:** they come back at once and the whole town’s morale rises by 20% for 5 days. **Leave them:** nothing more is lost. Their empty worker slots fill again with new recruits over a few days, and the prisoners walk home on their own when that town is freed.

### Ending the threat

- **Bandits:** raid their camp on Bandit ridge, or make a deal (pay a tribute each season, or free their captives). A deal stops their raids.
- **Ledger enforcers:** stop after Highseat falls.

## Replayability and endings

One playthrough takes about 15 to 25 hours. Each new game changes enough that the same plan will not work twice.

### What changes each new game

- **Town layouts** are assembled from hand-made blocks (street pieces, squares, Ledger House floor plans), so streets, drains and checkpoints sit differently.
- **Who is where:** which villagers are held in which town, where Ledger pages, seals and treasures are hidden, which guards have dogs.
- **The world map:** the positions of neutral areas and hidden places, and which routes exist.
- **Town conditions** (one or two per town, changing every season): festival (crowds to blend into), curfew (night streets empty, every NPC suspicious), sickness outbreak (fewer people, risk of catching it), Ledger inspection (extra agents checking papers), market day (traders from outside, new disguises on sale).
- **Events:** a fire, a wedding procession, a riot over grain prices, a caravan arriving. Each opens a short window: crowds, distracted guards, new routes.
- **Starting character:** start as Bram (classic), or unlock starting as Lina (searching for her father, Bram is the one to rescue) or Teo (escaped from the mines, both others are held).

### Many ways to every goal

Every main objective supports at least four approaches:

| Approach | Main character | Example: free the cook in Palmbrook |
| --- | --- | --- |
| Sneak | Lina | Crawl in through the drain under the cells |
| Talk | Teo | Bluff past the jailer with a forged order Lina wrote |
| Force | Bram | Break the cell bars at night and carry her out |
| Pay | Anyone | Pay her debt through zakat, or buy a Lost record from the Hermit and walk her out |

### Endings

The ending comes from choices made across the whole game, so nothing is decided by one button at the end.

**What decides it:**

- **Mercy or Fear:** how you freed people. Paying debts, zakat, sneaking and talking raise Mercy; forcing, threatening and bribing raise Fear.
- **Warren standing:** how many towns’ Warrens went straight or reached the top rank with you.
- **Leaning on the Judge:** how much you used his paid services.
- **The final choice at Highseat:** what you do with Varro (a trial, exile, or taking his ledger for yourself).

| Ending | How you get it | What happens |
| --- | --- | --- |
| The free valley | High Mercy and most Warrens gone straight | The towns rise with you. Varro stands trial before Judge Aldous. Hollowford becomes the heart of the valley and the Warren runs honest trades. |
| The thieves’ peace | High Warren trust, but more Fear than Mercy | The Ledger falls and the Warren takes its place, ruling the valley’s underworld openly: fair to the poor, hard on everyone else. Bram is its quiet head. |
| The new Collector | High Fear, few Warren allies, and you take Varro’s ledger | Bram keeps the master ledger and rules through debt and fear. Lina leaves him. A dark ending. |
| The Judge’s shadow | Heavy use of the Judge’s services | Varro flees and the ledger burns, but the Judge’s old network now runs the towns from behind closed doors. You are not sure that is better. |
| The open sea | The minimum: few people freed, little Warren trust | The ledger burns, but the valley drifts with no one to lead it. The family sails away from Hollowford’s port to start over. Bittersweet. |

**If two endings qualify,** the final choice at Highseat decides between them.

### Epilogue

After every ending, short pixel scenes show the fate of everything you touched:

- **Each town:** whether its Warren went straight or stayed a gang.
- **Hollowford:** a small village or a busy port town, depending on how far you built it.
- **Each mentor:** what became of them, based on your trust with them.
- **Faith:** if your community accepted it, a scene of the Friday gathering.
- **Lina and Teo:** what they grow into, based on what you used them for most (Lina a scholar if she read most of the books, or a master thief if she ran most of the drain jobs; Teo a merchant if he bargained most, or a dog trainer if he ran the kennel).

### After the ending

- **Free play:** keep your settlement, family and villagers. Build, farm, fish, trade by sea, take side missions and road events, with no story pressure. A relaxed bonus, not the main game.
- **Unlocks for the next game:** new starting characters, starting perks (begin with a rope, a donkey, one Hermit skill), outfit styles, and harder modes (Ironman: a jailed character stays jailed until rescued, no Pardon letters; Short winters: everything moves faster).

## Mobile controls and settings

Everything is playable with one thumb on each side of a phone held in portrait or landscape.

### On screen

| Control | Where | What it does |
| --- | --- | --- |
| Joystick | Left side | Move. Push gently to walk, fully to run (noisy) |
| Action button | Right side, large | Context action: pick up, climb, lockpick, open, carry, talk, craft |
| Sneak button | Above the action button | Toggle sneaking: slow, almost silent |
| Throw button | Beside sneak | Hold to aim a pebble or coin, release to throw |
| Quick-change bar | Above the buttons | Your outfits as small icons: one tap to change (out of sight, or you are noticed) |
| Family portraits | Top left | Tap to switch character; long-press the companion for Follow / Wait |
| Bag, Map, Settings | Top right | Inventory and crafting, discovered map, options |

- **Vibration:** a short buzz when someone starts to notice you, a strong one when you are caught or chased (Android).
- **Hiding:** walk into a hiding spot and press the action button; press again to leave.

### Settings

| Setting | Options |
| --- | --- |
| Joystick type | Floating (appears where you touch, default) or Fixed (always in the corner) |
| Handedness | Right-handed (joystick left, default) or Left-handed (swapped) |
| Button size | Small, medium, large |
| Orientation | Portrait, landscape, auto |
| Vibration | On / off |
| Show vision cones | Always, only when near, or off (hard mode) |
| Sound effects volume | 0 to 100% |
| Text size | Normal, large |
| Auto-run on long push | On / off |

## Build stages

Seven stages, each ending in something playable. Stage 1 builds on the current prototype; from stage 3 the game will outgrow a single web page, and moving to a game engine such as Godot (free, exports Android APKs directly) is recommended.

1. **Stealth upgrade (current prototype).** Settings menu (floating or fixed joystick, handedness, button size), sneak, throw, quick-change bar, hiding spots, noise, guards who search, pickpocketing, day and night, recognition, vibration.
2. **Palmbrook and the world map.** The animated intro. Palmbrook rebuilt as a real street town with fog of war, drains and rooftops; the woods; the parchment world map with discovery, travel and road encounters; Old Mags, coins and selling; the Hermit’s first tier.
3. **Survival and the camp.** Food, water and energy; cooking, fishing, foraging, farming; crafting stations; Camp and Hamlet stages; villagers and jobs.
4. **The family.** Lina freed and playable (drains, reading, pickpocketing); companion Follow / Wait; character switching; jail and sickness setbacks; books and reading.
5. **The settlement grows.** Founding the town, automatic roads, building placement, the automatic workforce, market and visitor income; mosque, Friday gathering and zakat; raids, guards, dogs and walls.
6. **The middle towns.** Saltreach, Ironcrag and Gildmere; neutral areas and generated side missions; seasons, weather, town conditions and events; Hermit tiers 2 and 3.
7. **The finale and replay.** Highseat and the final heist; the three endings; the harbour and trade routes; randomised valleys; starting characters, unlocks and hard modes.
