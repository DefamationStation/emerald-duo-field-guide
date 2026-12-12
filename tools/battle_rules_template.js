(function(g){
'use strict';
const [types,chart,species,moves,abilities]=/*EMERALD_DATA*/;
const stage=(raw,i)=>{const v=raw.stages?.[i];return Number.isInteger(v)&&v>=0&&v<=12?v-6:0};
const scaled=(raw,s)=>Number.isInteger(raw)&&raw>0?Math.max(1,Math.floor(raw*(2+Math.max(0,s))/(2+Math.max(0,-s)))):null;
function mon(raw) {
 const sp=species[raw?.species];if(!sp)return null;
 const [name,baseDef,baseSpd,a,b]=sp, defStage=stage(raw,1),spdStage=stage(raw,4);
 const type1=types[raw.type1]!=null?raw.type1:a, type2=types[raw.type2]!=null?raw.type2:b;
 const t=type1===type2?[type1]:[type1,type2];
 return {...raw,name,baseDef,baseSpd,defStage,spdStage,def:scaled(raw.defense,defStage),spd:scaled(raw.spDefense,spdStage),
  type1,type2,types:t.map(i=>types[i]),abilityName:abilities[raw.ability]||null};
}
function move(id,slot,p,e){
 const m=moves[id];if(!m)return null;
 const [name,t,bp,acc,eff]=m;
 const result={id,slot,name,type:types[t],category:bp===0?'status':t<9?'physical':'special',
  power:bp>1?bp:null,pp:p.pp?.[slot]??null,accuracy:acc||null,multiplier:null,stab:false};
 if(!bp)return result;
 // IV and field-weather state are not exposed by the observer.
 if(id===237||id===311)return {...result,type:'???',category:'unknown',power:null};
 if(id===165)return {...result,type:'???',category:'physical',multiplier:1};
 // Delayed, indirect, reactive and conditional damage: no normal chart promise.
 if([117,248,251,353].includes(id))return {...result,category:'unknown'};
 const fixed=[12,32,49,68,69,82,90,101,149,162,243,283,329].includes(id);
 if(fixed)result.category='fixed';
 const factor=d=>e.foresight&&d===7&&(t===0||t===1)?1:chart[t][d];
 let mult=factor(e.type1)*(e.type1===e.type2?1:factor(e.type2));
 const ability=e.ability;
 if((ability===26&&t===4)||(ability===10&&t===13)||(ability===11&&t===11)||
   (ability===25&&mult<=1)||(ability===43&&[173,253,304].includes(id))||
   ((ability===6||p.ability===6)&&[120,153].includes(id))||
   (ability===5&&eff===38))mult=0;
 if(ability===18&&t===10&&mult!==0)mult=e.frozen===false?0:e.frozen===true?mult:null;
 result.multiplier=fixed&&mult!==0?null:mult;
 result.stab=!fixed&&(p.type1===t||p.type2===t);
 return result;
}
function evaluate(player,enemy){
 const p=mon(player),e=mon(enemy);
 if(!p||!e)return null;
 return {player:p,enemy:e,moves:Array.from(p.moves||[]).slice(0,4).map((id,i)=>move(id,i,p,e)).filter(Boolean)};
}
g.BattleRules=Object.freeze({mon,evaluate});
})(globalThis);
