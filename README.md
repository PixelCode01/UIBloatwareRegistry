# Android Bloatware Remover
![GitHub All Releases](https://img.shields.io/github/downloads/PixelCode01/UIBloatwareRegistry/total?style=flat-square) [![Tests](https://github.com/PixelCode01/UIBloatwareRegistry/actions/workflows/tests.yml/badge.svg)](https://github.com/PixelCode01/UIBloatwareRegistry/actions/workflows/tests.yml)

Remove pre-installed apps from an Android phone over ADB, without root. It has curated package lists for 15 brands, marks each package as safe, caution or dangerous, and can put removed apps back.

Package lists: Samsung, Xiaomi/Redmi/POCO, Oppo, Vivo/iQOO, Realme, Tecno, OnePlus, Huawei, Honor, Motorola, Nothing, Asus, Google Pixel, Infinix and Lenovo.

Other phones work too. Without a list you can still go through every installed app and pick what to remove, or remove a package by name.

You can browse all the lists in the [web explorer](https://pixelcode01.github.io/UIBloatwareRegistry/). Tick the packages you want gone and download them as a list for `--remove-file`, or copy the adb commands (uninstall or disable, and the matching restore commands, to keep in case you change your mind).

![Checking a phone with --report, then going through packages one by one](docs/demo.gif)

![Web explorer filtered to Samsung, safe, "facebook"](docs/explorer.png)

## Quick start

1. Turn on USB debugging: Settings → About phone → tap Build number 7 times, then Settings → Developer options → USB debugging.
2. Download the file for your computer from [Releases](https://github.com/PixelCode01/UIBloatwareRegistry/releases):
   `android-bloatware-remover-windows.exe`, `android-bloatware-remover-linux` or `android-bloatware-remover-macos`.
3. Plug in the phone, run the file and accept the debugging prompt on the phone.

The tool needs `adb`. If it can't find one, it downloads Google's platform tools into a `platform-tools` folder next to the program. To use your own, put it on your PATH or set `ADB_PATH` to the full path of `adb`.

If Microsoft Defender flags the Windows download, keep it quarantined and follow the [verification and reporting instructions](SECURITY.md).

### Running from source

```bash
git clone https://github.com/PixelCode01/UIBloatwareRegistry.git
cd UIBloatwareRegistry
python main.py
```

ADB: `brew install android-platform-tools` on macOS, `sudo apt install android-tools-adb` on Debian/Ubuntu, or Google's Platform Tools zip on Windows.

## Using it

The tool detects the phone's brand and shows a menu:

1. **Interactive** - goes through the known bloatware for your brand one package at a time
2. **All apps** - lists everything installed with its risk level, you pick by number (`1,3,5-8`)
3. **Manual** - search by package name (`com.facebook.katana`) or app name (`facebook`)
4. **Remove all** - removes every installed SAFE package on your brand's list, and CAUTION ones if you say so. DANGEROUS packages are never removed in bulk
5. **Restore** - puts back apps you removed earlier

```
 12. [SAFE] Facebook
     Package: com.facebook.katana
     Description: Facebook

 13. [CAUTION] Gmail
     Package: com.google.android.gm
     Description: Gmail

Enter your selection: 12,15-18
```

Options:

- `--report` prints how many listed apps are installed, split by risk, and exits without changing anything. `--report phone.md` or `--report phone.json` also saves the full list. Packages are matched against every brand's list, since apps like Facebook and Netflix show up on many phones. Apps you've already disabled are listed apart and not counted.
- `--remove com.a,com.b` or `--remove-file list.txt` removes a list without the menus. The file can be plain package names, a script copied from the web explorer, or a backup `.json` this tool wrote, so you can repeat one phone's cleanup on another. Packages that aren't installed are skipped, CAUTION and DANGEROUS ones need `--allow-caution` / `--allow-dangerous`, and a few core system packages are never removed. Add `--yes` to skip the confirmation (required when not running in a terminal). The exit code is 0 on success, 1 if a removal failed and 2 for bad input.
- `--remove-safe` removes every package the list marks SAFE for your phone's brand, with the same checks and confirmation. Add `--allow-caution` to include CAUTION ones. A package that another brand rates higher keeps the higher rating.
- `--disable` turns packages off (`pm disable-user`) instead of uninstalling them, for the menus and the options above. It's the gentler choice, and it works for some system apps that refuse `pm uninstall`. Restoring turns a disabled package back on.
- `--restore com.a,com.b`, `--restore-file list.txt` or `--restore-all` puts packages back the same way. `--restore-all` restores everything this tool has removed from the connected phone. Only apps that are still on the phone's system image can come back.
- `--test` runs without a phone and makes no changes. Add `--brand xiaomi` (or `--brand generic`) to try another brand's list.
- `--wifi`, `--wifi-endpoint`, `--wifi-pair`, `--wifi-code` and `--enable-tcpip` connect over Wi-Fi. See [WIFI_ADB_GUIDE.md](WIFI_ADB_GUIDE.md).

### Undoing a removal

The Python CLI checks for `install-existing` before uninstalling for user 0. If Android lacks that command, use `--disable` and restore with `pm enable`. Raw ADB commands and standalone shell scripts skip this check. Only apps still present on the system image can be reinstalled this way. App data can be lost.

Every removal is recorded in `removed_packages.json` in the folder you run the tool from. **Restore removed or disabled apps** shows that list and reinstalls what you pick, or any package name you type. You can do the same by hand:

```bash
adb shell cmd package install-existing --user 0 com.example.app
adb shell pm enable --user 0 com.example.app   # for one turned off with --disable
```

A factory reset also brings everything back, and some apps return after system updates.

### Without a computer (Shizuku)

Each brand folder has a shell script, for example `Samsung/samsung_remover.sh`. Install [Shizuku](https://github.com/RikkaApps/Shizuku/releases), then run the script from a terminal app that works with it. [SHIZUKU.md](SHIZUKU.md) has the setup steps.

## Before you remove things

- Start with packages marked SAFE. CAUTION ones can break a feature; DANGEROUS ones can break the phone.
- Try it on a phone you don't depend on first.
- The menu can save the selected packages to a timestamped backup file before removing.

## Package data

All lists live in `packages_registry.json`. To get them as one flat JSON file (package, brand, description, risk, category):

```bash
python scripts/generate_data_bundle.py   # writes build/data.json
```

The web explorer is built from the same file.

## Development

```bash
python -m unittest discover -s tests -v       # tests
python main.py --test --brand samsung         # try the menus without a phone
python scripts/generate_brand_files.py --all  # regenerate brand files after editing the registry
python scripts/build_exe.py                   # build the executable (needs requirements-build.txt)
```

The per-brand `.py`, `.sh` and `.md` files are generated from `packages_registry.json`, and CI regenerates them on push. Before adding a package, check that it really ships on that brand's phones and what stops working without it. [CONTRIBUTING.md](CONTRIBUTING.md) has the details.

## License

MIT. This changes system software on your phone, so use it at your own risk.
