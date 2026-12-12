(()=> {
'use strict';
let active=false, left=[],right=[],p=0,t=0;
const invalid=new Set([6682,6429,6430,6431,6432,6433,6434,6912]);
function enterBattle(){
 if(active)return;
 active=true;cancelAnimationFrame(raf);move=null;
 $('#tip').style.display='none';document.body.setAttribute('data-battle','1');
}
function leaveBattle(){
 if(!active)return false;
 active=false;left=[];right=[];p=t=0;
 EmeraldBattleUI.hide();document.body.removeAttribute('data-battle');
 if(!tracked)document.body.dataset.wait='Waiting for a mapped area';
 return true;
}
function pending(){
 enterBattle();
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
 const model=BattleRules.evaluate(left[p],right[t]);
 if(!model){idle();return}
 const name=m=>BattleRules.mon(m).name;
 EmeraldBattleUI.show(model,{players:left.map(name),enemies:right.map(name),player:p,enemy:t,onSelect:select});
}
function fight(raw) {
 if(!Array.isArray(raw)||raw.length!==160||!raw.every(x=>Number.isInteger(x)&&x>=0&&x<=255)){idle();return;}
 const a=[unpack(raw,0),unpack(raw,2)].filter(Boolean), b=[unpack(raw,1),unpack(raw,3)].filter(Boolean);
 if(!a.length||!b.length||[...a,...b].some(m=>!BattleRules.mon(m))){idle();return;}
 const choose=(next,old)=>Math.max(0,next.findIndex(s=>old&&s.slot===old.slot));
 p=choose(a,left[p]);t=choose(b,right[t]);left=a;right=b;
 enterBattle();
 select(p,t);
}
window.EmeraldLive={map,fight,pending,idle,fieldUnavailable};
})();
