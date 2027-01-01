# Firmware patching design

## Why this is a hybrid, not a direct restore

The iPhone 4S is an A5 / n94ap device whose last official iOS release is 9.3.6 (13G37). iOS 10 dropped A5 devices. Therefore, an iOS 10 donor IPSW is not a native n94ap restore image and should not be made to look like one by editing its board identity.

The intended research strategy is:

- **Base:** exact iOS 9.3.6 iPhone4,1 / n94ap firmware. Preserve its boot chain, kernel, device tree, firmware, and native drivers as the hardware baseline.
- **Donor:** an iOS 10 IPSW from an eligible 32-bit device, selected only after Mach-O slice inspection. It is a source of candidate userland components, not a replacement restore image.
- **Port:** selectively adapt compatible userland components after their binary architecture, imports, ABI, dyld dependencies, code-signing behavior, launchd jobs, and Mach IPC requirements have been measured.

The donor's lack of an n94ap BuildIdentity is expected. The base's presence of n94ap is mandatory.

## Current tool

`tools/ipsw_audit.py` reads both IPSWs as ZIP archives, parses BuildManifest.plist, records hashes, lists BuildIdentity device classes, and inventories root filesystem images and kernelcache/bootloader entries.

```sh
python3 tools/ipsw_audit.py \
  --base firmware-inputs/iOS_9.3.6_iPhone4,1.ipsw \
  --donor firmware-inputs/iOS_10_32bit_donor.ipsw \
  --json
```

It does not decrypt IMG4, decrypt/extract DMGs, patch Mach-O files, edit code signatures, rebuild APFS/HFS images, generate restore metadata, or flash a device.

## Patch gates

A firmware image must not be produced until all gates pass:

1. **Input identity:** base manifest contains n94ap and is the exact intended iOS 9.3.6 build; donor manifest is iOS 10 and its device/architecture are recorded.
2. **Root filesystem extraction:** both file systems are extracted with a reproducible toolchain; originals remain read-only.
3. **Binary audit:** every candidate binary has architecture slices, UUID, code ranges, imports, exports, linked libraries, and hashes recorded.
4. **ABI compatibility:** each candidate's kernel calls, Mach traps, MIG interfaces, launch services, and private framework dependencies are mapped to the baseline.
5. **Hardware boundary:** device services resolve to native 9.3.6 providers or tested user-space adapters; unavailable features return explicit errors.
6. **Overlay manifest:** every copied/replaced file has an exact source path, expected SHA-256, destination path, reason, and review record.
7. **Image build:** a filesystem image is rebuilt with correct ownership, modes, symlinks, xattrs, code-signing metadata, and restore metadata. A normal ZIP repack is not enough.
8. **Boot validation:** boot chain, kernel, device tree, trust cache, launchd, dyld, and core services are validated with a recovery plan.
9. **Device testing:** results are recorded separately for DFU, iBSS, iBEC, kernel, launchd, SpringBoard, and hardware subsystems.

## Why the patcher does not blindly transplant frameworks

A framework file can load successfully and still fail when it contacts a newer daemon, calls an unavailable Mach trap, expects a newer kernel structure, or requests a hardware capability that does not exist. A raw file copy or a fake success return can create boot loops and data corruption.

No framework or daemon should be removed or replaced solely because its name appears in a blacklist. Dependency analysis and boot tests are mandatory.

## Inputs required for the next real patch stage

Keep the two IPSWs in local `firmware-inputs/`; that folder is ignored by Git. Do not commit proprietary firmware or personal device identifiers.

- iOS 9.3.6 (13G37) iPhone4,1/n94ap base IPSW.
- iOS 10 IPSW from a 32-bit supported donor device (not an A5 device); the exact donor model/build must be selected and audited.

Once those exact files are available, the next output can be a real, device-specific inventory report and an evidence-backed list of candidate userland components. A bootable hybrid IPSW remains a separate milestone.
