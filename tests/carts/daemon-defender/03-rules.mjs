// Daemon Defender: the rules of the spec (sections 5 to 7), with its numbers.
import { newGame, M, sfxLog, item, pick } from './lib.mjs';
let fails = 0;
const ok = (c, name, extra = '') => { console.log(`${c ? 'PASS' : 'FAIL'} ${name} ${extra}`); if (!c) fails++; };
const near = (a, b, e = 1e-6) => Math.abs(a - b) < e;
/** A threat that stands still out of reach, so a wave in a test does not clear itself. */
const hold = (p) => { const e = p.mkEnemy('packet', 8, 20); e.sp = 0; return e; };

// Shop: buying, placing, selling, rerolling, merging.
{
  const vm = newGame(1), p = vm.probe();
  p.offers = [item('sentry'), item('magnet'), item('shield'), item('rail'), item('pulse')];
  p.data = 100; pick(vm, p, 'offer', 'O', 0);
  ok(p.data === 92 && p.inv.R[0]?.id === 'sentry', 'a module costs its Data and goes to the first free Registry socket');
  pick(vm, p, 'offer', 'O', 1); ok(p.inv.D[1]?.id === 'magnet', 'a hotfix goes to the Daemon grid');
  pick(vm, p, 'offer', 'O', 2); ok(p.inv.K[0]?.id === 'shield', 'SHIELD.SYS goes to the Kernel socket');
  pick(vm, p, 'slot', 'D', 1); ok(p.hand?.it.id === 'magnet' && !p.inv.D[1], 'A on an item picks it up');
  pick(vm, p, 'slot', 'G', 0); ok(p.inv.G[0] === null && p.hand, 'a hotfix will not go in a socket');
  pick(vm, p, 'slot', 'S', 2); ok(p.inv.S[2]?.id === 'magnet' && !p.hand, 'but goes in the stash');
  pick(vm, p, 'slot', 'S', 2); const d = p.data; pick(vm, p, 'sell'); ok(p.data === d + 3 && !p.hand, 'SELL pays 60% (6 Data item: 3)');
  pick(vm, p, 'slot', 'R', 0); vm.press('B'); ok(p.inv.R[0]?.id === 'sentry', 'B puts a held item back where it was');
  const d2 = p.data, o = p.offers.map((x) => x && x.id).join(); pick(vm, p, 'reroll'); ok(p.data === d2 - 2, 'a reroll costs 2 Data'); pick(vm, p, 'reroll'); ok(p.data === d2 - 5, 'and one more each time');
  p.offers = [item('sentry'), item('sentry'), null, null, null]; p.data = 100;
  pick(vm, p, 'offer', 'O', 0); pick(vm, p, 'offer', 'O', 1);
  const all = ['D', 'G', 'R', 'K', 'S'].flatMap((g) => p.inv[g]).filter(Boolean);
  ok(all.filter((x) => x.id === 'sentry' && x.t === 1).length === 1 && all.filter((x) => x.id === 'sentry' && x.t === 2).length === 1, 'three sentries merge into one sentry at tier 2 (four make a T2 and a T1)');
  const s = p.itemStats(item('sentry', 2));
  ok(near(s.dmg, 3) && near(s.cd, 45 / Math.sqrt(1.5)) && s.rng === 64, 'tier 2: damage x1.5, cooldown / sqrt(1.5), range +8');
}

// Fusion after a wave.
{
  const vm = newGame(2), p = vm.probe();
  p.inv.D[0] = item('pulse', 2); p.inv.D[1] = item('scatter'); p.inv.G[0] = item('sentry'); p.inv.G[1] = item('scanner'); p.inv.G[1].lk = true;
  p.enterShop();
  ok(p.inv.D[0]?.id === 'prism' && p.inv.D[0].t === 2 && !p.inv.D[1], 'PULSE.LSR beside SCATTER.EXE fuse into PRISM.LSR, at the higher tier');
  ok(p.inv.G[0]?.id === 'sentry' && p.inv.G[1]?.id === 'scanner', 'a locked item does not fuse');
}

// Boot and drain.
{
  const vm = newGame(3), p = vm.probe();
  p.inv.R[0] = item('rail'); p.inv.R[1] = item('rail'); p.cycles = 5; // sentry 2 + rail 4 + rail 4, inner first
  pick(vm, p, 'run');
  const on = p.towers.filter((t) => t.on).map((t) => t.it.id).sort().join();
  ok(on === 'rail' && near(p.cycles, 1, 0.05), 'boot: inner grids first, while Cycles last (one rail on, the other rail and the sentry off)', `${on} ${p.cycles}`);
  p.cycles = 1; p.queue = []; hold(p); vm.run(320);
  ok(!p.powered && p.cycles === 0, 'drain empties the pool, and the towers power down');
  p.cycles = 2.5; vm.run(2); ok(p.powered, 'with 2 Cycles they come back');
}

// Pickups: 1.5x by hand, 1x automatic.
{
  const vm = newGame(4), p = vm.probe(); pick(vm, p, 'run'); p.queue = []; hold(p); p.weapons.length = 0; vm.run(1);
  const d0 = p.data; p.dropPickup('data', p.dmn.x, p.dmn.y, 2); vm.run(1);
  ok(p.data === d0 + 3, 'a 2-Data pickup collected by hand pays 3');
    const d1 = p.data; p.dropPickup('data', 20, 200, 2); vm.run(p.dstat.auto + 120);
  ok(p.data - d1 >= 2 && p.data - d1 < 3 + 3, 'one left alone flies to the daemon after the delay and pays 2', `${p.data - d1}`);
}

// Threats: mutation, forking, escalation, the core.
{
  const vm = newGame(5), p = vm.probe(); pick(vm, p, 'run'); p.queue = []; p.enemies.length = 0; for (const t of p.towers) t.on = false; p.weapons.length = 0;
  const e = p.mkEnemy('packet', 128, 204 - 113); vm.run(10);
  ok(e.k === 'rogue' && e.sh === 2, 'a packet entering the Registry becomes an encrypted Rogue Process');
  p.hurt(e, 1, 'd'); ok(e.sh === 1 && p.enemies.length === 1, 'the shield takes the first hits');
  e.tag = 60; p.hurt(e, 1, 'd'); ok(p.enemies.filter((x) => x.k === 'thread').length === 2, 'hurt when tagged, it forks two threads');
  e.y = 204 - 57; vm.run(20);
  ok(e.k === 'rootkit' && p.clockSlow, 'in the Kernel it escalates to a Rootkit, and the clock slows');
  const i0 = p.integrity; e.y = 204 - 10; vm.run(3);
  ok(p.integrity === i0 - 4, 'a Rootkit reaching the core costs 4 integrity');
}

// Spyware steals Cycles; the dash dodges it.
{
  const vm = newGame(6), p = vm.probe(); pick(vm, p, 'run'); p.queue = []; p.enemies.length = 0; p.weapons.length = 0; for (const t of p.towers) t.on = false;
  p.cycles = 10; p.mkEnemy('spy', p.dmn.x, p.dmn.y); vm.run(1);
  ok(near(p.cycles, 7, 0.01), 'spyware touching the daemon steals 3 Cycles', `${p.cycles}`);
}
{
  const vm = newGame(12), p = vm.probe(); pick(vm, p, 'run'); p.queue = []; p.enemies.length = 0; p.weapons.length = 0; for (const t of p.towers) t.on = false;
  p.cycles = 0; hold(p); vm.run(1); sfxLog(vm);
  const spy = p.mkEnemy('spy', p.dmn.x, p.dmn.y); vm.run(1);
  ok(!sfxLog(vm).some(([n]) => n === p.SFX.back) && spy.sc === 0, 'at 0 Cycles a spyware takes nothing: no steal sound, no cooldown');
  p.cycles = 5; vm.run(1);
  ok(near(p.cycles, 2, 0.01), 'and steals as soon as there are Cycles again', `${p.cycles}`);
}
{ // abandoning a run banks its shards (doc 14: never lost), without a top-10 entry
  for (const [sel, name, end] of [[1, 'RESTART RUN', 'shop'], [2, 'QUIT TO TITLE', 'title']]) {
    const vm = newGame(13), p = vm.probe(); pick(vm, p, 'run'); p.wave = 5; p.score = 4100; vm.run(2);
    vm.press('START'); for (let k = 0; k < sel; k++) vm.press('DOWN'); vm.press('A');
    ok(p.state === end && vm.m.save[p.NV_SHARDS] === 4 + 2 && !p.topTen()[0].score, `${name} banks the run's shards (4 waves cleared + 2 for the score) and records no score`, `${vm.m.save[p.NV_SHARDS]}`);
  }
}

// Waves.
{
  const vm = newGame(7), p = vm.probe();
  const w1 = p.waveList(1), w5 = p.waveList(5);
  ok(w1.length === 8 && w1.every((k) => k === 'packet'), 'wave 1 is 8 packets');
  ok(w5.filter((k) => k === 'packet').length === 20 && w5.filter((k) => k === 'worm').length === 2 && w5.filter((k) => k === 'trojan').length === 1 && w5.filter((k) => k === 'spy').length === 1 && w5[w5.length - 1] === 'boss', 'wave 5: 20 packets, 2 worms, a trojan, a spyware and the boss last');
}

// Regressions found in review.
{
  const vm = newGame(9), p = vm.probe(); pick(vm, p, 'run'); p.queue = []; p.integrity = 1; p.score = 3000;
  p.mkEnemy('packet', 128, 194); p.mkEnemy('packet', 129, 194); p.mkEnemy('packet', 127, 194); vm.run(10);
  ok(p.state === 'over' && vm.m.save[p.NV_SHARDS] === p.shardsWon && p.topTen().filter((e) => e.score === 3000).length === 1, 'three threats reaching the core in one frame end the run once (shards and the top 10 counted once)');
}
{
  const vm = newGame(10), p = vm.probe();
  p.inv.G[0] = item('firewall'); p.inv.S[0] = item('magnet');
  pick(vm, p, 'slot', 'G', 0); pick(vm, p, 'slot', 'S', 0);
  ok(p.inv.S[0]?.id === 'firewall' && p.hand?.it.id === 'magnet', 'a module put on a stashed hotfix swaps them, the hotfix in hand');
  vm.press('B');
  ok(!p.inv.G.some((x) => x && x.id === 'magnet') && p.inv.S.some((x) => x && x.id === 'magnet'), 'B sends the hotfix to the stash, not into the empty socket it cannot use');
}
{
  const vm = newGame(11), p = vm.probe(); pick(vm, p, 'run'); p.queue = []; for (const t of p.towers) t.on = false; p.weapons.length = 0;
  const e = p.mkEnemy('packet', 128, 204 - 40); vm.run(10);
  ok(e.k === 'packet', 'a packet released inside the Kernel stays a packet (it never crossed a boundary)');
}

// Targeting mode.
{
  const vm = newGame(8), p = vm.probe(); pick(vm, p, 'run'); vm.press('B');
  ok(p.targetMode === 1, 'B switches the daemon to the threat nearest the core');
}
console.log(fails ? 'SOME FAILED' : 'ALL PASS'); process.exit(fails ? 1 : 0);
