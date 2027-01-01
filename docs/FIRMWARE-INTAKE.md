# Firmware intake and extraction

## Host prerequisites

- Python 3.10+
- The current `ipsw` CLI from [blacktop/ipsw](https://github.com/blacktop/ipsw).
- Enough free disk space for the two firmware inputs and extracted kernel/dyld artifacts.

On a Chromebook, run this in the Linux environment. Follow the upstream project's current installation instructions; do not download random prebuilt binaries from mirrors.

## Input files

Keep firmware inputs in the ignored local folder:

- `firmware-inputs/iOS_9.3.6_iPhone4,1.ipsw` — base, expected board `n94ap` and build `13G37`.
- `firmware-inputs/iOS_10_32bit_donor.ipsw` — donor from a supported 32-bit iOS 10 device; the exact product/build must be identified by the audit.

Do not commit IPSWs, extracted root filesystems, kernelcaches, dyld caches, personal device identifiers, or firmware keys to this public repository.

## Run

```sh
mkdir -p firmware-inputs
# Put your two IPSWs into firmware-inputs/ first.
bash tools/firmware-intake.sh \
  firmware-inputs/iOS_9.3.6_iPhone4,1.ipsw \
  firmware-inputs/iOS_10_32bit_donor.ipsw \
  staging/firmware-intake
```

The script:
1. Runs the built-in BuildManifest/ZIP audit.
2. Records the `ipsw` version and per-IPSW info.
3. Extracts kernelcache, DeviceTree, iBoot, dyld shared cache, and system-version metadata from both inputs using the upstream `ipsw extract` command.
4. Leaves both original IPSWs untouched.

If the manifest audit fails, extraction stops before processing the firmware. If the upstream extractor cannot decrypt or parse an older artifact, the script stops and preserves the log.

## Critical limitation

This is an intake stage, **not a firmware patcher**. It does not extract or rebuild the full root filesystem, resolve all donor/base dependencies, rewrite binaries, patch trust/signing infrastructure, generate a restore IPSW, or flash the phone. The output must be inspected before any patch plan is approved.

The upstream `ipsw extract` command supports extracting kernelcache, dyld shared cache, DeviceTree, iBoot, system-version metadata, and selected filesystem files; exact support depends on the firmware format and host environment. See the upstream [extract CLI documentation](https://blacktop.github.io/ipsw/docs/cli/ipsw/extract/).
