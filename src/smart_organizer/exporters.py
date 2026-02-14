"""
Export reports to CSV and PDF formats.

This module provides dataclasses for report data and
exporter implementations using Protocol for interface
abstraction.
"""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar, List, Protocol

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


@dataclass
class ReportItem:
    """A single file entry in an organization report."""

    filename: str
    original_path: Path
    new_path: Path
    category: str
    size_bytes: int


@dataclass
class Report:
    """Complete organization report."""

    folder: Path
    created_at_iso: str
    items: List[ReportItem]


class Exporter(Protocol):
    """Protocol for report exporters."""

    def export(
        self,
        report: Report,
        out_path: Path,
    ) -> None:
        """
        Export a report to a file.

        Args:
            report: The report to export.
            out_path: Output file path.
        """
        ...


class RegisteredExporter:
    """
    Base class that auto-registers exporter subclasses.

    This uses __init_subclass__ for class-level metaprogramming.
    """

    registry: ClassVar[dict[str, type["RegisteredExporter"]]] = {}
    name: ClassVar[str]

    def __init_subclass__(cls) -> None:
        """Register subclasses that define a non-empty 'name'."""
        super().__init_subclass__()
        name = getattr(cls, "name", "")
        if isinstance(name, str) and name:
            RegisteredExporter.registry[name] = cls



class CSVExporter(RegisteredExporter):
    """Export reports to CSV format."""

    name: ClassVar[str] = "csv"

    def export(
        self,
        report: Report,
        out_path: Path,
    ) -> None:
        """
        Export report to CSV file.

        Args:
            report: The report to export.
            out_path: Output CSV file path.
        """
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "Filename",
                    "Original Path",
                    "New Path",
                    "Category",
                    "Size (bytes)",
                ]
            )

            for item in report.items:
                writer.writerow(
                    [
                        item.filename,
                        str(item.original_path),
                        str(item.new_path),
                        item.category,
                        item.size_bytes,
                    ]
                )


class PDFExporter(RegisteredExporter):
    """Export reports to PDF format using reportlab."""

    name: ClassVar[str] = "pdf"

    def export(
        self,
        report: Report,
        out_path: Path,
    ) -> None:
        """
        Export report to PDF file.

        Args:
            report: The report to export.
            out_path: Output PDF file path.
        """
        doc = SimpleDocTemplate(
            str(out_path),
            pagesize=letter,
        )
        story: list[object] = []

        styles = getSampleStyleSheet()
        title_style = styles["Heading1"]
        normal_style = styles["Normal"]

        story.append(
            Paragraph(
                f"File Organization Report - {report.folder}",
                title_style,
            )
        )
        story.append(Spacer(1, 0.3 * inch))

        story.append(
            Paragraph(
                f"Created: {report.created_at_iso}",
                normal_style,
            )
        )
        story.append(Spacer(1, 0.2 * inch))

        category_counts: dict[str, int] = {}
        total_size: int = 0

        for item in report.items:
            category_counts[item.category] = (
                category_counts.get(item.category, 0) + 1
            )
            total_size += item.size_bytes

        story.append(
            Paragraph(
                f"Total Files: {len(report.items)}, "
                f"Total Size: {total_size} bytes",
                normal_style,
            )
        )
        story.append(Spacer(1, 0.2 * inch))

        if report.items:
            story.append(
                Paragraph(
                    "Summary by Category:",
                    title_style,
                )
            )
            story.append(Spacer(1, 0.1 * inch))

            for category, count in sorted(category_counts.items()):
                story.append(
                    Paragraph(
                        f"{category}: {count} file(s)",
                        normal_style,
                    )
                )

            story.append(Spacer(1, 0.3 * inch))
            story.append(Paragraph("Files:", title_style))
            story.append(Spacer(1, 0.1 * inch))

            table_data: list[list[str]] = [
                ["Filename", "Category", "Size (bytes)"],
            ]
            for item in report.items:
                table_data.append(
                    [
                        item.filename,
                        item.category,
                        str(item.size_bytes),
                    ]
                )

            table = Table(table_data)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, 0), 10),
                        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                        ("GRID", (0, 0), (-1, -1), 1, colors.black),
                    ]
                )
            )
            story.append(table)
        else:
            story.append(
                Paragraph(
                    "No files to report.",
                    normal_style,
                )
            )

        doc.build(story)
