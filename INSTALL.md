# Windows build and install

This builds the app and an arm64 mGBA core from source, using a supported local Pokémon Emerald dump. Nothing downloads a game or installs on a device during the build-only flow.

1. Install [Git for Windows](https://git-scm.com/install/windows), [Python 3.10–3.13](https://www.python.org/downloads/windows/) (enable Python on PATH), and [Android Studio](https://developer.android.com/studio). A JDK 17+ and stand-alone SDK also work. On Studio's **SDK Manager → SDK Tools** tab, install **Android SDK Command-line Tools (latest)**. Open the SDK Manager to accept the relevant Android licenses. The script asks the standard SDK manager for Platform 36, Build Tools 35.0.0, NDK r27d, CMake 3.22.1 and Platform Tools if missing.
2. Double-click Install.cmd or run it in a terminal and enter the path to your own uncompressed 16 MiB ROM. USB debugging on the Retroid is only needed for install, not for build. The workflow never selects a device automatically. Check the serial and authorize your own computer on the Retroid.
3. In arm64 RetroArch (package com.retroarch), use **Load Core → Install or Restore a Core** and choose the exact file under RetroArch/downloads printed by the installer. Keep RetroArch verification enabled. If prompted to trust this exact locally built core, compare the file and SHA-256 first. If your RetroArch cannot import custom cores, stop; don't disable its checks or install via root. The standard mGBA core does not communicate with the guide.
4. Open **Emerald Duo Guide** once to put it on the lower screen. In RetroArch, load the newly installed core and choose the staged ROM from the exact path printed by the installer. The guide reacts to the field and to battles on the lower screen; the emulator still drives the top screen. No controller bindings, existing ROMs, RetroArch settings, or saves are updated.

Build without touching a device:

    Install.cmd -BuildOnly -Rom "D:/My own dumps/Emerald.gba"

If needed, supply -SdkRoot or -JavaHome. For diagnostics, the optional -NdkRoot and -CmakeRoot flags point to existing installations of those versions, and -Adb points to platform-tools/adb.exe. The script relies on the common Ninja build executable bundled with SDK CMake or on PATH. Keep the workspace path reasonably short; some Windows Android tools have path-length limits. Git and Python must be in PATH. See the official [SDK Manager reference](https://developer.android.com/tools/sdkmanager) for manual setup.

The build prints the APK/core paths and hashes. Its local private signing key stays in the ignored build directory; use the same checkout/key for APK updates. The APK contains assets your ROM generated and is not redistributable from this project. Do not publish the generated APK, core, screenshots of extracted assets, or anything in build. To remove the guide from your device, uninstall Emerald Duo Guide and remove only the dedicated staged files/core if no longer needed; leave RetroArch saves alone.

## Dependencies and compatibility

- Retroid Pocket Duo Lite+ with its lower display addressable as Android display 2; no root, no changes to wireless debugging, and no need to keep a PC attached after installing.
- Locally built, pinned [Libretro mGBA](https://github.com/libretro/mgba/tree/0756cfb071bf1031b60777cfa02efa360a015c32), source fetched at build time. Its MPL-2.0 applies separately. The integration adds an observer include plus frame and unload hooks. License copy: core/MPL-2.0.txt.
- The installer checks pinned [pret/pokeemerald metadata](https://github.com/pret/pokeemerald/tree/6794a61d4d2d1efdc5a8002bd0fd05ac2a06f516) and never builds or obtains the game from that repository. Assets, item tables, maps, and battle graphics are built on the user's computer.
- Clean English BPEE Rev 0 support is gated by exact SHA-1/CRC and table validation. Stock was not exercised on hardware for this release; a locally owned compatible fixture built offline. Other revisions, ROM hacks, and randomizers are not generally supported.
