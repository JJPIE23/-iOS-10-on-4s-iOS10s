# CPU and ABI compatibility

The initial translator milestone is inspection and reporting, not binary mutation.

The Cortex-A9/ARMv7 target requires auditing executable ARM and Thumb code for unsupported instructions and ABI assumptions. Mach-O headers provide a starting point but do not prove every instruction is compatible.

## Rules

- Audit executable ranges only.
- Record architecture, instruction mode, file offset, virtual address and mnemonic.
- Use a real decoder (Capstone) rather than raw byte signatures.
- Do not patch unknown instructions or rewrite arbitrary instruction bytes.
- A future rewriter must be function-aware, relocation-aware, mode-aware, and preserve flags/registers/calling conventions.
- Verify output with a second disassembler and a test harness before device execution.
