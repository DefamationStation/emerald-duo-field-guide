# Battle assets

Compile the portable battle rules and interface with the archived game's own species and move data. Use Python 3.10+ and Pillow. No server, ROM download, artwork dependency or copy of a ROM is included.

    python tools/generate_battle.py --rom "/path/to/your/dump.gba" --out build/assets

Input support is deliberately pinned to the 16 MiB US/Europe English Emerald (BPEE, revision 0; SHA-1 f3ae088181bf583e55daf962a92bb46f4f1d07b7, CRC32 1f1c08fb). The optional fixture fingerprint in the helper supports one checked derivative, not arbitrary hacks. The exact fixture reproduced both deployed battle assets byte for byte. A clean stock dump was not available on the development machine for an end-to-end test.

Use the generated battle.css with ui/battle.html and ui/battle.js. Include generated rules.js before the UI. Generated rules.js contains move/species/stats/matchup data from the ROM; generated battle.css includes the local ROM-derived icon sheet. Keep build/assets private; do not commit/distribute these outputs or the input ROM. The project code license does not license the Pokémon data, art or game; those remain with their respective rights holders.

The matchup guide uses Generation III mechanics and live type/Defense/Sp. Defense stage values. It is not a damage calculator: varying powers, weather, abilities and conditional moves affect the real result. No assets or upstream source code were vendored into this helper.
