import {M,newGame as boot} from './lib.mjs';
export const defaults={frames:12500,seeds:1,set:{skill:[1],upgrade:[1],mission:[1,2,3,4,5,6]}};
export const newGame=(seed,opts={})=>{
  if(!opts.mission)return boot(seed);
  const vm=boot(seed,{campaign:true}),p=vm.probe();
  p.difficulty=opts.difficulty??1;p.startGame();p.startStage(opts.mission-1);
  // Shortened test battle retains the real schedule, hazards and boss health.
  p.FLIGHT.bossAt=2800;
  if(opts.mission>1){for(const i of [1,1,3,4,0]){p.energy=12;p.buyModule(i);}p.energy=3;p.snapshot(0);}
  return vm;
};
export function pad(vm,p,frame,opts){
  // Aim at a nearby target, dodge shots headed toward the left lane.
  const target=p.boss || p.enemies.filter(e=>e.x>p.px+40&&e.x<258).sort((a,b)=>Math.abs(a.y-p.py)-Math.abs(b.y-p.py))[0];
  let x=42, y=target?(target.kind==='interceptor'?target.baseY:target.y):108;
  if(opts.upgrade){
    const desired=[1,1,3,0,4,5,6,2,7].find((i,j)=>(i===7?!p.shield:p.upgrades[i]<(j===1?2:1)));
    if(p.moduleOpen){
      if(frame%2)return 0;
      if(desired===undefined||p.energy<p.MODS[desired].cost)return M('B');
      return p.moduleCursor===desired?M('A'):M('RIGHT');
    }
    if(desired!==undefined&&p.energy>=p.MODS[desired].cost){
      return frame%2?0:M('B');
    }
    const pickup=p.pickups.filter(q=>q.x<115&&q.x>12&&!p.deckHit(q.x,q.y,12,12)).sort((a,b)=>Math.hypot(a.x-p.px,a.y-p.py)-Math.hypot(b.x-p.px,b.y-p.py))[0];
    if(pickup){x=pickup.x;y=pickup.y;}
  }
  // Evaluate short flight paths against projected projectiles and enemy motion.
  // Prefer the desired firing lane unless a candidate has a much safer path.
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const speed=1.8+.4*p.upgrades[0], candidates=[y,p.py,p.py-24,p.py+24,p.py-48,p.py+48,35,78,118,175];
  const enemies=p.enemies.filter(e=>e.x>p.px-30&&e.x<p.px+130);
  const shots=p.hostile.filter(q=>q.x>p.px-30&&q.x<p.px+115);
  let best=Infinity,bestY=y;
  for(const candidate of candidates){
    const dest=clamp(candidate,29,185);
    let cost=Math.abs(dest-y)*.25+Math.abs(dest-p.py)*.12;
    for(let dt=4;dt<=40*(opts.skill??1);dt+=4){
      const yy=p.py+clamp(dest-p.py,-speed*dt,speed*dt),xx=p.px+clamp(x-p.px,-speed*dt,speed*dt);
      for(const q of shots){const dx=Math.abs(q.x+q.vx*dt-xx),dy=Math.abs(q.y+q.vy*dt-yy);if(dx<13&&dy<12)cost+=300*(1-dx/13)*(1-dy/12)+15;}
      for(const e of enemies){
        const k=e.kind,ex=e.x-dt*(k==='scout'?1.45:k==='interceptor'?1.72:k==='carrier'?.88:k==='gunboat'?.82:k==='mine'?.75:k==='rock'?1.05:.65);
        const ey=k==='mine'||k==='turret'||k==='rock'?e.y:e.baseY+Math.sin((e.age+dt)/(k==='interceptor'?21:24))*(k==='interceptor'?19:k==='scout'?12:4);
        const f=p.FOES[k];if(Math.abs(ex-xx)<f.w+13&&Math.abs(ey-yy)<f.h+10)cost+=130;
      }
      for(const h of p.hazards)if(h.age+dt>=75&&h.age+dt<110&&Math.abs(yy-h.y)<16)cost+=500;
      for(const t of p.terrain)if(xx+8>t.x-.65*dt&&xx-8<t.x+t.w-.65*dt&&yy+8>t.y&&yy-8<t.y+t.h)cost+=500;
    }
    if(cost<best){best=cost;bestY=dest;}
  }
  y=bestY;
  let mask=M('A');
  if(Math.abs(p.px-x)>2)mask|=M(p.px<x?'RIGHT':'LEFT');
  if(Math.abs(p.py-y)>2)mask|=M(p.py<y?'DOWN':'UP');
  return mask;
}
export const finished=p=>p.state!=='play';
export const result=p=>({win:p.cleared||p.state==='mission'?1:0,score:p.score,lives:p.lives,kills:p.kills,modules:p.upgrades.reduce((a,b)=>a+b,0),energy:p.energy,problems:p.state==='play'?['still playing']:[]});
