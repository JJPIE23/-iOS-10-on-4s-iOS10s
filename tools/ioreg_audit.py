#!/usr/bin/env python3
"""Search an IORegistry text dump for proposed iOS10s driver/service names.

A match is only a text occurrence. This tool cannot prove a kext is loaded,
bound to the right provider, or functionally working.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

def audit(dump: str, targets: dict[str, Any]) -> dict[str, Any]:
    results = {}
    for subsystem, tokens in targets.get("subsystems", {}).items():
        matches = [token for token in tokens if token.casefold() in dump.casefold()]
        missing = [token for token in tokens if token not in matches]
        results[subsystem] = {
            "present_in_dump": matches,
            "not_present_in_dump": missing,
            "status": "text-match-found" if matches else "no-text-match"
        }
    return {
        "source_type": "plain-text IORegistry dump",
        "subsystems": results,
        "warning": "A text match is not proof that a driver is loaded or working; verify IOService class, provider chain, bundle ID, firmware version, and live behavior."
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dump", type=Path, help="text output, e.g. ioreg -l -w 0")
    parser.add_argument("--targets", type=Path, default=ROOT / "config" / "driver-targets.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        text = args.dump.read_text(encoding="utf-8", errors="replace")
        targets = json.loads(args.targets.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ioreg-audit: error: {exc}", file=sys.stderr)
        return 2
    result = audit(text, targets)
    result["dump"] = str(args.dump)
    result["targets"] = str(args.targets)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for subsystem, item in result["subsystems"].items():
            print(f"{subsystem}: {item['status']}")
            for token in item["present_in_dump"]:
                print(f"  + {token}")
            for token in item["not_present_in_dump"]:
                print(f"  ? {token}")
        print(result["warning"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
