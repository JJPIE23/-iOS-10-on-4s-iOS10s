# Reviewed userland overlay staging

After the donor root filesystem has been extracted, `tools/overlay_stager.py` can copy individually reviewed userland files into a separate overlay tree.

It is deliberately not an automatic framework transplant tool. Every file requires:
- an exact donor-relative source path,
- an allowed userland destination path,
- expected SHA-256,
- `reviewed: true`,
- a compatibility report reference explaining the ABI/dependency review.

Destinations are restricted to userland locations under:
- `System/Library/Frameworks/`
- `System/Library/PrivateFrameworks/`
- `usr/lib/`
- `usr/bin/`
- `usr/sbin/`

Kernel, boot, driver, firmware, device tree, and dyld cache paths are not allowed destinations. A source mismatch fails closed. Originals are never modified.

## Use

Copy the template after review; do not put unreviewed paths into the template:

```sh
cp config/userland-overlay.template.json staging/userland-overlay.json
```

Populate the donor build and reviewed operations, then run:

```sh
python3 tools/overlay_stager.py \
  --manifest staging/userland-overlay.json \
  --donor-root staging/donor/rootfs \
  --output staging/userland-overlay
```

The tool creates an isolated tree and `iOS10s-overlay-report.json` with file hashes and review references. It does not merge the overlay into the base root filesystem, preserve all Apple filesystem metadata, repair code signatures, resolve runtime dependencies, or rebuild an IPSW. It is an intermediate artifact for additional validation only.
