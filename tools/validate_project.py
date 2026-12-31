#!/usr/bin/env python3
"""Validate iOS10s device profile and 512 MB planning budget."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value

def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    try:
        device = load_json(root / "config" / "n94ap.json")
        budget = load_json(root / "config" / "memory-budget.json")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return [str(exc)]

    target = device.get("device", {})
    cpu = target.get("cpu", {})
    gpu = target.get("gpu", {})
    display = target.get("display", {})
    software = device.get("software", {})
    rules = device.get("rules", {})
    checks = [
        (target.get("product") == "iPhone4,1", "device.product must be iPhone4,1"),
        (target.get("board") == "n94ap", "device.board must be n94ap"),
        (target.get("soc") == "Apple A5", "device.soc must be Apple A5"),
        (cpu.get("cores") == 2, "CPU must be dual-core"),
        (cpu.get("bits") == 32, "CPU must be 32-bit"),
        (cpu.get("isa") == "ARMv7-A", "CPU ISA must be ARMv7-A"),
        (gpu.get("name") == "PowerVR SGX543MP2", "GPU must be SGX543MP2"),
        (target.get("ram_mb") == 512, "physical RAM profile must be 512 MB"),
        (display.get("width") == 960 and display.get("height") == 640, "display must be 960x640"),
        (software.get("kernel_baseline") == "iOS 9.3.6 XNU for n94ap", "kernel baseline mismatch"),
        (rules.get("driver_names_are_verified") is False, "driver names must remain unverified until evidence is recorded"),
        (rules.get("never_fake_success_for_unsupported_features") is True, "unsupported-feature error policy must remain enabled")
    ]
    errors.extend(message for ok, message in checks if not ok)

    total = budget.get("total_physical_ram_mb")
    allocations = budget.get("allocations_mb", {})
    if not isinstance(allocations, dict) or not allocations:
        errors.append("memory allocations must be a non-empty object")
    elif not all(isinstance(v, int) and v >= 0 for v in allocations.values()):
        errors.append("all memory allocations must be non-negative integers")
    elif sum(allocations.values()) != total:
        errors.append(f"memory allocations sum to {sum(allocations.values())} MB, expected {total} MB")
    if total != 512:
        errors.append("total_physical_ram_mb must be 512")
    active_cache = allocations.get("active_code_cache", 0) if isinstance(allocations, dict) else 0
    hot_region = budget.get("code_cache_hot_region_mb", 0)
    if not isinstance(hot_region, int) or hot_region < 0 or hot_region > active_cache:
        errors.append("hot code region must fit inside active_code_cache (not be an extra allocation)")
    if budget.get("page_size_bytes") != 4096:
        errors.append("page size target must be 4096 bytes")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()
    errors = validate(args.root)
    result = {"valid": not errors, "errors": errors}
    if args.json:
        print(json.dumps(result, indent=2))
    elif errors:
        print("iOS10s configuration invalid:")
        for error in errors:
            print(f"- {error}")
    else:
        print("iOS10s device profile and 512 MB budget are valid.")
    return 0 if not errors else 1

if __name__ == "__main__":
    raise SystemExit(main())
