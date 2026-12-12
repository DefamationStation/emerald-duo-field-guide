"""Generate private battle assets from a locally supplied Pokémon Emerald GBA image.

MIT-licensed helper; generated game data/assets are not covered by the code license.
"""
import argparse
import base64
import hashlib
import io
import json
import struct
import tempfile
import zlib
from pathlib import Path
from PIL import Image

TOOLS = Path(__file__).resolve().parent
from rom import validated_rom

def read_checked_rom(path):
    return validated_rom(path)[0]

def generate_rules(rom, output):
    codes={0:' ',172:'?',173:'.',174:'-',180:'’',181:'♂',182:'♀',**dict(enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ',187)),**dict(enumerate('0123456789',161))}
    def label(at,stride,i):
     off=at+stride*i
     return ''.join(codes[c] for c in rom[off:off+stride].split(b'\xff')[0]).title().replace('Farfetch’D','Farfetch’d')
    types=[label(0x31ae38,7,i) for i in range(18)]
    types[1]='Fighting';types[13]='Electric';types[14]='Psychic'
    assert types==['Normal','Fighting','Flying','Poison','Ground','Rock','Bug','Ghost','Steel','???','Fire','Water','Grass','Electric','Psychic','Ice','Dragon','Dark']
    chart=[[1]*18 for _ in range(18)]
    for j in range(0x31ace8,0x31ae38,3):
     a,d,q=rom[j:j+3]
     if a==255:break
     if a==254:continue
     assert a<18 and d<18 and q in (0,5,20)
     chart[a][d]=q/10
    assert chart[0][7]==chart[1][7]==0 and chart[17][8]==0.5
    species=[None]
    for i in range(1,412):
     s=0x3203cc+i*28
     v=rom[s:s+8]
     name=label(0x3185c8,11,i)
     species.append(None if name=='?' else [name,v[2],v[5],v[6],v[7]])
    assert species[1]==['Bulbasaur',49,65,12,3] and species[150][0]=='Mewtwo'
    moves=[None]
    pretty={3:'Double Slap',9:'Thunder Punch',11:'Vice Grip',49:'Sonic Boom',61:'Bubble Beam',76:'Solar Beam',77:'Poison Powder',84:'Thunder Shock',120:'Self-Destruct',135:'Soft-Boiled',136:'High Jump Kick',161:'Tri Attack',185:'Feint Attack',223:'Dynamic Punch',225:'Dragon Breath',245:'Extreme Speed',246:'Ancient Power',261:'Will-O-Wisp',265:'Smelling Salts',297:'Feather Dance',320:'Grass Whistle'}
    for i in range(1,355):
     s=0x31c898+12*i
     effect,power,typ,accuracy,pp=rom[s:s+5]
     assert typ<18 and pp>0 and accuracy<=100
     moves.append([pretty.get(i,label(0x31977c,13,i)),typ,power,accuracy,effect])
    abilities=[None]+[label(0x31b6db,13,i) for i in range(1,78)]
    assert abilities[26]=='Levitate' and abilities[25]=='Wonder Guard' and abilities[10]=='Volt Absorb'
    assert moves[44][:3]==['Bite',17,60] and moves[247][:3]==['Shadow Ball',7,80]
    data=json.dumps([types,chart,species,moves,abilities],separators=(',',':'),ensure_ascii=True)
    (output/'rules.js').write_text((TOOLS/'battle_rules_template.js').read_text(encoding='utf8').replace('/*EMERALD_DATA*/',data),encoding='utf8')
    print('species',sum(bool(s) for s in species),'moves',len(moves)-1,'type cells',len(chart)**2,'ability slots',len(abilities)-1)

def generate_styles(r, output):
    def ptr(n):
        v=struct.unpack_from('<I',r,n)[0]-0x8000000
        assert 0<v<len(r)
        return v
    icons,col,pal=map(ptr,[0x138,0x13c,0x140])
    sheet=Image.new('P',(32*21,32*20))
    rgb=[0]*768
    for i in range(3):
        for k,val in enumerate(struct.unpack_from('<16H',r,ptr(pal+i*8))):
            n=(i*16+k)*3
            rgb[n:n+3]=[((val>>shift)&31)*255//31 for shift in (0,5,10)]
    sheet.putpalette(rgb)
    for sp in range(1,412):
        if 252<=sp<=276:continue
        p=ptr(icons+4*sp)
        c=r[col+sp]
        assert c<3
        for y in range(32):
            for x in range(32):
                pix=(r[p+((y//8)*4+x//8)*32+(y%8)*4+(x%8)//2]>>((x%2)*4))&15
                if pix:sheet.putpixel(((sp%21)*32+x,(sp//21)*32+y),pix+c*16)
    b=io.BytesIO();sheet.save(b,'PNG',transparency=0,optimize=True)
    css=(TOOLS/'battle_design.css').read_text(encoding='utf8')
    (output/'battle.css').write_text(css.replace('SHEET_URI','data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()),encoding='utf8')
    print('386 local species icons; encoded PNG bytes',len(b.getvalue()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        r = read_checked_rom(args.rom)
        # Validate both sets before replacing any downstream package.
        args.out.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".battle-", dir=args.out) as tmp:
            staged = Path(tmp)
            generate_rules(r, staged)
            generate_styles(r, staged)
            for name in ("rules.js", "battle.css"):
                (staged / name).replace(args.out / name)
    except (OSError, ValueError, AssertionError, KeyError, IndexError, struct.error) as error:
        parser.error(str(error) or "unexpected ROM table contents")

if __name__ == "__main__":
    main()
