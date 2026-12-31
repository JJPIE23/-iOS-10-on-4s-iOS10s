#!/usr/bin/env python3
"""Read an extracted IPSW BuildManifest.plist and summarize board/build identities."""
from __future__ import annotations

import argparse
import hashlib
import json
import plistlib
import sys
from pathlib import Path
from typing import Any

def _text(value: Any) -> str | None:
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, (str, int, float, bool)):
        return str(value)
    return None

def parse_manifest(raw: bytes) -> dict[str, Any]:
    try:
        data = plistlib.loads(raw)
    except Exception as exc:
        raise ValueError(f"cannot parse plist: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("BuildManifest root must be a dictionary")
    identities = data.get("BuildIdentities", [])
    if not isinstance(identities, list):
        raise ValueError("BuildIdentities must be an array")
    results = []
    for index, identity in enumerate(identities):
        if not isinstance(identity, dict):
            continue
        info = identity.get("Info", {})
        if not isinstance(info, dict):
            info = {}
        results.append({
            "index": index,
            "device_class": _text(info.get("DeviceClass")),
            "variant": _text(info.get("Variant")),
            "restore_behavior": _text(info.get("RestoreBehavior")),
            "ap_chip_id": _text(info.get("ApChipID")),
            "ap_board_id": _text(info.get("ApBoardID")),
            "identity_name": _text(info.get("Name"))
        })
    return {
        "product_version": _text(data.get("ProductVersion")),
        "product_build_version": _text(data.get("ProductBuildVersion")),
        "build_identities": results
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="extracted BuildManifest.plist")
    parser.add_argument("--require-board", default="n94ap")
    parser.add_argument("--no-require-board", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        raw = args.manifest.read_bytes()
        report = parse_manifest(raw)
    except (OSError, ValueError) as exc:
        print(f"firmware-manifest: error: {exc}", file=sys.stderr)
        return 2
    report["file"] = str(args.manifest)
    report["sha256"] = hashlib.sha256(raw).hexdigest()
    boards = sorted({item["device_class"] for item in report["build_identities"] if item["device_class"]})
    report["device_classes"] = boards
    board_found = args.no_require_board or args.require_board in boards
    report["required_board"] = None if args.no_require_board else args.require_board
    report["required_board_found"] = board_found
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"BuildManifest: {args.manifest}")
        print(f"Product version: {report['product_version'] or 'not present'}")
        print(f"Build version: {report['product_build_version'] or 'not present'}")
        print(f"Device classes: {', '.join(boards) if boards else 'not found'}")
        print(f"Required board {report['required_board']}: {'found' if board_found else 'NOT FOUND'}")
    return 0 if board_found else 1

if __name__ == "__main__":
    raise SystemExit(main())
