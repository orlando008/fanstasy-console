// Daemon Defender: the art made by art.py is in the cart and on the screen.
import { newGame, pick } from './lib.mjs';
let fails = 0;
const ok = (c, name, extra = '') => { console.log(`${c ? 'PASS' : 'FAIL'} ${name} ${extra}`); if (!c) fails++; };
const NAMES = ['daemon0', 'daemon1', 'daemon2', 'daemon3', 'glow', 'data', 'cycle', 'nvram', 'packet0', 'packet1', 'worm_head', 'worm_seg',
  'trojan0', 'trojan1', 'spy0', 'spy1', 'boss0', 'boss1', 'rogue0', 'rogue1', 'thread', 'rootkit0', 'rootkit1', 'twr_sentry', 'twr_firewall',
  'twr_ice', 'twr_scanner', 'twr_rail', 'twr_shield', 'twr_tracker', 'ico_pulse', 'ico_scatter', 'ico_gc', 'ico_prism', 'ico_overclk',
  'ico_magnet', 'ico_thrust', 'boom0', 'boom1', 'boom2', 'boom3'];
const tileEmpty = (vm, t) => { for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) if (vm.cart.tiles[(Math.floor(t / 16) * 8 + y) * 128 + (t % 16) * 8 + x]) return false; return true; };
{
  const vm = newGame(1), p = vm.probe(); vm.run(2);
  const { sprites, scenes, colors } = p.ART;
  const missing = NAMES.filter((n) => !sprites[n]);
  ok(!missing.length, 'every sprite the code draws is in the ART block', missing.join(','));
  ok(Object.values(p.IT).every((d) => sprites[d.ico]), 'every item has an icon');
  ok(Object.values(sprites).every((s) => { for (let j = 0; j < s.size / 8; j++) for (let i = 0; i < s.size / 8; i++) if (!tileEmpty(vm, s.tile + j * 16 + i)) return true; return false; }), 'every sprite is drawn (not all empty tiles)');
  ok(['arena', 'bios', 'logo'].every((n) => scenes[n]), 'the arena, the shop backdrop and the logo are scenes');
  ok(['INK', 'WHITE', 'CYAN', 'GREEN', 'RED', 'AMBER', 'MAGENTA', 'GLASS', 'GLASSC', 'GLASSR'].every((n) => colors[n]), 'the overlay colours are named');
  ok(colors.GLASS >= 192 && colors.GLASSC >= 192 && colors.GLASSR >= 192 && colors.WHITE < 192, 'panel fills are see-through (192 up) and text solid');
}
{
  const vm = newGame(2, { title: true }); vm.run(3);
  ok(vm.ppu.layers[0].show, 'the title shows the logo on layer 0'); vm.press('A'); vm.run(3); ok(!vm.ppu.layers[0].show, 'and the shop does not');
  const p = vm.probe(); pick(vm, p, 'run'); vm.run(600);
  ok(vm.ppu.oamCount <= 128, 'a wave stays within 128 sprites', `${vm.ppu.oamCount}`);
}
console.log(fails ? 'SOME FAILED' : 'ALL PASS'); process.exit(fails ? 1 : 0);
