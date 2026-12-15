## What's new

**Better package lists**
- Went through every package again. 35 that were marked safe but can actually break things (like `com.android.statementservice`, which makes links open in the right app, or Digital Wellbeing) are now marked caution or dangerous.
- Removed about 160 package names that don't exist on real phones.
- Most brands cover a lot more now:
  - Samsung 27 → 72, Xiaomi 12 → 52, Oppo 1 → 32
  - Lenovo 1 → 21, Infinix 4 → 33, Asus 6 → 24, Google Pixel 8 → 33
  - more for Tecno, Motorola and Nothing too
- All 15 brands now come from one file, `packages_registry.json`, and the downloads include it.

**Fixes**
- OnePlus phones with CPH model numbers were being detected as Oppo, and Honor phones as Huawei.
- Removed two test entries (`com.test.app`, `com.test.endtoend`) that were showing up in the Samsung and Xiaomi lists.
- Logs now go to the right brand's log file.

**New**
- Phones without a list work now. Before, an unrecognised brand just got "not supported". Now you can still go through all installed apps and pick what to remove, or remove a package by name.
- `--brand` lets you pick a brand's list in test mode, e.g. `--test --brand xiaomi` (or `--brand generic` for the no-list mode).

## Downloads

- Windows: `android-bloatware-remover-windows.exe`
- Linux: `android-bloatware-remover-linux`
- macOS: `android-bloatware-remover-macos`

You need ADB installed and USB debugging turned on. `HASHES.md` has SHA256 hashes if you want to check the files.

Windows Defender sometimes flags PyInstaller builds. It's a false positive, see [SECURITY.md](https://github.com/PixelCode01/UIBloatwareRegistry/blob/main/SECURITY.md). You can also just run it from source with `python main.py`.
