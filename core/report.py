"""Debloat report: which listed packages are installed on a phone.

Installed packages are matched against the phone's own brand list first and
then against every other brand's list, since Facebook, Netflix, Google and
carrier apps show up across manufacturers.
"""
import datetime
import json
from typing import Dict, Iterable, List, Optional

from .batch import risk_lookup

RISK_ORDER = ['safe', 'caution', 'dangerous']


def build_index(registry_data: Dict, brand: Optional[str]) -> Dict[str, Dict]:
    """package name -> entry, with the phone's own brand taking priority."""
    index: Dict[str, Dict] = {}
    risks = risk_lookup(registry_data)
    brands = registry_data.get('brands', {})
    order = ([brand] if brand in brands else []) + [b for b in brands if b != brand]
    for brand_id in order:
        info = brands[brand_id]
        for category_id, category in info.get('categories', {}).items():
            for pkg in category.get('packages', []):
                index.setdefault(pkg['name'], {
                    'package': pkg['name'],
                    'description': pkg.get('description', ''),
                    'risk': risks[pkg['name']],
                    'category': category.get('name', category_id),
                    'listed_under': info.get('name', brand_id),
                })
    return index


def build_report(installed: Iterable[str], registry_data: Dict, brand: Optional[str],
                 device: Optional[Dict] = None, disabled: Iterable[str] = ()) -> Dict:
    installed = sorted(set(installed))
    disabled = set(disabled)
    index = build_index(registry_data, brand)
    order = lambda e: (RISK_ORDER.index(e['risk']) if e['risk'] in RISK_ORDER else 9, e['package'])
    # Disabled apps are still installed, but they're already dealt with.
    matched = sorted((index[p] for p in installed if p in index and p not in disabled), key=order)
    already_off = sorted((index[p] for p in installed if p in index and p in disabled), key=order)
    counts = {risk: sum(1 for e in matched if e['risk'] == risk) for risk in RISK_ORDER}
    return {
        'generated_at': datetime.datetime.now().isoformat(timespec='seconds'),
        'device': {k: v for k, v in (device or {}).items() if k in ('manufacturer', 'brand', 'model', 'android_version')},
        'brand_list': brand,
        'installed_count': len(installed),
        'listed_count': len(matched),
        'by_risk': counts,
        'packages': matched,
        'disabled': already_off,
    }


def format_summary(report: Dict) -> str:
    counts = report['by_risk']
    lines = [
        f"{report['installed_count']} apps installed, {report['listed_count']} of them are in the registry:",
        f"  {counts['safe']:4d} safe to remove",
        f"  {counts['caution']:4d} caution (may break a feature)",
        f"  {counts['dangerous']:4d} dangerous (can break the phone)",
    ]
    if report.get('disabled'):
        lines.append(f"  {len(report['disabled']):4d} already disabled (not counted above)")
    safe = [e['package'] for e in report['packages'] if e['risk'] == 'safe']
    if safe:
        lines.append("")
        lines.append("Safe to remove: " + ", ".join(safe[:10]) + (" ..." if len(safe) > 10 else ""))
    return "\n".join(lines)


def to_markdown(report: Dict) -> str:
    device = report['device']
    name = " ".join(str(device[k]) for k in ('manufacturer', 'model') if device.get(k)) or 'Unknown phone'
    lines = [
        f"# Bloatware report: {name}",
        "",
        f"Generated {report['generated_at']}. {report['installed_count']} apps installed, "
        f"{report['listed_count']} found in the registry.",
        "",
        "| Risk | Count |",
        "| --- | --- |",
    ]
    lines += [f"| {risk} | {report['by_risk'][risk]} |" for risk in RISK_ORDER]
    lines += ["", "| Package | Risk | Description | Listed under |", "| --- | --- | --- | --- |"]
    for e in report['packages']:
        description = e['description'].replace('|', '\\|')
        lines.append(f"| `{e['package']}` | {e['risk']} | {description} | {e['listed_under']} |")
    if report.get('disabled'):
        lines += ["", "Already disabled:", ""]
        lines += [f"- `{e['package']}` ({e['risk']})" for e in report['disabled']]
    lines += ["", "Remove one with `adb shell pm uninstall --user 0 <package>` and undo with "
              "`adb shell cmd package install-existing --user 0 <package>`."]
    return "\n".join(lines) + "\n"


def write_report(report: Dict, path: str) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        if path.lower().endswith('.json'):
            json.dump(report, f, indent=2)
        else:
            f.write(to_markdown(report))
