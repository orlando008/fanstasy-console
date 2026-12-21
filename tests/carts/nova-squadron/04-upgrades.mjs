import {newGame,M,sfxLog} from './lib.mjs';
let fails=0;const ok=(v,n)=>{console.log((v?'PASS ':'FAIL ')+n);if(!v)fails++;};
{
 const vm=newGame(5),p=vm.probe();
 p.addEnergy(p.px,p.py,2);vm.run(1);
 ok(p.energy===2&&p.score===50&&p.pickups.length===0,'salvage collects and awards 25 each');
 p.energy=12;p.addEnergy(p.px,p.py);vm.run(1);ok(p.energy===12,'energy bank capped');
 vm.run(18,M('B'));ok(p.moduleOpen&&p.energy===12,'one B press opens menu; holding does not buy or close');
 const t=p.timer;vm.run(45);ok(p.timer===t,'menu freezes simulation');
 vm.run(30,M('A'));ok(p.upgrades[0]===1&&p.energy===10&&p.moduleOpen,'one A press buys and holding does not repeat');
 vm.run(1);vm.press('A');vm.press('A');ok(p.upgrades[0]===2&&p.energy===8&&p.moduleOpen,'maxed upgrade does not charge');
 vm.press('RIGHT');ok(p.moduleCursor===1&&p.energy===8,'arrows select without spending');
 vm.press('A');ok(p.upgrades[1]===1&&p.energy===5&&p.moduleOpen,'buy rail without leaving menu');
 vm.press('RIGHT');vm.press('A');ok(p.upgrades[2]===1&&p.energy===1,'multiple purchases in one visit');
 vm.press('RIGHT');vm.press('A');ok(p.upgrades[3]===0&&p.energy===1&&p.moduleOpen,'unaffordable purchase leaves bank unchanged');
 vm.press('B');ok(!p.moduleOpen&&p.energy===1,'B closes menu without buying');
 vm.run(1,M('A'));ok(p.shots.some(q=>q.kind==='cannon'&&q.dmg===1)&&p.shots.some(q=>q.kind==='rail'&&q.vy<0&&q.dmg===2),'rail adds separate upward ballistic shot');
}
{
 const vm=newGame(9),p=vm.probe();
 p.energy=12;p.buyModule(1);p.buyModule(5);
 vm.run(1,M('A'));vm.run(1,M('A','B'));vm.run(10,M('A'));
 ok(p.moduleOpen&&p.energy===4,'holding fire while opening menu cannot buy');
 vm.run(1);vm.press('RIGHT');vm.press('A');
 ok(p.moduleOpen&&p.upgrades[1]===2&&p.upgrades[5]===1&&p.energy===1,'first press buys next rail rank without disabling beam');
 vm.press('A');ok(p.energy===1,'maxed rail does not charge');
 vm.press('B');ok(!p.moduleOpen,'menu closes after weapon purchase');
}
{
 const vm=newGame(6),p=vm.probe();p.energy=0;ok(!p.buyModule(4)&&p.upgrades[4]===0,'unaffordable upgrade rejected');
 for(const i of [1,2,3,3,4,5,6,6]){p.energy=12;p.buyModule(i);}
 p.spawnEnemy('scout',35);p.enemies[0].x=180;
 vm.run(1,M('A'));
 const kinds=p.shots.map(q=>q.kind);
 ok(kinds.includes('beam')&&kinds.includes('cannon')&&kinds.includes('rail')&&p.shots.some(q=>q.kind==='beam'&&q.vy>0),'beam, rail and cannon fire together on distinct lanes');
 ok(p.shots.filter(q=>q.kind==='flak'&&q.owner===0).length===2,'flak fires angled pair');
 ok(p.shots.filter(q=>q.kind==='rocket'&&q.owner===0).length===2&&p.shots.some(q=>q.kind==='rocket'&&q.vy<0),'second rocket mount fires upward');
 ok(p.shots.some(q=>q.kind==='seeker'&&q.vy<0),'guided missile steers toward target');
 ok(p.wingmen.length===2&&p.wingmen.every(w=>p.shots.some(q=>q.kind==='cannon'&&q.owner===w.id)),'two wingmen provide full cannon fire');
 ok(p.shots.length<=p.MAX_SHOTS,'combined weapons remain inside shot budget');
 for(const i of [1,2,4,5]){p.energy=12;p.buyModule(i);}
 p.invuln=9999;
 let peak=0,seen=new Set();
 for(let i=0;i<240;i++){vm.step(M('A'));peak=Math.max(peak,p.shots.length);for(const q of p.shots)seen.add(q.kind);}
 ok(['cannon','rail','beam','flak','rocket','seeker'].every(k=>seen.has(k))&&peak<=p.MAX_SHOTS,'all six weapon types sustain fire at max rank within cap');
}
{
 const vm=newGame(7),p=vm.probe();p.energy=12;p.buyModule(5);
 p.spawnEnemy('gunboat',p.py+8);p.spawnEnemy('gunboat',p.py+10);
 p.enemies[0].x=p.px+24;p.enemies[1].x=p.px+39;
 const [a,b]=p.enemies;vm.run(5,M('A'));
 ok(a.hp<=10&&b.hp<=10&&p.shots.find(q=>q.kind==='beam')?.hits.length===2,'piercing beam hits both targets while cannon remains active');
}
{
 const vm=newGame(8),p=vm.probe();p.energy=12;p.buyModule(0);p.buyModule(1);p.buyModule(7);
 p.energy=8;p.score=600;p.snapshot();p.score=900;p.energy=10;
 const hit=()=>{p.invuln=0;p.hostile.push({x:p.px,y:p.py,vx:0,vy:0});vm.run(1);};
 hit();ok(p.shield===1&&p.lives===3,'shield absorbs first hit');
 hit();ok(p.shield===0&&p.lives===3,'shield absorbs second hit');
 hit();ok(p.lives===2&&p.score===600&&p.energy===4&&p.upgrades[0]===1&&p.upgrades[1]===0&&p.invuln===120,'death restores checkpoint, halves energy, retains thruster and loses weapons');
 p.score=777;p.energy=11;p.restoreCheckpoint(false);
 ok(p.score===600&&p.energy===4&&p.upgrades[1]===0&&p.lives===2,'manual restart cannot undo the death penalty');
}
console.log(fails?'SOME FAILED':'ALL PASS');process.exit(fails?1:0);
