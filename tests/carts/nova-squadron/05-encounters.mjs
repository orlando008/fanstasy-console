import {newGame,M,sfxLog} from './lib.mjs';
let fails=0;const ok=(v,n)=>{console.log((v?'PASS ':'FAIL ')+n);if(!v)fails++;};
{
 const vm=newGame(20),p=vm.probe();
 const e=p.spawnEnemy('interceptor',100);e.x=210;e.cool=25;
 const start=e.x;vm.run(1);
 ok(start-e.x>1.6&&e.warn>0,'fast fighter rushes and telegraphs a shot');
 vm.run(24);ok(p.hostile.length>0,'fighter releases its warned attack');
 const c=p.spawnEnemy('carrier',140);c.x=220;c.cool=1;vm.run(1);
 ok(p.enemies.some(e=>e.kind==='mine'),'carrier deploys destructible mine');
 const mine=p.enemies.find(e=>e.kind==='mine');p.shots.push({x:mine.x-5,y:mine.y});vm.run(1);
 ok(!p.enemies.includes(mine),'autocannon destroys mine');
}
{
 const vm=newGame(21),p=vm.probe();
 const t=p.spawnDeck(false,110,42);t.x=95;const turret=p.enemies.find(e=>e.kind==='turret');turret.x=127;
 ok(p.deckHit(110,180)&&!p.deckHit(110,147),'deck collision matches floor silhouette');
 vm.run(1);ok(Math.abs(t.x-94.35)<.001&&Math.abs(turret.x-126.35)<.001,'deck and turret move together');
 p.shots.push({x:100,y:180,vx:2,vy:0});vm.run(1);
 ok(!p.shots.some(q=>q.y===180),'solid terrain blocks gunfire');
 turret.hp=1;p.shots.push({kind:'rocket',x:turret.x-4,y:turret.y-2,vx:3.5,vy:1.9,dmg:2,blast:16,life:40});vm.run(1);
 ok(!p.enemies.includes(turret)&&p.pickups.length===2,'surface rocket destroys defense and drops salvage');
 ok(p.pickups.every(q=>!p.deckHit(q.x,q.y)),'defense salvage stays outside solid terrain');
 t.x=p.px-10;t.y=p.py;t.h=42;vm.run(1);
 ok(p.lives===2&&p.terrain.length===0&&p.invuln===120,'terrain collision costs life and restores safe checkpoint');
}
{
 const vm=newGame(22),p=vm.probe();p.spawnBoss();p.boss.x=220;p.boss.cool=25;vm.run(1);
 ok(p.boss.warn>0&&p.hostile.length===0,'boss gives advance warning before volley');
 ok(sfxLog(vm).some(([n])=>n===p.SFX.warning),'boss warning has sound cue');
 vm.run(24);ok(p.hostile.length===2,'first phase emits two shots');
 p.hostile.length=0;p.boss.hp=30;vm.run(1);ok(p.boss.phase===2,'boss changes to phase two');
 p.boss.cool=25;vm.run(25);ok(p.hostile.length===3,'phase two emits spread');
 p.hostile.length=0;p.boss.hp=10;vm.run(1);ok(p.boss.phase===3,'boss changes to final phase');
 p.boss.cool=25;vm.run(25);ok(p.hostile.length===5,'phase three emits broad volley');
}
{
 const vm=newGame(23),p=vm.probe();p.invuln=3000;let kinds=new Set(),decks=new Set();
 for(let i=0;i<1499;i++){vm.run(1);p.enemies.forEach(e=>kinds.add(e.kind));p.terrain.forEach(t=>decks.add(t.top));}
 ok(['scout','interceptor','carrier','gunboat','turret','mine'].every(k=>kinds.has(k)),'seeded sortie encounters all six enemy types');
 ok(decks.size===2,'sortie contains ceiling and floor terrain');
 vm.run(1);ok(p.boss&&p.terrain.length===0,'boss checkpoint clears terrain');
}
console.log(fails?'SOME FAILED':'ALL PASS');process.exit(fails?1:0);
