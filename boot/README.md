# Boot research

This folder documents the boot-chain research boundary. It intentionally does not contain a BootROM exploit, patched iBSS/iBEC, signing-bypass payload, or device-flashing script.

## Milestone 1 requirements

- Identify the exact A5 variant and upstream checkm8-a5 implementation/configuration used.
- Follow that project's current instructions for the Arduino and MAX3421E USB Host Shield setup.
- Record host OS, Arduino board, USB Host Shield revision, wiring, tool version, and logs.
- Preserve original boot components and a tested recovery procedure.
- Separate proof of DFU/BootROM communication from proof that a patched boot component executes.
- Never claim a successful boot without a repeatable device test.

Exploit-family and device support must be checked against the current upstream implementation. Do not infer support from an A4 or A5-family label alone.
