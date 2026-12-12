(()=> {
'use strict';
let active=false, left=[],right=[],p=0,t=0,cursor=null;
const invalid=new Set([6682,6429,6430,6431,6432,6433,6434,6912]);
function enterBattle(){
 if(active)return;
 active=true;cancelAnimationFrame(raf);move=null;
 $('#tip').style.display='none';document.body.setAttribute('data-battle','1');
}
function leaveBattle(){
 if(!active)return false;
 active=false;left=[];right=[];p=t=0;cursor=null;
 EmeraldBattleUI.hide();document.body.removeAttribute('data-battle');
 if(!tracked)document.body.dataset.wait='Waiting for a mapped area';
 return true;
}
function pending(){
 enterBattle();cursor=null;
 EmeraldBattleUI.pending();
}
function fieldUnavailable(){
 leaveBattle();
 update(-1,0,0,0,true);
}
function idle(){
 // A legacy v3 -1 does not tell us which side of the battle boundary we are on.
 if(active)pending();else fieldUnavailable();
}
function map(key,x,y,mask,dex="") {
 const row=tables[key];
 if(!row||invalid.has(key)||!Number.isInteger(x)||!Number.isInteger(y)||x<0||y<0||x>=row[4]||y>=row[5]||!Number.isInteger(mask)||mask<0||mask>=2**row[2].length){
  idle();return;
 }
 const bits=typeof dex==="string"&&/^[0-9a-f]{98}$/.test(dex)?dex:"";
 const changed=bits!==caughtBits,same=id===key&&!!img;
 caughtBits=bits;
 update(key,x,y,mask,leaveBattle());
 if(changed&&same)refreshEncounters(false);
}
function unpack(raw,i){
 const b=raw.slice(i*40,i*40+40), u=o=>b[o]|b[o+1]<<8;
 if(!u(0))return null;
 const m={species:u(0),attack:u(2),defense:u(4),speed:u(6),spAttack:u(8),spDefense:u(10),
  moves:[u(12),u(14),u(16),u(18)],hp:u(20),maxHP:u(22),level:b[24],type1:b[25],type2:b[26],
  ability:b[27],pp:b.slice(28,32),stages:b.slice(32,39),foresight:!!b[39],slot:i};
 if(m.species>411||m.level<1||m.level>100||m.type1>17||m.type2>17||m.hp>m.maxHP||
   !m.hp||!m.maxHP||m.stages.some(s=>s>12)||m.moves.some(v=>v>354))return null;
 return m;
}
function select(pi,ti){
 if(!active||!left[pi]||!right[ti])return;
 p=pi;t=ti;
 const toIndex=(team,slot)=>team.findIndex(m=>m.slot===slot);
 const actor=cursor?toIndex(left,cursor.actor):-1;
 if(actor>=0)p=actor;
 const target=cursor?.phase===3?toIndex(right,cursor.target):-1;
 const ally=cursor?.phase===3?toIndex(left,cursor.target):-1;
 if(target>=0)t=target;
 const model=BattleRules.evaluate(left[p],right[t]);
 if(!model){idle();return}
 const compare=cursor&&target<0&&right.length>1?right.map(foe=>BattleRules.evaluate(left[p],foe)):null;
 EmeraldBattleUI.show(model,{players:left.map(BattleRules.mon),enemies:right.map(BattleRules.mon),player:p,enemy:cursor?(target>=0?target:right.length===1?0:-1):t,
   ally,compare,auto:!!cursor,move:cursor?.move,onSelect:cursor?.phase?null:select});
}
function fight(raw) {
 if(!Array.isArray(raw)||(raw.length!==160&&raw.length!==164)||!raw.every(x=>Number.isInteger(x)&&x>=0&&x<=255)){idle();return;}
 const a=[unpack(raw,0),unpack(raw,2)].filter(Boolean), b=[unpack(raw,1),unpack(raw,3)].filter(Boolean);
 if(!a.length||!b.length||[...a,...b].some(m=>!BattleRules.mon(m))){idle();return;}
 const choose=(next,old)=>Math.max(0,next.findIndex(s=>old&&s.slot===old.slot));
 p=choose(a,left[p]);t=choose(b,right[t]);left=a;right=b;
 cursor=null;
 if(raw.length===164){
  const [actor,target,move,phase]=raw.slice(160);
  if((phase===0&&actor===255||phase>=1&&phase<=3&&(actor===0||actor===2))&&
     (target===255||phase===3&&target<=3)&&(move===255||phase>=2&&move<=3))
   cursor={actor,target,move,phase};
 }
 enterBattle();
 select(p,t);
}
window.EmeraldLive={map,fight,pending,idle,fieldUnavailable};
})();
