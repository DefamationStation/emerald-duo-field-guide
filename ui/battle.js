(()=>{
'use strict';
const root=document.getElementById('emerald-battle');
const paths={
 Normal:['#d4d6cc','M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0M10 12a2 2 0 1 0 4 0a2 2 0 1 0-4 0'],
 Grass:['#9cde87','M3 18C1 9 9 5 21 3c0 13-4 18-14 17M3 21l13-12'],
 Water:['#78c8ff','M12 2C10 6 5 10 5 14a7 7 0 0 0 14 0C19 10 14 6 12 2M8 14q0 3 3 3'],
 Fire:['#ff996c','M11 2C11 9 3 10 5 17q2 5 7 5c11 0 9-10 5-14l-1 4q0-7-5-10m1 12q-5 6 0 7q5-1 0-7'],
 Poison:['#e49af4','M5 15a8 8 0 1 1 14 0l-2 1v4H7v-4ZM9 10v2m6-2v2m-5 5v3m4-3v3'],
 Psychic:['#ffa8d0','M12 12a2 2 0 1 1-4 0a4 4 0 1 1 8 0a6 6 0 1 1-12 0a8 8 0 1 1 15 4'],
 Electric:['#ffd968','M14 2 4 14h7l-1 8 10-13h-7z'],
 Ice:['#9af1f8','M12 2v20M3 7l18 10M3 17 21 7M9 4l3 3 3-3M9 20l3-3 3 3'],
 Ground:['#efc278','M2 18 10 4l4 7-4 7zM14 18l4-7 4 7z'],
 Rock:['#e3d39b','M2 17l4-9 9-5 6 7v8l-10 3zM2 17l8-3 5-11m-5 11 1 7m-1-7 11-4'],
 Fighting:['#ff9e88','M5 12V7a2 2 0 0 1 4 0V5a2 2 0 0 1 4 0v1a2 2 0 0 1 4 0v2a2 2 0 0 1 4 0v6l-5 7H8l-6-7q-1-4 3-2l4 2h4M9 7v3m4-5v5m4-2v3'],
 Flying:['#bfbdff','M3 19C1 8 8 5 22 4l-5 6h-7l6 2-4 4H8l3 2-5 2z'],
 Bug:['#cfde71','M7 3l3 3m7-3-3 3M6 12a6 6 0 1 1 12 0v3a6 6 0 0 1-12 0zM6 11h12m-6 0v10M6 13 2 9m16 4 4-4M6 15l-4 3m16-3 4 3'],
 Ghost:['#c8aeff','M4 20V11a8 8 0 1 1 16 0v9l-4-3-4 3-4-3zM9 10v2m6-2v2'],
 Dark:['#c3b6d5','M14 3A9 9 0 1 0 21 16a8 8 0 0 1-7-13z'],
 Steel:['#c5dbed','M7 3h10l5 9-5 9H7L2 12zM8 12a4 4 0 1 0 8 0a4 4 0 1 0-8 0'],
 Dragon:['#aaa7ff','M2 13 11 4h6l-2 4 6 3-6 1 4 7-8-3-6 4 2-7zM10 10l2-1'],
 unknown:['#bfced0','M7 8a5 5 0 1 1 8 4q-3 1-3 4m0 4h.01'],
 physical:['','M5 17 15 4l6-1-1 6L7 19M4 13l7 7m-4-3-4 4'],
 special:['','M12 2 9 9 2 12l7 3 3 7 3-7 7-3-7-3zM19 2v5m-2.5-2.5h5'],
 status:['','M12 4a8 8 0 1 0 8 8M8 12h8m-4-4v8m7-14v5m-2.5-2.5h5'],
 fixed:['','M4 9h16M4 15h16'],
 vs:['','M4 20 20 4M13 4h7v7M4 4l5 5m5 5 6 6M4 13v7h7'],
 shield:['','M12 2 3 6v5q1 8 9 11 8-3 9-11V6zM12 6v11'],
 up:['','M5 16l7-7 7 7'],down:['','M5 8l7 7 7-7'],
 no:['','M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0M6.5 17.5l11-11'],
 swap:['','M3 8h17l-4-4m5 12H4l4 4']
};
function esc(x){return String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');}
function svg(k){return '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+(paths[k]||paths.unknown)[1]+'"/></svg>';}
function paint(k){return (paths[k]||paths.unknown)[0];}
function badge(k){return '<div class="eb-type" style="--el:'+paint(k)+'">'+svg(k)+esc(k||'???')+'</div>';}
function art(mon){
 const sp=Number(mon.species)||0, type=mon.types?.[0];
 const icon=sp>0&&sp<=411&&(sp<=251||sp>276)?'<div style="background-position:'+((sp%21)*5)+'% '+(Math.floor(sp/21)*100/19)+'%"></div>':svg(type);
 return '<div class="eb-art" aria-hidden="true" style="--el:'+paint(type)+'">'+icon+'</div>';
}
function side(mon,foe){
 const j=foe?'enemy':'player',types=Array.from(new Set(mon.types||[]));
 return '<div class="eb-side'+(foe?' eb-foe':'')+'">'+art(mon)+'<div>'+
 '<div class="eb-line" data-slot="'+j+'">'+(foe?'FOE':'YOU')+(mon.level?'<em>Lv. '+esc(mon.level)+'</em>':'')+'</div>'+
 '<div class="eb-title">'+esc(mon.name)+'</div><div class="eb-line">'+types.map(badge).join('')+'</div></div></div>';
}
function roster(mons,foe,chosen,opt){
 const side=foe?'enemy':'player',label=foe?'Opponents':'Your team';
 return '<div class="eb-roster" role="group" aria-label="'+label+'"><div class="eb-roster-label">'+label+'</div>'+
 '<div class="eb-roster-picks">'+mons.map((mon,i)=>{
  const types=Array.from(new Set(mon.types||[])),level=mon.level?'Lv. '+esc(mon.level):'';
  const targeted=!foe&&i===opt.ally;
  return '<button type="button" class="eb-pick'+(targeted?' eb-ally-target':'')+'" data-side="'+side+'" data-choice="'+i+'" aria-pressed="'+(i===chosen)+'" aria-disabled="'+(!opt.onSelect||foe&&opt.auto)+'" aria-label="'+esc(mon.name)+', '+level+', '+esc(types.join(' / '))+(targeted?', target':'')+'">'+
   '<div class="eb-pick-head">'+art(mon)+'<div class="eb-pick-id"><div class="eb-pick-name">'+esc(mon.name)+'</div><div class="eb-pick-level">'+level+'</div></div></div>'+
   '<div class="eb-pick-types">'+types.map(badge).join('')+'</div>'+
   (foe&&opt.auto&&mons.length>1?'<small class="eb-number" aria-hidden="true">'+(i+1)+'</small>':'')+'</button>';
 }).join('')+'</div></div>';
}
function stats(mon){
 const live=Number(mon.def)>0&&Number(mon.spd)>0;
 const d=live?mon.def:mon.baseDef,s=live?mon.spd:mon.baseSpd;
 const max=Math.max(1,d||0,s||0,live?2*(Number(mon.level)||1)+5:100);
 function bar(label,number,c){
  return '<div class="eb-stat" style="--stat:var(--'+c+')">'+label+'<div class="eb-track"><div style="width:'+Math.max(0,Math.min(100,(Number(number)||0)*100/max))+'%"></div></div><div class="eb-val">'+esc(number||'—')+'</div></div>';
 }
 return '<div class="eb-stats"><div class="eb-target">'+svg('shield')+(live?'FOE':'FOE BASE')+'</div>'+bar('Def',d,'def')+bar('Sp. Def',s,'sp')+'</div>';
}
function compareStats(models){
 return '<div class="eb-stats eb-stats-pair">'+models.map(({enemy:m},i)=>
  '<div><b class="eb-stat-number">'+(i+1)+'</b> <span class="eb-defense">Def '+esc(m.def||m.baseDef)+'</span> <span class="eb-spdef">Sp. Def '+esc(m.spd||m.baseSpd)+'</span></div>').join('')+'</div>';
}
function card(m,compare,highlight){
 if(!m||!m.name)return '<div class="eb-card eb-empty">—</div>';
 const {category:k,multiplier:v}=m, labels={status:'Status',fixed:'Fixed',physical:'Physical',special:'Special',unknown:'—'};
 const [cls,ex]=effect(m);
 const chips=compare?'<div class="eb-chips">'+compare.map((v,i)=>{const [kind,symbol]=effect(v||m);return '<div class="eb-effect eb-'+kind+'" title="Opponent '+(i+1)+'"><small>'+(i+1)+'</small>'+symbol+'</div>';}).join('')+'</div>':'<div class="eb-effect">'+ex+'</div>';
 const tint=k==='special'?'var(--sp)':k==='physical'?'var(--def)':'#c5d0d3';
 return '<div class="eb-card eb-'+(compare?'inert':cls)+(m.pp===0?' eb-none':'')+(highlight?' eb-move-cursor':'')+'"><div class="eb-out">'+badge(m.type)+chips+'</div>'+
 '<div class="eb-name">'+esc(m.name)+'</div>'+
 '<div class="eb-meta"><div class="eb-kind" style="--stat:'+tint+'">'+svg(k)+esc(labels[k]||'-')+'</div>'+
 ((m.power>1&&k!=='fixed'&&k!=='status')?'<div>Pwr '+esc(m.power)+'</div>':'')+
 (Number.isFinite(m.pp)?'<div class="eb-pp">PP '+esc(m.pp)+'</div>':'')+
 '</div></div>';
}
function effect({category:k,multiplier:v}){
 return v==null?['inert',k==='status'||k==='fixed'?'—':'?']:v===0?['immune',svg('no')+'0×']:v>1?['strong',svg('up')+v+'×']:v<1?['weak',svg('down')+(v===.25?'¼':v===.5?'½':v)+'×']:['neutral','1×'];
}
let last='',options={};
root.addEventListener('click',e=>{
 const choice=e.target.closest('button[data-choice]');
 if(!choice||!options.onSelect||choice.getAttribute('aria-disabled')==='true')return;
 const i=Number(choice.dataset.choice),side=choice.dataset.side;
 const p=options.player||0,t=options.enemy||0;
 if(side==='player')options.onSelect(i,t);
 else if(side==='enemy')options.onSelect(p,i);
});
function show(model,opt={}){
 if(!model?.player||!model?.enemy||!Array.isArray(model.moves)){hide();return;}
 options=opt||{};
 const multi=(opt.auto||opt.onSelect)&&(opt.players?.length>1||opt.enemies?.length>1);
 const middle='<div class="eb-vs">'+svg('vs')+'</div>';
 const head=multi?roster(opt.players,false,opt.player,opt)+middle+roster(opt.enemies,true,opt.enemy,opt):side(model.player,false)+middle+side(model.enemy,true);
 const output='<div class="eb-versus'+(multi?' eb-doubles':'')+'">'+head+'</div>'+
 (opt.compare?compareStats(opt.compare):stats(model.enemy))+'<div class="eb-grid">'+[0,1,2,3].map(i=>{
  const m=model.moves.find(v=>v.slot===i)||(!opt.auto?model.moves[i]:null);
  return card(m,opt.compare?.map(v=>v.moves.find(x=>x.slot===i)),opt.move===i);
 }).join('')+'</div>';
 if(output!==last){
  const focused=document.activeElement?.dataset;
  root.innerHTML=output;last=output;
  if(focused?.side&&(focused.choice==='0'||focused.choice==='1')&&(focused.side==='player'||focused.side==='enemy'))
   root.querySelector('button[data-side="'+focused.side+'"][data-choice="'+focused.choice+'"]')?.focus({preventScroll:true});
 }
 root.hidden=false;
}
function pending(){
 // Preserve layout, conceal all stale typings, values, and target controls.
 show({player:{name:"—"},enemy:{name:"—"},moves:[]});
}
function hide(){root.hidden=true;options={};}
window.EmeraldBattleUI={show,pending,hide};
})();
