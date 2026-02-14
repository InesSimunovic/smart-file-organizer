import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from smart_organizer.worker import OrganizerWorker


class TestOrganizerWorker(unittest.TestCase):
    def test_submit_dry_run_returns_report(self) -> None:
        worker = OrganizerWorker(max_workers=2)
        try:
            with TemporaryDirectory() as tmp:
                root = Path(tmp)

                (root / "a.pdf").write_text("x", encoding="utf-8")
                (root / "b.jpg").write_text("x", encoding="utf-8")
                (root / "c.mp3").write_text("x", encoding="utf-8")

                future = worker.submit(root, dry_run=True)
                report = future.result(timeout=5)

                self.assertEqual(report.folder, root)
                self.assertEqual(len(report.items), 3)

                names = {item.filename for item in report.items}
                self.assertIn("a.pdf", names)
                self.assertIn("b.jpg", names)
                self.assertIn("c.mp3", names)

                # Dry run must not move files
                self.assertTrue((root / "a.pdf").exists())
                self.assertTrue((root / "b.jpg").exists())
                self.assertTrue((root / "c.mp3").exists())
        finally:
            worker.shutdown(wait=True)

    def test_submit_real_run_moves_files(self) -> None:
        worker = OrganizerWorker(max_workers=2)
        try:
            with TemporaryDirectory() as tmp:
                root = Path(tmp)

                (root / "a.pdf").write_text("x", encoding="utf-8")
                (root / "b.jpg").write_text("x", encoding="utf-8")

                future = worker.submit(root, dry_run=False)
                report = future.result(timeout=5)

                self.assertEqual(len(report.items), 2)

                # Files must be moved into category folders
                self.assertFalse((root / "a.pdf").exists())
                self.assertFalse((root / "b.jpg").exists())
                self.assertTrue((root / "Documents" / "a.pdf").exists())
                self.assertTrue((root / "Images" / "b.jpg").exists())
        finally:
            worker.shutdown(wait=True)


if __name__ == "__main__":
    unittest.main()
