# Running without a computer (Shizuku)

Each brand folder has a shell script, such as `Samsung/samsung_remover.sh`. It runs on the phone itself through [Shizuku](https://github.com/RikkaApps/Shizuku), which gives a terminal app the same permissions `adb shell` has.

## Setup

1. Install Shizuku from [GitHub](https://github.com/RikkaApps/Shizuku/releases) or Google Play.
2. Turn on Developer options (tap Build number 7 times under About phone) and enable **Wireless debugging**.
3. Open Shizuku and start it with **Wireless debugging** (Android 11 and newer, no computer needed). On older Android versions it has to be started once from a computer over USB.
4. In Shizuku, open **Use Shizuku in terminal apps** and export the `rish` files. Copy them into Termux's home folder as that screen describes.
5. Download your brand's `.sh` file from this repository to `Download/` on the phone.

## Running a script

In Termux:

```sh
sh rish
sh /sdcard/Download/samsung_remover.sh
```

The script asks three questions in order: remove the SAFE packages, the CAUTION ones, then the DANGEROUS ones (which needs a second "yes"). Each package is uninstalled for your user with `pm uninstall --user 0`; if that's refused, it's disabled instead. Packages that aren't installed just show as failed.

## Undoing it

```sh
cmd package install-existing com.example.app     # brings back an uninstalled package
pm enable com.example.app                         # re-enables a disabled one
```

A factory reset also restores everything.
