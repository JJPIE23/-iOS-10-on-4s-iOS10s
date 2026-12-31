# ARMv7 AOT audit

`analyze_macho.py` is an audit-only utility. It uses the kernel inspector to find executable Mach-O segments and Capstone (optional dependency) to look for `SDIV` and `UDIV`.

```sh
python3 -m pip install -r requirements-dev.txt
python3 translator/armv7-aot/analyze_macho.py path/to/app-binary --mode thumb
python3 translator/armv7-aot/analyze_macho.py path/to/app-binary --mode arm --json
```

It does **not** alter the binary. A correct replacement needs function-level control-flow analysis, register/flag preservation, Thumb IT-block handling, relocations, and code-signature/fixup treatment. The report is a candidate inventory for review, not a patch plan.
