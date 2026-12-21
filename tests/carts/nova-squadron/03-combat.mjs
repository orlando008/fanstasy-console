import {newGame,M,sfxLog} from './lib.mjs';
let fails=0;const ok=(v,n)=>{console.log((v?'PASS ':'FAIL ')+n);if(!v)fails++;};
{
 const vm=newGame(2),p=vm.probe(),x=p.px,y=p.py;
 p.invuln=999;vm.run(10,M('RIGHT','UP'));ok(Math.abs(Math.hypot(p.px-x,p.py-y)-18)<.01,'diagonal movement is normalized to 1.8px/frame');
 vm.run(200,M('LEFT','UP'));ok(p.px===16&&p.py===29,'ship is clamped to the playfield');
 vm.run(200,M('DOWN','RIGHT'));ok(p.px===240&&p.py===185,'bottom-right limits work');
}
{
 const vm=newGame(1),p=vm.probe();
 vm.run(17,M('A'));ok(p.shots.length===3,'autocannon fires once per eight frames');
 ok(sfxLog(vm).some(([n,ch])=>n===p.SFX.fire&&ch>=6),'gunfire effect uses an effects channel');
 p.shots.length=0; p.spawnEnemy('scout',p.py);const target=p.enemies.at(-1); target.x=p.px+24;
 p.shots.push({x:target.x-5.5,y:target.y});vm.run(1);
 ok(target.hp===1,'a hit damages a scout');
 p.shots.push({x:target.x-5.5,y:target.y});vm.run(1);
 ok(p.kills===1&&p.score===100,'destroying a scout pays 100 points once');
}
{
 const vm=newGame(3),p=vm.probe();p.hostile.push({x:p.px,y:p.py,vx:0,vy:0});vm.run(1);
 ok(p.lives===2&&p.invuln===120,'hit costs one life and grants 120-frame protection');
 p.hostile.push({x:p.px,y:p.py,vx:0,vy:0});vm.run(1);ok(p.lives===2,'protected ship cannot lose another life');
}
{
 const vm=newGame(4),p=vm.probe();
 p.spawnBoss();p.boss.x=220;p.boss.hp=2;
 p.shots.push({x:214,y:p.boss.y});vm.run(1);
 ok(p.boss.hp===1&&p.state==='play','boss can be damaged');
 p.shots.push({x:214,y:p.boss.y});vm.run(1);
 ok(p.cleared&&p.state==='over'&&p.score===8000,'destroying the boss clears the sortie and awards 5000 points plus life bonus');
}
{
 const vm=newGame(4),p=vm.probe();vm.run(40);
 ok(p.enemies.length>0&&p.enemies.length<=16,'first enemy formation spawns');
 p.spawnBoss();p.boss.x=220;p.boss.hp=30;p.boss.phase=2;p.boss.cool=25;vm.run(25);
 ok(p.hostile.length===3,'second boss phase fires a three-round spread');
 p.boss.age=p.FLIGHT.bossLimit+1;vm.run(1);
 ok(p.state==='over'&&!p.cleared,'boss timer ends an abandoned sortie');
}
console.log(fails?'SOME FAILED':'ALL PASS');process.exit(fails?1:0);
