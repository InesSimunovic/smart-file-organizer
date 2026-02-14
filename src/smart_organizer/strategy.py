"""
Strategy pattern for file categorization.

This module defines an abstract base class for file categorization
strategies and a concrete strategy that categorizes files by their
extension.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict

CATEGORY_FOLDERS: tuple[str, ...] = (
    "Documents",
    "Images",
    "Audio",
    "Video",
    "Code",
    "Archives",
    "Other",
)


class CategoryStrategy(ABC):
    """
    Abstract base class for file categorization strategies.
    """

    @abstractmethod
    def categorize(self, path: Path) -> str:
        """
        Categorize a file based on its path.

        Args:
            path: The file path to categorize.

        Returns:
            The category name for the file.
        """


class ExtensionStrategy(CategoryStrategy):
    """
    Categorize files using extension matching.
    """

    def __init__(self) -> None:
        """
        Initialize the extension-based categorization strategy.
        """
        self._extension_map: Dict[str, str] = _default_extension_map()

    def categorize(self, path: Path) -> str:
        """
        Categorize a file based on its extension.

        Args:
            path: The file path to categorize.

        Returns:
            The category name for the file.
        """
        ext: str = path.suffix
        return get_category_for_extension(ext, self._extension_map)


def get_category_for_extension(
    ext: str,
    extension_map: Dict[str, str] | None = None,
) -> str:
    """
    Get the category for a given file extension.

    Args:
        ext: File extension (e.g., ".pdf", "jpg").
        extension_map: Optional mapping to use. If not provided, the
            default extension map is used.

    Returns:
        Category name (Documents, Images, Audio, Video, Code, Archives,
        or Other).

    >>> get_category_for_extension(".pdf")
    'Documents'
    >>> get_category_for_extension("jpg")
    'Images'
    >>> get_category_for_extension(".unknown")
    'Other'
    """
    if not ext:
        return "Other"

    if not ext.startswith("."):
        ext = "." + ext

    ext = ext.lower()

    mapping: Dict[str, str]
    if extension_map is None:
        mapping = _default_extension_map()
    else:
        mapping = extension_map

    return mapping.get(ext, "Other")


def _default_extension_map() -> dict[str, str]:
    """
    Return the default extension to category mapping.
    """

    return {
        ".pdf": "Documents",
        ".doc": "Documents",
        ".docx": "Documents",
        ".txt": "Documents",
        ".rtf": "Documents",
        ".xls": "Documents",
        ".xlsx": "Documents",
        ".ppt": "Documents",
        ".pptx": "Documents",
        ".csv": "Documents",
        ".md": "Documents",
        ".odt": "Documents",
        ".ods": "Documents",
        ".odp": "Documents",
        ".epub": "Documents",
        ".tex": "Documents",
        ".log": "Documents",
        ".ini": "Documents",
        ".cfg": "Documents",
        ".conf": "Documents",
        ".jpg": "Images",
        ".jpeg": "Images",
        ".png": "Images",
        ".gif": "Images",
        ".bmp": "Images",
        ".webp": "Images",
        ".svg": "Images",
        ".tiff": "Images",
        ".tif": "Images",
        ".ico": "Images",
        ".heic": "Images",
        ".mp3": "Audio",
        ".wav": "Audio",
        ".flac": "Audio",
        ".aac": "Audio",
        ".ogg": "Audio",
        ".m4a": "Audio",
        ".wma": "Audio",
        ".aiff": "Audio",
        ".mp4": "Video",
        ".avi": "Video",
        ".mkv": "Video",
        ".mov": "Video",
        ".wmv": "Video",
        ".webm": "Video",
        ".m4v": "Video",
        ".flv": "Video",
        ".py": "Code",
        ".pyw": "Code",
        ".js": "Code",
        ".ts": "Code",
        ".java": "Code",
        ".c": "Code",
        ".cpp": "Code",
        ".h": "Code",
        ".hpp": "Code",
        ".html": "Code",
        ".css": "Code",
        ".json": "Code",
        ".xml": "Code",
        ".yml": "Code",
        ".yaml": "Code",
        ".sh": "Code",
        ".bat": "Code",
        ".ps1": "Code",
        ".go": "Code",
        ".rs": "Code",
        ".php": "Code",
        ".rb": "Code",
        ".swift": "Code",
        ".kt": "Code",
        ".sql": "Code",
        ".ipynb": "Code",
        ".env": "Code",
        ".zip": "Archives",
        ".rar": "Archives",
        ".7z": "Archives",
        ".tar": "Archives",
        ".gz": "Archives",
        ".bz2": "Archives",
        ".xz": "Archives",
        ".iso": "Archives",
        ".tgz": "Archives",
        ".exe": "Executables",
        ".msi": "Executables",
        ".dmg": "Executables",
        ".pkg": "Executables",
        ".deb": "Executables",
        ".rpm": "Executables",
        ".apk": "Executables",
    }
