"""Build stable map group/number indexes from the validated Emerald ROM."""
import struct
from rom import GROUP_TABLE, LAYOUT_TABLE, integer, pointer


def build_index(rom, layouts, groups):
    def info(group, number, name, layout):
        addr = pointer(rom, LAYOUT_TABLE + 4 * (layout - 1))
        w, h = struct.unpack_from("<II", rom, addr)
        ref = layouts[layout - 1]
        if (w, h) != (ref["width"], ref["height"]) or not 0 < min(w, h) <= max(w, h) < 256:
            raise ValueError(f"Unexpected layout dimensions: {name}")
        return dict(group=group, number=number, name=name, layout=layout, addr=addr + 0x08000000,
                    width=w, height=h, image=f"maps/{layout}.png")

    data, variants = {}, {}
    idx = 0
    for group, group_name in enumerate(groups["group_order"]):
        group_ptr = pointer(rom, GROUP_TABLE + group * 4)
        if group_ptr != 0x485D60 + 4 * idx:
            raise ValueError(f"Group offset mismatch: {group_name}")
        for number, name in enumerate(groups[group_name]):
            header = pointer(rom, group_ptr + 4 * number)
            layout = struct.unpack_from("<H", rom, header + 18)[0]
            entry = info(group, number, name, layout)
            if entry["addr"] != integer(rom, header) or header != 0x4824B8 + 28 * idx:
                raise ValueError(f"Map offset mismatch: {name}")
            data[(group << 8) | number] = entry
            idx += 1
    if len(data) != 518:
        raise ValueError("Unexpected map count")
    # Known story variants are exceptions to the map header's default layout.
    changes = {46: "Route130", 319: "Route131", 326: "SeafloorCavern_Room9", 357: "SootopolisCity",
               392: "Route111", 432: "LittlerootTown_ProfessorBirchsLab", 441: "SootopolisCity_MysteryEventsHouse_1F"}
    changes.update({433 + j: "SkyPillar_" + s for j, s in enumerate(("1F", "2F", "3F", "4F", "5F", "Top"))})
    by_name = {entry["name"]: key for key, entry in data.items()}
    for layout, name in changes.items():
        k = by_name[name]
        variants[0x8000 | layout] = dict(info(k >> 8, k & 255, name, layout), baseKey=k)
    # The ROM's Battle Pyramid floor layout is a placeholder, not a playable map.
    unavailable = {
        key for key, entry in data.items()
        if min(entry["width"], entry["height"]) == 1 or entry["name"] == "BattleFrontier_BattlePyramidFloor"
    }
    if len(unavailable) != 8:
        raise ValueError("Unexpected placeholder map count")
    return data, variants, unavailable
