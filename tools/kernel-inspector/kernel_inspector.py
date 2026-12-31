#!/usr/bin/env python3
"""Read-only Mach-O/FAT Mach-O inspector for iOS10s.

Supports classic 32/64-bit Mach-O headers, LC_SEGMENT[_64], LC_SYMTAB,
LC_UUID, and FAT/FAT64 containers. It does not decrypt or unpack IMG4 files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

CPU_TYPE_ARM = 12
CPU_TYPE_ARM64 = 0x0100000C
LC_SEGMENT = 0x1
LC_SYMTAB = 0x2
LC_UUID = 0x1B
LC_SEGMENT_64 = 0x19
LC_VERSION_MIN_IPHONEOS = 0x25
LC_BUILD_VERSION = 0x32

class MachOError(ValueError):
    """Malformed or unsupported Mach-O input."""

def _need(data: bytes, offset: int, size: int, what: str) -> None:
    if offset < 0 or size < 0 or offset + size > len(data):
        raise MachOError(f"truncated {what} at offset 0x{offset:x}")

def _cstring(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("utf-8", "replace")

def _magic(data: bytes) -> tuple[str, bool]:
    table = {
        b"\xce\xfa\xed\xfe": ("<", False),
        b"\xcf\xfa\xed\xfe": ("<", True),
        b"\xfe\xed\xfa\xce": (">", False),
        b"\xfe\xed\xfa\xcf": (">", True),
    }
    if len(data) < 4:
        raise MachOError("file is shorter than a Mach-O magic")
    if data[:4] not in table:
        raise MachOError(f"unrecognized Mach-O magic: {data[:4].hex()}")
    return table[data[:4]]

def _cpu_name(cpu: int, subtype: int) -> str:
    base = {
        CPU_TYPE_ARM: "ARM",
        CPU_TYPE_ARM64: "ARM64",
        7: "x86",
        0x01000007: "x86_64",
    }.get(cpu, f"cpu_{cpu}")
    return f"{base} subtype {subtype & 0x00FFFFFF}"

@dataclass
class Segment:
    name: str
    vmaddr: int
    vmsize: int
    fileoff: int
    filesize: int
    maxprot: int
    initprot: int
    nsects: int
    flags: int

@dataclass
class MachOSlice:
    offset: int
    size: int
    endian: str
    is_64: bool
    cpu_type: int
    cpu_subtype: int
    filetype: int
    ncmds: int
    sizeofcmds: int
    flags: int
    uuid: str | None = None
    min_os_command: dict[str, int] | None = None
    segments: list[Segment] = field(default_factory=list)
    symbols: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["architecture"] = _cpu_name(self.cpu_type, self.cpu_subtype)
        result["is_armv7_family"] = self.cpu_type == CPU_TYPE_ARM
        result["is_arm64"] = self.cpu_type == CPU_TYPE_ARM64
        return result

def parse_slice(data: bytes, file_offset: int = 0, file_size: int | None = None,
                include_symbols: bool = False, max_symbols: int = 1000) -> MachOSlice:
    size = len(data) if file_size is None else file_size
    endian, is_64 = _magic(data)
    header_size = 32 if is_64 else 28
    _need(data, 0, header_size, "Mach-O header")
    fmt = endian + ("IiiIIIII" if is_64 else "IiiIIII")
    values = struct.unpack_from(fmt, data, 0)
    if is_64:
        _, cpu, subtype, filetype, ncmds, sizeofcmds, flags, _reserved = values
    else:
        _, cpu, subtype, filetype, ncmds, sizeofcmds, flags = values
    if ncmds > 100000:
        raise MachOError(f"implausible load command count: {ncmds}")
    _need(data, header_size, sizeofcmds, "load command area")
    result = MachOSlice(file_offset, size, endian, is_64, cpu, subtype,
                        filetype, ncmds, sizeofcmds, flags)
    cursor = header_size
    symtab: tuple[int, int, int, int] | None = None
    for index in range(ncmds):
        _need(data, cursor, 8, f"load command {index}")
        cmd, cmdsize = struct.unpack_from(endian + "II", data, cursor)
        if cmdsize < 8:
            raise MachOError(f"invalid cmdsize {cmdsize} in load command {index}")
        _need(data, cursor, cmdsize, f"load command {index}")
        if cmd == LC_SEGMENT and not is_64:
            _need(data, cursor, 56, "LC_SEGMENT")
            vals = struct.unpack_from(endian + "II16sIIIIIIII", data, cursor)
            result.segments.append(Segment(_cstring(vals[2]), *vals[3:]))
        elif cmd == LC_SEGMENT_64 and is_64:
            _need(data, cursor, 72, "LC_SEGMENT_64")
            vals = struct.unpack_from(endian + "II16sQQQQIIII", data, cursor)
            result.segments.append(Segment(_cstring(vals[2]), *vals[3:]))
        elif cmd == LC_UUID:
            _need(data, cursor, 24, "LC_UUID")
            raw = data[cursor + 8:cursor + 24]
            result.uuid = "-".join((raw[:4].hex(), raw[4:6].hex(),
                                    raw[6:8].hex(), raw[8:10].hex(), raw[10:].hex()))
        elif cmd == LC_SYMTAB:
            _need(data, cursor, 24, "LC_SYMTAB")
            _, _, symoff, nsyms, stroff, strsize = struct.unpack_from(endian + "IIIIII", data, cursor)
            symtab = (symoff, nsyms, stroff, strsize)
        elif cmd == LC_VERSION_MIN_IPHONEOS and cmdsize >= 16:
            _, _, version, sdk = struct.unpack_from(endian + "IIII", data, cursor)
            result.min_os_command = {"command": cmd, "version": version, "sdk": sdk}
        elif cmd == LC_BUILD_VERSION and cmdsize >= 24:
            _, _, platform, minos, sdk, ntools = struct.unpack_from(endian + "IIIIII", data, cursor)
            result.min_os_command = {"command": cmd, "platform": platform,
                                     "minos": minos, "sdk": sdk, "ntools": ntools}
        cursor += cmdsize
    if cursor > header_size + sizeofcmds:
        raise MachOError("load commands exceed declared command area")
    if include_symbols and symtab:
        symoff, nsyms, stroff, strsize = symtab
        entry_size = 16 if is_64 else 12
        nsyms = min(nsyms, max_symbols)
        _need(data, symoff, nsyms * entry_size, "symbol table")
        _need(data, stroff, strsize, "symbol string table")
        strings = data[stroff:stroff + strsize]
        for i in range(nsyms):
            pos = symoff + i * entry_size
            strx = struct.unpack_from(endian + "I", data, pos)[0]
            if strx == 0 or strx >= len(strings):
                continue
            end = strings.find(b"\0", strx)
            if end < 0:
                end = len(strings)
            name = strings[strx:end].decode("utf-8", "replace")
            if name:
                result.symbols.append(name)
    return result

def parse_file(data: bytes, include_symbols: bool = False,
               max_symbols: int = 1000) -> list[MachOSlice]:
    if len(data) < 4:
        raise MachOError("input is too short")
    fat_formats = {
        b"\xca\xfe\xba\xbe": (">", False),
        b"\xbe\xba\xfe\xca": ("<", False),
        b"\xca\xfe\xba\xbf": (">", True),
        b"\xbf\xba\xfe\xca": ("<", True),
    }
    if data[:4] not in fat_formats:
        return [parse_slice(data, include_symbols=include_symbols, max_symbols=max_symbols)]
    endian, fat64 = fat_formats[data[:4]]
    _need(data, 0, 8, "FAT header")
    nfat = struct.unpack_from(endian + "I", data, 4)[0]
    if nfat > 128:
        raise MachOError(f"implausible FAT architecture count: {nfat}")
    entry_size = 32 if fat64 else 20
    _need(data, 8, nfat * entry_size, "FAT architecture table")
    slices = []
    for i in range(nfat):
        pos = 8 + i * entry_size
        if fat64:
            _cpu, _subtype, offset, size, _align, _reserved = struct.unpack_from(endian + "iiQQII", data, pos)
        else:
            _cpu, _subtype, offset, size, _align = struct.unpack_from(endian + "iiIII", data, pos)
        _need(data, offset, size, f"FAT slice {i}")
        parsed = parse_slice(data[offset:offset + size], file_offset=offset, file_size=size,
                             include_symbols=include_symbols, max_symbols=max_symbols)
        slices.append(parsed)
    return slices

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--symbols", action="store_true", help="include nlist symbols")
    parser.add_argument("--max-symbols", type=int, default=1000)
    args = parser.parse_args()
    if args.max_symbols < 0:
        parser.error("--max-symbols must be non-negative")
    try:
        raw = args.file.read_bytes()
        slices = parse_file(raw, args.symbols, args.max_symbols)
    except (OSError, MachOError, struct.error) as exc:
        print(f"kernel-inspector: error: {exc}", file=sys.stderr)
        return 2
    payload = {"file": str(args.file), "size": len(raw),
               "sha256": hashlib.sha256(raw).hexdigest(),
               "slices": [s.to_dict() for s in slices]}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"File: {args.file} ({len(raw)} bytes)")
        print(f"SHA-256: {payload['sha256']}")
        for i, item in enumerate(payload["slices"]):
            print(f"\nSlice {i}: {item['architecture']} offset=0x{item['offset']:x} size={item['size']}")
            print(f"  filetype={item['filetype']} load_commands={item['ncmds']} uuid={item['uuid'] or 'not present'}")
            for seg in item["segments"]:
                print(f"  {seg['name']}: fileoff=0x{seg['fileoff']:x} filesize=0x{seg['filesize']:x} "
                      f"vmaddr=0x{seg['vmaddr']:x} initprot={seg['initprot']}")
            if args.symbols:
                print(f"  symbols ({len(item['symbols'])} shown):")
                for symbol in item["symbols"]:
                    print(f"    {symbol}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
