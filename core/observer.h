#pragma once
#include <stdint.h>
#include <string.h>
#include "emerald_maps.h"
// In-process, read-only observation of the pinned revision's GBA memory.
static const uint8_t *iw,*ew;
static unsigned get32(const uint8_t *p){uint32_t v;memcpy(&v,p,4);return v;}
static int get16(const uint8_t *p){int16_t v;memcpy(&v,p,2);return v;}
static int64_t observe(void) {
 if(!iw || !ew) return -1;
 const unsigned off=get32(iw+0x5d8c)-0x02000000u;
 if(off>0x40000u-0x139cu || (off&3u)) return -1;
 const uint8_t *sb=ew+off;
 const unsigned group=sb[4], number=sb[5], addr=get32(ew+0x37318);
 // Never present the procedural Battle Pyramid or unused 1x1 ROM placeholders as navigable.
 if((group==26 && number==26) || (group==25 && number>=29 && number<=34) || (group==27 && number==0)) return -1;
 if(group>=sizeof(guideGroups)/sizeof(guideGroups[0]) || number>=guideGroups[group].count) return -1;
 const struct GuideMap *m=guideMaps+guideGroups[group].offset+number;
 if(m->addr!=addr) {
  // Only accept declared variants for the same map. Never substitute a shared layout.
  unsigned i=m->firstVariant, end=i+m->variants;
  for(;i<end && guideVariants[i].addr!=addr;++i) {}
  if(i==end) return -1;
  m=guideVariants+i;
 }
 const unsigned player=ew[0x37595];
 if(player>=16) return -1;
 const uint8_t *obj=ew+0x37350+36*player;
 if((get32(obj)&0x10001u)!=0x10001u) return -1;
 const int x=get16(obj+16)-7, y=get16(obj+18)-7;
 if(x<0||y<0||x>=m->width||y>=m->height) return -1;
 uint32_t mask=0;
 for(unsigned i=0;i<m->count;i++) {
  const unsigned f=guideFlags[m->flags+i];
  if(f && (sb[0x1270+(f>>3)]&(1u<<(f&7)))) mask|=1u<<i;
 }
 return (int64_t)((uint64_t)m->key|((uint64_t)x<<16)|((uint64_t)y<<24)|((uint64_t)mask<<32));
}

// Pinned Emerald BPEE: main.h, pokemon.h, constants/battle.h and pokeemerald.sym.
// Only battle-specific state is emitted, never names, party storage, or IDs of trainers.
static int inEmeraldBattle(void) {
 return iw && ew && (iw[0x26f9]&2u); // gMain.inBattle
}
static int battleSnapshot(uint8_t out[160]){
 memset(out,0,160);
 if(!inEmeraldBattle() || ew[0x2433a] || (get32(ew+0x22fec)&0x80u))return 0;
 // BattleMainCB2 and completion of BattleIntroGetMonsData. Guard against
 // old structs persisting during the next encounter's setup and fadeout.
 if(get32(iw+0x22c4)!=0x08038421u || get32(iw+0x5d04)==0x0803abc1u)return 0;
 unsigned count=ew[0x2406c],absent=ew[0x24210],seen=0,alive=0;
 if(count!=2 && count!=4)return 0;
 for(unsigned b=0;b<count;b++){
  if(absent&(1u<<b))continue;
  unsigned pos=ew[0x24076+b];
  if(pos>3 || (seen&(1u<<pos)))return 0;
  seen|=1u<<pos;
  const uint8_t *m=ew+0x24084+b*0x58;
  unsigned hp=(uint16_t)get16(m+0x28),maxhp=(uint16_t)get16(m+0x2c);
  if(!hp)continue; // Fainted and switching out.
  unsigned species=(uint16_t)get16(m);
  if(!species||species>411||(species>=252&&species<=276)||
    hp>maxhp||maxhp>999||!m[42]||m[42]>100||m[33]>17||m[34]>17||m[32]>77)return 0;
  for(unsigned k=1;k<=5;k++){
   unsigned stat=(uint16_t)get16(m+2*k);if(!stat||stat>4095)return 0;
  }
  for(unsigned k=0;k<4;k++)if((uint16_t)get16(m+12+2*k)>354||m[36+k]>64)return 0;
  for(unsigned k=0;k<7;k++)if(m[25+k]>12)return 0;
  uint8_t *dest=out+40*pos;
  memcpy(dest,m,20);memcpy(dest+20,m+40,2);memcpy(dest+22,m+44,2);
  dest[24]=m[42];dest[25]=m[33];dest[26]=m[34];dest[27]=m[32];
  memcpy(dest+28,m+36,4);memcpy(dest+32,m+25,7);
  dest[39]=(uint8_t)((get32(m+80)>>29)&1u);
  alive|=1u<<(pos&1u);
 }
 return alive==3;
}
// Pinned pokéemerald symbols: gBattlerControllerFuncs, gBattleControllerExecFlags,
// gMoveSelectionCursor and gMultiUsePlayerCursor. The last is also used for
// yes/no and move reordering; read it only during HandleInputChooseTarget.
static void doubleCursor(const uint8_t battle[160],uint8_t out[4]){
 out[0]=out[1]=out[2]=255;out[3]=0;
 const unsigned exec=get32(ew+0x24068);
 unsigned active=4,phase=0;
 for(unsigned b=0;b<4;b++){
  const unsigned pos=ew[0x24076+b];
  if(pos>2 || (pos&1u) || !get16(battle+40*pos) || !(exec&(1u<<b)))continue;
  const unsigned cb=get32(iw+0x5d60+4*b);
  const unsigned kind=cb==0x08057589u?1:cb==0x08057bfdu?2:cb==0x08057825u?3:0;
  if(!kind)continue;
  if(active<4)return; // Ambiguous: never guess which player controls input.
  active=b;phase=kind;
 }
 if(active>=4)return;
 const unsigned pos=ew[0x24076+active];
 out[0]=(uint8_t)pos;out[3]=(uint8_t)phase;
 if(phase>=2){
  const unsigned move=ew[0x244b0+active];
  if(move<4 && get16(battle+40*pos+12+2*move))out[2]=(uint8_t)move;
 }
 if(phase==3){
  const unsigned target=iw[0x5d74];
  if(target<4 && !(ew[0x24210]&(1u<<target))){
   const unsigned targetPos=ew[0x24076+target];
   if(targetPos<4 && get16(battle+40*targetPos))out[1]=(uint8_t)targetPos;
  }
 }
}
// ELF target arm64 and test host x64 are little-endian. 8-byte map frames are
// unchanged; -2 carries four 40-byte position-indexed battler records.
// -6 is the same battle snapshot plus four locally verified cursor bytes.
static unsigned guidePacket(uint8_t packet[172]){
 int64_t token;
 if(inEmeraldBattle()){
  // Between battlers there is still a battle, but no safe matchup to report.
  token=battleSnapshot(packet+8)?-2:-3;
  if(token==-2 && ew[0x2406c]==4 && (get32(ew+0x22fec)&1u)){
   token=-6;doubleCursor(packet+8,packet+168);
  }
 }else{
  token=observe();
  if(token==-1)token=-4; // Out of battle in an unmapped or unavailable field.
 }
 if(token>=0){
  // SaveBlock2.pokedex.owned, not the separate seen flags.
  const unsigned off=get32(iw+0x5d90)-0x02000000u;
  const unsigned sb1=get32(iw+0x5d8c)-0x02000000u;
  if(off<=0x40000u-0x5cu-49u && !(off&3u) && sb1<=0x40000u-0x3b24u-49u && !(sb1&3u)){
   const int64_t dexTag=-5;
   memcpy(packet,&dexTag,8);
   memcpy(packet+8,&token,8);
   // Mirror FLAG_GET_CAUGHT, without its repair writes on inconsistency.
   for(unsigned i=0;i<49;++i)
    packet[16+i]=ew[off+0x28+i]&ew[off+0x5c+i]&ew[sb1+0x988+i]&ew[sb1+0x3b24+i];
   packet[64]&=3u; // Only National Dex entries 385 and 386 in the last byte.
   return 65;
  }
 }
 memcpy(packet,&token,8);
 return token==-6?172:token==-2?168:8;
}
#ifndef EMERALD_STANDALONE
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
static int guideFd=-1, cooldown;
static uint8_t sentFrame[172];
static unsigned sentSize;
static void guideClose(void){
 if(guideFd>=0)close(guideFd);
 guideFd=-1;sentSize=0;cooldown=0;iw=ew=NULL;
}
static void guideTick(void){
 if(core->platform(core)!=mPLATFORM_GBA)return;
 struct GBA *gba=core->board;
 if(gba->romCrc32!=GUIDE_ROM_CRC32)return;
 if(guideFd<0){
  if(cooldown>0){--cooldown;return;}
  struct sockaddr_un endpoint={0};
  endpoint.sun_family=AF_UNIX;
  const char name[]="org.emeraldduo.fieldguide.v3";
  memcpy(endpoint.sun_path+1,name,sizeof(name)-1);
  guideFd=socket(AF_UNIX,SOCK_STREAM|SOCK_NONBLOCK|SOCK_CLOEXEC,0);
  if(guideFd<0||connect(guideFd,(struct sockaddr*)&endpoint,offsetof(struct sockaddr_un,sun_path)+sizeof(name))){
   guideClose();cooldown=60;return;
  }
 }
 iw=(const uint8_t*)gba->memory.iwram;
 ew=(const uint8_t*)gba->memory.wram;

 uint8_t now[172];
 unsigned size=guidePacket(now);
 if(size==sentSize && !memcmp(sentFrame,now,size) && ++cooldown<120)return;
 if(send(guideFd,now,size,MSG_NOSIGNAL|MSG_DONTWAIT)!=(ssize_t)size){guideClose();cooldown=15;return;}
 cooldown=0;sentSize=size;memcpy(sentFrame,now,size);
}
#endif
