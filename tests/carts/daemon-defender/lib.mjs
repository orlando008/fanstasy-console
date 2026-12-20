// The test helpers for Daemon Defender: boot the cart with its variables exposed.
import { fileURLToPath } from 'node:url';
import { BTN, boot } from '../../../tools/devkit/harness.mjs';
export { BTN };
export const CART = process.env.DD_CART || fileURLToPath(new URL('../../../carts/daemon-defender.nova', import.meta.url));

const PROBE = `__expose(() => ({
  get state() { return state; }, get paused() { return paused; }, get timer() { return timer; }, get playing() { return playing; },
  get score() { return score; }, set score(v) { score = v; }, get wave() { return wave; }, set wave(v) { wave = v; },
  get data() { return data; }, set data(v) { data = v; }, get cycles() { return cycles; }, set cycles(v) { cycles = v; },
  get integrity() { return integrity; }, set integrity(v) { integrity = v; }, get maxIntegrity() { return maxIntegrity; },
  get inv() { return inv; }, get offers() { return offers; }, set offers(v) { offers = v; }, get hand() { return hand; },
  get cur() { return cur; }, set cur(v) { cur = v; }, get CELLS() { return CELLS; },
  get dmn() { return dmn; }, get enemies() { return enemies; }, get pickups() { return pickups; }, get towers() { return towers; },
  get weapons() { return weapons; }, get queue() { return queue; }, set queue(v) { queue = v; }, get powered() { return powered; },
  get dstat() { return dstat; }, get clockSlow() { return clockSlow; }, get targetMode() { return targetMode; }, get kills() { return kills; },
  get ART() { return ART; }, get rank() { return rank; }, get initials() { return initials; }, get titleSel() { return titleSel; },
  get pauseSel() { return pauseSel; }, get firmSel() { return firmSel; }, get fused() { return fused; }, get shardsWon() { return shardsWon; },
  SFX, SONG, IT, EN, NV, TOP_SLOT, ENTRY, NV_SHARDS, NV_LV, insertTop, topTen, packInitials, unpackInitials,
  mkEnemy, hurt, kill, dropPickup, collect, startWave, enterShop, autoShop, mergePass, fusePass, itemStats, findCell, waveList, bootPlan,
}));`;

/** A new game. title: true to start on the title (otherwise straight into a new run's shop). save: a save to start from. */
export const newGame = (seed = 1, { title = false, save = null } = {}) =>
  boot(CART, { seed, save, extra: (title ? '' : 'skipTitle = true;') + PROBE });
export const M = (...names) => names.reduce((m, n) => m | (1 << BTN[n]), 0);
export const sfxLog = (vm) => { const r = vm.audioLog.filter((a) => a[1] === 'sfx').map((a) => [a[2], a[3]]); vm.audioLog.length = 0; return r; };
export const musicLog = (vm) => { const r = vm.audioLog.filter((a) => a[1] === 'music').map((a) => a[2]); vm.audioLog.length = 0; return r; };
/** An item instance. */
export const item = (id, t = 1) => ({ id, t, lk: false });
/** Move the shop cursor straight to a cell and press A. */
export const pick = (vm, p, id, g = '', i = 0) => { p.cur = p.findCell(id, g, i); vm.press('A'); };
