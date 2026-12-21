# Nova Squadron: Cart Specification

**Version:** 0.12 (towed wingmen and cartridge cover)
**Status:** Steps 1–8 accepted; wingman and cartridge-label preview verified; final human balance and README release notes remain Step 9.
**Shelf and players:** Arcade; 1 player.
**Cart source:** `carts/src/nova-squadron/` → `carts/nova-squadron.nova`

## 1. Concept

An original horizontal auto-scrolling military science-fiction shoot 'em up. As pilot of the NS-7 interceptor, defend a human fleet against the rogue autonomous Meridian Armada. Fly through six distinct battlefields, collect energy as upgrade currency, install physical guns, missiles, rockets and energy weapons during combat, and destroy a multi-phase command warship at each stage. The tone is cinematic and military, with original spacecraft, environments, encounters, music and visual identity.

## 2. Core loop

Fly → dodge terrain and enemy fire → destroy enemy formations → collect energy → choose whether to spend or bank energy for stronger modules → defeat boss → next mission. A run ends upon clearing all six missions or exhausting lives and declining/using all continues. Target length 30–40 minutes excluding retries.

## 3. Controls

| Button | Action |
|---|---|
| D-pad (arrows) | Move in eight directions |
| A (X) | Hold to fire installed weapons |
| B (Z) | Tap to open or close the paused upgrade shop |
| START (Enter) | Pause; resume, restart checkpoint or quit |
| SELECT | Optional shortcut to open module selector (not required) |

Menus: D-pad navigates; A confirms (purchases immediately in the upgrade shop), B backs out. Esc opens the console pause menu. A held during a menu transition must not skip the next screen.

## 4. Screen layout

256 × 224 px. HUD y=0–15 shows score, lives, shield and stage progress; playfield y=16–199; bottom y=200–223 contains eight module icons, energy count, selected cost and button hint. Player and enemies stay inside the playfield. Distinguish friendly shots (cyan/white), enemy shots (amber/magenta), pickups (teal), terrain (desaturated steel) and hazards with clear outlines and contrast.

## 5. Rules (initial values, to be tuned)

- 60 updates/s. Start with 3 lives on Normal. Ship speed 1.8 px/frame, up to 2.6; normalized diagonals. A 24–32 px ship has a forgiving 10×8 px collision hull.
- The starting ballistic autocannon fires every 8 frames (1 damage per hit); bullets move 5.5 px/frame. Energy salvage is purchase currency only, not ammunition. All installed weapons fire when A is held, each at its own rate; no ammunition counter or recurring energy cost. World scroll starts at 0.65 px/frame. Enemy shots begin at 1.2 px/frame.
- Energy salvage drops from marked carriers and selected complete formations. Each pickup adds one unit; bank at most 12. Uncollected salvage drifts left and expires. Tap B to open the paused shop; D-pad highlights an upgrade, A purchases it immediately if affordable, and B closes the shop. Multiple purchases are possible in one visit. Affordable choices are green, unaffordable choices are dimmed, maxed ranks display MAX. Holding A or B cannot repeat a purchase or toggle the shop. Select is an optional shop shortcut. Unaffordable purchases show the missing energy without charging. The shop remembers the last selection. Every purchased weapon remains active; purchases add ranks rather than switching weapons.
- Upgrades persist between missions; losing a life resets offensive upgrades to base and halves banked energy, then resumes the latest checkpoint with 120 frames of invulnerability. Shield absorbs hits before hull; no unavoidable contact on respawn. A lethal collision costs one life.
- On Normal, 3 continues restore lives, resume checkpoint, and reset score eligibility for the no-continue leaderboard. Easy has unlimited continues; Hard has one. Checkpoint restart cannot duplicate scored kills or energy (restore snapshot).
- Suggested module balance:

| Module | Energy | Effect | Limit |
|---|---:|---|---|
| Thruster | 2 | +0.4 px/frame | 2 |
| Rail cannon | 3 | Separate shallow upward ballistic shot; rank 2 increases damage and rate | 2 |
| Flak array | 4 | Add angled short-range shots | 2 |
| Surface rockets | 4 | Launch physical rockets diagonally down to strike ground defenses; second rank adds an upward firing mount | 2 |
| Seeker pod | 5 | Guided explosive missile every 42 frames, prioritizing nearby airborne enemies | 2 |
| Pulse beam | 5 | Separate shallow downward piercing beam; rank 2 increases damage | 2 |
| Wingman | 6 | Add one towed escort with the player’s complete current weapon loadout; one hit destroys it | 4 |
| Deflector | 7 | Absorb 2 hits; replenishable | 2 hits |

All weapon mounts coexist: the starting straight autocannon, upward rail shot, wide flak, ground rockets, guided missiles, downward pulse beam and up to four wingmen fire simultaneously when their independent cooldowns allow. No weapon overrides another. Rockets and missiles have visible exhaust, distinct explosions and impact sounds; explosive ordnance is distinct from the energy beam. Cap player/fleet projectiles at 320 and enforce recoverable spawn patterns. Wingmen are 16px escort craft with 20px maximum towing-link spacing, following the ship ahead through turns. They copy all current weapon levels, but never shields. Enemy shots, contact, terrain and lightning destroy them on one hit; destroyed escorts must be purchased again, even after manual checkpoint retry. Player death still resets offensive upgrades and escorts under existing checkpoint penalties.

## 6. Levels or content

Six full missions (30:00 total scrolling combat at 60 Hz, plus bosses, menus and retries); checkpoints every 3,000 frames (50 s) and just before each boss. Each mission clear awards one replacement craft, capped at the starting lives for the chosen difficulty. Original encounter layouts designed for the console's resolution.

| Stage | Mission / setting | Boss | Signature hazard | Scroll time |
|---|---|---|---|---|
| 1 | Perimeter breach — orbital convoy | Bastion frigate | Escort formations | 4:35 |
| 2 | Fragment field — asteroid mining belt | Quarry siege platform | Moving debris | 4:45 |
| 3 | Sky blockade — storm over a gas giant | Tempest carrier | Lightning lanes | 4:55 |
| 4 | Blackwater — submerged industrial moon | Leviathan dredger | Machinery and closing gates | 5:00 |
| 5 | Steel labyrinth — orbital shipyard | Forge guardian | Turrets and assembly arms | 5:10 |
| 6 | Final intercept — Armada command citadel | Meridian flagship | Layered defensive batteries | 5:35 |

Each boss has 2–3 telegraphed attack phases and an exposed weak region. Stage layout, exact boss health, timing and patterns will be written/tuned in tests during content development.

## 7. Opponents and hazards

Initial enemies: scouts (2 HP, 100 score), interceptors (4 HP, 200), armored gunboats (12 HP, 600), turrets (6 HP, 300), mine carriers (8 HP, 400). Enemies enter in readable formations; aiming shots have a cooldown and warning. Normal starting caps: 16 tracked enemies and 32 hostile projectiles, with decluttering and OAM budgeting. Minibosses optional for later balance. Death or clear must never leave a frozen screen.

## 8. Modes

Single-player campaign only. Easy/Normal/Hard; starting lives 5/3/2, enemy fire interval multiplier 1.4/1.0/0.8, enemy shot speed multiplier 0.8/1.0/1.2. Difficulty affects score category, not stage count. Boss rush and unlockable craft deferred.

## 9. Scoring

Points per enemy as above; energy pickup 25; boss 5,000 × stage number; stage clear 1,000 × remaining lives. Separate top 10 tables per difficulty; only no-continue runs eligible. Resume/checkpoint transactions roll back points to prevent farming. Save score, initials, deepest mission and campaign completion flag.

## 10. Screens and flow

Title (PLAY, RECORDS) → difficulty → mission briefing (A proceeds) → play → checkpoint → boss → mission result → next briefing → final victory → initials/records when eligible. Death: respawn or continue screen when lives depleted; exhausted/declined continues → defeat → initials if eligible. Pause includes RESUME, RESTART CHECKPOINT and QUIT TO TITLE.

## 11. Audio

Original cinematic score composed in audio.py using new chip sampled soft brass, strings, bass and restrained battle drums. Song library checked: no exact fit for the requested military sci-fi style; compose original themes with shared motifs. 0 title/briefing, 1–3 stage arrangements (shared across pairs), 4 boss, 5 final boss, 6 victory, 7 defeat. Reuse patterns to fit 64 maximum. Music uses 0–5; SFX use 6–7. Effects include fire (rate-limited), heavy shot, pickup, upgrade, damage, shield, explosion, checkpoint, boss telegraph, victory. Follow playbook loudness and pierce thresholds; test with loud.mjs, sfx.mjs and clash.py. No copied soundtrack.

## 12. Video layers

Art generated in art.py; original 24–32 px interceptor, modular enemy sprites and 48–96 px segmented bosses. BG2 far stars/planets and gradient, BG1 distant fleet/structures, BG0 near scenery/terrain consistent with collision geometry. Parallax around 0.15/0.35/1.0 of world scroll. Overlay HUD, projectiles if needed to manage OAM, effects and briefings. Art proof stage 2 before full production: interceptor animation, palettes, one actual combat screen; user approval required.

## 13. Persistence (save slots)

Slot 0 format version; 1 last initials; 2 last selected difficulty; 3–5 deepest visited mission per difficulty; 6–8 campaign completed flags. 10–39 Easy top ten, 40–69 Normal, 70–99 Hard (three ints per entry: score, initials, deepest mission). 100–255 reserved. Checkpoints in-memory during a run; persistent stage resume not part of initial scope.

## 14. Asset budget

| Asset | Target |
|---|---|
| Code | 54.1 KB packed now; target about 55 KB of 64 KB |
| Tiles | 998 allocated tiles; highest index 999; reuse field-only tiles across missions |
| Sprites | Aim ≤96 OAM and ≤26 per scanline; hard limits 128/32; overlay shots and cap effects |
| Palettes | 8 BG and 8 sprite; reuse shades and dynamically swap by stage |
| ROM | 77,098 bytes of 128 KB; six streamed field art banks |
| Songs / SFX | ≤8 songs, 64 patterns, 32 instruments, 32 KB sample RAM, 24 SFX target (64 maximum) |
| PNG payload | 107,080 of 147,443 bytes including approved label |

## 15. Implementation plan

0. Scaffold with repository starter; write spec and verify placeholder. No shooter mechanics yet.
   - **Built:** starter, metadata, initial spec and packed placeholder.
   - **Results:** full verify passed, including 39 starter checks, random soak and music levels; starter art contrast and sprite-under-text warnings remain. Browser smoke attempted but blocked by unavailable Chromium binary and denied browser download. The placeholder is not yet browser-verified.
1. **Vertical slice:** player, scrolling space, firing, one enemy formation, collision, test arena and provisional boss.
   - **Built:** normalized 1.8 px/frame 8-way flight, 8-frame ballistic autocannon, 3 lives, 120-frame respawn protection, seeded scout and gunboat formations, aimed enemy projectiles, kill scoring, 25-second scrolling test sortie followed by a 45 HP Bastion frigate with two firing phases and a 40-second boss timeout; victory/defeat and starter records. Provisional pixel art, star parallax and two new gunfire/explosion sounds generated by art.py/audio.py. Module selection, additional weapons, checkpoints, difficulty, campaign and soundtrack are later steps.
   - **Results:** verify.js passed 46 checks, 3,000-frame random soak and music levels. Sweep: six seeded runs (skills 0.7 and 1.0), all cleared and no stuck states; slightly forgiving by design, final balance later. Real console smoke.mjs passed 12 s random inputs at 60 fps with 6 distinct screens and no errors (alternate Chromium executable installed locally). Gallery, sprite sheet and field scene inspected; opaque modal panels improved readability; art critique still flags title contrast and intentional modal overlap, to revisit in art proof. SFX 7/8 RMS 0.020/0.041, peaks 0.10. HTTP server served exact packed cart. 15,277 code bytes, 311 allocated tiles, 9 SFX, 12,704 sample bytes.
   - **Player feedback:** user tried the vertical slice and said it worked pretty good; movement and shooting retained.
2. **Art proof:** designed interceptor frames, palettes and one battle screen; use proof.mjs and ask user to approve before producing more art.
   - **Built:** four-frame 32 px NS-7 interceptor with steel/navy plates, cyan cockpit and twin engine trails; separate scout and armored gunboat silhouettes; full 64×64 Bastion frigate composed of four sprites (original collision dimensions unchanged). Dark blue orbital sector with a gradient sky, ringed planet, subdued distant ships on BG1 and near stars on BG0. HUD, projectiles and boss bar restyled in cyan/amber; pause box widened. No rules, weapon balance or audio changes. Proof generated from an actual seeded sortie with the boss encounter; scope is one sector and initial cast, not all six stages.
   - **Results:** full verify passed 48 checks and soak/levels; real browser smoke passed 12 s random keys, 60 fps, six changing screens, no errors. Final gallery and proof inspected, visual critique only warns about an enemy intentionally obscured by the pause panel. HTTP served the exact packed cart. 17,653 code bytes; 495 allocated tiles, 10 sprite frames; pack payload 26,925 bytes. 
   - **Player feedback:** rejected first proof as visually weak; requested cooler artwork that really pops. Gameplay inspiration only, not visual imitation.
   - **Revision:** original 40px long interceptor with brighter white/steel facets, red-orange markings, glass canopy and four animated additive cyan exhaust sprites; sharp crimson scouts and gunboat; elongated 80px Bastion hull with six sprite pieces, bridge tower, gun batteries, vented engine decks and bright windows. Violet stellar dust cloud, dramatic blue planet horizon fixed at infinity to avoid wrapping seams, scrolling distant cruisers and near stars. New metallic two-line title and high-contrast beam/projectile effects. Collision and flight rules unchanged; hulls are visually larger with forgiving existing collision areas. The far layer is stationary in this proof and the other two layers scroll.
   - **Revision results:** 48 checks pass, 3,000-frame soak and audio levels pass, browser smoke passes 12s at 60 fps and no errors. Gallery/proof and actual gameplay frames inspected; two visual warnings are intentional modal overlap. HTTP server served identical cart. 18,388 code bytes, 946 allocated tiles (607 BG/339 sprites), 31,363 byte PNG payload. Near tile budget; later art pass must reuse tiles/palettes and/or load stage assets from ROM rather than keep all stage art resident. No changes to game rules or audio.
   - **Agreed:** user approved the revised visual proof ("looks good").
3. **Core mechanics:** energy, eight upgrade modules (including ballistic weaponry, surface rockets, homing missiles and piercing beam), shields, lives, checkpoint snapshot and scoring tests.
   - **Built:** energy salvage from highlighted carriers and full formations, 12-unit bank, eight upgrade modules with independent weapon timers and ranked upgrades, paused B-hold selector, weapon choice and purchasing, distinct weapon effects, two-hit replenishable shield, checkpoint snapshots at start/mid-sortie/boss, rollback of score/energy/gear with persistent death penalties, deterministic formation seeds, and a compact equipment HUD. Six original new SFX (9–14) and support drone tile art. The prototype remains a 25-second sortie and one boss; terrain and full missions are later steps. Surface rockets fly diagonally and cause splash damage; ground turrets arrive in Step 4.
   - **Results:** 69 checks pass, 3,000-frame random soak and music levels pass, all 12 seeded sweep runs complete cleanly (all baseline bots win; 3/6 pickup-seeking upgrade bots win, so pickup risk needs later balancing). Real console browser smoke passed 12 seconds at 60 fps, no errors. Seven gallery screens inspected; 3 deliberate modal overlaps and one boss-area contrast warning. SFX 9–14 RMS 0.017–0.057, peak 0.06–0.10, within effect-level guidance. HTTP served the identical packed cart. 28,275 code bytes, highest tile 948, 15 SFX, 34,703-byte PNG payload.
   - **Player feedback and revision:** user found the select-then-buy flow awkward and approved a one-press shop: B opens/closes, arrows navigate, A buys while staying in the shop. Live energy and rank updates, green affordable choices, dim unaffordable choices, MAX and purchase messages. Owned alternate primary guns can still be equipped at no cost.
   - **Player approval:** user confirmed the revised shop works well and asked to move on.
   - **Revision results:** 76 checks and full verify pass, including 3,000-frame random soak, music levels, and eight inspected gallery screens; all 12 seeded sweep runs finish cleanly (nine wins). HTTP served identical cart. Real browser smoke passed after recovering an alternate Chromium binary: explicit menu key sequence then 12 seconds of random inputs, 60 fps, six changing frames and no errors. 28,544 code bytes and 34,819-byte PNG payload.
4. **Opponents:** diverse enemies, terrain hazards, telegraphed bosses, seeded encounter scheduler and bot.
   - **Built:** six opponent types including a faster sweeping interceptor, armored 12-HP gunboat, mine carrier, destructible mines and ground/ceiling turrets. Seven deterministic seeded formations at 220-frame intervals, two solid station decks with mounted defenses, contact and projectile collision, rocket splash damage, salvage outside terrain, and warned attacks. Bastion has 54 HP, three phases with two/three/five-shot patterns, 24-frame audio/visual charge cue and central illuminated core. Additional checkpoints at frames 450 and 1200; the existing 750 and boss checkpoints remain. Redesigned predictive bot evaluates candidate flight lanes against nearby moving threats. The one-sortie prototype remains 25 seconds before boss; original campaign stages and full difficulty options remain Step 5/6. Four additional original sprites (22 total), procedural station deck art and warning SFX 15.
   - **Results:** 96 checks pass, 3,000-frame random soak and music levels pass; all 12 final seeded simulations clear with and without upgrades at both bot look-ahead settings, no stuck states. Initial naive bots repeatedly collided, prompting wider encounter spacing, reduced hitboxes and predictive path evaluation. Browser smoke passes 12 seconds of random keys at 60 fps, six changing screens, no errors. Ten gallery screens inspected (four intentional modal sprite overlaps and warning-overlay contrast flagged; minor stray-color notes); HTTP served identical cart. Warning SFX on both effects channels RMS 0.014, peak 0.05. 32,560 code bytes, 960 allocated tiles (highest index 961), 16 SFX, 36,639-byte PNG payload. Full human balancing and all stage-specific scenery deferred to content and polish.
5. **Content:** all six original military sci-fi missions with balanced 30–40 minute target length.
   - **Built:** six continuous original missions with 108,000 scrolling frames, stage progress/time HUD, deterministic eight-beat formation sequences and quiet boss approaches, unique palette-tinted parallax maps, destructible debris, warned lightning lanes, moving floor/ceiling gates and assembly arms, paired batteries, and six bosses with independent volley profiles and distinct silhouettes (Bastion sprite hull, five code-drawn polygon hulls with generated equipment sprites). Boss HP 90/110/132/150/175/205, three phases each, 120 s timeout costs one life and restarts pre-boss checkpoint. Stage clear awards scaled score, carries installed gear and energy forward and replenishes one life up to three; results require a fresh A/Start press. Final boss ends campaign and records the score. Full briefings, difficulties, continues, per-difficulty records and campaign persistence metadata remain Step 6; detail art and music remain Steps 7–8.
   - **Results:** full verify passes 173 checks including 72 campaign timing, hazard, carryover, and victory checks plus five later-boss frame-budget checks. The 3,000-frame random soak, music levels, and pack checks pass. Six shortened per-mission bot sweeps (one seed each, later missions start with representative carryover gear) all clear; separate real-length no-render bot run with seed 1 clears all six missions, 349,025 points, three remaining lives. Full runtime schedule test uses invulnerability and forced finishing shots solely to verify all events and transitions, not as a playability claim. Browser smoke passes 12 s random keys at 60 fps with six changing screens and no errors. Twenty gallery screens inspected; intentional overlay/hardware overlaps and four low-contrast warning/terrain edges flagged for later polish, no new runtime errors. HTTP serves identical cart. 45,985 packed code bytes, 995 allocated tiles (highest 996), 28 sprites, nine scenes, 16 SFX, 43,438-byte PNG payload. Tile budget very tight; use tile sharing, procedural artwork or dynamic stage assets in remaining art pass. No new soundtrack in this step.
6. **Flow:** title, difficulty, briefings, checkpoints/continues, high scores, completion records and menus.
   - **Built:** Easy (5 lives, unlimited continues), Normal (3 lives, 3 continues), Hard (2 lives, 1 continue); mode-scaled shots and firing intervals, six mission briefings, fresh action presses, per-mode top ten, deepest mission reached and completion flags. Continued runs restore checkpoint progress with the existing weapon/energy penalty and cannot rank. Version-one high scores migrate to Normal with unknown mission number. Difficulty selection persists. Replacement craft after mission clear capped to the chosen mode.
   - **Results:** 215 total automated checks pass, including difficulty, briefing/continue behavior, score isolation, old-save migration, and full schedule. Nine shortened bot sweeps across missions 1, 3 and 6 in all three modes all clear. Three full-length seeded bot runs (no forced invulnerability) clear in approximately 31 minutes, scores 361,800 / 350,350 / 344,350, no continues, 5/3/2 lives; human difficulty balance remains unverified. The strong bot loses no lives, so consider further difficulty separation in Step 9.
7. **Art pass:** remaining sprites, warships, scenes and HUD; gallery and critique screens.
   - **Built:** original cratered mining moon, gas giant storm, submerged industrial moon, orbital gantry shipyard and segmented command ring, in addition to approved opening orbital planet. Generated ROM banks stream only field-exclusive tiles and map entries, preserving sprites and other maps. Capital hull bevels, details, vents, lit indicators, deck stripes and a less obstructive lightning effect. New menu overlays and difficulty-separated record display.
   - **Results:** six distinct fields and restoration of the original field tested. 23 gameplay/menu/gallery screens inspected; art critique flags intentional overlay/sprite overlaps, three lower-contrast edges and two deliberately subdued underwater screens. 995 allocated tiles, six ROM blobs totaling 77,098 bytes. Final visual taste and human readability remain for player feedback.
8. **Audio:** compose and measure cinematic soundtrack and effects, test cues and levels.
   - **Built:** eight original tracks: title, three paired stage arrangements, boss, final boss, victory and defeat; brass, strings, bass and percussion arranged around original motifs. Cue changes tested; five additional original effects for deployment, clear, continue, lightning and gate. No external game music or samples copied.
   - **Results:** music levels pass for all eight songs (median RMS 0.042–0.050, peak ≤0.21), clash reports zero events, new effects RMS 0.028–0.058, peak ≤0.10. Audio measured, not audibly judged. 24 patterns, 21 SFX, 12,704 sample bytes, 51,868 packed code bytes, 74,779-byte PNG payload. Full verify passes 215 checks, random soak and music levels; browser smoke passes at 60 FPS, HTTP served an exact cart. Step 9 remains release label, PNG export, Library index and final tuning.
   - **Player feedback (0.11):** user requested additive weapons with different firing angles and simultaneous fire. Cannon always remains active; rail and beam now have separate diagonal trajectories and timers. Removed the free equip/switch feature. Verification: 216 checks pass, including all seven weapon types at maximum ranks and 64-projectile cap; 3,000-frame soak and music levels pass; three Normal-mode shortened sweeps cleared missions 1, 3 and 6. Simultaneous fire screenshot inspected; browser smoke passes 12 seconds at 60 FPS without errors. HTTP serves identical cart. 51,840 code bytes and 74,747-byte PNG payload. Final human balance remains Step 9.
   - **Player feedback (0.12):** four towed wingmen inherit all weapon levels in real time; independent single-hit losses, six-energy replacements, updated count and shop max. Original generated cartridge cover approved by player, resized to the 256×224 label and embedded; playable PNG exported and locally indexed. 234 automated checks pass, 3,000-frame soak and audio levels pass, three shortened Normal runs clear, 24 gallery screens reviewed (existing modal and contrast warnings); full fleet sustained 112 projectiles at 2.80ms p95 in representative stress test, below 8ms target. Browser smoke passes at 60 FPS, 6 distinct screens, no errors; release PNG decodes byte-for-byte to packed cart, 107,080-byte compressed payload, HTTP serves identical PNG. Human tuning remains.
9. **Balance and polish:** bot sweeps per difficulty and stage; full checks, smoke, gallery, release label/PNG cart, Library index and README.

After each implementation step: regenerate assets, pack, run verify.js and smoke.mjs, sweep for rules/AI changes, record Built/Results in this spec, commit, push when remote is available, show the user how to play, and wait for approval. No upstream PR without explicit request.

## 16. Open questions / proposed defaults

User confirmed title, single-player, six stages, energy-based selectable upgrades (energy is currency only; conventional guns, missiles and rockets alongside energy weapons), A fires/B upgrades, three difficulty levels, 30–40 minute duration, military science fiction, cinematic military soundtrack, checkpoints/continues, high scores, mission briefings. Proposed for approval: original campaign story and mission/boss names; ship and module names and stats; checkpoint spacing and upgrade-loss penalties; exact difficulty/continue limits, no-continue score policy; no persistent campaign resume. Deferred: unlockable spacecraft, boss rush, multiplayer. Full art direction to be agreed after the art proof.
