# Architecture

## Non-negotiable baseline

The target is iPhone4,1 / `n94ap`: Apple A5 (S5L8940 family), dual Cortex-A9 ARMv7, SGX543MP2, and 512 MB RAM. The baseline is the device's native iOS 9.3.6 XNU kernel and matching hardware support. Do not mix kernel collections or drivers from another board or iOS build.

The project direction is a stripped iOS 10 userland experiment, not a replacement boot ROM or a generic A4 port.

## Layer model

```text
A5 BootROM
  -> verified/researched A5-compatible boot chain
  -> native iOS 9.3.6 iBSS/iBEC/kernel baseline
  -> native n94ap drivers and firmware interfaces
  -> explicit iOS10s compatibility services
  -> selected iOS 10 userland frameworks / daemons
  -> SpringBoard and applications
```

The diagram is conceptual. No boot component is built by this repository.

## Compatibility contract

Every bridge must declare one of:
- **native** — confirmed available from the baseline.
- **emulated** — implemented by a tested adapter over a native service.
- **unsupported** — returns a documented error such as `ENOTSUP`; it must not manufacture a successful object or pretend unavailable hardware exists.
- **unknown** — not yet verified.

Feature discovery must be queryable before a client attempts to use an optional feature.

## CPU and executable compatibility

Cortex-A9 is ARMv7-A and does not implement the ARM integer divide instructions. An executable's Mach-O CPU subtype alone is not enough to decide whether every instruction is usable. Audit executable code ranges with a decoder and retain offsets, instruction mode, and function context.

The initial analyzer is **read-only**. Correct replacement requires decoding control flow, preserving flags/registers/calling conventions, respecting Thumb IT blocks and relocations, and revalidating code signatures and fixups. A byte-pattern replacement is not acceptable.

## Kernel and syscall boundary

Do not patch a live kernel `sysent` table as an initial milestone. First inventory the actual 9.3.6 syscall ABI, Mach traps, MIG interfaces, and userland imports. Put adapters in user space where possible. Any kernel change must be isolated, version-locked, reviewable, and tested with a recovery path.

## Display and graphics

Target 960×640 BGRA8888/sRGB surfaces and OpenGL ES 2.0. Wide-color, Night Shift, Metal, and unsupported effects must be explicitly unavailable. Prefer opaque layers, pre-rendered assets, and 2D transforms. Never assume a framework fallback works until measured on hardware.

## Memory policy

The configured 512 MB is a planning budget, not a guarantee of available user memory. GPU allocations, DMA carveouts, kernel wired memory, page tables, compression metadata, and fragmentation must be measured. Clean file-backed pages may be discarded and faulted back from their source; dirty anonymous pages need a real backing/compression strategy.

ARM page-access tracking must be verified from the actual A5 MMU configuration. The host simulator models a policy clock, not an actual hardware accessed-bit implementation.

## Provenance

Record for every reverse-engineered fact: device, exact firmware build, source file/kernelcache hash, tool version, method, and confidence. Keep hypotheses separate from verified findings.
