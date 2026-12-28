## What's new

- The [web explorer](https://pixelcode01.github.io/UIBloatwareRegistry/) now lets you copy the commands to turn disabled apps back on (`pm enable`). Use **Copy restore commands** for apps you uninstalled and **Copy enable commands** for ones you disabled.
- Before uninstalling an app, the tool checks whether your phone can put it back with `install-existing`. If that command isn't available, use `--disable` instead.

## What's fixed

- If your phone disconnects or a Wi-Fi connection fails, the tool stops instead of switching to another phone. `--test` no longer tries to pair or connect over Wi-Fi.
- Some Android 9 phones support `install-existing` even though it's missing from the help text. The tool now recognizes it on those phones.
- `--report`, bulk removal and the web explorer use the higher risk level when two brands rate the same app differently. Searching by name also skips protected system packages.
- **Restore** no longer lists the same app twice or crashes if a date is missing from `removed_packages.json`.
- The web explorer reads directly from `packages_registry.json`, so changes to the lists show up without regenerating the brand scripts first.
- If you ask to remove and restore apps in the same command, the tool now stops before changing anything. It also tells you when it can't read a package list or save a report.

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

Enable USB debugging on the phone. If ADB is missing, the program downloads Google’s Platform Tools. Compare your file with the SHA-256 hashes in `HASHES.md`.

If Microsoft Defender flags the Windows download, keep it quarantined and see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
