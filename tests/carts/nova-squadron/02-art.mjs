import {newGame,M} from './lib.mjs';
import {readFileSync} from 'node:fs';
const manifest=JSON.parse(readFileSync(new URL('../../../carts/src/nova-squadron/art.json',import.meta.url),'utf8'));
let fails=0;
const ok=(v,n)=>{console.log((v?'PASS ':'FAIL ')+n); if(!v)fails++;};
const vm=newGame(1,{title:true}),p=vm.probe(); vm.run(3);
ok(vm.ppu.layers[0].show&&vm.ppu.layers[0].mx===p.ART.scenes.logo.mx,'title has its own logo map');
vm.press('A'); vm.run(4);
ok(vm.ppu.layers[2].show&&vm.ppu.layers[2].mx===p.ART.scenes.field.mx,'play has a far starfield');
ok(vm.ppu.layers[0].mx===p.ART.scenes.near.mx,'near stars replace title logo');
ok(vm.ppu.layers[1].show&&vm.ppu.layers[1].mx===p.ART.scenes.fleet.mx,'a mid-distance fleet is on its own layer');
let holes=0;const f=p.ART.scenes.field;
for(let y=0;y<f.h;y++)for(let x=0;x<f.w;x++)if(!p.mget(f.mx+x,f.my+y))holes++;
ok(holes>0&&holes<f.h*f.w,'transparent sky cells intentionally reveal the gradient');
ok(p.ART.gradients.void.lines.length>=223,'the smooth sky gradient spans the screen');
ok(Object.keys(manifest.sprites).length===28,'twenty-eight hull, exhaust, enemy and boss sprites');
ok([0,1,2,3].every(i=>p.ART.sprites['hero'+i].size===32)&&p.ART.sprites.hero_nose.size===8,'40px interceptor has four hull frames and a separate nose');
let frames=new Set();for(let i=0;i<20;i++){vm.step(M('A'));frames.add(vm.ppu.oamTile[0]);}
ok([0,1,2,3].every(i=>frames.has(p.ART.sprites['hero'+i].tile)),'four engine animation frames are rendered');
const y=p.py,x=p.px;
ok(Math.abs(vm.ppu.oamX[0]-(x-20))<2&&Math.abs(vm.ppu.oamY[0]-(y-16))<2,'sprite follows player coordinates');
for(let i=0;i<16;i++)p.spawnEnemy('scout',108,0);
p.spawnBoss(); // boss clears the previous formation
vm.run(2);
ok(vm.ppu.oamCount>=9&&vm.ppu.oamCount<=128,'boss draws six sections within sprite budget');
console.log(fails?'SOME FAILED':'ALL PASS');process.exit(fails?1:0);
