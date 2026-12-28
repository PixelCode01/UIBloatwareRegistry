# Security

## Windows Defender warnings

The Windows release is an unsigned PyInstaller executable. If Defender flags a download, leave it quarantined and keep protection enabled. Record the release version and the detection name from Windows Security → Protection history.

If the file is available, compare its SHA-256 hash with the entry in the same release's `HASHES.md`.

```powershell
Get-FileHash -Algorithm SHA256 .\android-bloatware-remover-windows.exe
```

A matching hash confirms that the file matches the published asset. It cannot establish whether the file is safe. If the hashes differ, stop and report the mismatch privately. You can also review the tagged source and run `python main.py` from a trusted checkout.

Maintainers can [submit the exact release file to Microsoft](https://www.microsoft.com/en-us/wdsi/filesubmission) as a software developer for review. Include the detection name, release URL and build details. Check the result before describing a detection as a false positive. For signed releases, sign and timestamp the final Windows executable before generating the published hashes.

## What the tool does

It sends nothing anywhere. The only download it ever does is Google's Android platform tools (from `dl.google.com`), and only when it can't find `adb` on your computer. On the phone it uses:

```bash
adb devices
adb shell getprop ro.product.brand
adb shell pm list packages --user 0
adb shell pm disable-user --user 0 <package>       # disable
adb shell pm enable --user 0 <package>             # enable
adb shell pm uninstall --user 0 <package>          # remove for your user
adb shell cmd package install-existing --user 0 <package>   # restore
```

On your computer it writes a log file, `removed_packages.json` and any backup files you ask for, all in the folder you run it from.

## Reporting a vulnerability

Please don't open a public issue for a security problem. Use **Report a vulnerability** on the repository's Security tab if it's available, or open an issue asking for a private contact without including the details.
