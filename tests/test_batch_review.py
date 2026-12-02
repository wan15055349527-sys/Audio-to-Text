import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from threading import Event
from unittest.mock import patch

from library import Library


class BatchReviewTest(unittest.TestCase):
    def test_apply_keeps_prior_and_concurrent_edits(self):
        with tempfile.TemporaryDirectory() as folder, patch("library.Engines") as engines, ExitStack() as cleanup:
            library = Library(folder, folder)
            cleanup.callback(library.shutdown)
            source = Path(folder) / "input.mp3"
            source.touch()
            job = library.add(source)
            ident = job["id"]
            library.patch(ident, status="done", rows=[
                {"start": i, "end": i + 1, "text": str(i)} for i in range(5)
            ])
            library.edit(ident, 0, "手动一")

            def review_segments(preview, rows, stop):
                self.assertEqual([row["start"] for row in rows], [1, 2, 3, 4])
                library.edit(ident, 1, "手动二")
                return iter(["建议一", "建议二", "", "4"])

            engines.return_value.review_segments.side_effect = review_segments
            library.start_batch_review(ident)
            library.workers.submit(lambda: None).result(timeout=8)

            ready = library.get(ident)
            self.assertEqual(ready["batch_review"]["status"], "ready")
            self.assertEqual(ready["rows"][2]["text"], "2")
            result = library.apply_batch_review(ident)
            self.assertEqual([row["text"] for row in result["rows"]],
                             ["手动一", "手动二", "建议二", "3", "4"])
            self.assertEqual(result["rows"][2]["original"], "2")
            self.assertEqual(result["batch_review"]["applied"], 1)

    def test_cancel_discards_unapplied_suggestions(self):
        with tempfile.TemporaryDirectory() as folder, patch("library.Engines") as engines, ExitStack() as cleanup:
            library = Library(folder, folder)
            cleanup.callback(library.shutdown)
            source = Path(folder) / "input.mp3"
            source.touch()
            ident = library.add(source)["id"]
            library.patch(ident, status="done", rows=[{"start": 0, "end": 1, "text": "原稿"}])
            started = Event()

            def review_segments(preview, rows, stop):
                started.set()
                stop.wait(5)
                yield "改稿"

            engines.return_value.review_segments.side_effect = review_segments
            library.start_batch_review(ident)
            self.assertTrue(started.wait(5))
            library.cancel_batch_review(ident)
            library.workers.submit(lambda: None).result(timeout=8)
            result = library.get(ident)
            self.assertEqual(result["batch_review"], {"status": "cancelled"})
            self.assertEqual(result["rows"][0]["text"], "原稿")


if __name__ == "__main__":
    unittest.main()
