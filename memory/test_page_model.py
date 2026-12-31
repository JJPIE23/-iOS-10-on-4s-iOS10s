import unittest

from page_model import Backing, Page, PageManager

class PageManagerTests(unittest.TestCase):
    def test_clean_file_page_is_discarded(self):
        manager = PageManager(zram_limit_bytes=4096)
        manager.add_page(Page("code", backing=Backing.FILE))
        result = manager.sweep()
        self.assertEqual(result["evicted_clean"], ["code"])
        self.assertFalse(manager.pages["code"].resident)

    def test_dirty_file_page_is_written_back_before_eviction(self):
        manager = PageManager(zram_limit_bytes=4096)
        page = Page("mapped-file", backing=Backing.FILE, dirty=True)
        manager.add_page(page)
        result = manager.sweep()
        self.assertEqual(result["written_back"], ["mapped-file"])
        self.assertFalse(page.dirty)
        self.assertFalse(page.resident)

    def test_dirty_anonymous_page_is_compressed(self):
        manager = PageManager(zram_limit_bytes=4096)
        page = Page("heap", dirty=True)
        manager.add_page(page)
        result = manager.sweep()
        self.assertEqual(result["compressed_dirty"], ["heap"])
        self.assertEqual(manager.zram_used_bytes, 2048)

    def test_clean_anonymous_page_is_retained_unless_reconstructible(self):
        manager = PageManager(zram_limit_bytes=4096)
        manager.add_page(Page("live-data"))
        manager.add_page(Page("zero-fill", reconstructible=True))
        result = manager.sweep()
        self.assertEqual(result["evicted_clean"], ["zero-fill"])
        self.assertEqual(result["skipped"], ["live-data"])

    def test_pinned_page_is_not_evicted(self):
        manager = PageManager(zram_limit_bytes=4096)
        manager.add_page(Page("pinned", pinned=True))
        manager.sweep()
        self.assertTrue(manager.pages["pinned"].resident)

    def test_zram_cap_is_respected(self):
        manager = PageManager(zram_limit_bytes=1000)
        page = Page("dirty", dirty=True)
        manager.add_page(page)
        result = manager.sweep()
        self.assertEqual(result["skipped"], ["dirty"])
        self.assertTrue(page.resident)
        self.assertEqual(manager.zram_used_bytes, 0)

    def test_touch_decompresses_page_accounting(self):
        manager = PageManager(zram_limit_bytes=4096)
        page = Page("heap", dirty=True)
        manager.add_page(page)
        manager.sweep()
        manager.touch("heap")
        self.assertTrue(page.resident)
        self.assertEqual(manager.zram_used_bytes, 0)
        self.assertEqual(page.compressed_bytes, 0)

    def test_duplicate_page_rejected(self):
        manager = PageManager(4096)
        manager.add_page(Page("x"))
        with self.assertRaises(ValueError):
            manager.add_page(Page("x"))

if __name__ == "__main__":
    unittest.main()
