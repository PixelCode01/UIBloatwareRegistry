## What's new

- `--remove` and `--remove-file` remove a list of packages without the menus, for example a list copied from the web explorer. Caution and dangerous packages are skipped unless you pass `--allow-caution` or `--allow-dangerous`, and it asks before removing unless you pass `--yes`.
- `--restore`, `--restore-file` and `--restore-all` put packages back without the menus. `--restore-all` restores everything this tool removed from the connected phone.
- `--disable` turns packages off (`pm disable-user`) instead of uninstalling them, in the menus and with the options above. Restore turns them back on with `pm enable`.
- `--report` lists apps you've already disabled separately instead of counting them as bloat.
- `--remove-safe` removes everything the brand's list marks SAFE (add `--allow-caution` for CAUTION too), with the usual checks and confirmation.
- Test mode shows a realistic sample device and app names from the registry.

## What's fixed

- If `adb` isn't installed, the program downloads Google's platform tools. The release executables saved them in a temporary folder that's deleted on exit, so they were downloaded again every time. They're now kept in a `platform-tools` folder next to the executable.

- A package now has the same risk level on every brand. Utility apps (calculator, compass, recorder, backup) are rated caution everywhere, YouTube and the Netflix activation stub safe.

1.7.1 also made **Remove all** safer: it only removes installed packages marked safe, asks before including caution ones, and never removes dangerous ones in bulk.

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

You need ADB installed and USB debugging turned on. `HASHES.md` has SHA256 hashes if you want to check the files.

Windows Defender sometimes flags PyInstaller builds. It's a false positive, see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
