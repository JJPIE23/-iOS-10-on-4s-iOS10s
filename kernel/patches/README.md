# Kernel patch policy

No kernel patch is currently implemented.

Every future patch must include:
- exact iOS build and board match,
- input and output hashes,
- offset and symbol provenance,
- rationale and expected behavior,
- failure mode and recovery procedure,
- static validation and device test evidence.

Do not patch a live syscall table or kernel text as a substitute for understanding the ABI. Prefer a user-space adapter until a kernel change is demonstrably required.
