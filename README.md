# Emerald Duo Field Guide

An unofficial second-screen companion for Pokémon Emerald on dual-screen Android handhelds. Keep the game on top and use the lower screen for the map or a quick battle matchup.

- **Exploring:** live position, visible and hidden pickups, and encounter odds for grass, surfing, and fishing. Tap the map to switch between the close-up and the full area. Collected map items disappear. A Poké Ball marks encounter species already caught in your Pokédex.
- **Battling:** both Pokémon's types, the opponent's Defense and Sp. Def, and type matchups for your active Pokémon's moves. Move badges use green for super effective, blue for neutral, amber for resisted, red for immune and gray when there is no multiplier to display. The multiplier and icons stay visible. In Double Battles, the guide follows your active Pokémon, highlights the selected move and target, and compares both opponents before a target is chosen. With an older compatible core, you can still tap battlers to compare them manually. These are Generation III matchup indicators, not exact damage predictions.
- **Local:** the guide reads a small amount of game state from a custom mGBA core over a local socket. No account, network connection, screen capture, or PC is needed while playing. The lower-screen guide closes after Emerald unloads or RetroArch quits.

## Setup

**Windows quick start:** download and extract the source ZIP from [Releases](../../releases), then run Install.cmd. It checks your own ROM, builds the companion and core locally, and guides USB setup. The first run needs the Android build tools; see [the installer and compatibility notes](INSTALL.md) for prerequisites, the exact ROM revision, and build-only mode. You must supply your own compatible Emerald ROM. The ROM and its generated map and sprite assets stay on your computer and handheld. This repository does not provide a ROM, a save, or a prebuilt APK with game assets.

The private reference build was tested on a Retroid Pocket Duo Lite+. Other devices, RetroArch builds, ROM revisions, languages, and ROM hacks should not be assumed compatible. The random Battle Pyramid floors and scripted gifts are outside the map guide's coverage.

## Updates

**Already installed?** Before you run `Install.cmd` from a newly extracted release ZIP, copy `build/local-only.keystore` from your previous build folder into the new folder’s `build` directory (create it if needed). Keep that file private. Android won’t install the update over your existing app if it’s signed with a different key. If you’ve lost the original key, stop before uninstalling anything.

The guide and its modified mGBA core are versioned together. Read the release notes before updating, especially if the core or ROM compatibility changes. Quit RetroArch before replacing a core and use an ordinary in-game save rather than relying on save-state compatibility.

## Credits

Uses [mGBA](https://github.com/libretro/mgba) under [MPL 2.0](https://www.mozilla.org/MPL/2.0/) and works with [RetroArch](https://www.retroarch.com/). See [third-party notices](THIRD_PARTY_NOTICES.md) for the exact upstream source and changes. Pokémon, Emerald, and Retroid names are used to identify compatibility. This project is not affiliated with Nintendo, Game Freak, The Pokémon Company, Libretro, or Retroid.
