#!/usr/bin/env python3
"""Audit executable Mach-O segments for SDIV/UDIV; never modifies input files."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INSPECTOR = ROOT / "tools" / "kernel-inspector" / "kernel_inspector.py"

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--mode", choices=("arm", "thumb"), default="thumb")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        import capstone
    except ImportError:
        print("Capstone is required. Run: python3 -m pip install -r requirements-dev.txt", file=sys.stderr)
        return 2
    run = subprocess.run([sys.executable, str(INSPECTOR), str(args.file), "--json"],
                         capture_output=True, text=True, check=False)
    if run.returncode:
        print(run.stderr.strip(), file=sys.stderr)
        return run.returncode
    info = json.loads(run.stdout)
    data = args.file.read_bytes()
    mode = capstone.CS_MODE_ARM if args.mode == "arm" else capstone.CS_MODE_THUMB
    md = capstone.Cs(capstone.CS_ARCH_ARM, mode)
    findings = []
    for slice_index, item in enumerate(info["slices"]):
        if item["cpu_type"] != 12:
            continue
        slice_start = item["offset"]
        for seg in item["segments"]:
            if not (seg["initprot"] & 4) or seg["filesize"] <= 0:
                continue
            start = slice_start + seg["fileoff"]
            end = start + seg["filesize"]
            if start < 0 or end > len(data):
                continue
            for insn in md.disasm(data[start:end], seg["vmaddr"]):
                if insn.mnemonic.lower() in ("sdiv", "udiv"):
                    findings.append({
                        "slice": slice_index, "segment": seg["name"],
                        "file_offset": start + insn.address - seg["vmaddr"],
                        "virtual_address": insn.address,
                        "mnemonic": insn.mnemonic, "operands": insn.op_str,
                        "mode": args.mode
                    })
    report = {
        "input": str(args.file), "sha256": info["sha256"], "mode": args.mode,
        "findings": findings, "patched": False,
        "note": "Audit only. No binary bytes were changed. Disassembly gaps and mixed ARM/Thumb functions require manual review."
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Input: {args.file}\nFindings: {len(findings)}")
        for hit in findings:
            print(f"  {hit['file_offset']:#x} VA {hit['virtual_address']:#x}: "
                  f"{hit['mnemonic']} {hit['operands']} ({hit['mode']})")
        print(report["note"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
