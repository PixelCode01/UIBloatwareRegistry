# Security

## Windows Defender warnings

Windows Defender and some other antivirus tools flag the Windows release. The executable is built with PyInstaller, which packs Python and the program into one unsigned file, and antivirus heuristics often treat files like that as suspicious. It's a false positive, but you don't have to take that on trust:

- Each release has a `HASHES.md` with SHA-256 hashes. Compare with `Get-FileHash -Algorithm SHA256 android-bloatware-remover-windows.exe`.
- The release is built by the public "Build and Release" GitHub Actions workflow from the tagged source, so you can read exactly what went into it.
- You can upload the file to VirusTotal to see what other scanners say.
- Or skip the executable: run `python main.py` from a clone, or build it yourself with `pip install -r requirements-build.txt` and `python scripts/build_exe.py`.

If you trust the file and Defender blocks it, add an exclusion for it under Windows Security > Virus & threat protection > Manage settings > Exclusions.

## What the tool does

It sends nothing anywhere. The only download it ever does is Google's Android platform tools (from `dl.google.com`), and only when it can't find `adb` on your computer. On the phone it uses:

```bash
adb devices
adb shell getprop ro.product.brand
adb shell pm list packages --user 0
adb shell pm uninstall --user 0 <package>          # remove for your user
adb shell cmd package install-existing <package>   # restore
```

On your computer it writes a log file, `removed_packages.json` and any backup files you ask for, all in the folder you run it from.

## Reporting a vulnerability

Please don't open a public issue for a security problem. Use **Report a vulnerability** on the repository's Security tab if it's available, or open an issue asking for a private contact without including the details.
