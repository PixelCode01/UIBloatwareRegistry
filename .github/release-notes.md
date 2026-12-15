## What's new

**See what's on a phone before removing anything**
- `--report` lists how many apps from the registry are installed, split into safe, caution and dangerous, then exits without changing anything.
- `--report phone.md` or `--report phone.json` saves the full list with descriptions.
- Installed apps are matched against every brand's list, not just the phone's own, since apps like Facebook and Netflix are preinstalled on many brands.

**Interactive mode**
- Only lists packages that are actually installed, and shows your position (`12/72`).
- Type `q` to stop going through the list and go straight to the summary.

**Other**
- Shorter README with a quick start.

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

You need ADB installed and USB debugging turned on. `HASHES.md` has SHA256 hashes if you want to check the files.

Windows Defender sometimes flags PyInstaller builds. It's a false positive, see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
