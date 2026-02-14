"""
Tkinter GUI for Smart File Organizer.

This module provides the main GUI application window
for file organization. Tkinter imports are deferred
to allow headless imports.
"""

from concurrent.futures import Future
from pathlib import Path
from typing import Any, Optional

from smart_organizer.exporters import CSVExporter, PDFExporter, Report
from smart_organizer.worker import OrganizerWorker


class SmartFileOrganizerApp:
    """Main GUI application."""

    def __init__(self, root: Any) -> None:
        """
        Initialize the GUI application.

        Args:
            root: The tkinter root window.
        """
        import tkinter as tk
        from tkinter import ttk

        self.root: Any = root
        self.root.title("Smart File Organizer")
        self.root.geometry("900x600")

        self.selected_folder: Optional[Path] = None
        self._current_report: Optional[Report] = None
        self._current_future: Optional[Future[Report]] = (
            None
        )
        self.worker: OrganizerWorker = OrganizerWorker()

        self.tk = tk
        self.ttk = ttk

        self._build_ui()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self._on_window_close,
        )

    def _build_ui(self) -> None:
        """Build the user interface."""
        # Folder selection frame
        folder_frame = self.ttk.Frame(self.root)
        folder_frame.pack(
            side="top",
            fill="x",
            padx=10,
            pady=10,
        )

        self.folder_label: Any = self.ttk.Label(
            folder_frame,
            text="No folder selected",
        )
        self.folder_label.pack(
            side="left",
            fill="x",
            expand=True,
        )

        self.choose_btn: Any = self.ttk.Button(
            folder_frame,
            text="Choose Folder",
            command=self._on_choose_folder,
        )
        self.choose_btn.pack(side="right")

        # Buttons frame
        btn_frame = self.ttk.Frame(self.root)
        btn_frame.pack(
            side="top",
            fill="x",
            padx=10,
            pady=5,
        )

        self.preview_btn: Any = self.ttk.Button(
            btn_frame,
            text="Preview",
            command=self._on_preview,
            state="disabled",
        )
        self.preview_btn.pack(side="left", padx=5)

        self.organize_btn: Any = self.ttk.Button(
            btn_frame,
            text="Organize",
            command=self._on_organize,
            state="disabled",
        )
        self.organize_btn.pack(side="left", padx=5)

        self.export_csv_btn: Any = self.ttk.Button(
            btn_frame,
            text="Export CSV",
            command=self._on_export_csv,
            state="disabled",
        )
        self.export_csv_btn.pack(side="left", padx=5)

        self.export_pdf_btn: Any = self.ttk.Button(
            btn_frame,
            text="Export PDF",
            command=self._on_export_pdf,
            state="disabled",
        )
        self.export_pdf_btn.pack(side="left", padx=5)

        # Progress bar
        self.progress: Any = self.ttk.Progressbar(
            self.root,
            mode="indeterminate",
        )
        self.progress.pack(
            side="top",
            fill="x",
            padx=10,
            pady=5,
        )

        # Treeview with scrollbar
        tree_frame = self.ttk.Frame(self.root)
        tree_frame.pack(
            side="top",
            fill="both",
            expand=True,
            padx=10,
            pady=10,
        )

        scrollbar = self.ttk.Scrollbar(tree_frame)
        scrollbar.pack(side="right", fill="y")

        self.tree: Any = self.ttk.Treeview(
            tree_frame,
            columns=(
                "Category",
                "Original Path",
                "New Path",
                "Size (bytes)",
            ),
            yscrollcommand=scrollbar.set,
            height=15,
        )
        scrollbar.config(command=self.tree.yview)

        self.tree.column("#0", width=150, anchor="w")
        self.tree.column("Category", width=100, anchor="w")
        self.tree.column(
            "Original Path",
            width=200,
            anchor="w",
        )
        self.tree.column(
            "New Path",
            width=200,
            anchor="w",
        )
        self.tree.column(
            "Size (bytes)",
            width=100,
            anchor="w",
        )

        self.tree.heading("#0", text="Filename", anchor="w")
        self.tree.heading(
            "Category",
            text="Category",
            anchor="w",
        )
        self.tree.heading(
            "Original Path",
            text="Original Path",
            anchor="w",
        )
        self.tree.heading(
            "New Path",
            text="New Path",
            anchor="w",
        )
        self.tree.heading(
            "Size (bytes)",
            text="Size (bytes)",
            anchor="w",
        )

        self.tree.pack(fill="both", expand=True)

    def _on_choose_folder(self) -> None:
        """Handle folder selection."""
        from tkinter import filedialog

        folder = filedialog.askdirectory()
        if folder:
            self.selected_folder = Path(folder)
            self.folder_label.config(
                text=str(self.selected_folder)
            )
            self.preview_btn.config(state="normal")
            self.organize_btn.config(state="normal")

    def _on_preview(self) -> None:
        """Handle preview button."""
        if self.selected_folder is None:
            return

        self._start_task(dry_run=True)

    def _on_organize(self) -> None:
        """Handle organize button."""
        if self.selected_folder is None:
            return

        self._start_task(dry_run=False)

    def _start_task(self, dry_run: bool) -> None:
        """
        Start an organization task.

        Args:
            dry_run: If True, preview only.
        """
        self.progress.start()
        self.choose_btn.config(state="disabled")
        self.preview_btn.config(state="disabled")
        self.organize_btn.config(state="disabled")
        self.export_csv_btn.config(state="disabled")
        self.export_pdf_btn.config(state="disabled")

        self.tree.delete(*self.tree.get_children())

        self._current_future = self.worker.submit(
            self.selected_folder,
            dry_run,
        )

        self._poll_future()

    def _poll_future(self) -> None:
        """Poll the future for task completion."""
        if self._current_future is None:
            return

        if self._current_future.done():
            self.progress.stop()
            self.choose_btn.config(state="normal")
            self.preview_btn.config(state="normal")
            self.organize_btn.config(state="normal")

            try:
                report: Report = self._current_future.result()
                self._current_report = report

                for item in report.items:
                    self.tree.insert(
                        "",
                        "end",
                        text=item.filename,
                        values=(
                            item.category,
                            str(item.original_path),
                            str(item.new_path),
                            item.size_bytes,
                        ),
                    )

                self.export_csv_btn.config(state="normal")
                self.export_pdf_btn.config(state="normal")

            except Exception as exc:
                from tkinter import messagebox

                messagebox.showerror(
                    "Error",
                    f"Task failed: {exc}",
                )

            self._current_future = None

        else:
            self.root.after(100, self._poll_future)

    def _on_export_csv(self) -> None:
        """Export current report to CSV."""
        from tkinter import filedialog
        from tkinter import messagebox

        if self._current_report is None:
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"),
                       ("All files", "*.*")],
        )
        if path:
            try:
                exporter: CSVExporter = CSVExporter()
                exporter.export(
                    self._current_report,
                    Path(path),
                )
                messagebox.showinfo(
                    "Success",
                    f"Report exported to {path}",
                )
            except Exception as exc:
                messagebox.showerror(
                    "Error",
                    f"Export failed: {exc}",
                )

    def _on_export_pdf(self) -> None:
        """Export current report to PDF."""
        from tkinter import filedialog
        from tkinter import messagebox

        if self._current_report is None:
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"),
                       ("All files", "*.*")],
        )
        if path:
            try:
                exporter: PDFExporter = PDFExporter()
                exporter.export(
                    self._current_report,
                    Path(path),
                )
                messagebox.showinfo(
                    "Success",
                    f"Report exported to {path}",
                )
            except Exception as exc:
                messagebox.showerror(
                    "Error",
                    f"Export failed: {exc}",
                )

    def _on_window_close(self) -> None:
        """Handle window close event."""
        self.worker.shutdown(wait=True)
        self.root.destroy()


def main() -> None:
    """Launch the Smart File Organizer GUI."""
    import tkinter as tk

    root: Any = tk.Tk()
    app: SmartFileOrganizerApp = SmartFileOrganizerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
