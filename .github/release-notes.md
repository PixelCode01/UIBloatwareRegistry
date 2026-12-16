## What's fixed

**Remove all is safer**
- It used to run the uninstall on every package in your brand's list, including the ones marked dangerous.
- Now it only removes installed packages marked safe. It shows how many safe, caution and dangerous packages are installed, asks whether to include the caution ones, and offers a backup before it starts.
- Dangerous packages are never removed in bulk. You can still pick them one by one in interactive mode or the app list.
- Packages that aren't installed are skipped instead of being counted as failures.

**Quieter output**
- Log lines no longer repeat every message on screen. The full log is still written to `<brand>_removal.log`.

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

You need ADB installed and USB debugging turned on. `HASHES.md` has SHA256 hashes if you want to check the files.

Windows Defender sometimes flags PyInstaller builds. It's a false positive, see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
