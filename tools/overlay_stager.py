#!/usr/bin/env python3
"""Stage explicitly reviewed donor userland files into a separate overlay tree.

This never modifies either extracted filesystem and never rebuilds an IPSW.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path, PurePosixPath
from typing import Any

ALLOWED_PREFIXES = (
    "System/Library/Frameworks/",
    "System/Library/PrivateFrameworks/",
    "usr/lib/",
    "usr/bin/",
    "usr/sbin/",
)

class OverlayError(ValueError):
    pass

def safe_relative(value: Any, field: str) -> PurePosixPath:
    if not isinstance(value, str) or not value:
        raise OverlayError(f"{field} must be a non-empty relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise OverlayError(f"{field} contains an unsafe path: {value!r}")
    if "\\" in value or ":" in value:
        raise OverlayError(f"{field} contains an unsupported path character")
    return path

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def ensure_no_symlink(root: Path, rel: PurePosixPath) -> Path:
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            raise OverlayError(f"symlink path component is not allowed: {current}")
    return current

def stage(manifest: dict[str, Any], donor_root: Path, output_root: Path) -> dict[str, Any]:
    if manifest.get("project") != "iOS10s":
        raise OverlayError("manifest project must be 'iOS10s'")
    if manifest.get("target_board") != "n94ap":
        raise OverlayError("manifest target_board must be 'n94ap'")
    if not donor_root.is_dir():
        raise OverlayError(f"donor root does not exist or is not a directory: {donor_root}")
    operations = manifest.get("operations")
    if not isinstance(operations, list) or not operations:
        raise OverlayError("manifest contains no reviewed operations; refusing to create an empty overlay")

    if output_root.exists():
        if not output_root.is_dir() or any(output_root.iterdir()):
            raise OverlayError(f"output directory must be new or empty: {output_root}")
    else:
        output_root.mkdir(parents=True)

    completed = []
    try:
        for index, operation in enumerate(operations):
            if not isinstance(operation, dict):
                raise OverlayError(f"operation {index} must be an object")
            if operation.get("type") != "copy_file":
                raise OverlayError(f"operation {index}: only copy_file is supported")
            if operation.get("reviewed") is not True:
                raise OverlayError(f"operation {index}: reviewed must be true")
            note = operation.get("compatibility_report")
            if not isinstance(note, str) or not note.strip():
                raise OverlayError(f"operation {index}: compatibility_report is required")
            source_rel = safe_relative(operation.get("source"), f"operation {index} source")
            dest_rel = safe_relative(operation.get("destination"), f"operation {index} destination")
            if not any(str(dest_rel).startswith(prefix) for prefix in ALLOWED_PREFIXES):
                raise OverlayError(f"operation {index}: destination is outside the userland allowlist")
            source = ensure_no_symlink(donor_root, source_rel)
            if not source.is_file():
                raise OverlayError(f"operation {index}: source is not a regular file: {source}")
            expected = operation.get("sha256")
            if not isinstance(expected, str) or len(expected) != 64:
                raise OverlayError(f"operation {index}: sha256 must contain 64 hexadecimal characters")
            try:
                int(expected, 16)
            except ValueError as exc:
                raise OverlayError(f"operation {index}: sha256 is not hexadecimal") from exc
            actual = sha256_file(source)
            if actual.lower() != expected.lower():
                raise OverlayError(f"operation {index}: SHA-256 mismatch for {source_rel}")
            destination = ensure_no_symlink(output_root, dest_rel)
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                raise OverlayError(f"operation {index}: duplicate destination: {dest_rel}")
            shutil.copy2(source, destination)
            completed.append({
                "source": str(source_rel),
                "destination": str(dest_rel),
                "sha256": actual,
                "compatibility_report": note.strip()
            })
    except Exception:
        shutil.rmtree(output_root, ignore_errors=True)
        raise

    report = {
        "project": "iOS10s",
        "target_board": "n94ap",
        "staged_file_count": len(completed),
        "staged_files": completed,
        "bootable_image_created": False,
        "warning": "This is a donor-file overlay only. Ownership, xattrs, code signatures, dependency compatibility, root filesystem integration, and restore metadata are not implemented."
    }
    (output_root / "iOS10s-overlay-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    return report

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--donor-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise OverlayError("manifest root must be a JSON object")
        report = stage(manifest, args.donor_root, args.output)
    except (OSError, json.JSONDecodeError, OverlayError, shutil.Error) as exc:
        print(f"overlay-stager: error: {exc}", file=sys.stderr)
        return 2
    print(f"Staged {report['staged_file_count']} reviewed donor files into {args.output}")
    print(report["warning"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
