// Daemon Defender: its screens, for node tools/devkit/gallery.mjs daemon-defender.
import { newGame, item, pick } from './lib.mjs';

/** The main character's sprites (their names in art.py). */
export const hero = ['daemon0', 'daemon1', 'daemon2', 'daemon3'];

export default function screens(shot) {
  const vm = newGame(1, { title: true });
  vm.run(90); shot(vm, 'title');
  vm.press('DOWN'); vm.press('A'); vm.run(10); shot(vm, 'firmware'); vm.press('B');
  vm.press('DOWN'); vm.press('DOWN'); vm.press('A'); vm.run(30); shot(vm, 'records'); vm.press('START'); vm.run(5);
  const g = newGame(2), p = g.probe(); g.run(5); shot(g, 'shop');
  p.inv.R[0] = item('firewall', 2); p.inv.K[0] = item('shield'); p.inv.G[0] = item('rail'); p.inv.D[1] = item('scatter'); p.inv.S[0] = item('ice');
  pick(g, p, 'slot', 'S', 0); g.run(2); shot(g, 'shop-holding');
  g.press('B'); p.cycles = 30; pick(g, p, 'run'); g.run(420); shot(g, 'wave');
  p.mkEnemy('rootkit', 120, 170); p.mkEnemy('rogue', 150, 120); p.mkEnemy('trojan', 90, 70); p.mkEnemy('spy', 160, 60); p.mkEnemy('boss', 128, 40);
  g.run(20); shot(g, 'mutations');
  g.press('START'); g.run(5); shot(g, 'pause'); g.press('START');
  p.integrity = 1; p.mkEnemy('packet', 128, 196); g.run(40); shot(g, 'kernel-panic');
}
