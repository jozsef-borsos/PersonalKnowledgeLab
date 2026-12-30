"""Offline acceptance tests. No clipboard access or private catalogue needed."""
import tempfile
import unittest
from pathlib import Path

from src.packtclip import packtclip as app


def page(count=24, *, duplicate=False, extent="123 Pages", offset=0):
    lines = ["Your Owned Content", "Filter owned content", "Free learning", "2165"]
    for i in range(count):
        number = offset + (0 if duplicate and i == 16 else i)
        lines.extend(["", f"Sample {number}", "By Test Author", "Aug 2017",
                      extent if i == 11 else "123 Pages"])
    return "\n".join(lines + ["", "Ebooks & Videos"])


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def collect(self, text):
        n, history = app.scan(self.folder)
        return app.save(self.folder, n, history, text)

    def test_book_page(self):
        self.assertTrue(self.collect(page()))
        self.assertEqual(app.scan(self.folder)[0], 2)

    def test_video(self):
        self.assertEqual(app.entries(page(extent="6 hours 19 minutes"))[11][-1],
                         "6 hours 19 minutes")

    def test_duplicate(self):
        text = page(duplicate=True)
        try:
            self.assertTrue(self.collect(text))
        except ValueError as exc:
            self.fail(str(exc))
        saved = self.folder / "PacktPage001.txt"
        self.assertEqual(saved.read_text(encoding="utf-8"), text)
        self.assertEqual(app.scan(self.folder)[0], 2)

    def test_zero(self):
        records = app.entries(page(extent="0"))
        self.assertEqual(len(records), 24)
        self.assertEqual(records[11][-1], "0")
        self.assertEqual(records[12][0], "Sample 12")

    def test_repeated_page(self):
        self.assertTrue(self.collect(page()))
        with self.assertRaises(ValueError):
            self.collect(page())
        self.assertFalse((self.folder / "PacktPage002.txt").exists())

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            self.collect(page(23))
        self.assertFalse(list(self.folder.iterdir()))

    def test_unrelated_clipboard(self):
        self.assertFalse(self.collect("ordinary text"))
        self.assertFalse(list(self.folder.iterdir()))

    def test_last_page(self):
        for n in range(1, 91):
            path = self.folder / f"PacktPage{n:03}.txt"
            path.write_text(page(offset=24*n), encoding="utf-8")
        self.assertTrue(self.collect(page(9)))
        self.assertEqual(app.scan(self.folder)[0], 92)
