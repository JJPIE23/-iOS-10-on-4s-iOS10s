# Graphics target

Target GPU: PowerVR SGX543MP2. The initial rendering contract is OpenGL ES 2.0 with 960×640 output and 2× assets.

## Initial constraints

- Use BGRA8888/sRGB only after confirming the native framebuffer/surface format.
- Do not assume Display P3, Night Shift gamma transforms, Metal, or ES 3.0.
- Prefer opaque surfaces and pre-baked assets.
- Avoid real-time Gaussian blur, dynamic drop shadows, and expensive masks until measured.
- Keep transforms 2D for the first performance baseline.
- Measure GPU surfaces and DMA carveouts as part of the 55 MB system reserve; do not infer available RAM from installed physical RAM.

No renderer or private IOMobileFramebuffer shim is implemented yet.
