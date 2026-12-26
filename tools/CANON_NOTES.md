# Canon research notes (source: Resident Evil Wiki via residentevil.fandom.com/api.php?action=parse)
Corrections found when auditing against the wiki (fandom pages are blocked for curl but the MediaWiki api.php works):
- Adjule: Plaga-infected DOG (Type-2) that opens its head to let the parasite eat prey. (was: humanoid)
- Kipepeo: Type-2 Plaga butterfly-parasite that bursts out of Majini hosts, flies in flocks, grabs. (was: giant moth)
- Reaper: cockroach + Uroboros; sting, grab, claws. (jaw clamp not canon)
- Ndesu: giant human, spiked bracelets, belt of skull trophies, punches, slams, throws objects. (no mace)
- Gnezdo: swarm of insects merged into a humanoid FEMALE figure + a 'Queen' insect that hides in the swarm; hatch from chrysalids.
- Drain Deimos: mutated flea, Chimera-like (claws, grabbing, egg implantation RE3). Brain Sucker is a relative.
- Grave Digger: burrowing arthropod (white in sewers, brown in park), collapses ground.
- Sturm: Soldat with aircraft radial engine as torso + 3 chainsaw/propeller blades, NO arms; charge (needs rev-up), overheats -> flames, multiple charges, flamethrower-style propeller.
- Soldat: drill arms. Eins (left drill), Zwei (both), Jet (jetpack dash), Panzer (3 drills per arm, armor); weak red exhaust port.
- Urias: troll-like Lycan, war-hammer, huge jumps, throws columns.
- Lycan: canine-like, claws and weapons.
- Daughters (Bela/Cassandra/Daniela): human+blowfly; swarm form (can't be hurt, DoT, lunge neck bite, phase through doors); in cold -> sickle frenzy.
- Marguerite: human woman w/ demonic eyes, controls insects; mutated: huge limbs, wall crawl, swollen insect-hive abdomen discharging swarms, elongated arm.
- Dimitrescu: retractable claws, regeneration, grows huge; dragon-like winged form after poison.
- Heisenberg: 2nd form = massive cybernetic slug-like creature in his machine. Moreau: fish monster, green acid vomit, 2nd form w/ original body in the mouth.
- Mendez: 2nd form: elongated talons, segmented limbs from back, torso split by spinal structure with tiny legs; flings around with back limbs.
- Krauser: arm -> large blade (withstands rocket), TMP, flash grenades, drones, hand-to-hand.
- Executioner Majini: Slam, Double Swing, Berserk (low hp), Grab (QTE, throw, slam); can leap (Mercenaries).
- Fat Molded: projectile corrosive vomit, charge, arm swing, grapple+vomit, headless exploding variant, counterattack when shot idle, acid stuns other enemies, explodes on death.
- J'avo mutations: Glava-Sluz(web spit) -Smech(mandibles lift/bisect) -Begunats(berserk) -Dim(poison gas); Ruka-Srp(sickle arm) -Khvatanje(stretch grab) -Bedem(armour arm/shield); Noga-Trchanje(insect body pounce) -Let(moth wings+stinger) -Skakanje(insect legs kick) -Oklop(armoured legs jump kick); Telo-Eksplozija(cocoon, explodes) -Krljusht(scales, bullet immune) -Magla(immobile gas); Chrysalid (stasis then random).
- Garrador: claws, hearing; bell rage -> charges bell, exposes back; armoured variant. Verdugo: cloaked (red butler / black maid). Armadura: Plaga-possessed armour, swords+halberds, silver/black variants. Colmillos: need to spot you; Plaga emerges to attack. Novistador: camouflage.
- Gap audit, checked against the wiki /gameplay pages (canon_moves.py "gap audit" block):
  Novistador: acid is a close-range stationary vomit (not a ranged spit) + jump kick. Verdugo: tail stab through grates, 4x tail throw, leap slash.
  Napad: Ram (wind-up charge, knockdown), Throw (two swings to grab, throws down), weak flesh on the back. Reaper: vents gas = blur cloak, weak point on the back; instakill grab.
  Hunter Gamma: swallows prey whole. Iron Maiden: arms extend and pull onto the spikes; spikes extend with almost no warning. Regenerador: arms stretch out to pull the victim into a neck bite.
  Pale Head: regenerates, moves and attacks FASTER than a normal zombie (was slower). Brain Sucker: poisons at close range. Simmons: fires bone shards in mutated forms. Jill (RE5): machine pistols.
  Tyrant kneeling at spawn is intended (dormant until approached).
  Verdugo has a bladed tail (CanonVisuals SWING whips it on tail moves); one Lycan in four is an archer (bow instead of axe, by entity id).
- Known gaps left: Del Lago boat ram (uses Neptune's lunge/drag), Ustanak arm attachments and cage, Mia chainsaw, Garrador claws stuck in walls after a rush.
- Second wiki pass (~45 /gameplay pages): Colmillos' Plaga whips with tentacles (was a poison spike burst); Miranda raises mold spikes under a distant target and fires a fireball torrent;
  Plant 42 sprays acid (move renamed); Ogroman weak on its back; Uroboros weak to fire. Checked and already matching: Hunter, Chimera, Neptune, Yawn, El Gigante, Executioner, Krauser, Nemesis, Kipepeo, Wesker, Dimitrescu, Moreau, Crow, Mendez.
- Third pass: Garrador's missed rush leaves it stuck (claws in the wall) for 3 s, and the rush only connects within reach (was 15 blocks); RE4R Verdugo has the bladed tail and tail moves;
  Mia picks up the chainsaw once wounded (mut 1: chainsaw swing / lunge). Del Lago's boat attack is Neptune's tail slap (ejects boat passengers), inherited.
- Ustanak: attachments by mut (claw + cage / gun / needle claw) with the wiki attack table (Shot, Battering Ram, Grenade, Kick, Overhead Smash, Cage Deposit, Blood Drain, Extending Claw).
- Ivy (Plant 43 page): ranged acid glob added; vine lash and grab-with-acid already present. Tyrant T-002, Mr. X: the wiki has no attack table beyond what is implemented; Salazar has no gameplay page.
- Fourth pass (size / shape / attack audit of all 105 creatures against reference pictures and /gameplay pages):
  - Wrong body plan, rebuilt on another rig: Drain Deimos, Brain Sucker, Novistador (insects, were lickers/moths), Hunter Gamma (hunter), Quick Molded (crawls on all fours), Reaper, Napad, HAOS (7 m), Uroboros Mkono, Moreau.
  - Whole-body transformations with their own hitbox and scale: Dimitrescu (dragon), Heisenberg (scrap machine with drill and saw), Moreau (giant fish), Saddler (eye stalk and spider legs), Armadura (Plaga out of the helmet).
  - Rebuilt silhouettes: Garrador, Crow, Plant 42, Ivy, Salazar, Regenerador, Iron Maiden, Pale Head, Verdugo, Hunter Beta, Grave Digger, Sturm, Urias, Miranda, Mia, Ndesu and the remake versions of these.
  - The ganado and licker rigs stood 0.4-0.7 m deep in the floor: `BioModel.ground()` now lifts any rig until its soles touch the ground.
  - Creatures no longer keep moves inherited from the rig they were built on (REPL): see the audit block in `canon_moves.py`. New effects: `execute` (finishers on weak prey), `shot("rock")` (visible boulder).
  - Kept on purpose: finishers need prey at 30-60 % health instead of killing outright.
- Fifth pass (every creature its own body, bosses at their real size):
  - `tools/physique.py` gives 97 creatures an own skeleton stance, proportions, muscles/fat and gait (`assets/reevil/physique.txt`, read by `client/organic/Physique.java`). No two creatures share a build any more; edit a creature there first, then measure with `tools/sizes.py`.
  - Own bodies for later forms, each with its own hitbox (`CreatureSizes` keys `creature:m1` / `creature:f2`) and its own moves: Simmons (1 Centaur, 2 Giganotosaurus 6 m high and 14 m long, 3 Mega Fly with 11 m wings), Nemesis (2 crawling mound), Nemesis RE3R (1 hound, 2 the 8 m wall of flesh), Dimitrescu 15 m, Heisenberg 8 m, Moreau 15 m, Salazar 10 m.
  - Giants (hitbox at least 1.9 wide and 3 high) crush every breakable block they touch and walk straight through buildings: `BioMonster.demolish()`, config `giantsBreakBlocks`, gamerule `mobGriefing`. The lowest course is stepped over, obsidian/bedrock hold.
  - Heights are measured from the finished body (`tools/heights.json`), not guessed from the rig.
- Sixth pass (attack animations and missing attacks; 384 generated moves):
  - Transformed bodies own their attacks: `OWN` in `canon_moves.py` drops the human moves in that stage. Before, a stage could end up with a single blow (Simmons' forms) or with punches of a body that is gone.
  - `ATK` / `atk_()` / `put_()`: (wind-up, strike) per joint of bodies and limbs outside the standard skeleton, timed to the hit ticks by `CanonVisuals.strike()`. Every hit of a combo is animated (`build()`), `MANNER` gives each creature its own handedness, wind-up and stoop, `ARMED` / `LEFT` decide which arm carries the blow.
  - Added attacks (source: /gameplay pages), by creature: Nemesis x3 last forms (body slam, tentacle cleave / thrust, rib scissor, fluid injection), Krauser (continuous knife, roundhouse + hook kick; arm blade: double roundhouse, uppercut, leg sweep), Mendez, Saddler, Simmons' three forms, Ogroman, Ndesu, Napad, HAOS, J'avo (gun or machete, whip of the stretched arm), Molded family, Jack, Marguerite, Dimitrescu (claws, dragon), Heisenberg (hammer, drill, saw), Moreau, Urias, Miranda, Lisa, Yawn, Neptune, Del Lago, Plant 42, zombies' dive.
  - Mutated Jack is the storey-high mass with orange nodules (`jack_baker:m2`), Miranda's spider shape has six legs, Mendez' back limbs are as long as he is tall. The Molded family and J'avo no longer hatch a Plaga; Blade Molded was locked in the headless Plaga form.
  - Audit: `tools/anim_report.py` (usage in its header) lists attacks that hardly move the body or never move the limb they are named after. Must print 0.
  - Kept: few close attacks where the original has few (bugs, Kipepeo, crawling zombies, Gatling Majini, Sturm). Simmons does not turn human again between forms.
