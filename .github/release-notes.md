## What's new

**Undo removals**
- New **Restore removed apps** option in the menu. Every app the tool removes is recorded in `removed_packages.json`, and you can pick from that list (or type any package name) to put it back. It uses `cmd package install-existing`, so no factory reset is needed.
- Backups are now saved with a timestamp instead of overwriting the previous one.

**Fixes**
- "List all apps" was hiding most apps. Anything with `android` in its package name, such as `com.google.android.youtube`, was treated as a system app and left out of the list.
- Number selection (`1,3,5-8`) is handled the same way everywhere, and reversed ranges like `8-5` work.

**Web explorer**
- Each package has buttons to copy its uninstall and restore commands, and you can copy the commands for all current results at once.
- Search and filters are kept in the URL, so you can share a filtered view.

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

You need ADB installed and USB debugging turned on. `HASHES.md` has SHA256 hashes if you want to check the files.

Windows Defender sometimes flags PyInstaller builds. It's a false positive, see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
