"""
Background worker for file organization.

This module provides a worker class that performs
file scanning and organization asynchronously using
ThreadPoolExecutor.
"""

from concurrent.futures import Future, ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from smart_organizer.exporters import Report, ReportItem
from smart_organizer.move import organize_files
from smart_organizer.scan import FileInfo, scan_folder
from smart_organizer.strategy import ExtensionStrategy


class OrganizerWorker:
    """Worker for file organization tasks."""

    def __init__(self, max_workers: int = 4) -> None:
        """
        Initialize the organizer worker.

        Args:
            max_workers: Maximum number of worker threads.
        """
        self._executor: ThreadPoolExecutor = ThreadPoolExecutor(
            max_workers=max_workers
        )

    def submit(
        self,
        folder: Path,
        dry_run: bool,
    ) -> Future[Report]:
        """
        Submit an organization task.

        Args:
            folder: The folder to organize.
            dry_run: If True, compute only without moving.

        Returns:
            A Future that resolves to the Report.
        """
        return self._executor.submit(
            self._organize_task,
            folder,
            dry_run,
        )

    def _organize_task(
        self,
        folder: Path,
        dry_run: bool,
    ) -> Report:
        """
        Background task for file organization.

        Args:
            folder: The folder to organize.
            dry_run: If True, compute only without moving.

        Returns:
            A Report with organized files information.
        """
        strategy = ExtensionStrategy()

        file_infos: list[FileInfo] = scan_folder(
            folder,
            strategy,
        )

        move_results = organize_files(
            file_infos,
            folder,
            dry_run,
        )

        items: list[ReportItem] = []
        for src_path, dst_path, category, size_bytes in move_results:
            items.append(
                ReportItem(
                    filename=src_path.name,
                    original_path=src_path,
                    new_path=dst_path,
                    category=category,
                    size_bytes=size_bytes,
                )
            )

        created_at_iso: str = datetime.now().isoformat()
        return Report(
            folder=folder,
            created_at_iso=created_at_iso,
            items=items,
        )

    def shutdown(self, wait: bool = True) -> None:
        """
        Shutdown the worker executor.

        Args:
            wait: If True, wait for all tasks to complete.
        """
        self._executor.shutdown(wait=wait)
