import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from smart_organizer.filters import make_extension_filter
from smart_organizer.scan import scan_folder
from smart_organizer.strategy import ExtensionStrategy


class TestScanFolder(unittest.TestCase):
    def test_scan_folder_categorizes_files(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)

            (root / "a.pdf").write_text("x", encoding="utf-8")
            (root / "b.jpg").write_text("x", encoding="utf-8")
            (root / "c.mp3").write_text("x", encoding="utf-8")
            (root / "noext").write_text("x", encoding="utf-8")

            strategy = ExtensionStrategy()
            results = scan_folder(root, strategy)

            names = {fi.path.name for fi in results}
            self.assertIn("a.pdf", names)
            self.assertIn("b.jpg", names)
            self.assertIn("c.mp3", names)
            self.assertIn("noext", names)

            by_name = {fi.path.name: fi for fi in results}
            self.assertEqual(by_name["a.pdf"].category, "Documents")
            self.assertEqual(by_name["b.jpg"].category, "Images")
            self.assertEqual(by_name["c.mp3"].category, "Audio")
            self.assertEqual(by_name["noext"].category, "Other")

    def test_scan_folder_skips_category_folders_recursively(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)

            docs = root / "Documents"
            imgs = root / "Images"
            docs.mkdir()
            imgs.mkdir()

            (docs / "skip.pdf").write_text("x", encoding="utf-8")
            (imgs / "skip.jpg").write_text("x", encoding="utf-8")

            nested = docs / "nested"
            nested.mkdir()
            (nested / "skip2.txt").write_text("x", encoding="utf-8")

            (root / "keep.pdf").write_text("x", encoding="utf-8")

            strategy = ExtensionStrategy()
            results = scan_folder(root, strategy)

            names = {fi.path.name for fi in results}
            self.assertIn("keep.pdf", names)
            self.assertNotIn("skip.pdf", names)
            self.assertNotIn("skip.jpg", names)
            self.assertNotIn("skip2.txt", names)

    def test_scan_folder_applies_file_filter(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)

            (root / "a.pdf").write_text("x", encoding="utf-8")
            (root / "b.jpg").write_text("x", encoding="utf-8")

            strategy = ExtensionStrategy()
            only_docs = make_extension_filter({"pdf"})
            results = scan_folder(root, strategy, file_filter=only_docs)

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].path.name, "a.pdf")
            self.assertEqual(results[0].category, "Documents")


if __name__ == "__main__":
    unittest.main()
