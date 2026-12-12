"""Extract standard encounter weights and persistent item flags."""
import struct
from collections import Counter

GROUPS, WILD, ITEM, SPECIES = 0x486578, 0x552d48, 0x5839a0, 0x3185c8
FIRST_HIDDEN = 0x1f4
def check(cond, context):
    if not cond:
        raise ValueError(context)

def words(rom, at, fmt):
    return struct.unpack_from('<' + fmt, rom, at)

def ptr(rom, at):
    p, = words(rom, at, 'I')
    if not p:
        return None
    p -= 0x8000000
    check(0 <= p < len(rom), f'Invalid pointer at {at:x}')
    return p

def decode(data):
    codes = {0:' ', 0x1b:'E', 0xad:'.', **dict(enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 187)),
             **dict(enumerate('0123456789', 161))}
    return ''.join(codes[x] for x in data.split(b'\xff')[0])

def item_label(rom, id_):
    start = ITEM + id_ * 44
    check(words(rom, start + 14, 'H')[0] == id_ > 0, ('item index', id_))
    raw = decode(rom[start:start+14])
    return {'ENERGYPOWDER':'ENERGY_POWDER','PARLYZ HEAL':'PARALYZE_HEAL',
            'TINYMUSHROOM':'TINY_MUSHROOM','THUNDERSTONE':'THUNDER_STONE',
            'BLACKGLASSES':'BLACK_GLASSES','NEVERMELTICE':'NEVER_MELT_ICE'}.get(raw, raw.replace(' ', '_'))

def pickups(rom, header, name, skipped):
    events = ptr(rom, header + 4)
    if events is None:
        return
    # Item-ball sprites are also used for scripted encounters, gifts and props.
    # Require the standard finditem bytecode, one item, and a persistent flag.
    for i in range(rom[events]):
        obj = ptr(rom, events + 4) + 24 * i
        if rom[obj+1] != 59:
            continue
        x,y = words(rom, obj+4, 'HH')
        flag, = words(rom, obj+20, 'H')
        script = ptr(rom, obj+16)
        if script is None or not flag or rom[script:script+3] != bytes.fromhex('1A0080') or rom[script+5:script+13] != bytes.fromhex('1A01800100090102'):
            kind = ('dynamic' if name.startswith('BattlePyramidSquare') else
                    'no script' if script is None else 'scripted event')
            skipped.append([name, x, y, kind])
            continue
        id_, = words(rom, script+3, 'H')
        yield [x, y, 0, item_label(rom, id_)], flag
    # BGEVENT_HIDDEN_ITEM = 7, NOT 8 (secret base entrance).
    for i in range(rom[events+3]):
        bg = ptr(rom, events+16) + 12 * i
        if rom[bg+5] != 7:
            continue
        x,y,id_,index = words(rom, bg, 'HH4xHH')
        yield [x, y, 1, item_label(rom, id_)], FIRST_HIDDEN + index

def wild(rom, names, data):
    tables = {}
    slots = 0
    for i, ref in enumerate(data['encounters']):
        header = WILD + 20 * i
        group, number = rom[header:header+2]
        key = (group << 8) | number
        name = names[key]
        check(ref['map'][4:].replace('_','').lower() == name.replace('_','').lower(), ('map', name))
        info = {}
        for j, field in enumerate(data['fields']):
            mode = field['type']
            sub = ptr(rom, header + 4 + j*4)
            check((sub is None) == (mode not in ref), ('method',name,mode))
            if sub is None:
                continue
            row = ref[mode]
            check(rom[sub] == row['encounter_rate'] > 0, ('rate',name,mode))
            mons = ptr(rom, sub+4)
            rates = field['encounter_rates']
            check(len(rates) == len(row['mons']), ('slots',name,mode))
            labels = []
            for k, mon in enumerate(row['mons']):
                lo,hi,id_ = words(rom, mons + 4*k, 'BBH')
                start = SPECIES + 11*id_
                species = decode(rom[start:start+11])
                check((lo,hi,species.replace(' ','')) == (mon['min_level'],mon['max_level'],mon['species'][8:].replace('_','')), ('species',name,mode,k))
                labels.append(species.title())
                slots += 1
            if mode == 'rock_smash_mons':
                continue
            for method, indices in field.get('groups', {mode:range(len(rates))}).items():
                odds = Counter()
                for k in indices:
                    odds[labels[k]] += rates[k]
                check(sum(odds.values()) == 100, ('odds',name,method))
                info[method] = dict(odds.most_common())
        if key in tables:
            check(name == 'AlteringCave', ('unexpected duplicate', name))
            continue  # Standard table only, not the eight event-switched alternatives.
        tables[key] = info
    end = WILD + 20 * len(data['encounters'])
    check(rom[end:end+2] == b'\xff\xff', 'wild table terminator')
    return tables, slots

def build_items(rom, groups, enc):
    output, names, skipped = {}, {}, []
    for group, group_name in enumerate(groups['group_order']):
        base = ptr(rom, GROUPS + group*4)
        end = base + len(groups[group_name])*4
        check(end == (ptr(rom, GROUPS + (group+1)*4) if group+1 < len(groups['group_order']) else GROUPS), f'Group size {group_name}')
        for num, name in enumerate(groups[group_name]):
            key = (group << 8) | num
            names[key] = name
            header = ptr(rom, base + num*4)
            width,height = words(rom, ptr(rom,header), 'II')
            markers, flags = [], []
            for item,flag in pickups(rom, header, name, skipped):
                check(0 <= item[0] < width and 0 <= item[1] < height, ('position',name,item))
                check(0 < flag < 0x500, ('flag',name,flag))
                markers.append(item)
                flags.append(flag)
            output[key] = {'items':markers, 'flags':flags, 'encounters':{}}
    tables, slots = wild(rom, names, enc)
    for key, values in tables.items():
        output[key]['encounters'] = values
    rows = list(output.values())
    flags = [f for row in rows for f in row['flags']]
    check(len(set(flags)) == len(flags), 'repeated pickup flag')
    stats = dict(maps=len(rows), maps_with_pickups=sum(bool(row['items']) for row in rows),
                 visible=sum(not t[2] for row in rows for t in row['items']), hidden=sum(t[2] for row in rows for t in row['items']),
                 max_per_map=max(len(row['items']) for row in rows), maps_with_encounters=sum(bool(row['encounters']) for row in rows),
                 methods=sum(len(row['encounters']) for row in rows), verified_rom_species_slots=slots,
                 not_static_pickups=dict(Counter(s[-1] for s in skipped)))
    return output, stats, skipped
