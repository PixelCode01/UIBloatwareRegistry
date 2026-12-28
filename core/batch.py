"""Removing a known list of packages without the menus (--remove / --remove-file).

The list can be:
- package names, separated by commas, spaces or new lines ('#' starts a comment)
- a script copied from the web explorer (`adb shell pm uninstall --user 0 <pkg>` lines)
- a backup file this tool wrote (`<brand>_backup_<time>.json`)

The same safety rules as the menus apply: packages that aren't installed are
skipped, a few core system packages are never removed, and CAUTION or
DANGEROUS packages are only removed when explicitly allowed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, Iterable, List

PACKAGE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")
RISK_ORDER = {"safe": 0, "unknown": 1, "caution": 2, "dangerous": 3}


class PackageListError(ValueError):
    pass


def parse_package_text(text: str) -> List[str]:
    """Package names from free text, an explorer script or a plain list, in order, without repeats."""
    found: List[str] = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        for token in re.split(r"[\s,;]+", line):
            if PACKAGE_RE.match(token) and token not in found:
                found.append(token)
    return found


def read_package_list(path: str) -> List[str]:
    file = Path(path)
    try:
        text = file.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise PackageListError(f"{path} must be a UTF-8 text file") from exc
    except OSError as exc:
        raise PackageListError(f"Can't read {path}: {exc.strerror or exc}") from exc
    if file.suffix.lower() == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise PackageListError(f"{path} is not valid JSON: {exc.msg}") from exc
        items = data.get("packages", []) if isinstance(data, dict) else data
        if not isinstance(items, list):
            raise PackageListError(f"{path} has no 'packages' list")
        packages = []
        for item in items:
            name = item.get("name") or item.get("package") if isinstance(item, dict) else item
            if isinstance(name, str) and PACKAGE_RE.match(name) and name not in packages:
                packages.append(name)
        return packages
    return parse_package_text(text)


def risk_lookup(registry_data: Dict) -> Dict[str, str]:
    """Package -> risk. A package listed under several brands gets its highest risk."""
    risks: Dict[str, str] = {}
    for brand in registry_data.get("brands", {}).values():
        for category in brand.get("categories", {}).values():
            for pkg in category.get("packages", []):
                name, risk = pkg["name"], pkg.get("risk", "unknown")
                previous = risks.get(name)
                if previous is None or RISK_ORDER.get(risk, 1) > RISK_ORDER.get(previous, 1):
                    risks[name] = risk
    return risks


def plan_removal(packages: Iterable[str], installed: Iterable[str], risks: Dict[str, str],
                 core: Iterable[str], allow_caution: bool = False, allow_dangerous: bool = False) -> Dict[str, List[str]]:
    installed = set(installed)
    core = set(core)
    plan = {"remove": [], "not_installed": [], "core": [], "caution": [], "dangerous": [], "unlisted": []}
    for pkg in packages:
        if pkg in core:
            plan["core"].append(pkg)
        elif pkg not in installed:
            plan["not_installed"].append(pkg)
        else:
            risk = risks.get(pkg)
            if risk == "dangerous" and not allow_dangerous:
                plan["dangerous"].append(pkg)
            elif risk == "caution" and not allow_caution:
                plan["caution"].append(pkg)
            else:
                if risk is None:
                    plan["unlisted"].append(pkg)  # removed, but called out in the summary
                plan["remove"].append(pkg)
    return plan


def describe_plan(plan: Dict[str, List[str]], verb: str = "remove") -> List[str]:
    lines = [f"{len(plan['remove'])} to {verb}"]
    notes = [
        ("not_installed", "not installed, skipped"),
        ("caution", "CAUTION, skipped (add --allow-caution)"),
        ("dangerous", "DANGEROUS, skipped (add --allow-dangerous)"),
        ("core", "core system packages, never removed"),
        ("unlisted", f"not in the registry, will be {verb}d as given"),
    ]
    for key, text in notes:
        if plan[key]:
            lines.append(f"{len(plan[key])} {text}: {', '.join(plan[key])}")
    return lines
