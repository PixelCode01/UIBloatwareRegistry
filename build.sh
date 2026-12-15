#!/bin/sh
# Build dist/android-bloatware-remover for this OS.
set -e
python3 -m pip install -r requirements-build.txt
python3 scripts/build_exe.py
