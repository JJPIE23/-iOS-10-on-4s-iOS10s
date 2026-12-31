# checkm8-a5 integration notes

iOS10s treats checkm8-a5 as an external, versioned research dependency. No exploit source or payload is vendored here.

Before integrating:
1. Identify the precise A5 SoC variant and board.
2. Read the upstream project's supported-device table and current instructions.
3. Confirm whether the selected implementation supports the iPhone 4S / S5L8940 variant.
4. Use the project's documented Arduino + MAX3421E setup; do not substitute wiring from another board revision.
5. Record exact iBSS/iBEC build identifiers and hashes used in tests.
6. Keep boot experiments in RAM where the upstream workflow permits, and maintain a recovery route.

A DFU connection, pwned DFU state, booting iBSS, booting iBEC, loading a kernel, and reaching userland are distinct test results. Report them separately.
