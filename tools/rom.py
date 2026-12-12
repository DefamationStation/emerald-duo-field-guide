"""Validate user-supplied game bytes and separately downloaded metadata."""
import hashlib
import json
import struct
import zlib

# Reject arbitrary revisions rather than interpreting their bytes at these offsets.
# Clean ROM SHA-1 is pinned by upstream's compare-build rom.sha1. Stock addresses
# were cross-checked using upstream's matching-build symbols:
# pret/pokeemerald@34801648e774770df81fe27968075429778ebe31:pokeemerald.sym
STOCK_SHA1 = "f3ae088181bf583e55daf962a92bb46f4f1d07b7"
STOCK_CRC32 = 0x1F1C08FB
PATCHED_CRC32 = 0xA7E81D47
ROM_SHA256 = "a20a5a88ad0b1f6ad8b6ccba5b6341973facb2347bccd43f337a992822f92f64"
METADATA_REVISION = "6794a61d4d2d1efdc5a8002bd0fd05ac2a06f516"
METADATA_FILES = {
    "data/layouts/layouts.json": "5ac58ee1072862c937f82121a931b3315ccca3b5ae807f2a28a0e273957c2e4f",
    "data/maps/map_groups.json": "e82b8e9149e73384e5f4eb5a2c120cc17b80e11530ea24b96c5f2b4e6972eee7",
    "src/data/wild_encounters.json": "b53bc396f37ef900b585241911acff9c416571ef083fa8b724f4a0563a06769a",
}
GROUP_TABLE = 0x486578
LAYOUT_TABLE = 0x481DD4


def validated_rom(path):
    if path.stat().st_size != 16 * 1024 * 1024:
        raise ValueError("Expected an uncompressed 16 MiB .gba file")
    rom = path.read_bytes()
    return rom, identify_rom(rom)


def identify_rom(rom):
    if len(rom) != 16 * 1024 * 1024 or rom[0xAC:0xB2] != b"BPEE01" or rom[0xBC] != 0:
        raise ValueError("Expected English Emerald Rev 0 (BPEE) in an uncompressed 16 MiB .gba")
    sha256 = hashlib.sha256(rom).hexdigest()
    crc32 = zlib.crc32(rom)
    if crc32 == PATCHED_CRC32 and sha256 == ROM_SHA256:
        kind = "tested-patched-rev0"
    elif crc32 == STOCK_CRC32 and hashlib.sha1(rom).hexdigest() == STOCK_SHA1:
        kind = "stock-rev0"
    else:
        raise ValueError("Unsupported ROM; use an exact English Emerald Rev 0 dump")
    return dict(kind=kind, sha256=sha256, crc32=f"{crc32:08x}")


def validated_metadata(directory):
    records = []
    for filename, expected in METADATA_FILES.items():
        # Git checkouts on Windows may have CRLF even at the same commit.
        contents = (directory / filename).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(contents).hexdigest() != expected:
            raise ValueError(f"Wrong metadata revision or modified file: {filename}; use {METADATA_REVISION}")
        records.append(json.loads(contents))
    return records


def integer(rom, offset):
    return struct.unpack_from("<I", rom, offset)[0]


def pointer(rom, offset):
    value = integer(rom, offset) - 0x08000000
    if not 0 <= value < len(rom):
        raise ValueError(f"Invalid ROM pointer at 0x{offset:x}")
    return value
