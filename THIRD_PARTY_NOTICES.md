# Third-party notices

- The emulator core is built from [libretro/mgba at 0756cfb071bf1031b60777cfa02efa360a015c32](https://github.com/libretro/mgba/tree/0756cfb071bf1031b60777cfa02efa360a015c32), under the [Mozilla Public License 2.0](core/MPL-2.0.txt). The local build injects the read-only observer from `core/observer.h` and lifecycle hooks from `tools/assemble.py`. These are the source and build instructions for the modifications to the core; an upstream source tree or compiled core is not bundled here.
- The local asset generator reads annotations from [pret/pokeemerald at 6794a61d4d2d1efdc5a8002bd0fd05ac2a06f516](https://github.com/pret/pokeemerald/tree/6794a61d4d2d1efdc5a8002bd0fd05ac2a06f516). That checkout is fetched separately and does not form part of this repository.
- RetroArch and the Android toolchain are separate software. Use their official download locations.
- Pokémon game data and artwork are not licensed or redistributed by this project. The installer makes compatible assets locally from the user's own copy. Do not publish the generated APK or asset folders.
