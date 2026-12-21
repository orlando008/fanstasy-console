import {newGame,M,musicLog} from './lib.mjs';
let fails=0;const ok=(v,n)=>{console.log((v?'PASS ':'FAIL ')+n);if(!v)fails++;};
for(let d=0;d<3;d++){
 const v=newGame(12,{campaign:true,title:true}),p=v.probe();
 v.press('A');ok(p.state==='difficulty','difficulty menu opens');
 if(d===0)v.press('UP');if(d===2)v.press('DOWN');
 v.press('A');ok(p.state==='briefing'&&p.difficulty===d&&v.m.save[2]===d,'difficulty persists and briefing opens '+d);
 v.run(40,M('A'));ok(p.state==='briefing','held action does not skip briefing');
 v.run(1);v.press('A');ok(p.state==='play'&&p.lives===p.DIFFS[d].lives&&p.continuesLeft===p.DIFFS[d].continues,'mode starting resources '+d);
 const e=p.spawnEnemy('scout',80,0,false,null,100);p.hostileShot(180,90,0,2);
 ok(e.cool===Math.round(100*p.DIFFS[d].interval)&&Math.abs(p.hostile[0].vx-2*p.DIFFS[d].speed)<.001,'mode attack tuning '+d);
 p.score=100;p.energy=4;p.snapshot(0);p.score=500;p.energy=12;p.lives=1;p.damagePlayer();
 ok(p.state==='continue','last craft opens continue '+d);
 v.run(31);v.press('A');ok(p.state==='play'&&p.usedContinue&&p.lives===p.DIFFS[d].lives&&p.score===100&&p.energy<12,'continue rolls back and restores craft '+d);
 ok(p.continuesLeft===(d===0?-1:p.DIFFS[d].continues-1),'continue cost '+d);
 p.score=10000;p.gameOver();ok(p.rank===-1&&p.topTen(d)[0].score===0,'continued run not ranked '+d);
}
{
 const v=newGame(2,{campaign:true}),p=v.probe();p.lives=1;p.damagePlayer();v.run(31);v.press('B');ok(p.state==='over'&&!p.usedContinue,'decline continue ends run');
 p.insertTop({score:123,initials:'ACE',stage:2},0);
 p.insertTop({score:456,initials:'JET',stage:4},2);
 ok(p.topTen(0)[0].score===123&&p.topTen(1)[0].score===0&&p.topTen(2)[0].score===456,'score tables isolated');
 p.startStage(4);ok(v.m.save[4]===5,'deepest mission recorded');
}
{
 const save=new Int32Array(256);save[0]=1;save[1]=0x414243;save[10]=600;save[11]=0x58595a;
 const v=newGame(7,{campaign:true,title:true,save}),p=v.probe();
 ok(v.m.save[0]===2&&p.topTen(1)[0].score===600&&p.topTen(1)[0].initials==='XYZ'&&p.topTen(0)[0].score===0,'legacy records migrate to Normal');
}
{
 const v=newGame(3,{campaign:true}),p=v.probe();
 const image=()=>{let h=0;for(let i=0;i<896;i++){const e=p.mget(i%32,i>>5);h=(Math.imul(h,31)+e)|0;const t=e&1023;h=(Math.imul(h,31)+p.sget(t%16*8,(t>>4)*8))|0;}return h;};
 const first=image(),seen=new Set([first]);
 for(let i=1;i<6;i++){musicLog(v);p.startStage(i);seen.add(image());ok(p.loadedField===i&&p.playing===p.SONG.play+Math.floor(i/2),'field and stage music '+(i+1));p.spawnBoss();ok(p.playing===(i===5?p.SONG.finalBoss:p.SONG.boss),'boss cue '+(i+1));}
 p.toTitle();ok(seen.size===6&&image()===first,'six distinct fields and exact initial field restored');
}
console.log(fails?'SOME FAILED':'ALL PASS');process.exit(fails?1:0);
