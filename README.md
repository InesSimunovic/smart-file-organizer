# Smart File Organizer

Smart File Organizer is a Python GUI application for
automated file organization inside a selected folder.

The application classifies files by extension
(Documents, Images, Audio, Video, Code, Archives, Other)
and moves them into appropriate subfolders.

In addition to organizing files, the application provides:
- preview mode (dry run)
- actual file moving
- CSV and PDF report export
- exception logging


------------------------------------------------------------
PROJECT STRUCTURE
------------------------------------------------------------
```bash
src/
    smart_organizer/
        app.py
        worker.py
        strategy.py
        filters.py
        scan.py
        move.py
        exporters.py
        logging_utils.py

tests/
    test_strategy.py
    test_filters.py
    test_scan.py
    test_move.py
    test_logging_utils.py
    test_exporters.py
    test_worker.py
    test_app_concurrency.py
requirements.txt
```

------------------------------------------------------------
INSTALLATION
------------------------------------------------------------
Requirements:
- Python 3.10 or newer (developed and tested with Python 3.13.5)


1. Create a virtual environment
```
    python -m venv venv
    venv\Scripts\activate
```
2. Install dependencies
```
    pip install -r requirements.txt
```

------------------------------------------------------------
RUNNING THE APPLICATION
------------------------------------------------------------

Because the project uses a src layout, PYTHONPATH must
be set before running.


    set PYTHONPATH=src
    python -m smart_organizer.app



------------------------------------------------------------
RUNNING TESTS
------------------------------------------------------------

Unittests:

    set PYTHONPATH=src
    python -m unittest -v

Doctests:

    python -m doctest -v src/smart_organizer/strategy.py
    python -m doctest -v src/smart_organizer/filters.py


------------------------------------------------------------
CONCURRENCY MODEL
------------------------------------------------------------

The application uses ThreadPoolExecutor through the
OrganizerWorker class.

The GUI:
- calls worker.submit(...)
- receives a Future object
- polls the result using root.after(100, ...)

This prevents blocking the main GUI thread and keeps
the application responsive while processing a large
number of files.

The concurrency model is tested in:

tests/test_worker.py
tests/test_app_concurrency.py


------------------------------------------------------------
DESIGN PATTERN
------------------------------------------------------------



The application uses the Strategy pattern for file
categorization.

CategoryStrategy (ABC) defines the interface.

ExtensionStrategy provides a concrete implementation.

This allows replacing the categorization logic
without modifying the rest of the system.

------------------------------------------------------------
INTERFACES, PROTOCOLS and ABC
------------------------------------------------------------

The project demonstrates  abstraction
mechanisms:

- Abstract Base Classes (ABC) used for CategoryStrategy.

- Protocol (structural typing) used for the Exporter interface.




------------------------------------------------------------
DECORATOR
------------------------------------------------------------

The log_exceptions decorator factory:

- catches exceptions
- writes them to log.txt with a timestamp
- re-raises the exception

It is applied to:
- safe_move_file
- organize_files


------------------------------------------------------------
CLOSURES
------------------------------------------------------------

In filters.py, closure-based filter factories are
implemented:

- make_extension_filter
- make_category_filter




------------------------------------------------------------
EXPORT SYSTEM
------------------------------------------------------------

The project uses a Protocol to define the exporter
interface:

class Exporter(Protocol):
    def export(self, report: Report, out_path: Path) -> None

Implementations:
- CSVExporter
- PDFExporter (using ReportLab)


------------------------------------------------------------
METAPROGRAMMING
------------------------------------------------------------

The project uses __init_subclass__ to automatically
register exporter classes.

Each class inheriting from RegisteredExporter is
automatically added to a registry dictionary at
class definition time.

This is an example of class-level metaprogramming.





------------------------------------------------------------
NOTES
------------------------------------------------------------

The application does not import tkinter at module
import time, allowing headless test execution
without requiring a Tcl/Tk environment.
