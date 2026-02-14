import threading
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from smart_organizer.worker import OrganizerWorker


class TestAppConcurrencyModel(unittest.TestCase):
    def test_worker_runs_in_background_thread_and_can_be_polled(self) -> None:
        worker = OrganizerWorker(max_workers=2)
        try:
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "a.pdf").write_text("x", encoding="utf-8")
                (root / "b.jpg").write_text("x", encoding="utf-8")

                main_thread_id = threading.get_ident()
                worker_thread_id: list[int] = []

                original_task = worker._organize_task

                def wrapped_task(folder: Path, dry_run: bool):
                    worker_thread_id.append(threading.get_ident())
                    return original_task(folder, dry_run)

                worker._organize_task = wrapped_task  # type: ignore

                future = worker.submit(root, dry_run=True)

                deadline = time.time() + 5.0
                while not future.done():
                    if time.time() > deadline:
                        self.fail("Future did not complete in time.")
                    time.sleep(0.01)

                report = future.result()

                self.assertTrue(worker_thread_id)
                self.assertNotEqual(worker_thread_id[0], main_thread_id)

                names = {item.filename for item in report.items}
                self.assertIn("a.pdf", names)
                self.assertIn("b.jpg", names)

                self.assertTrue((root / "a.pdf").exists())
                self.assertTrue((root / "b.jpg").exists())
        finally:
            worker.shutdown(wait=True)


if __name__ == "__main__":
    unittest.main()
