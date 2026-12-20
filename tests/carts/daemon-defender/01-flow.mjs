// Daemon Defender: the screens in order (title, firmware, records, shop, wave, cleared, game over, initials) and their cues.
import { newGame, M, sfxLog, musicLog, pick } from './lib.mjs';
let fails = 0;
const ok = (c, name, extra = '') => { console.log(`${c ? 'PASS' : 'FAIL'} ${name} ${extra}`); if (!c) fails++; };

// 1. The title and its menu.
{
  const vm = newGame(1, { title: true }), p = vm.probe(); vm.run(3);
  ok(p.state === 'title' && p.playing === p.SONG.title, 'the game opens on the title, with its song');
  vm.press('DOWN'); ok(p.titleSel === 1, 'DOWN moves down the menu'); vm.press('UP'); ok(p.titleSel === 0, 'and UP back');
  vm.press('DOWN'); vm.press('A'); ok(p.state === 'firm', 'FIRMWARE opens the root terminal');
  vm.press('B'); ok(p.state === 'title', 'B goes back to the title');
  vm.press('DOWN'); vm.press('DOWN'); vm.press('A'); ok(p.state === 'records', 'RECORDS opens the records');
  vm.run(25); vm.press('START'); ok(p.state === 'title', 'START goes back');
  vm.press('A');
  ok(p.state === 'shop' && p.playing === p.SONG.bios, 'START RUN opens the BIOS shop, with its song');
  ok(p.inv.D[0]?.id === 'pulse' && p.inv.G[7]?.id === 'sentry' && p.data === 20 && p.integrity === 20, 'a run starts with a pulse laser, a sentry, 20 Data and 20 integrity');
}

// 2. Shop to wave to cleared and back.
{
  const vm = newGame(2), p = vm.probe(); musicLog(vm);
  pick(vm, p, 'run');
  ok(p.state === 'wave' && p.wave === 1 && musicLog(vm).includes(p.SONG.combat), 'RUN starts wave 1 with the combat song');
  ok(p.queue.length > 0 && p.dmn, 'with threats queued and the daemon in the arena');
  p.queue = []; for (const e of p.enemies) e.dead = true; vm.run(2);
  ok(p.state === 'clear', 'a wave with nothing left is cleared');
  const d = p.data; vm.run(160);
  ok(p.state === 'shop' && p.wave === 2 && p.data >= d, 'then the shop opens for wave 2, the bonus paid');
}

// 3. Pause.
{
  const vm = newGame(3), p = vm.probe(); pick(vm, p, 'run'); vm.run(120);
  vm.press('START'); ok(p.paused, 'START pauses the wave');
  const pos = p.enemies.map((e) => e.y.toFixed(2)).join(); vm.run(30); ok(p.enemies.map((e) => e.y.toFixed(2)).join() === pos, 'and the threats stand still');
  vm.press('DOWN'); vm.press('A'); vm.run(2);
  ok(!p.paused && p.state === 'shop' && p.wave === 1, 'RESTART RUN starts a new run in the shop');
  vm.press('START'); vm.press('UP'); vm.press('A'); ok(p.state === 'title' && !p.paused, 'QUIT TO TITLE goes back to the title');
}

// 4. Game over, shards, initials and records.
{
  const vm = newGame(4), p = vm.probe(); pick(vm, p, 'run'); vm.run(5);
  p.score = 4321; p.wave = 6; p.integrity = 1; musicLog(vm); sfxLog(vm);
  p.mkEnemy('packet', 128, 196); vm.run(30);
  ok(p.state === 'over' && p.rank === 0, 'a threat reaching the core at 1 integrity is a KERNEL PANIC, with a rank in the top 10');
  ok(musicLog(vm).includes(p.SONG.crash), 'the crash song plays');
  ok(p.shardsWon === 5 + 2 && vm.m.save[p.NV_SHARDS] === 7, 'shards for waves cleared and score are saved', `${p.shardsWon}`);
  vm.run(100); vm.press('A'); ok(p.state === 'initials', 'A asks for initials');
  vm.run(25); vm.press('UP'); vm.press('START');
  ok(p.state === 'records' && p.topTen()[0].score === 4321 && p.topTen()[0].initials === 'BAA' && p.topTen()[0].wave === 6, 'START saves them, with the wave reached', JSON.stringify(p.topTen()[0]));
}

// 5. Firmware upgrades are bought with shards and kept.
{
  const save = new Int32Array(256); save[0] = 1; save[40] = 5;
  const vm = newGame(5, { title: true, save }), p = vm.probe(); vm.run(2);
  vm.press('DOWN'); vm.press('A'); vm.press('A');
  ok(vm.m.save[p.NV_LV] === 1 && vm.m.save[p.NV_SHARDS] === 3, 'A buys CORE INTEGRITY level 1 for 2 shards');
  vm.press('UP'); vm.press('A');
  ok(vm.m.save[p.NV_SHARDS] === 5 && vm.m.save[p.NV_LV] === 0, 'RESPEC refunds every shard');
  vm.press('DOWN'); vm.press('A'); vm.press('B'); vm.press('A');
  ok(p.maxIntegrity === 24, 'and a run then starts with the extra integrity', `${p.maxIntegrity}`);
}

// 6. Frames are quick in a busy wave.
{
  const vm = newGame(6), p = vm.probe(); p.wave = 10; pick(vm, p, 'run'); const times = [];
  for (let i = 0; i < 900; i++) { vm.step(i % 60 < 30 ? M('LEFT') : M('RIGHT')); if (i > 200) times.push(vm.m.stats.cpu); }
  times.sort((a, b) => a - b); const p99 = times[Math.floor(times.length * 0.99)];
  ok(p99 < 8 * (process.env.CI ? 3 : 1), 'frames are quick', `99th percentile ${p99.toFixed(2)} ms, ${p.enemies.length} threats`);
}
console.log(fails ? 'SOME FAILED' : 'ALL PASS'); process.exit(fails ? 1 : 0);
