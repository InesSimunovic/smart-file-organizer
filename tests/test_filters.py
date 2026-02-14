import unittest
from pathlib import Path

from smart_organizer.filters import make_extension_filter, make_category_filter
from smart_organizer.strategy import ExtensionStrategy


class TestFilters(unittest.TestCase):
    def test_make_extension_filter_normalizes(self) -> None:
        filt = make_extension_filter({"pdf", " TXT ", ".JPG"})
        self.assertTrue(filt(Path("a.pdf")))
        self.assertTrue(filt(Path("b.txt")))
        self.assertTrue(filt(Path("c.jpg")))
        self.assertFalse(filt(Path("d.png")))

    def test_make_category_filter(self) -> None:
        strategy = ExtensionStrategy()
        filt = make_category_filter(strategy, "Images")
        self.assertTrue(filt(Path("photo.png")))
        self.assertFalse(filt(Path("song.mp3")))
