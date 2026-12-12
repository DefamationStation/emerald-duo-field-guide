"""Prepare the local app bundle and patch a pinned mGBA checkout. No assets are distributed."""
from pathlib import Path
import argparse, hashlib, json, shutil, zipfile, zlib, re
P=Path(__file__).resolve().parent.parent
def read(p):return p.read_text(encoding='utf-8-sig')
def replace(text,from_,to):
 if text.count(from_)!=1:raise ValueError(f'Expected a unique patch anchor: {from_!r}')
 return text.replace(from_,to)
def prepare(a):
 a.gen=a.gen.resolve(); a.core=a.core.resolve()
 app=a.gen/'assets'
 data=read(a.gen/'tables.json')
 assert isinstance(json.loads(data),dict)
 t=replace(read(P/'app/template.html'),'TABLE_DATA',data.replace('<',r'\u003c'))
 t=replace(t,'DEX_DATA',read(a.gen/'dex.json').replace('<',r'\u003c'))
 # v1.2.1: avoid repeated status DOM mutations; only paint visible markers.
 t=replace(t,"let img=null, cacheBytes=0;", "let img=null, cacheBytes=0;\nconst statusEl=$('#status');")
 old=next(line for line in t.splitlines() if line.startswith(" $('#status').textContent=(demo?"))
 expr=old.split('=',1)[1]
 t=replace(t,old,' const statusText='+expr+';\n if(statusEl.textContent!==statusText)statusEl.textContent=statusText;')
 t=replace(t," ctx.save();ctx.translate(X+(a+.5)*S,Y+(b+.5)*S)\n let r=type===2?Math.max(7,S*.44):Math.max(5,S*.39)", " const mx=X+(a+.5)*S,my=Y+(b+.5)*S;\n const r=type===2?Math.max(7,S*.44):Math.max(5,S*.39), pad=r*1.25+3;\n if(mx < -pad || my < -pad || mx > w+pad || my > h+pad)return;\n ctx.save();ctx.translate(mx,my)")
 css=read(a.gen/'battle.css')
 assert '</style' not in css.lower()
 t=t.replace('</style>','</style>\n<style>'+css+'\nbody[data-battle]::after{display:none!important}</style>',1)
 t+='\n'+read(P/'ui/battle.html')
 for js in (a.gen/'rules.js',P/'ui/battle.js',P/'app/live.js'):
  s=read(js);assert '</script' not in s.lower()
  t+='\n<script>\n'+s+'\n</script>\n'
 (app/'index.html').write_text(t,encoding='utf8')
 rel=a.core/'src/platform/libretro';rel.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(P/'core/observer.h',rel/'emerald.h')
 shutil.copyfile(a.gen/'emerald_maps.h',rel/'emerald_maps.h')
 crc=zlib.crc32(a.rom.read_bytes())
 assert f'0x{crc:08x}' in read(a.gen/'emerald_maps.h').lower(), 'ROM compatibility header mismatch'
 lib=rel/'libretro.c';s=read(lib)
 if '#include "emerald.h"' not in s:
  s=replace(s,'void retro_run(void) {','#include "emerald.h"\nvoid retro_run(void) {')
  s=replace(s,'\tcore->runFrame(core);','\tcore->runFrame(core);\n\tguideTick();')
  s=replace(s,'void retro_unload_game(void) {','void retro_unload_game(void) {\n\tguideClose();')
  lib.write_text(s,encoding='utf8',newline='\n')
 # Android linker scripts must reference the actual checkout, not a fixed relative source directory.
 cm=a.core/'CMakeLists.txt';s=read(cm)
 if 'link.T' in s:
  s,n=re.subn(r'\.\./[^/\s"]+/src/platform/libretro/link\.T',r'${CMAKE_CURRENT_SOURCE_DIR}/src/platform/libretro/link.T',s)
  if n:cm.write_text(s,encoding='utf8',newline='\n')
def pack(a):
 assets=a.gen/'assets'
 expect={p.relative_to(a.gen).as_posix() for p in assets.rglob('*') if p.is_file()}
 with zipfile.ZipFile(a.apkin) as src,zipfile.ZipFile(a.apkout,'w') as dst:
  names=set()
  for item in src.infolist():
   n=item.orig_filename.replace(chr(92),'/');assert n not in names
   names.add(n);dst.writestr(n,src.read(item),item.compress_type)
  dst.write(a.dex,'classes.dex',zipfile.ZIP_STORED)
  assert {n for n in names if n.startswith('assets/') and not n.endswith('/')}==expect
 with zipfile.ZipFile(a.apkout) as z:
  assert not z.testzip()
  assert all(chr(92) not in f.orig_filename for f in z.infolist())
  assert all(z.read(n)==(a.gen/n).read_bytes() for n in expect)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 mode=p.add_subparsers(required=True)
 x=mode.add_parser('prepare');x.add_argument('--rom',required=True,type=Path);x.add_argument('--gen',required=True,type=Path);x.add_argument('--core',required=True,type=Path);x.set_defaults(action=prepare)
 x=mode.add_parser('pack');x.add_argument('--gen',required=True,type=Path);x.add_argument('--apkin',required=True,type=Path);x.add_argument('--apkout',required=True,type=Path);x.add_argument('--dex',required=True,type=Path);x.set_defaults(action=pack)
 a=p.parse_args();a.action(a)
