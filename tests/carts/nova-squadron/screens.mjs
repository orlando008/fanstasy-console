import {newGame,M} from './lib.mjs';
import {pad} from './bot.mjs';
export const hero=['hero0','hero1','hero2','hero3'];
export default function screens(shot){
 const vm=newGame(1,{title:true,campaign:true});vm.run(30);shot(vm,'title');
 vm.press('DOWN');vm.press('A');vm.run(30);shot(vm,'records');
 const menu=newGame(8,{title:true,campaign:true}),mp=menu.probe();menu.press('A');shot(menu,'difficulty');menu.press('A');menu.run(22);shot(menu,'briefing');menu.press('A');mp.lives=1;mp.damagePlayer();menu.run(32);shot(menu,'continue');
 const play=newGame(1);play.run(95,M('A'));shot(play,'play');
 play.probe().energy=4;play.press('B');shot(play,'modules');play.press('A');shot(play,'purchase');play.press('B');play.press('START');shot(play,'pause');
 const wing=newGame(9,{campaign:true}),wp=wing.probe();for(const i of [1,2,3,4,5,6,6,6,6]){wp.energy=12;wp.buyModule(i);}wing.run(65,M('RIGHT','A'));wing.run(32,M('UP','A'));shot(wing,'wingmen');
 const station=newGame(2),sp=station.probe();sp.invuln=3000;
 for(let i=0;i<440&&sp.state==='play';i++)station.step(pad(station,sp,i,{skill:1}));
 if(sp.terrain.length&&sp.state==='play')shot(station,'station');
 const fight=newGame(2),p=fight.probe();p.invuln=6000;
 for(let i=0;i<6000&&p.state==='play'&&(!p.boss||p.boss.age<110);i++)fight.step(pad(fight,p,i,{skill:1}));
 if(p.boss&&p.state==='play'){p.invuln=2;fight.run(1);}
 if(!p.boss||p.state!=='play')throw new Error('boss art proof requires an active authentic boss encounter');
 shot(fight,'boss');
 p.boss.cool=25;p.invuln=3;fight.run(1);shot(fight,'warning');
 p.boss.hp=1;p.shots.push({x:p.boss.x-10,y:p.boss.y});fight.run(2);shot(fight,'results');
 for(let i=1;i<6;i++){
   const v=newGame(3,{campaign:true}),q=v.probe();q.startStage(i);q.invuln=9999;
   q.timer=q.MISSIONS[i].period*2+179;v.run(i===2?80:180,M('A'));q.invuln=2;v.run(1);shot(v,'mission-'+(i+1));
   q.timer=q.FLIGHT.bossAt-1; q.invuln=9999;v.run(105,M('A'));q.invuln=2;v.run(1);shot(v,'boss-'+(i+1));
 }
}
