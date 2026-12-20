# Daemon Defender: Cart Specification

**Version:** 0.1 (first playable port)
**Status:** Playable: combat, the BIOS shop, merging and fusion, power drain, mutations, bosses, firmware upgrades and the top 10
**Shelf and players:** Strategy; 1 player (`genre` and `players` in `carts/src/daemon-defender/meta.json`).
**Cart source:** `carts/src/daemon-defender/` → `carts/daemon-defender.nova`

A port of Jaret's Godot 4 concept *Daemon Defender*. Its design docs are not public, so this spec stands on its own:
where the concept leaves a number open, it picks one, and those picks are listed under Open questions.

---

## 1. Concept

Inside a compromised mainframe, the player steers the **Daemon**, a small utility orb, while its installed **hotfixes**
fire by themselves at threats marching on the **Kernel**. Between waves, the **BIOS shop** sells hotfixes (for the
Daemon) and **modules** (towers for sockets in three defence bands) for **Data**. Towers cost **Cycles** to boot and
drain Cycles every second; at zero they go offline. Threats that break through a band **mutate**: packets become forking
Rogue Processes in the Registry and huge Rootkits in Ring 0. A bullet heaven, an inventory auto-battler and a defence in
depth on one screen.

## 2. Core loop

1. **BIOS shop** (phase 1): buy, place, swap, merge and sell items; RUN starts the wave.
2. **Wave** (phase 2): everything boots (inner grids first, while Cycles last), the Daemon moves and collects, towers
   fire and drain, threats come in from the top arc.
3. **Cleared**: a Data bonus, leftover pickups collected, then any fusion of neighbours, and back to the shop.
4. A run ends when the core's **integrity** reaches 0 (KERNEL PANIC). Shards earned buy permanent firmware upgrades.

## 3. Controls

| Button | Shop | Wave |
|---|---|---|
| D-pad | Move the cursor between cells (auto-repeat) | Move the Daemon (8 directions, with momentum) |
| A | Buy / pick up / put down / press a button | Dash (10 frames at 3.6 px/frame, every 1.5 s) |
| B | Put the held item back | Target mode: nearest the Daemon, or nearest the core |
| SELECT | Fusion lock on the item under the cursor | |
| START | Pause (RESUME, RESTART RUN, QUIT TO TITLE) | Pause |

## 4. Screen layout

- **Arena** (wave, title, game over): the core at (128, 204), threats spawning on a 42° arc either side of straight up
  at radius 190. Bands by distance from the core: Gateway 112 to 176, Registry 56 to 112, Kernel under 56. HUD in the
  top 11 px (wave, Data, Cycles with the drain per second, the core's integrity bar).
- **Shop**: offers (left), REROLL and SELL, the stash (6), and on the right the Gateway 3×3, Registry 2×2, Kernel 1×1
  and Daemon 2×2 grids, RUN, the boot budget, and an info panel along the bottom.

## 5. The rules

### 5.1 The Daemon

| Stat | Value |
|---|---|
| Top speed | 1.5 px/frame × (1 + 0.2 per THRUST.SYS tier unit) × (1 + 0.08 per THRUSTERS level) |
| Acceleration | closes 25% of the gap to the input velocity each frame; 0.8 friction when released |
| Dash | 10 frames at 3.6 px/frame, 90-frame cooldown; spyware cannot steal during a dash |
| Pickup radius | 10 px + 12 per MAGNET.DLL tier unit + 6 per MAGNET COIL level |
| Autocollect delay | 240 frames − 90 per MAGNET.DLL unit − 30 per MAGNET COIL level (at least 60) |
| Memory leak pools | half speed inside 11 px |

### 5.2 Economy

- **Data** (integer): start 20 (+6 per BOOT DATA level). Spent in the shop.
- **Cycles** (float): start 15 (+4 per BOOT CYCLES level). Each wave, every equipped item pays its **boot** cost, in the
  order Daemon, Kernel, Registry, Gateway, while Cycles last; an item that cannot pay stays offline for the wave.
  Online towers then drain their cost per second. At 0 Cycles every tower powers down; at 2 or more they come back.
  Hotfixes never drain.
- **Drops**: every kill drops Data (its table value); a Cycle chip drops 60% of the time from a Daemon kill and 20% from
  a tower kill. Picking up by hand pays 1.5× (Data: v + floor(v/2)); after the autocollect delay a pickup flies to the
  Daemon and pays 1×. At most 30 pickups lie on the field (the oldest is collected at 1× to make room).
- **Wave clear**: +4 + wave Data; score +100 × wave + 10 × integrity.

### 5.3 Items

Tier scaling (doc 13): damage × (1 + 0.5(T − 1)), cooldown ÷ √(1 + 0.5(T − 1)), range +8 per tier, drain × (1 + 0.25(T − 1)).
Three of the same item at the same tier merge at once into one a tier up (to T3). Sell back for 60% of the value
(cost × 3^(T − 1)).

| Item | Kind | ★ | Cost | Boot | Drain/s | Dmg | Cooldown (f) | Range | Notes |
|---|---|---|---|---|---|---|---|---|---|
| PULSE.LSR | hotfix weapon | 1 | 6 | 0 | | 2 | 40 | 80 | nearest threat; the starting weapon |
| SCATTER.EXE | hotfix weapon | 2 | 10 | 1 | | 1 | 56 | 64 | three targets |
| GC.EXE | hotfix weapon | 3 | 14 | 2 | | 5 | 96 | 56 | ×2 on mutated or tagged threats |
| PRISM.LSR | hotfix weapon | 4 | (fusion) | 1 | | 2 | 44 | 88 | four targets |
| OVERCLK.SYS | hotfix passive | 2 | 10 | 1 | | | | | weapon cooldowns × (1 − 0.15 per tier unit), at least × 0.4 |
| MAGNET.DLL | hotfix passive | 1 | 6 | 0 | | | | | pickups (5.1) |
| THRUST.SYS | hotfix passive | 1 | 6 | 0 | | | | | speed (5.1) |
| SENTRY.BIN | module | 1 | 8 | 2 | 0.10 | 2 | 45 | 56 | one target, nearest the core |
| FIREWALL.EXE | module | 1 | 8 | 2 | 0.15 | 1 | 30 | 26 | burns everything in range |
| THROTTLE.DLL | module | 2 | 10 | 1 | 0.08 | | | 32 | slows to 50% |
| SCANNER.EXE | module | 2 | 10 | 1 | 0.06 | | 20 | 40 | tags for 90 f: +50% damage, strips shields |
| RAIL.BIN | module | 3 | 16 | 4 | 0.20 | 9 | 150 | 120 | pierces along its line |
| SHIELD.SYS | module, Kernel only | 3 | 14 | 3 | 0.12 | | | | blocks one core hit, recharges in 360 f |
| TRACKER.BIN | module | 4 | (fusion) | 3 | 0.15 | 3 | 36 | 64 | tags its target for 120 f |

**Shop**: 4 offers (5 with SHOP SLOT), stars weighted by wave (doc 13): waves 1-3 70/25/5, 4-7 40/35/25, 8+ 15/30/55
for 1/2/3 stars. Reroll 2 Data, +1 per reroll in the same shop (FREE REROLL makes the first free). A bought item goes
straight to a free cell of its own kind (hotfix: the Daemon grid; module: Registry, then Gateway; SHIELD.SYS: the
Kernel), else the stash, else it stays in hand. A new run starts with PULSE.LSR in the Daemon grid and SENTRY.BIN in
the middle Gateway socket.

**Fusion** (after each wave; neighbours side by side or above and below, neither locked with SELECT):
PULSE.LSR + SCATTER.EXE in the Daemon grid → PRISM.LSR; SENTRY.BIN + SCANNER.EXE in a socket grid → TRACKER.BIN.
The result takes the higher tier.

### 5.4 Clocks and anomalies

While any Rootkit lives: every weapon and tower cooldown × 1.2 (CLOCK −20%), and each Rootkit fragments one random
online tower (offline, outlined in magenta) until it dies.

## 6. Waves

Wave w: 5 + 3w packets; from wave 3, floor((w − 1)/2) worms; from wave 4, floor((w − 2)/2) trojans; from wave 5,
w − 4 spyware; shuffled. Every fifth wave ends with a MEGA TROJAN. A spawn every max(16, 54 − 2w) frames (a packet
sometimes brings a second one at once); spawning waits while 60 threats are alive (forks and death spawns may go to 72, never more). A threat changes only as it crosses a boundary inwards: one released inside a band (a boss's packets) stays what it is. Hit points × (1 + 0.15(w − 1)), rounded (at least 1). Endless.

## 7. Threats

| Threat | HP | Speed (px/f) | Core damage | Data | Points | Notes |
|---|---|---|---|---|---|---|
| Packet | 2 | 0.36 | 1 | 2 | 10 | straight at the core |
| Worm | 2 × 5 segments | 0.34 | 1 each | 1 each | 10 each | segments follow the head 6 px apart |
| Trojan | 16 | 0.22 | 3 | 6 | 40 | releases 3 packets when killed |
| Spyware | 4 | 0.60 | 1 | 3 | 20 | weaves; steals up to 3 Cycles from the Daemon on contact (then waits 90 f; with 0 Cycles nothing happens) |
| MEGA TROJAN | 70 | 0.14 | 8 | 24 | 500 | boss; drops an NVRAM chip and 8 packets; never mutates |
| Rogue Process | 2 × HP left (at least 4 × the wave's HP scale); a Trojan 1.5 × HP left | 0.32 | 2 | 3 | 30 | Registry mutation; encrypted (absorbs 2 hits unless tagged); forks 2 threads when first hurt; leaves leak pools |
| Thread | 2 | 0.50 | 1 | 1 | 10 | forked child |
| Rootkit | HP left + 6 (at least 10) | 0.15 | 4 | 8 | 80 | a Rogue Process reaching the Kernel (threads do not escalate); anomalies (5.4) |

## 8. Modes

One endless run; persistent firmware (section 13).

| Firmware | Per level | Costs (shards) |
|---|---|---|
| CORE INTEGRITY | +4 integrity (base 20) | 2, 3, 4, 6, 8 |
| BOOT DATA | +6 Data | 2, 3, 4, 6, 8 |
| BOOT CYCLES | +4 Cycles | 2, 3, 4, 6, 8 |
| THRUSTERS | +8% speed | 3, 5, 8 |
| MAGNET COIL | +6 radius, autocollect 30 f sooner | 3, 5, 8 |
| SHOP SLOT | +1 offer | 10 |
| FREE REROLL | first reroll each shop free | 8 |

RESPEC refunds every shard. Shards for a run: waves cleared + floor(score / 2000) + NVRAM chips collected. They are
banked however the run ends: KERNEL PANIC, or RESTART RUN and QUIT TO TITLE from the pause menu (an abandoned run
is not recorded in the top 10).

## 9. Scoring

Kill points (section 7), +100 × wave and +10 × integrity per wave cleared. The top 10 keeps score, initials and wave.

## 10. Screens and flow

1. **Title** over the arena (a demo daemon circling): START RUN, FIRMWARE, RECORDS.
2. **Shop** → **Wave** → **Cleared** → Shop... with **Pause** (START) in the shop and the wave.
3. **KERNEL PANIC**, then **initials** if in the top 10, then the **records**.

## 11. Audio

Songs: 0 title, 1 BIOS shop, 2 combat (waves 1-7), 3 overdrive (wave 8 on and boss waves), 4 crash (game over, once).
Effects 0-26 in the order of `SFX` in `code.js`; frequent ones (zap, tower shot, hit, kill, pickups) are rate-limited
in code. Levels per the playbook (`loud.mjs --check`).

## 12. Video layers

BG1: the arena (or the shop's terminal backdrop); BG0: the title's lettering; backdrop: a gradient set per line.
Sprites: the Daemon (16 px, 4 frames) and its translucent glow, threats (8, 16 and 32 px), towers (16 px; offline in a
dim translucent palette), pickups (8 px), explosions. Overlay: tracers, rings, shields, tags, health bars, HUD and the
shop's panels (see-through, CGRAM 200-202).

## 13. Persistence (save slots)

| Slots | Contents |
|---|---|
| 0 | Format version |
| 1 | Last initials entered |
| 10–39 | Top 10, 3 slots each: score, initials, wave |
| 40 | NVRAM shards unspent |
| 41 | NVRAM shards earned in all |
| 42–48 | Firmware levels |
| 50 | Best wave |

## 14. Asset budget

| Asset | Budget |
|---|---|
| Code | 49.5 KB of the 64 KB limit, packed with strip on |
| Tiles | 763 of 1,024 (backgrounds 559 of 575, sprites 204 of 448) |
| Sprites | up to 72 threats, 30 pickups, 14 towers, 8 explosions, the Daemon and its glow (128 in OAM) |
| Songs / SFX | 5 songs, 27 effects |

## 15. Implementation plan

1. **Vertical slice**: arena, Daemon, packets, the pulse laser. **Built** with step 3.
2. **The art proof.** Done by the art script in one pass with the rest (port); to be agreed with the user.
3. **Core mechanics**: shop, boot and drain, pickups, merging, fusion. **Built.**
4. **Threats**: the table of section 7, mutations, anomalies, the boss. **Built.**
5. **Content**: endless waves (section 6). **Built.**
6. **Flow**: title, firmware, records, pause. **Built.**
7. **Art pass.**
8. **Audio pass.**
9. **Balance and polish**: bot sweep, label, Library entry. **Results:** `sweep.mjs --seeds 10`: the bot reaches wave 9.3 (skill 1) and 11.1 (skill 0.6) on average, range 5 to 21, no failures; a 20,000-frame soak at 0.6 ms median per frame, OAM at most 20. The PNG cart (`release.js`) is still to make: it needs Playwright.

## 16. Open questions

- Items are all one cell (the concept's W×H shapes and rotation are left out: a d-pad cursor and 18 px cells).
- Hotfix boot costs (0 to 2) and the starting Sentry are this port's choice.
- The concept's Entity category (sector buildings) and the minimap are left out (one screen shows everything).
- Shop slots cannot be frozen.
- The Daemon is 16 px (the concept's sprite guide says 32): small enough to weave through a crowd on a 256 px screen.
