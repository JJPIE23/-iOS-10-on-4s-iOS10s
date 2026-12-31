# Native kernel baseline

The baseline is the iPhone 4S-specific iOS 9.3.6 XNU kernel and its matching n94ap driver/firmware set.

## Rules

- Never substitute a kernelcache from another board or firmware build.
- Keep an untouched copy and record SHA-256, build number, source IPSW, and extraction steps.
- Use tools/kernel-inspector on an extracted/decrypted Mach-O only.
- Inventory Mach-O load commands, segments, UUID, symbols, and IOKit class names before proposing a patch.
- Keep kernel patches separate, minimal, and build-specific.
- Never write kernel memory or patch syscall tables as an exploratory first step.

## Required local artifacts (do not commit proprietary firmware)

Store local-only evidence outside Git:
- original IPSW / kernelcache,
- extracted/decrypted kernel Mach-O,
- symbol map,
- IORegistry dump,
- hashes and extraction log.

Only commit metadata, scripts, and reports that do not redistribute proprietary firmware.
