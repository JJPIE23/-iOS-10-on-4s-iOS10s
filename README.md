# iOS10s
### iOS 10 userland compatibility research for iPhone 4S (n94ap)

iOS10s is an experimental compatibility project exploring whether a constrained iOS 10 userland can be hosted on the iPhone 4S using its native iOS 9.3.6 kernel and device support as a baseline.

> **Status:** early research and tooling. This repository does not currently contain a bootable iOS image, a working iOS 10 port, a BootROM exploit implementation, Apple's proprietary firmware, or a verified kernel patch. The tools here inspect files supplied by the developer and model selected design decisions. Passing host tests is not evidence that the phone can boot the result.

## Target device

| Property | Target |
|---|---|
| Board | `n94ap` |
| Product | iPhone 4S / iPhone4,1 |
| SoC | Apple A5, S5L8940 family |
| CPU | Dual-core ARM Cortex-A9, 32-bit ARMv7 |
| GPU | PowerVR SGX543MP2 |
| RAM | 512 MB physical |
| Display | 960 × 640, 2× |
| Native baseline | iOS 9.3.6 kernel and n94ap drivers |
| Intended userland | stripped iOS 10 components |
| Graphics target | OpenGL ES 2.0 |
| Storage target | NAND; root filesystem research budget 850 MB–1.1 GB |

Driver names under `docs/DRIVER-VERIFICATION.md` are **hypotheses**, not confirmed kext names. Verify them against a legally obtained, extracted iOS 9.3.6 n94ap kernelcache and device IORegistry before writing a bridge.

## Repository map

- `boot/` — boot-chain research notes and test gates.
- `kernel/` — native-kernel baseline, symbol inventory, and patch policy.
- `compatibility/` — portable feature capability API and host tests.
- `translator/` — ARMv7 executable audit tooling; no blind binary rewriting.
- `memory/` — host-side 512 MB page-policy simulator.
- `graphics/` — SGX543MP2 / ES 2.0 rendering constraints.
- `userland/` — userland inventory and stripping policy.
- `tools/kernel-inspector/` — Mach-O / universal-binary inspector.
- `config/` — machine-readable n94ap and memory-budget profiles.
- `docs/` — architecture, hardware verification, and milestones.

## Build and test (Linux / Chromebook Linux)

Prerequisites: Python 3.10+, CMake 3.16+, a C compiler (GCC or Clang), and Make (optional).

```sh
make test
```

Inspect an already extracted Mach-O kernel or executable:

```sh
python3 tools/kernel-inspector/kernel_inspector.py path/to/decrypted-kernelcache --json
```

Audit executable sections for ARM divide instructions (optional Capstone dependency):

```sh
python3 -m pip install -r requirements-dev.txt
python3 translator/armv7-aot/analyze_macho.py path/to/executable --mode thumb
```

Check an extracted IPSW BuildManifest for the n94ap board identity:

```sh
python3 tools/firmware_manifest.py path/to/BuildManifest.plist --require-board n94ap
```

Search an IORegistry text capture for proposed driver/service names:

```sh
python3 tools/ioreg_audit.py path/to/ioreg.txt --json
```

Audit an iOS 9.3.6 n94ap base IPSW against an iOS 10 donor IPSW:

```sh
python3 tools/ipsw_audit.py --base firmware/iOS_9.3.6_n94ap.ipsw --donor firmware/iOS_10_donor.ipsw --json
```

The audit reads ZIP and BuildManifest metadata only. It does not decrypt IMG4, extract/rebuild DMGs, patch binaries, or create a bootable IPSW. The hybrid design keeps the 9.3.6 n94ap boot/kernel/driver baseline; the iOS 10 IPSW is only a donor source for individually audited userland components. An IORegistry text match is a lead only, not proof of a loaded or functional driver.

For repeatable firmware intake with the upstream `ipsw` CLI:

```sh
make firmware-audit BASE_IPSW=firmware-inputs/base.ipsw DONOR_IPSW=firmware-inputs/donor.ipsw

make firmware-intake \
  BASE_IPSW=firmware-inputs/base.ipsw \
  DONOR_IPSW=firmware-inputs/donor.ipsw \
  OUTPUT_DIR=staging/firmware-intake
```

See [docs/FIRMWARE-PATCHING.md](docs/FIRMWARE-PATCHING.md) and [docs/FIRMWARE-INTAKE.md](docs/FIRMWARE-INTAKE.md). These tools preflight and extract research artifacts; they do not build a bootable hybrid IPSW.


The inspector does not decrypt IMG4/IM4P containers, bypass signing, exploit a device, or fetch firmware. Supply an extracted Mach-O file. Keep personal backups and preserve a tested recovery path.

## Milestone 1

1. Identify the target board and boot-chain compatibility.
2. Preserve an untouched iOS 9.3.6 kernel/driver baseline.
3. Inspect extracted Mach-O files and build a symbol/segment inventory.
4. Verify proposed driver names using IORegistry evidence.
5. Build the portable compatibility layer and run host tests.
6. Establish documented boot/recovery tests **before** modifying SpringBoard or replacing frameworks.

See [docs/ROADMAP.md](docs/ROADMAP.md).

## Safety and scope

- Do not flash an unverified kernel, boot component, or filesystem.
- Do not treat a parser or simulator test as a device boot test.
- Do not return fake success for unavailable hardware. Use explicit unsupported results.
- Keep original firmware and a known-good recovery path.
- Apple firmware, private frameworks, kernel binaries, and proprietary assets are not included. Use files you are authorized to possess and analyze.

## Current reality

The project is a research foundation. A true iOS 10 userland on an iOS 9.3.6 kernel requires substantial ABI, dyld, framework, launch services, Mach IPC, code-signing, graphics, and hardware-service compatibility work. The current repository provides groundwork and validation tools, not those finished subsystems.
