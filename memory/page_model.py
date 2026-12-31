"""Host-side model of iOS10s page eviction policy; not an XNU VM implementation."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

class Backing(Enum):
    FILE = "file"
    ANON = "anonymous"

@dataclass
class Page:
    page_id: str
    backing: Backing = Backing.ANON
    pinned: bool = False
    dirty: bool = False
    reconstructible: bool = False
    resident: bool = True
    last_touch: int = 0
    compressed_bytes: int = 0

class PageManager:
    def __init__(self, zram_limit_bytes: int, page_size: int = 4096,
                 compression_ratio: float = 0.5):
        if zram_limit_bytes < 0 or page_size <= 0 or not (0 < compression_ratio <= 1):
            raise ValueError("invalid memory manager configuration")
        self.zram_limit_bytes = zram_limit_bytes
        self.page_size = page_size
        self.compression_ratio = compression_ratio
        self.clock = 0
        self.zram_used_bytes = 0
        self.pages: dict[str, Page] = {}

    def add_page(self, page: Page) -> None:
        if page.page_id in self.pages:
            raise ValueError(f"duplicate page id: {page.page_id}")
        if page.compressed_bytes < 0:
            raise ValueError("compressed_bytes must not be negative")
        self.pages[page.page_id] = page
        self.zram_used_bytes += page.compressed_bytes
        if self.zram_used_bytes > self.zram_limit_bytes:
            del self.pages[page.page_id]
            self.zram_used_bytes -= page.compressed_bytes
            raise ValueError("existing compressed pages exceed the ZRAM limit")

    def touch(self, page_id: str) -> None:
        page = self.pages[page_id]
        self.clock += 1
        page.last_touch = self.clock
        page.resident = True
        if page.compressed_bytes:
            self.zram_used_bytes -= page.compressed_bytes
            page.compressed_bytes = 0

    def mark_dirty(self, page_id: str) -> None:
        self.pages[page_id].dirty = True

    def sweep(self, keep_recent: int = 0) -> dict[str, list[str]]:
        """Sweep old pages; model file writeback and bounded dirty-anonymous compression."""
        if keep_recent < 0:
            raise ValueError("keep_recent must be non-negative")
        cutoff = self.clock - keep_recent
        evicted_clean: list[str] = []
        written_back: list[str] = []
        compressed_dirty: list[str] = []
        skipped: list[str] = []
        candidates = sorted(
            (p for p in self.pages.values() if p.resident and not p.pinned and p.last_touch <= cutoff),
            key=lambda p: p.last_touch
        )
        for page in candidates:
            if page.backing == Backing.FILE:
                if page.dirty:
                    # Simulate completed writeback; a real kernel must perform I/O first.
                    page.dirty = False
                    written_back.append(page.page_id)
                page.resident = False
                evicted_clean.append(page.page_id)
                continue
            if page.dirty:
                compressed = max(1, int(self.page_size * self.compression_ratio))
                if self.zram_used_bytes + compressed > self.zram_limit_bytes:
                    skipped.append(page.page_id)
                    continue
                page.resident = False
                page.compressed_bytes = compressed
                self.zram_used_bytes += compressed
                compressed_dirty.append(page.page_id)
            elif page.reconstructible:
                page.resident = False
                evicted_clean.append(page.page_id)
            else:
                # A clean anonymous page may still contain live data; retain it.
                skipped.append(page.page_id)
        return {
            "evicted_clean": evicted_clean,
            "written_back": written_back,
            "compressed_dirty": compressed_dirty,
            "skipped": skipped
        }
