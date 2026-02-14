import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from smart_organizer.move import (
    compute_destination,
    organize_files,
    safe_move_file,
)
from smart_organizer.scan import FileInfo


class TestMove(unittest.TestCase):
    def test_compute_destination(self) -> None:
        root = Path("root")
        src = Path("a") / "file.pdf"
        dst = compute_destination(root, src, "Documents")
        self.assertEqual(dst, root / "Documents" / "file.pdf")

    def test_safe_move_file_collision_renames(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            dst_dir = root / "Documents"
            dst_dir.mkdir(parents=True, exist_ok=True)

            # Existing destination file
            (dst_dir / "file.txt").write_text("existing", encoding="utf-8")

            # Source file to move (same name)
            src = root / "file.txt"
            src.write_text("new", encoding="utf-8")

            moved_to = safe_move_file(src, dst_dir)

            self.assertFalse(src.exists())
            self.assertTrue(moved_to.exists())
            self.assertEqual(moved_to.name, "file (1).txt")
            self.assertEqual(
                moved_to.read_text(encoding="utf-8"),
                "new",
            )

    def test_organize_files_dry_run_does_not_move(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)

            src = root / "a.pdf"
            src.write_text("x", encoding="utf-8")

            info = FileInfo(
                path=src,
                category="Documents",
                size_bytes=src.stat().st_size,
            )

            results = organize_files([info], root, dry_run=True)

            self.assertTrue(src.exists())
            self.assertEqual(len(results), 1)

            old_path, new_path, category, size_bytes = results[0]
            self.assertEqual(old_path, src)
            self.assertEqual(category, "Documents")
            self.assertEqual(size_bytes, info.size_bytes)
            self.assertEqual(new_path, root / "Documents" / "a.pdf")

    def test_organize_files_real_run_moves(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)

            src = root / "a.pdf"
            src.write_text("x", encoding="utf-8")

            info = FileInfo(
                path=src,
                category="Documents",
                size_bytes=src.stat().st_size,
            )

            results = organize_files([info], root, dry_run=False)

            self.assertFalse(src.exists())
            self.assertEqual(len(results), 1)

            old_path, new_path, category, _ = results[0]
            self.assertEqual(old_path, src)
            self.assertEqual(category, "Documents")
            self.assertTrue(new_path.exists())
            self.assertEqual(new_path, root / "Documents" / "a.pdf")


if __name__ == "__main__":
    unittest.main()
