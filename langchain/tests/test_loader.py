import tempfile
import unittest
from pathlib import Path

from src.context.loader import load_cv
from tests.fixtures import write_docx, write_pdf


class LoadCvTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def test_docx_keeps_order_nested_tables_and_margins(self):
        self.assertEqual(load_cv(str(write_docx(self.dir / "cv.docx"))).text.split("\n"), [
            "HEADER", "Kinh nghiệm", "Công ty X", "2019 - 2023 | Backend | NESTED", "Backend", "Học vấn", "FOOTER",
        ])

    def test_pdf_reports_pages_without_text(self):
        cv = load_cv(str(write_pdf(self.dir / "cv.PDF", ["Python 3 years", None, "", "FastAPI"])))
        self.assertEqual(cv.text, "Python 3 years\nFastAPI")
        self.assertEqual(cv.unreadable_pages, 1)

    def test_txt_ignores_bom(self):
        path = self.dir / "cv.txt"
        path.write_text("Kỹ năng: Python", encoding="utf-8-sig")
        self.assertEqual(load_cv(str(path)).text, "Kỹ năng: Python")

    def test_rejects_unusable_files(self):
        (self.dir / "empty.txt").write_text(" \n")
        (self.dir / "cv.doc").write_text("x")
        write_pdf(self.dir / "scan.pdf", [None])
        for name, error in [
            ("missing.pdf", FileNotFoundError), ("empty.txt", ValueError),
            ("cv.doc", ValueError), ("scan.pdf", ValueError),
        ]:
            with self.subTest(name=name), self.assertRaises(error):
                load_cv(str(self.dir / name))


if __name__ == "__main__":
    unittest.main()
