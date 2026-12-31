# Memory policy model

The iOS10s planning budget is 512 MB:

| Pool | MB |
|---|---:|
| XNU kernel and drivers | 65 |
| Hardware/system reserve | 55 |
| Pinned working set | 40 |
| ZRAM pool cap | 75 |
| Active code cache | 80 |
| Foreground app heap | 197 |
| **Total** | **512** |

The hot 20 MB of UIKit/CoreAnimation code is included inside the 80 MB active code cache.

`page_model.py` is a host-side policy simulator. It demonstrates clean-page discard, dirty-page compression, page pinning, and a ZRAM cap. It does not implement XNU VM, kernel ZRAM, an ARM MMU accessed bit, NAND I/O, or device jetsam.
