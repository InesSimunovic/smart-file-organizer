import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from smart_organizer.exporters import (
    CSVExporter,
    PDFExporter,
    Report,
    ReportItem,
)


class TestExporters(unittest.TestCase):
    def _sample_report(
        self,
        root: Path,
        empty: bool,
    ) -> Report:
        created = "2026-01-01T12:00:00"
        items: list[ReportItem] = []

        if not empty:
            items.append(
                ReportItem(
                    filename="a.pdf",
                    original_path=root / "a.pdf",
                    new_path=root / "Documents" / "a.pdf",
                    category="Documents",
                    size_bytes=10,
                )
            )
            items.append(
                ReportItem(
                    filename="b.jpg",
                    original_path=root / "b.jpg",
                    new_path=root / "Images" / "b.jpg",
                    category="Images",
                    size_bytes=20,
                )
            )

        return Report(
            folder=root,
            created_at_iso=created,
            items=items,
        )

    def test_csv_export_writes_header_and_rows(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = self._sample_report(root, empty=False)
            out_path = root / "report.csv"

            exporter = CSVExporter()
            exporter.export(report, out_path)

            self.assertTrue(out_path.exists())

            with open(out_path, newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)

            self.assertGreaterEqual(len(rows), 1)
            self.assertEqual(
                rows[0],
                [
                    "Filename",
                    "Original Path",
                    "New Path",
                    "Category",
                    "Size (bytes)",
                ],
            )
            self.assertEqual(len(rows) - 1, len(report.items))

    def test_csv_export_empty_report_has_only_header(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = self._sample_report(root, empty=True)
            out_path = root / "report.csv"

            exporter = CSVExporter()
            exporter.export(report, out_path)

            with open(out_path, newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)

            self.assertEqual(len(rows), 1)

    def test_pdf_export_creates_non_empty_file(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = self._sample_report(root, empty=False)
            out_path = root / "report.pdf"

            exporter = PDFExporter()
            exporter.export(report, out_path)

            self.assertTrue(out_path.exists())
            self.assertGreater(out_path.stat().st_size, 0)

    def test_pdf_export_empty_report_creates_file(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = self._sample_report(root, empty=True)
            out_path = root / "report.pdf"

            exporter = PDFExporter()
            exporter.export(report, out_path)

            self.assertTrue(out_path.exists())
            self.assertGreater(out_path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
