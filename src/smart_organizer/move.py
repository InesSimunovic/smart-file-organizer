"""
File movement and organization.

This module provides utilities to move files, handle
collisions, and organize files into category folders.
"""

import shutil
from pathlib import Path
from typing import List, Tuple

from smart_organizer.logging_utils import log_exceptions
from smart_organizer.scan import FileInfo


def compute_destination(
    root: Path,
    src: Path,
    category: str,
) -> Path:
    """
    Compute the destination path for a file.

    Args:
        root: Root folder for organization.
        src: Source file path.
        category: Target category folder name.

    Returns:
        Destination path (not yet checked for
        collisions).
    """
    return root / category / src.name


@log_exceptions(Path("log.txt"))
def safe_move_file(src: Path, dst_dir: Path) -> Path:
    """
    Move a file, handling collisions by renaming.

    Args:
        src: Source file path.
        dst_dir: Destination directory.

    Returns:
        The final path where the file was moved.
    """
    dst_dir.mkdir(parents=True, exist_ok=True)

    final_path: Path = dst_dir / src.name

    if final_path.exists():
        stem: str = src.stem
        suffix: str = src.suffix
        counter: int = 1

        while True:
            new_name: str = f"{stem} ({counter}){suffix}"
            final_path = dst_dir / new_name
            if not final_path.exists():
                break
            counter += 1

    shutil.move(str(src), str(final_path))
    return final_path


@log_exceptions(Path("log.txt"))
def organize_files(
    file_infos: List[FileInfo],
    root: Path,
    dry_run: bool,
) -> List[Tuple[Path, Path, str, int]]:
    """
    Organize files into category folders.

    Args:
        file_infos: List of FileInfo objects.
        root: Root folder for organization.
        dry_run: If True, compute moves without
            actually moving.

    Returns:
        List of (src_path, dst_path, category,
        size_bytes) tuples.
    """
    results: List[Tuple[Path, Path, str, int]] = []

    for file_info in file_infos:
        dst_dir: Path = root / file_info.category

        if dry_run:
            final_dst: Path = compute_destination(
                root,
                file_info.path,
                file_info.category,
            )
        else:
            final_dst = safe_move_file(
                file_info.path,
                dst_dir,
            )

        results.append(
            (
                file_info.path,
                final_dst,
                file_info.category,
                file_info.size_bytes,
            )
        )

    return results
