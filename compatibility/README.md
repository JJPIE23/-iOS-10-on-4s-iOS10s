# Compatibility layer

This is a portable, host-buildable **feature capability contract**, not an iOS private-framework shim or kernel extension.

Each iOS 10 feature is classified as native, emulated, unsupported, or unknown. Unsupported calls return explicit errors; callers must not receive fake success values for unavailable hardware.

Build and test:

```sh
cmake -S compatibility -B build/compatibility
cmake --build build/compatibility
ctest --test-dir build/compatibility --output-on-failure
```

The feature table is intentionally conservative. Change a feature to native/emulated only after device-specific evidence and tests have been committed.
