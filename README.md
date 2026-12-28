# Android Bloatware Remover
![GitHub All Releases](https://img.shields.io/github/downloads/PixelCode01/UIBloatwareRegistry/total?style=flat-square) [![Tests](https://github.com/PixelCode01/UIBloatwareRegistry/actions/workflows/tests.yml/badge.svg)](https://github.com/PixelCode01/UIBloatwareRegistry/actions/workflows/tests.yml)

Use Android Debug Bridge (ADB) to find, disable or uninstall pre-installed apps without rooting your phone. The tool works on Android **user 0**, usually the phone’s owner.

If you’re unsure about an app, **disable it first**. You can turn it back on without reinstalling it. Some system apps can be disabled even when Android refuses to uninstall them. Uninstalling can erase app data, and some phones can’t reinstall a removed app through ADB.

## Connect your phone

1. On the phone, open **Settings → About phone** and tap **Build number** seven times. On some phones it’s under **Software information**.
2. Open **Developer options** and turn on **USB debugging**.
3. Download the file for your computer from [Releases](https://github.com/PixelCode01/UIBloatwareRegistry/releases). Open a terminal in the download folder.
4. Connect the unlocked phone with a USB data cable. Run the report command for your system. Accept the debugging prompt on the phone if you recognize the computer.

| System | Download | Run a read-only report |
| --- | --- | --- |
| Windows (PowerShell) | `android-bloatware-remover-windows.exe` | `.\android-bloatware-remover-windows.exe --report` |
| Linux | `android-bloatware-remover-linux` | `./android-bloatware-remover-linux --report` |
| macOS | `android-bloatware-remover-macos` | `./android-bloatware-remover-macos --report` |

On Linux or macOS, make the file executable first with `chmod +x android-bloatware-remover-linux` or `chmod +x android-bloatware-remover-macos`. If Microsoft Defender flags the Windows download, leave it quarantined and follow the [verification and reporting instructions](SECURITY.md).

The program looks for `adb` on your PATH. You can also set `ADB_PATH` to the full path of the executable. If it can’t find ADB, it downloads Google’s Platform Tools into a `platform-tools` folder next to the program.

To install ADB yourself, use `brew install android-platform-tools` on macOS, `sudo apt install android-tools-adb` on Debian or Ubuntu, or download [Google’s Platform Tools ZIP](https://developer.android.com/tools/releases/platform-tools) for Windows.

### Run from source

Use Python 3.10 or newer. You can try the menus without connecting a phone.

```bash
git clone https://github.com/PixelCode01/UIBloatwareRegistry.git
cd UIBloatwareRegistry
python main.py --test --brand samsung
```

Run `python main.py` to connect to a phone. If you downloaded an executable, replace `python main.py` in the examples below with the command for your system, keeping only the flags you want.

## Check what’s installed

```bash
python main.py --report
python main.py --report phone.md
python main.py --report phone.json
```

The report checks every brand’s list because apps like Facebook and Netflix ship on many phones. It counts installed matches by risk and lists disabled apps separately. The Markdown and JSON files include the matching package names and descriptions.

The 15 brand lists cover Samsung, Xiaomi (Redmi and POCO), Oppo, Vivo (iQOO), Realme, Tecno, OnePlus, Huawei, Honor, Motorola, Nothing, Asus, Google Pixel, Infinix and Lenovo.

If your phone has no curated list, you can still browse installed apps, search by name and restore apps. To try that menu without a device, run `python main.py --test --brand generic`. Use `--test --brand xiaomi` to try a different list. Test mode simulates the phone and sends no ADB commands. On a connected phone, `--brand xiaomi` overrides automatic detection and uses Xiaomi’s list.

![Checking a phone with --report, then reviewing packages one by one](docs/demo.gif)

## Choose apps in the menu

Run `python main.py --disable` to turn apps off, or `python main.py` to uninstall them. If you have a spare phone, try it there first.

| Menu option | What it does |
| --- | --- |
| 1. Review packages | Walk through installed apps from your brand’s list one at a time. |
| 2. List all apps | Select apps by number or range, such as `1,3,5-8`. Protected system packages are hidden. |
| 3. Search | Enter a package name like `com.facebook.katana` or part of an app name like `facebook`. |
| 4. Bulk removal | Select all installed **safe** apps on your brand’s list. You can include **caution** apps. This option always skips **dangerous** apps. |
| 5. Restore | Reinstall removed apps or turn disabled apps back on. |
| 6. Exit | Close the program. |

These numbers apply to phones with a curated list. The generic menu has fewer options.

**Safe** means the app is usually optional. **Caution** means removing it may break a feature you use. **Dangerous** means removal could leave the phone unusable. If brands disagree, the tool uses the highest risk. An **unknown** app hasn’t been rated.

```text
 12. [SAFE] Facebook
     Package: com.facebook.katana
     Description: Facebook

 13. [CAUTION] Gmail
     Package: com.google.android.gm
     Description: Gmail

Enter your selection: 12,15-18
```

The menu can save your selection to a timestamped JSON file before making changes. This backs up the package names only. It does not save APKs or app data.

## Work from a list

In the [web explorer](https://pixelcode01.github.io/UIBloatwareRegistry/), filter by brand or risk, select packages and download the list for `--remove-file`. You can also copy ADB commands. Save the matching undo commands before running them.

![Web explorer filtered to safe Samsung packages matching Facebook](docs/explorer.png)

Run the first command to preview your list without a phone. Once you’ve checked it, connect your phone and run the second command to disable the apps.

```bash
python main.py --test --disable --remove-file bloatware-list.txt
python main.py --disable --remove-file bloatware-list.txt
```

Test mode assumes the packages you supply are installed. Check the actual selection on the second run before confirming.

- `--remove com.a,com.b` selects packages by name. Replace the examples with actual package IDs.
- `--remove-file list.txt` accepts plain names, a removal script copied from the explorer, or a JSON backup made by the tool. You can reuse a selection on another phone. Add `--disable` explicitly to turn apps off, even if the input file contains disable commands.
- `--remove-safe` selects safe packages on your phone’s brand list. Add `--allow-caution` to include caution packages.
- For explicit names and files, caution and dangerous packages require `--allow-caution` and `--allow-dangerous` respectively. Missing and protected core packages are skipped. **Unlisted packages can still be removed if you name them explicitly.**
- `--yes` skips confirmation. It’s required without an interactive terminal. Batch commands return `0` on success, including when everything was skipped, `1` on failure and `2` for invalid input or missing confirmation.

Run reports, removals and restores as separate commands. Use `python main.py --help` for the full option list.

## Undo a change

Run the tool from the same folder as before. It keeps a record of successful changes in `removed_packages.json` and uses it to decide whether to reinstall or re-enable each app. The history is matched by device serial. If you switched between USB and Wi-Fi, try the original connection.

```bash
python main.py --restore com.a,com.b
python main.py --restore-file list.txt
python main.py --restore-all
```

Use the **Restore** menu to select individual history entries or type a package name. `--restore-all` tries every recorded change for the connected phone. The tool can reinstall an app only if its APK is still available on the device.

The CLI checks for `install-existing` before it uninstalls anything. If Android lacks that command, use `--disable`. Standalone shell scripts and raw ADB commands skip this check and don’t update the tool’s history.

To undo a change by hand, choose the command that matches what you did.

```bash
# Reinstall a system app removed for user 0
adb shell cmd package install-existing --user 0 com.example.app

# Turn a disabled app back on
adb shell pm enable --user 0 com.example.app
```

Some apps return after a system update. A factory reset usually restores pre-installed apps but erases your personal data.

## Wi-Fi and Shizuku

For wireless ADB, start with `python main.py --wifi`. The [Wi-Fi guide](WIFI_ADB_GUIDE.md) covers `--wifi-endpoint`, `--wifi-pair`, `--wifi-code` and `--enable-tcpip`.

To run a brand script on the phone, install [Shizuku](https://github.com/RikkaApps/Shizuku/releases) and follow the [terminal setup guide](SHIZUKU.md). Each brand folder contains a script, for example [Samsung/samsung_remover.sh](Samsung/samsung_remover.sh). Android 11 and newer support setup without a computer. Older versions need a computer to start Shizuku over USB.

## Package data and development

Edit [packages_registry.json](packages_registry.json) to change the lists. Before adding a package, check that it ships on that brand’s phones and find out what stops working without it. See [CONTRIBUTING.md](CONTRIBUTING.md) for the review criteria and the optional read-only Android test.

```bash
python -m unittest discover -s tests -v
python scripts/generate_brand_files.py --all
python scripts/generate_data_bundle.py
```

CI checks the generated brand files (`.py`, `.sh` and `.md`) and regenerates them on registry pushes to `main`. The data bundle contains the package, brand, description, risk and category. The generator writes it to `build/data.json` and `web/public/data.json` for the [web explorer](web/README.md).

Build a standalone executable for your platform with PyInstaller.

```bash
python -m pip install -r requirements-build.txt
python scripts/build_exe.py
```

## License

[MIT](LICENSE). You’re changing system software on your phone. Use it at your own risk.
