// The bot for tools/devkit/sweep.mjs: plays Daemon Defender by itself.
//   node tools/devkit/sweep.mjs daemon-defender --seeds 8 --set skill=0.5,1
// In the shop it uses the cart's autoShop() (buy what fits, towers first) and starts the wave; in a wave it steers the
// daemon to pickups and to the threat nearest the core. skill: how sharp the steering is (0 drifts, 1 is tight).
import { M, newGame as boot } from './lib.mjs';

export const defaults = { frames: 60000, seeds: 6, set: { skill: [0.5, 1] } };
export const newGame = (seed) => boot(seed);
export const setup = () => {};

export function pad(vm, p, frame, opts) {
  const skill = opts.skill ?? 1;
  if (p.state === 'shop') { p.autoShop(); p.startWave(); return 0; }
  if (p.state === 'clear') return frame % 2 ? M('A') : 0;
  if (p.state !== 'wave') return 0;
  const d = p.dmn;
  let tx = 128, ty = 150;
  const threat = p.enemies.slice().sort((a, b) => Math.hypot(a.x - 128, a.y - 204) - Math.hypot(b.x - 128, b.y - 204))[0];
  const pk = p.pickups.filter((q) => !q.mag).sort((a, b) => Math.hypot(a.x - d.x, a.y - d.y) - Math.hypot(b.x - d.x, b.y - d.y))[0];
  if (threat && Math.hypot(threat.x - 128, threat.y - 204) < 100) { tx = threat.x; ty = threat.y + 24; }
  else if (pk) { tx = pk.x; ty = pk.y; }
  else if (threat) { tx = threat.x; ty = threat.y + 40; }
  if ((frame * 7919) % 100 >= skill * 100) return 0; // a less skilled bot misses some frames of steering
  let m = 0;
  if (tx < d.x - 3) m |= M('LEFT'); if (tx > d.x + 3) m |= M('RIGHT');
  if (ty < d.y - 3) m |= M('UP'); if (ty > d.y + 3) m |= M('DOWN');
  return m;
}

export const finished = (p) => p.state === 'over' || p.state === 'initials' || p.state === 'records' || p.wave > 20;
export function result(p) { return { wave: p.wave, score: p.score, kills: p.kills, problems: [] }; }
