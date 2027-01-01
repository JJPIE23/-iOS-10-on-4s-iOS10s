#!/usr/bin/env python3
"""Audit two IPSW archives for the iOS10s hybrid-firmware experiment.

Read-only: does not decrypt, modify, repack, restore, or flash firmware.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import plistlib
import sys
import zipfile
from pathlib import Path
from typing import Any

TARGET_BOARD = "n94ap"
BASE_VERSION = "9.3.6"

def _as_text(value: Any) -> str | None:
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, (str, int, float, bool)):
        return str(value)
    return None

def inspect_ipsw(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise ValueError(f"not a file: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)

    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            if "BuildManifest.plist" not in names:
                raise ValueError(f"{path}: BuildManifest.plist is missing")
            manifest_raw = archive.read("BuildManifest.plist")
            manifest = plistlib.loads(manifest_raw)
    except zipfile.BadZipFile as exc:
        raise ValueError(f"{path}: not a valid IPSW ZIP archive") from exc
    except plistlib.InvalidFileException as exc:
        raise ValueError(f"{path}: invalid BuildManifest.plist: {exc}") from exc

    if not isinstance(manifest, dict):
        raise ValueError(f"{path}: BuildManifest root is not a dictionary")
    identities = manifest.get("BuildIdentities", [])
    if not isinstance(identities, list):
        raise ValueError(f"{path}: BuildIdentities is not an array")

    identity_rows = []
    for index, identity in enumerate(identities):
        if not isinstance(identity, dict):
            continue
        info = identity.get("Info", {})
        if not isinstance(info, dict):
            info = {}
        identity_rows.append({
            "index": index,
            "device_class": _as_text(info.get("DeviceClass")),
            "variant": _as_text(info.get("Variant")),
            "restore_behavior": _as_text(info.get("RestoreBehavior")),
            "ap_chip_id": _as_text(info.get("ApChipID")),
            "ap_board_id": _as_text(info.get("ApBoardID"))
        })

    classes = sorted({row["device_class"] for row in identity_rows if row["device_class"]})
    lowercase_names = [name.lower() for name in names]
    inventory = {
        "rootfs_images": [n for n in names if n.lower().endswith((".dmg", ".dmg.aea"))],
        "kernelcaches": [n for n in names if "kernelcache" in n.lower()],
        "ibss": [n for n in names if "/ibss" in n.lower() or n.lower().startswith("ibss")],
        "ibec": [n for n in names if "/ibec" in n.lower() or n.lower().startswith("ibec")],
        "build_manifest": "BuildManifest.plist" in names,
        "restore_plist": "Restore.plist" in names
    }
    return {
        "path": str(path),
        "size_bytes": path.stat().st_size,
        "sha256": digest.hexdigest(),
        "product_version": _as_text(manifest.get("ProductVersion")),
        "product_build_version": _as_text(manifest.get("ProductBuildVersion")),
        "device_classes": classes,
        "build_identities": identity_rows,
        "inventory": inventory,
        "archive_entry_count": len(names)
    }

def compare(base: dict[str, Any], donor: dict[str, Any]) -> dict[str, Any]:
    base_has_target = TARGET_BOARD in base["device_classes"]
    donor_has_target = TARGET_BOARD in donor["device_classes"]
    base_version_ok = base["product_version"] == BASE_VERSION
    donor_version = donor.get("product_version") or ""
    donor_major_ok = donor_version.split(".", 1)[0] == "10"
    blockers = []
    if not base_has_target:
        blockers.append("The base IPSW does not contain an n94ap BuildIdentity.")
    if not base_version_ok:
        blockers.append(f"The base IPSW is {base['product_version']!r}, not the requested iOS {BASE_VERSION}.")
    if not donor_major_ok:
        blockers.append(f"The donor IPSW is {donor_version!r}, not an iOS 10 build.")
    if donor_has_target:
        blockers.append("Unexpected: donor contains n94ap; verify the manifest and inputs.")
    if not base["inventory"]["rootfs_images"]:
        blockers.append("Base IPSW root filesystem image was not found.")
    if not donor["inventory"]["rootfs_images"]:
        blockers.append("Donor IPSW root filesystem image was not found.")
    if not base["inventory"]["kernelcaches"]:
        blockers.append("Base IPSW kernelcache was not found.")
    if not donor["inventory"]["kernelcaches"]:
        blockers.append("Donor IPSW kernelcache was not found.")

    facts = [
        "The iOS 10 donor is not expected to contain an n94ap restore identity; iOS 10 dropped A5 devices.",
        "The intended experiment is a hybrid: retain the iOS 9.3.6 n94ap kernel/boot/driver baseline and selectively port compatible iOS 10 userland components.",
        "BuildIdentity matching is only a firmware targeting check. It does not establish Mach-O, dyld, framework, IPC, code-signing, or hardware compatibility."
    ]
    return {
        "target_board": TARGET_BOARD,
        "base_has_target_identity": base_has_target,
        "base_version_matches": base_version_ok,
        "donor_is_ios10": donor_major_ok,
        "donor_has_target_identity": donor_has_target,
        "metadata_checks_pass": not blockers,
        "bootable_image_ready": False,
        "blockers": blockers,
        "facts": facts,
        "required_next_steps": [
            "Extract the root filesystem images using a format-aware toolchain and keep the originals unchanged.",
            "Inventory donor and base Mach-O binaries, architectures, imports, exports, load commands, and code signatures.",
            "Resolve the exact dyld shared cache and framework dependency graph before copying any userland files.",
            "Implement and test specific compatibility adapters against the native 9.3.6 services.",
            "Only after those gates, assemble a staged filesystem and validate it without flashing."
        ]
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, type=Path, help="iOS 9.3.6 n94ap base IPSW")
    parser.add_argument("--donor", required=True, type=Path, help="iOS 10 donor IPSW for userland research")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        base = inspect_ipsw(args.base)
        donor = inspect_ipsw(args.donor)
    except (OSError, ValueError, zipfile.BadZipFile, plistlib.InvalidFileException) as exc:
        print(f"ipsw-audit: error: {exc}", file=sys.stderr)
        return 2
    report = {"base": base, "donor": donor, "comparison": compare(base, donor)}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("iOS10s firmware input audit")
        print(f"Base:  iOS {base['product_version']} ({base['product_build_version']})")
        print(f"       boards: {', '.join(base['device_classes']) or 'none found'}")
        print(f"Donor: iOS {donor['product_version']} ({donor['product_build_version']})")
        print(f"       boards: {', '.join(donor['device_classes']) or 'none found'}")
        print(f"n94ap base identity: {report['comparison']['base_has_target_identity']}")
        print(f"iOS 10 donor: {report['comparison']['donor_is_ios10']}")
        print(f"Metadata checks: {'PASS' if report['comparison']['metadata_checks_pass'] else 'BLOCKED'}")
        for blocker in report["comparison"]["blockers"]:
            print(f"BLOCKER: {blocker}")
        print("Bootable image ready: NO (userland compatibility and image assembly are not implemented)")
    return 0 if report["comparison"]["metadata_checks_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
