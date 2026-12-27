# Tales of Hearts R · Project Nativ Kit

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20me-FF5E5B?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/joaorab)

> **AI disclosure** — This kit was developed with the help of artificial intelligence (AI).

Build a native PC version of *Tales of Hearts R* from your own PS Vita copy using [Project Nativ](https://github.com/TheLostPantheon/nativ). This kit targets **US version 1.00 (`PCSE00429`)** and applies the 60 FPS patch automatically for exploration and battles. Some menus and movies keep their original timing.

**120 FPS (experimental):** choose 60 or 120 FPS in *Settings > Display*; the change applies while the game runs. A monitor shows at most its own refresh rate, and some cut-in animations still move at 30 FPS. If something feels wrong at 120, switch back to 60 FPS.

[Windows setup](#windows-setup) · [Linux setup](#linux-x86-64-experimental) · [Controls](#controls) · [Fast-forward](#fast-forward) · [Cheats](#cheats) · [DLC](#dlc-experimental) · [Saves](#importing-a-vita3k-save) · [Translations](#translations) · [Credits](#credits)

![Windows setup for Tales of Hearts R with file selectors, a language menu and a build log](docs/images/setup.png)

## RecompLauncher

Extract the Windows x64 ZIP or Linux x64 tarball. In RecompLauncher, enable Developer tools, choose **Add a build** and select the folder containing `recomplauncher.json`. Use Easy Setup to select your US 1.00 game folder, a trusted Project Nativ v0.1.6 installation and your Vita firmware. For encrypted copies, select the matching `work.bin` (usually in `sce_sys/package`) or `.rif`. Fully decrypted game folders can skip this. Extract VPKs first.

Choose **Play** after the build. The launcher uses the same program for preparation and play. The Windows program still opens the original setup window when run manually. For Linux, install the [dependencies](LINUX.md) first, including Nativ's Python requirements. Easy Setup never downloads them.

The launcher keeps a private copy of the input folder for updates, so allow extra disk space equal to your dump size. Keep Project Nativ, firmware and any required license available for rebuilds. Inside `recompdata/game/` you will find `fs/savedata0/`, `settings.ini`, `logs/` and `textures/import/PCSE00429/`. **Open Mods Folder** opens the texture import directory. Keep `recompdata` private. Standalone installs keep their original paths.

## Requirements

| Item | What you need |
| --- | --- |
| Windows | Windows 10 or 11 x64 and a Vulkan-capable GPU with current drivers |
| Project Nativ | The complete **v0.1.6 Windows package** from [Project Nativ releases](https://github.com/TheLostPantheon/nativ/releases). Extract it before starting. |
| Game | Your own `PCSE00429` folder with `eboot.bin`, `sce_sys` and the game data |
| License | The matching `work.bin` or `.rif` for your game. A fully decrypted copy may not need a license file. |
| Firmware | Your PS Vita firmware 3.74 update file (`.PUP`) |
| Build resources | 16 GB of RAM recommended. Allow at least 8 GB of free space for the build, plus space for your source files and tools. |

**Windows users do not need to install Python or a compiler separately.** The complete Windows distribution of Project Nativ includes Python, the required Python packages and LLVM-MinGW. Keep its `python` and `toolchain` folders intact. You do not need Vita3K to run the game.

## Windows setup

1. Download the **windows-x64** ZIP from this project's Releases page. Extract the entire archive and keep `TalesOfHeartsR.exe` beside the `kit` folder. If you downloaded source code, [build the setup window first](#building-the-windows-setup-from-source).
2. Open **`TalesOfHeartsR.exe`**. Use the top-right menu to choose English, Brazilian Portuguese, Spanish, French, German, Italian or Japanese. This changes the installer language only.
3. Check the five fields below. Use **Browse** to change a path.
4. Click **Install**. The seven segments track progress and **Build log** shows the output. When setup finishes, click **Play**. You can launch `TalesOfHeartsR.exe` directly from the install folder afterward.

| Setup field | What to select |
| --- | --- |
| **Project Nativ** | The folder containing `Project Nativ.exe` |
| **Game folder** | The `PCSE00429` folder itself |
| **License** | Your matching `work.bin` or `.rif` file |
| **Firmware** | The Vita update file, usually named `PSP2UPDAT.PUP` or `PSVUPDAT.PUP` |
| **Install folder** | A separate, writable folder for the finished game. Start with an empty folder. |

**Where is `work.bin`?** It is usually inside the game folder under `sce_sys\package`. For this title, look for the following path.

```text
PCSE00429\sce_sys\package\work.bin
```

Setup may fill in a nearby license automatically. Check that it belongs to `PCSE00429`, especially if you keep multiple games in the same directory.

**Keep build files for faster rebuilds** retains `_build` and links `fs\app0` to its game data. If you enable this option, keep `_build` in place. Otherwise, setup moves the data into the install folder and removes the temporary build after success. Back up your saves before reinstalling.

## Translations

**Data-only fan translations may be compatible** with the US 1.00 release. The kit checks the decrypted executable against the original US build before applying the 60 FPS patch. A translation that changes that executable will fail the check. No specific Hearts R translation has been verified with this kit.

The translation is optional and must be obtained separately. Follow the translation project's instructions for your exact game region and version. When switching between an original and translated copy, use a **fresh install folder** to avoid reusing cached game files.

## Linux x86-64 (experimental)

Use the ready-to-run `TalesOfHeartsR-vX.Y.Z-linux-x64.AppImage` installer from [GitHub Releases](https://github.com/joao-rab/tales-of-hearts-r-recomp/releases) when it is available for your release. Open a terminal in the download folder and replace `vX.Y.Z` with the version in the filename.

```bash
chmod +x ./TalesOfHeartsR-vX.Y.Z-linux-x64.AppImage
./TalesOfHeartsR-vX.Y.Z-linux-x64.AppImage
```

The installer prompts for the Project Nativ, game, firmware, license and destination paths, then compiles the game locally. If FUSE is unavailable, add `--appimage-extract-and-run` after the AppImage filename. For the `.tar.gz` package, extract it and run the installer from that folder.

```bash
bash Install.sh
```

If you downloaded Project Nativ as an AppImage, [extract it first](LINUX.md#extracting-the-project-nativ-appimage) and select the extracted Project Nativ folder during setup. Linux requires Bash, Python 3.11 or newer, Project Nativ v0.1.6 and a Linux build toolchain. The script can use Nativ's Python environment or install its Python dependencies in a private virtual environment using `venv` and `pip`. It supports Nativ's Linux toolchain or a system compiler with SDL3, FFmpeg and zlib development files.

See [LINUX.md](LINUX.md) for dependency checks, toolchain setup and unattended builds. Native Linux compilation and gameplay still need testing.

## Controls

Open **F1 → Display → Menu language** to switch the Recomp menu immediately. The menu supports Brazilian Portuguese, English, Spanish, French, German, Italian and Japanese. The choice is saved in `settings.ini` for this installation.

Open **Shortcuts** in the pause menu. Select a keyboard cell and press a key, or select a controller cell and press a button. For a two-button shortcut, hold the first button and press the second before releasing it. Both stick clicks (L3 + R3) and analog triggers (L2 + R2) work. Press Esc to cancel. Use **Clear binding** to remove a shortcut or **Reset shortcuts** to restore the defaults. Assigning an existing shortcut moves it to the new action. Guide remains available to open the menu.

The game saves shortcuts in `settings.ini`. **Backspace** is the default keyboard button for Vita Select. The table below shows the default shortcuts.

| Key | Action |
| --- | --- |
| **Tab** | Toggle fast-forward |
| **F1** | Open the pause menu |
| **F2** | Cycle between hidden, FPS only and full statistics |
| **F3** | Change internal resolution |
| **F4** | Toggle FSR when experimental FSR 3.1 is selected |
| **F5** | Mark the session log |
| **F7** | Toggle the camera lamp |
| **F8** | Toggle raw mouse look |
| **F9** | Reload custom textures |
| **F12** | Capture a frame |
| **R3** | Recenter the gyro |
| **Back + Start** | Toggle the pause menu |

## Textures

To use a Vita3K-compatible texture pack, place the textures in `textures/import/PCSE00429/` inside the install folder. Open **F1 → Display → Custom textures** and enable it. Use **Export textures** to save dumps to `textures/export/PCSE00429/`.

The bottom face button confirms on a controller. This kit includes fixes for crashes during battles and area transitions, missing tree textures, controller detection and save slots incorrectly shown as corrupted.

Rebuild with the current kit to fix clipped explored areas on the world map and minimap. Overlapping reveal marks now preserve the opacity of areas already explored.

## Fast-forward

Set **Fast-forward speed** under **Performance** (110%–300%, default 200%). Press **Tab** during play to switch between normal speed and your target. You can change that binding in **Shortcuts**. Audio follows the selected speed while preserving pitch. The speed you can reach depends on your hardware.

## Cheats

The Recomp has partial support for VitaCheat `.psv` files for US 1.00. Create a `cheats` folder beside the game executable and put your file at `cheats/PCSE00429.psv`. You can start with the [community VitaCheat table](https://github.com/r0ah/vitacheat/blob/master/db/PCSE00429.psv) or write your own entries. Open **Cheats** in the pause menu and use **Reload cheats** after editing or replacing the file.

Check an entry to apply it while playing. Every entry starts off when the file loads or reloads. The Recomp supports direct writes (`$0000`, `$0100`, `$0200`) and repeated writes (`$4001`, `$4101`, `$4201`) of 8, 16 or 32 bits. Every write must fit inside the game's writable data segment. The menu shows why an entry is unavailable, including when it uses an unsupported instruction such as a conditional or memory copy.

Turning off an entry stops further writes. Values already changed stay changed and can be reflected in your save.

## DLC (experimental)

**This method is experimental and has not been tested with a real DLC package.** Use an already decrypted DLC folder for the US 1.00 game (`PCSE00429`).

1. Close the game. In your Vita3K data folder, find `ux0/addcont/PCSE00429/<DLC_ID>/`.
2. Create `fs/addcont0/` inside your Recomp game folder, beside `fs/app0/`. Copy the individual `<DLC_ID>` folder directly into `fs/addcont0/` and keep everything inside it. For RecompLauncher, use `recompdata/game/fs/addcont0/`.
3. Start the game and check whether the DLC appears. If it fails, share the new `logs/session.log` and the folder layout in [issue #3](https://github.com/joao-rab/tales-of-hearts-r-recomp/issues/3).

```text
fs/
└── addcont0/
    └── <DLC_ID>/
        └── En/
            └── Info.dat
```

## Achievements

The runtime keeps Vita trophies in the local Nativ trophy profile. In supported RecompLauncher sessions it also sends Vita trophy unlocks to Recomp Achievements. Existing trophies are reported as Casual. The launcher applies its normal rules to new unlocks, and using a VitaCheat code marks the session Casual. Easy Setup's save paths include the local trophy profile.

The [event list](achievements.json) is the draft for the US 1.00 trophy set. It uses the original unlock conditions evaluated by the game. The launcher must host the list before it appears in the public catalog. To test locally, run a new build with `RL_ACH_TEST` set to the absolute path to this JSON file. The SDK writes its messages to `rl_achievements_test.log`.

## Saves and troubleshooting

For crashes logged as `thread table full (1024)`, rebuild with the updated kit. The runtime now reuses slots and guest memory left by deleted threads.

Rebuild the game to apply runtime updates. This build skips an unmapped record (0x3C1) that can stop the US 1.00 game after loading Clear Data. The workaround leaves the original save file untouched during loading. Back up your saves before testing and save to a new slot until you have checked your party and inventory.

- **Saves** are in `fs/savedata0/`. Back up the entire directory. The game writes preferences to `settings.ini`.
- **Setup errors** appear in the build log. On Windows, click **Copy** before closing the setup window. On Linux, the extracted kit saves logs in `logs/`, and the AppImage saves them under `${XDG_STATE_HOME:-$HOME/.local/state}/tales-of-hearts-r-recomp/logs/`.
- **Game errors** are recorded in `logs/session.log` and `logs/session.prev.log` inside the install folder. Check `gaps.json` for missing imports. Remove personal paths before posting diagnostic excerpts.
- **Patch validation errors** usually indicate a different region, version or modified executable. Verify the source files and keep the supplied patch byte-for-byte intact.

### Importing a Vita3K save

Close the game and back up `fs/savedata0/`. Copy the `SlotParam_X.bin` and `TOH_DATA000X.bin` pair from Vita3K into `fs/savedata0/` with both filenames intact. For example, slot 0 uses `SlotParam_0.bin` and `TOH_DATA0000.bin`. For RecompLauncher, use `recompdata/game/fs/savedata0/`. Existing Recomp saves are also compatible.

## Building the Windows setup from source

Use PowerShell in the repository root with the Windows distribution of Project Nativ v0.1.6. Replace the example path with your own.

```powershell
.\Build-Setup.ps1 -Nativ 'C:\Tools\ProjectNativ'
```

This creates `TalesOfHeartsR-Setup.exe` in the repository root. Run it directly for standalone setup. The Windows release packages it as `TalesOfHeartsR.exe`. The Windows source archive includes the Win32 source files and resources in `kit/setup/`.

<details>
<summary>Build and compatibility notes</summary>

The installer copies Nativ's tools into a private workspace and applies [the kit overrides](kit/overrides/). The original Project Nativ installation stays unchanged. The final program loads `game60.img` and its module images from its own directory.

The Windows installer uses [pack.toml](kit/pack.toml) and the `libc`, `libgxm_es4`, `libgpu_es4`, `libfios2`, `libsas` and `libpgf` modules. The supported decrypted ELF SHA-256 is `5c7a0c8148aa504aa31d19114c85a75edc79bd51f2e99b08e8c3176ab3d1f36b`.

| File | Change |
|---|---|
| `gfx_gpu.c` | Render targets the CPU had overwritten are no longer copied back over game memory (the crash at `0x81019f7c` and the black trees); FSR and custom-texture hooks |
| `texrepl.c` | Vita3K-compatible texture dump and load (xxHash3) |
| `overlay.cpp`, `window.c` | Menu scaling, window size, keys, gamepad events forwarded to the menu |
| `metrics.c`, `hwstats.c` | The stats overlay (AMD ADL, NVIDIA NVML or Windows counters) |
| `main.c` | Built-in play settings and arguments; the stop trace |
| `apputil.c` | The save-slot status fix |
| `libc.c` | `sceClibStrlcpy` |
| `pipeline/packs.py` | SAS/PGF modules |

</details>

## Packaging a release

Set the version in `kit/overrides/runtime/core/hearts_version.h` before building. The setup and pause menu show this version. The **Release packages** GitHub Actions workflow builds the Windows setup and the Linux AppImage for version tags, and uploads the Windows ZIP and the AppImage as artifacts. To build the other packages, build the Windows program from the Git checkout, then run `python package.py vX.Y.Z` with your release tag. Attach the two artifacts to the release together with the Linux tarball and combined source ZIP from `dist/`. To build the AppImage locally on Linux, run `python3 package.py vX.Y.Z --linux-only --appimage` with `appimagetool` installed. Run `python -B tests/test_launcher.py` for the synthetic preparation tests.

## Credits

| Project | Contribution |
| --- | --- |
| [Guido Cella · tales-patches](https://github.com/guidocella/tales-patches) | 60 FPS patch for exploration and battles, including timing corrections |
| [TheLostPantheon · Project Nativ](https://github.com/TheLostPantheon/nativ) | PS Vita static recompiler, runtime and build pipeline |
| [Vita3K team · Vita3K](https://github.com/Vita3K/Vita3K) | Texture replacement format and the texture hashing code adapted in [texrepl.c](kit/overrides/runtime/gfx/texrepl.c) |
| [Yann Collet · xxHash](https://github.com/Cyan4973/xxHash) | XXH3 texture hashing |
| [Dear ImGui](https://github.com/ocornut/imgui) and [SDL](https://libsdl.org/) | In-game overlay, window management and input through Project Nativ |

## License

The kit code and changes to Project Nativ are licensed under [GPL-2.0-or-later](LICENSE). See the bundled [xxHash license](kit/overrides/third_party/xxhash/LICENSE) and Project Nativ's `THIRD_PARTY.md` for third-party notices. The supplied patch retains its original authorship and terms.

*Tales of Hearts R* belongs to Bandai Namco. Use your own legally obtained game and firmware. Keep the generated game folder, firmware, license files and saves private.

