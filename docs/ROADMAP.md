# Roadmap

## Milestone 1 — A5 boot and kernel foundation

- [ ] Confirm physical device reports product iPhone4,1 and board n94ap.
- [ ] Record exact iOS 9.3.6 build and firmware provenance.
- [ ] Preserve untouched kernelcache, matching BuildManifest, and required firmware.
- [ ] Establish A5 checkm8 toolchain and confirm exact supported configuration from upstream documentation.
- [ ] Document Arduino + MAX3421E USB Host Shield wiring and recovery process using the chosen upstream tool's instructions.
- [ ] Extract/decrypt kernelcache with a documented, reproducible toolchain.
- [ ] Run kernel_inspector.py and archive JSON output and SHA-256 hashes.
- [ ] Capture IORegistry and verify proposed driver/service names.
- [ ] Build compatibility API and pass host tests.
- [ ] Establish repeatable boot/recovery tests before userland modifications.

## Milestone 2 — Executable and ABI inventory

- [ ] Inventory Mach-O architectures, load commands, linked libraries, and symbols.
- [ ] Audit ARM/Thumb instruction sets with a disassembler.
- [ ] Compare iOS 10 imports and IPC contracts to the exact 9.3.6 baseline.
- [ ] Produce a per-framework compatibility matrix.

## Milestone 3 — First user-space compatibility services

- [ ] Implement feature discovery and explicit unsupported results.
- [ ] Prototype non-privileged service adapters with host tests.
- [ ] Define versioned IPC schemas and error behavior.
- [ ] Avoid modifying Apple's original binaries in-place.

## Milestone 4 — Graphics and memory experiments

- [ ] Validate ES 2.0 surface formats and compositing constraints.
- [ ] Measure GPU/DMA memory overhead on device.
- [ ] Compare measured memory use with config/memory-budget.json.
- [ ] Prototype page-cache and compression policies in a simulator first.

## Milestone 5 — Incremental userland bring-up

- [ ] Start with one independently testable framework/service.
- [ ] Add framework dependencies only after import and IPC audits.
- [ ] Bring up a minimal UI shell before SpringBoard replacement.
- [ ] Keep a bootable recovery image at every stage.

## Release gate

A milestone is not complete because code compiles. It needs reproducible test output, exact device/firmware metadata, known limitations, and a documented rollback path.
