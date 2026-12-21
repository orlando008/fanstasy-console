// The test helpers for Nova Squadron: boot the cart with its variables exposed.
import { fileURLToPath } from 'node:url';
import { BTN, boot } from '../../../tools/devkit/harness.mjs';
export { BTN };
export const CART = fileURLToPath(new URL('../../../carts/nova-squadron.nova', import.meta.url));

// Whatever a test needs to read or set is exposed here (the cart's code runs in one scope, so getters see its variables).
// Add to this list as the game grows.
const PROBE = `__expose(() => ({
  get state() { return state; }, get paused() { return paused; }, get timer() { return timer; }, set timer(v) { timer=v; }, get playing() { return playing; },
  get score() { return score; }, set score(v) { score = v; }, get lives() { return lives; }, set lives(v) { lives = v; },
  get enemies() { return enemies; }, get shots() { return shots; }, get hostile() { return hostile; }, get px() { return px; }, get py() { return py; }, get boss() { return boss; }, get invuln() { return invuln; }, set invuln(v) { invuln=v; }, get cleared() { return cleared; }, get kills() { return kills; }, get scroll() { return scroll; }, spawnEnemy, spawnBoss, spawnDeck, deckHit, get terrain() { return terrain; }, get hazards(){return hazards;}, get stage(){return stage;}, MISSIONS, startStage, campaignEncounter, spawnLightning, spawnGate, spawnRock, lightningHit, logicUpdate:update, FLIGHT, FOES, get ART() { return ART; }, mget: (x, y) => mget(x, y), get rank() { return rank; }, get initials() { return initials; },
  get titleSel() { return titleSel; }, get pauseSel() { return pauseSel; },
  get wingmen(){return wingmen;},MAX_SHOTS,MAX_WINGS,WING_GAP,loseWing,towWings, get energy() { return energy; }, set energy(v) { energy=v; }, get upgrades() { return upgrades; }, get shield() { return shield; }, get pickups() { return pickups; }, get moduleSel() { return moduleSel; }, get moduleCursor() { return moduleCursor; }, get moduleOpen() { return moduleOpen; }, addEnergy, buyModule, snapshot, restoreCheckpoint, collectEnergy, MODS, get checkpoint() { return checkpoint; },
  get difficulty(){return difficulty;},set difficulty(v){difficulty=v;},get continuesLeft(){return continuesLeft;},get usedContinue(){return usedContinue;},get recordDiff(){return recordDiff;},get loadedField(){return loadedField;},sget:(x,y)=>sget(x,y),startGame,damagePlayer,hostileShot,gameOver,toTitle,DIFFS,tableSlot,SFX, SONG, TOP_SLOT, ENTRY, insertTop, topTen, packInitials, unpackInitials,
}));`;

/** A new game. title: true to start on the title (otherwise straight into play). save: a save to start from. */
export const newGame = (seed = 1, { title = false, save = null, campaign = false } = {}) =>
  boot(CART, { seed, save, extra: (campaign?'':'testSortie = true;') + (title ? '' : 'skipTitle = true;') + PROBE });
export const M = (...names) => names.reduce((m, n) => m | (1 << BTN[n]), 0);
/** The sfx commands since the last call: [[n, channel], ...]. */
export const sfxLog = (vm) => { const r = vm.audioLog.filter((a) => a[1] === 'sfx').map((a) => [a[2], a[3]]); vm.audioLog.length = 0; return r; };
export const musicLog = (vm) => { const r = vm.audioLog.filter((a) => a[1] === 'music').map((a) => a[2]); vm.audioLog.length = 0; return r; };
