"""Keeps track of removed packages so they can be restored later.

`pm uninstall --user 0` only removes an app for the current user; the APK stays
on the system partition and `cmd package install-existing` brings it back. To
offer that, every successful removal is written to a small JSON file. Packages
turned off with `pm disable-user` are recorded too and come back with `pm enable`.
"""
import datetime
import json
import os
from typing import Dict, List, Optional

HISTORY_FILE = os.environ.get("UIBR_HISTORY_FILE", "removed_packages.json")


class RemovalHistory:
    def __init__(self, path: Optional[str] = None) -> None:
        self.path = path or HISTORY_FILE

    def load(self) -> List[Dict[str, str]]:
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        return [e for e in data if isinstance(e, dict) and isinstance(e.get("package"), str)]

    def _save(self, entries: List[Dict[str, str]]) -> None:
        tmp_path = self.path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2)
        os.replace(tmp_path, self.path)

    def record(self, package: str, brand: str, device: Optional[str] = None, method: str = "uninstall") -> None:
        # Keep one entry per package and device, with the latest removal time.
        entries = [e for e in self.load() if not (e["package"] == package and e.get("device") == device)]
        entries.append({
            "package": package,
            "brand": brand,
            "device": device,
            "removed_at": datetime.datetime.now().isoformat(timespec="seconds"),
            "method": method,
        })
        self._save(entries)

    def forget(self, package: str, device: Optional[str] = None) -> None:
        entries = self.load()
        kept = [e for e in entries if not (e["package"] == package and e.get("device") in (device, None))]
        if len(kept) != len(entries):
            self._save(kept)

    def for_device(self, device: Optional[str]) -> List[Dict[str, str]]:
        """Entries for this device, plus ones recorded without a serial. Newest first."""
        entries = self.load()
        if device is None:
            entries = [e for e in entries if e.get("device") is None]
        else:
            current = [e for e in entries if e.get("device") == device]
            names = {e["package"] for e in current}
            legacy = [e for e in entries if e.get("device") is None and e["package"] not in names]
            entries = current + legacy
        return sorted(entries, key=lambda e: e.get("removed_at", ""), reverse=True)

    def method_for(self, package: str, device: Optional[str]) -> str:
        """How the package was taken off this phone: "uninstall" or "disable".

        Entries written before disabling existed have no method; they were uninstalls.
        """
        for entry in self.for_device(device):
            if entry["package"] == package:
                return entry.get("method") or "uninstall"
        return "uninstall"
