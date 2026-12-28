## Android Bloatware Remover 1.7.3

- The CLI stops if the selected phone disconnects or a Wi-Fi connection fails. Test mode skips Wi-Fi pairing and connection attempts.
- Before uninstalling, the CLI checks whether Android supports `install-existing`. This includes Android 9 phones that omit the command from help. If the check fails, use `--disable` to keep the app on the phone.
- Reports, bulk selection and the web explorer use the highest risk rating listed for each package. Manual search skips protected system packages.
- Restore now handles duplicate history entries and missing dates. The explorer has separate commands for reinstalling and re-enabling apps.
- The explorer reads package data directly from the registry. The CLI rejects conflicting actions and reports unreadable lists and failed report writes.

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

Enable USB debugging on the phone. If ADB is missing, the program downloads Google’s Platform Tools. Compare your file with the SHA-256 hashes in `HASHES.md`.

If Microsoft Defender flags the Windows download, keep it quarantined and see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
