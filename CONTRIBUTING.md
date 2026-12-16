# Contributing

Most contributions are package entries: a package that ships on a brand's phones, what it is, and how risky it is to remove. All of them live in `packages_registry.json`. The per-brand `.py`, `.sh` and `.md` files are generated from it, so don't edit those by hand.

## Adding or changing a package

The easiest way is the contribution tool, which checks the format and refuses duplicates:

```bash
python contribute.py                     # asks for brand, category, package, description and risk
python contribute.py add --brand samsung --category bixby \
  --package com.samsung.android.bixby.agent --description "Bixby voice assistant" --risk caution
python contribute.py search --query bixby
python contribute.py remove --brand samsung --package com.samsung.android.bixby.agent
```

`contribute.py` regenerates that brand's files itself. After editing the JSON by hand, regenerate them and run the tests:

```bash
python scripts/generate_brand_files.py --all
python -m unittest discover -s tests
```

CI fails if the brand files don't match the registry, if a package appears twice for a brand, or if a risk level isn't one of the four below.

## Finding packages on your phone

```bash
adb shell pm list packages --user 0          # everything installed
adb shell pm list packages -s                # system packages only
adb shell pm path com.example.app            # where the APK lives
adb shell dumpsys package com.example.app | grep versionName
```

Search the package name online before adding it; many names don't say what the app does.

## Risk levels

- **safe**: nothing else depends on it. Games, shopping apps, preinstalled social apps, carrier extras.
  Example: `com.samsung.android.game.gamehome` (Game Launcher).
- **caution**: a feature some people use goes away, but the phone works. Default browser, messages app, a brand's cloud backup.
  Example: `com.sec.android.app.sbrowser` (Samsung Internet).
- **dangerous**: can break login, payments, notifications or boot. Only listed so people know to leave it alone.
  Example: `com.google.android.gms` (Play Services).
- **unknown**: not tested yet. Prefer testing first.

When in doubt, pick the riskier level. The bulk "Remove all" option only ever removes safe packages.

## Testing a removal

Use a phone you don't depend on, and remove one package at a time:

```bash
adb shell pm uninstall --user 0 com.example.app
# use the phone for a day: calls, messages, notifications, camera, restart
adb shell cmd package install-existing com.example.app    # put it back
```

Write down what stopped working, if anything, and put it in the description or the pull request.

## Code changes

Run `python -m unittest discover -s tests` and `python main.py --test --brand samsung` before opening a pull request. Keep changes focused; one fix or feature per pull request is easiest to review.

## Reporting problems

If removing a package caused trouble, open an issue with the "Removal Problem Report" template: the phone, Android version, package, and what broke. That's how risk levels get corrected.
