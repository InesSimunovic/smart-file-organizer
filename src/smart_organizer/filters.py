"""
Dynamic filtering using closures.

This module provides factory functions that create filter
predicates for files based on extension and category.
"""

from pathlib import Path
from typing import Callable, Set

from smart_organizer.strategy import CategoryStrategy


def make_extension_filter(
    extensions: Set[str],
) -> Callable[[Path], bool]:
    """
    Create a filter function for file extensions.

    Args:
        extensions: Set of extensions to match (e.g.,
        {'.pdf', '.txt'}).

    Returns:
        A callable that returns True if a Path has a
        matching extension.

    >>> filter_docs = make_extension_filter({'.pdf', '.txt'})
    >>> filter_docs(Path('file.pdf'))
    True
    >>> filter_docs(Path('image.png'))
    False
    """

    normalized: Set[str] = set()
    for ext in extensions:
        ext = ext.strip().lower()
        if not ext:
            continue
        if not ext.startswith("."):
            ext = "." + ext
        normalized.add(ext)

    def filter_by_extension(path: Path) -> bool:
        """Check if path has extension in the set."""
        return path.suffix.lower() in normalized

    return filter_by_extension


def make_category_filter(
    strategy: CategoryStrategy,
    category: str,
) -> Callable[[Path], bool]:
    """
    Create a filter function for file categories.

    Args:
        strategy: Categorization strategy to use.
        category: Target category name (e.g.,
        'Documents').

    Returns:
        A callable that returns True if a Path belongs
        to the target category.

    >>> from smart_organizer.strategy import ExtensionStrategy
    >>> strategy = ExtensionStrategy()
    >>> filter_images = make_category_filter(strategy, 'Images')
    >>> filter_images(Path('photo.jpg'))
    True
    >>> filter_images(Path('document.pdf'))
    False
    """

    def filter_by_category(path: Path) -> bool:
        """Check if path categorizes to target category."""
        return strategy.categorize(path) == category

    return filter_by_category
