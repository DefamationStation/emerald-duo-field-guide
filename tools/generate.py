"""Generate all map-guide runtime assets locally; never upload generated outputs."""
import argparse
import json
from pathlib import Path
import re
import tempfile

from map_art import render
from map_index import build_index
from map_items import build_items
from rom import validated_metadata, validated_rom


def json_file(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=True, separators=(",", ":")), encoding="utf-8")


def write_runtime(out, groups, base, variants, items, profile):
    tables, flags, rows, alts, ranges = {}, [], [], [], []
    by_key = {}
    for key, entry in variants.items():
        by_key.setdefault(entry["baseKey"], []).append(key)

    def emit(key, entry, base_key, start=0, count=0):
        w, h = entry["width"], entry["height"]
        record = items[base_key]
        markers, current = record["items"], record["flags"]
        if not len(markers) == len(current) <= 32 or len(flags) + len(current) > 65535:
            raise ValueError(f"Too many item flags for map {key}")
        if any(not (0 <= x < w and 0 <= y < h and kind in (0, 1)) for x, y, kind, _ in markers):
            raise ValueError(f"An item marker is outside map {key}")
        if any(not 0 < f < 0x12c * 8 for f in current):
            raise ValueError(f"An item flag is outside map {key}")
        name = re.sub(r"([a-z])([A-Z0-9])", r"\1 \2", entry["name"].replace("_", " "))
        name = name.replace("Pokemon","Pokémon").replace("Poké mon","Pokémon").replace("Poke Mart","Poké Mart")
        tables[key] = [name, record["encounters"], markers, entry["layout"], w, h]
        start_flag = len(flags)
        flags.extend(current)
        return "{" + f"0x{entry['addr']:x}u,{key},{start_flag},{w},{h},{len(markers)},{start},{count}" + "}"

    for group, group_name in enumerate(groups["group_order"]):
        names = groups[group_name]
        ranges.append("{" + f"{len(rows)},{len(names)}" + "}")
        for number in range(len(names)):
            key = (group << 8) | number
            alternatives = by_key.get(key, [])
            rows.append(emit(key, base[key], key, len(alts), len(alternatives)))
            alts.extend(emit(k, variants[k], key) for k in alternatives)

    header = f"""#pragma once
#include <stdint.h>
#define GUIDE_ROM_CRC32 0x{profile['crc32']}u
struct GuideMap {{ uint32_t addr; uint16_t key,flags; uint8_t width,height,count,firstVariant,variants; }};
"""
    for dtype, symbol, data in (
        ("struct { uint16_t offset,count; }", "guideGroups", ranges),
        ("struct GuideMap", "guideMaps", rows),
        ("struct GuideMap", "guideVariants", alts),
        ("uint16_t", "guideFlags", flags),
    ):
        header += f"static const {dtype} {symbol}[]={{\n" + ",\n".join(map(str,data)) + "\n};\n"
    (out/"emerald_maps.h").write_text(header, encoding="utf-8")
    json_file(out/"tables.json", tables)


def generate(rom_path, metadata_path, out):
    rom, profile = validated_rom(rom_path)
    layouts, groups, wild_encounters = validated_metadata(metadata_path)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Output directory must be empty or not exist")
    base, variants, unavailable = build_index(rom, layouts["layouts"], groups)
    items, stats, _ = build_items(rom, groups, wild_encounters["wild_encounter_groups"][0])
    if base.keys() != items.keys():
        raise ValueError("Map index and item list differ")
    # Stage beside the target so an incomplete build is not mistaken for a valid one.
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".emerald-", dir=out.parent) as tmp:
        stage = Path(tmp) / "generated"
        images = stage/"assets"
        (images/"maps").mkdir(parents=True)
        entries = {entry["layout"]: entry for entry in (base | variants).values()}
        for entry in entries.values():
            image = render(rom, entry)
            image.save(images/entry["image"], compress_level=6)
        for name, data in (("index", base), ("variants", variants), ("items", items), ("map_groups", groups), ("rom_compat", profile)):
            json_file(stage/(name+".json"), data)
        write_runtime(stage, groups, base, variants, items, profile)
        # Encounter labels come from the validated ROM. Join them to the
        # pinned National Dex enum, not the internal species/Hoenn numbering.
        dex = (metadata_path/"include/constants/pokedex.h").read_text(encoding="utf-8")
        order = re.findall(r"^\s*NATIONAL_DEX_([A-Z0-9_]+),", dex, flags=re.M)
        if order[0] != "NONE" or order[386] != "DEOXYS":
            raise ValueError("Unexpected National Dex numbering")
        labels = {re.sub(r"[^A-Z0-9]", "", k): n for n,k in enumerate(order[1:387],1)}
        names = {name for area in items.values() for method in area["encounters"].values() for name in method}
        try:
            numbers = {name: labels[re.sub(r"[^A-Z0-9]", "", name.upper())] for name in sorted(names)}
        except KeyError as exc:
            raise ValueError(f"Unmapped National Dex entry: {exc}") from exc
        json_file(stage/"dex.json", numbers)
        if out.is_dir():
            out.rmdir()
        stage.replace(out)
    if profile["kind"] == "stock-rev0":
        print("Stock ROM identity and data validated. Stock gameplay on the handheld is not yet verified.")
    print(f"Generated {len(base)-len(unavailable)} navigable static maps plus {len(variants)} variants; "
          f"{len(entries)} shared PNG files, {stats['visible']+stats['hidden']} item markers, "
          f"{stats['maps_with_encounters']} encounter areas.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rom", required=True, type=Path, help="path to your compatible local .gba dump")
    p.add_argument("--metadata", required=True, type=Path, help="path to the pinned pret/pokeemerald checkout")
    p.add_argument("--out", required=True, type=Path, help="empty build-only directory")
    a = p.parse_args()
    try:
        generate(a.rom, a.metadata, a.out)
    except (ValueError, OSError) as exc:
        p.exit(1, f"Generation failed: {exc}\n")


if __name__ == "__main__":
    main()
