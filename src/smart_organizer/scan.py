"""
File scanning and categorization.

This module provides utilities to scan directories and
collect file information along with categorization.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from smart_organizer.strategy import CATEGORY_FOLDERS, CategoryStrategy


@dataclass
class FileInfo:
    """Information about a file for organization."""

    path: Path
    category: str
    size_bytes: int


def scan_folder(
    folder: Path,
    strategy: CategoryStrategy,
    file_filter: Callable[[Path], bool] | None = None,
) -> list[FileInfo]:
    """
    Scan a folder and categorize files.

    Args:
        folder: The folder to scan.
        strategy: Categorization strategy to use.
        file_filter: Optional filter function for files.

    Returns:
        List of categorized file information.
    """
    results: list[FileInfo] = []

    for item in folder.rglob("*"):
        if not item.is_file():
            continue

        if any(p.name in CATEGORY_FOLDERS for p in item.parents):
            continue

        if file_filter is not None and not file_filter(item):
            continue

        category: str = strategy.categorize(item)
        size_bytes: int = item.stat().st_size
        results.append(
            FileInfo(
                path=item,
                category=category,
                size_bytes=size_bytes,
            )
        )

    return results
