import {newGame,M} from './lib.mjs';
let fails=0;const ok=(v,n)=>{console.log((v?'PASS ':'FAIL ')+n);if(!v)fails++;};
// The real-length campaign schedule, using normal game update logic and no renderer
// for the long sections. Invulnerability only here to test every scheduled event.
const vm=newGame(19,{campaign:true,title:true}),p=vm.probe();
vm.press('A');vm.press('A');vm.run(20);vm.press('A');ok(p.state==='play'&&p.stage===0,'title launches real campaign');
p.energy=12;p.buyModule(1);p.buyModule(3);const gear=p.upgrades.slice();
let total=0;
for(let i=0;i<6;i++){
 const m=p.MISSIONS[i],len=m.duration,startScore=p.score;
 ok(p.stage===i&&p.FLIGHT.bossAt===len&&p.FLIGHT.bossHP===m.hp,'mission '+(i+1)+' loads authored duration and boss');
 ok(p.upgrades.every((v,j)=>v===gear[j]),'mission '+(i+1)+' retains installed gear');
 const scene=['fleet','belt','storm','water','yard','citadel'][i];
 ok(vm.ppu.layers[1].mx===p.ART.scenes[scene].mx&&vm.ppu.layers[1].my===p.ART.scenes[scene].my,'mission '+(i+1)+' uses distinct parallax map');
 p.invuln=100000;
 let found=false,maxEnemies=0,maxHostile=0,gap=999;
 while(p.timer<len&&!p.boss&&p.state==='play'){
   p.logicUpdate();
   maxEnemies=Math.max(maxEnemies,p.enemies.length);maxHostile=Math.max(maxHostile,p.hostile.length);
   if(i===0)found=found||p.terrain.length>0;
   if(i===1)found=found||p.enemies.some(e=>e.kind==='rock');
   if(i===2)found=found||p.hazards.some(h=>h.age>=75&&h.age<110);
   if(i===3||i===4){const t=p.terrain.find(t=>t.top&&t.gate),b=p.terrain.find(t=>!t.top&&t.gate);if(t&&b){found=true;gap=Math.min(gap,b.y-(t.y+t.h));}}
   if(i===5)found=found||p.enemies.filter(e=>e.kind==='turret').length>=2;
   if(vm.m.audio.length>2000)vm.m.audio.length=0;
 }
 total+=p.timer;
 ok(found,'mission '+(i+1)+' runs signature hazard');
 ok(gap>=50,'mission '+(i+1)+' terrain maintains safe corridor');
 ok(maxEnemies<=16&&maxHostile<=32,'mission '+(i+1)+' stays within entity caps');
 ok(p.boss&&p.boss.hp===m.hp&&p.timer===len&&p.terrain.length===0&&p.hazards.length===0,'mission '+(i+1)+' reaches boss at full runtime and clears hazards');
 ok(p.checkpoint.timer===len-1,'mission '+(i+1)+' captures pre-boss checkpoint');
 p.boss.x=220;p.boss.hp=1;
 p.shots.push({x:214,y:p.boss.y,vx:5.5,vy:0,dmg:1,life:20});
 p.logicUpdate();
 ok(p.score>=startScore+5000*(i+1)+1000*p.lives,'mission '+(i+1)+' grants scaled completion bonus');
 if(i<5){
   ok(p.state==='mission'&&!p.cleared,'mission '+(i+1)+' opens next mission result without ending campaign');
   if(i===0)p.lives=2;
   vm.run(49);vm.press('A');vm.run(20);vm.press('A');
   ok(p.state==='play'&&p.stage===i+1&&p.lives===3,'next mission starts and replenishes one craft up to three');
 }else ok(p.state==='over'&&p.cleared&&p.rank>=0,'last boss wins campaign and saves score');
}
ok(total>=108000&&total<=126000,'total scrolling runtime is 30–35 minutes at 60 Hz');
{
 const v=newGame(2,{campaign:true}),q=v.probe();
 q.startStage(2);q.spawnLightning(108);q.invuln=999;
 v.run(74);ok(!q.lightningHit(34,108),'lightning warns before activation');
 v.run(1);ok(q.lightningHit(34,108)&&!q.lightningHit(34,145),'active lightning only hits its lane');
 v.run(50);ok(q.hazards.length===0,'lightning expires');
 q.startStage(3);q.spawnGate();q.invuln=999;
 const t=q.terrain[0],b=q.terrain[1],old=t.h;
 v.run(28);ok(t.h!==old&&b.y-(t.y+t.h)>=50,'moving gate closes with a safe passage');
 q.startStage(4);q.timer=q.FLIGHT.bossAt-1;v.run(1);q.boss.age=q.FLIGHT.bossLimit+1;v.run(1);
 ok(q.state==='play'&&q.lives===2&&!q.boss,'campaign boss timeout costs one life and retries checkpoint');
}
{
 const v=newGame(8,{campaign:true}),q=v.probe();
 for(let i=1;i<6;i++){q.startStage(i);q.spawnBoss();q.boss.x=220;q.invuln=999;const t=[];for(let j=0;j<90;j++){v.step(M('A'));t.push(v.m.stats.cpu);}t.sort((a,b)=>a-b);ok(t[85]<8*(process.env.CI?3:1),'boss '+(i+1)+' renders within frame budget');}
}
console.log(fails?'SOME FAILED':'ALL PASS');process.exit(fails?1:0);
