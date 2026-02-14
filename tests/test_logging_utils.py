import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from smart_organizer.logging_utils import log_exceptions


class TestLogExceptions(unittest.TestCase):
    def test_logs_exception_and_reraises(self) -> None:
        with TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "log.txt"

            @log_exceptions(log_file)
            def failing_function() -> None:
                raise ValueError("Test error")

            # Exception must be re-raised
            with self.assertRaises(ValueError):
                failing_function()

            # Log file must exist
            self.assertTrue(log_file.exists())

            content = log_file.read_text(encoding="utf-8")

            # Check that function name and error appear in log
            self.assertIn("failing_function", content)
            self.assertIn("ValueError", content)
            self.assertIn("Test error", content)

    def test_no_log_when_no_exception(self) -> None:
        with TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "log.txt"

            @log_exceptions(log_file)
            def working_function() -> int:
                return 42

            result = working_function()
            self.assertEqual(result, 42)

            # Log file should not be created
            self.assertFalse(log_file.exists())


if __name__ == "__main__":
    unittest.main()
