#!/usr/bin/env python3
"""Build the standalone executable with PyInstaller.

    python scripts/build_exe.py

Brand removers are imported by name at runtime (see DeviceDetector.REMOVERS),
so PyInstaller can't find them on its own; the list of hidden imports is taken
from that table so a new brand can't be forgotten here.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import PyInstaller.__main__  # noqa: E402

from device_detector import DeviceDetector  # noqa: E402

NAME = "android-bloatware-remover"


def main():
    args = [
        "main.py",
        "--name", NAME,
        "--onefile",
        "--console",
        "--clean",
        "--noconfirm",
        "--add-data", f"packages_registry.json{os.pathsep}.",
        "--hidden-import", "core.package_registry",
    ]
    for module, _ in DeviceDetector.REMOVERS.values():
        args += ["--hidden-import", module]

    PyInstaller.__main__.run(args)


if __name__ == "__main__":
    main()
