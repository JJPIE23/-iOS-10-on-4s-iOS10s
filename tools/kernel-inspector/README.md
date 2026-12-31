# Kernel inspector

A read-only Mach-O / universal-binary metadata inspector for extracted iOS kernel and userland binaries.

## Usage

```sh
python3 tools/kernel-inspector/kernel_inspector.py FILE
python3 tools/kernel-inspector/kernel_inspector.py FILE --json
python3 tools/kernel-inspector/kernel_inspector.py FILE --symbols --max-symbols 200
```

It reports architecture, CPU subtype, file type, UUID, load commands, segments and (when requested) nlist symbols. FAT/FAT64 universal files are split and inspected by slice.

## Limitations

- Does not decrypt IMG4/IM4P, decompress kernelcache wrappers, extract IPSW files, resolve chained fixups, or parse every private Apple kernelcache format.
- Input must already be a raw Mach-O or FAT Mach-O.
- A kernelcache may require a separate extraction/decryption step before it is recognizable as Mach-O.
- Symbol names may be stripped or absent.
- Output is evidence for analysis, not proof that the kernel can run on the target device.

Only inspect firmware you are authorized to possess.
