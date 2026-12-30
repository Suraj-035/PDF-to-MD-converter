import tempfile
import unittest
from pathlib import Path

import pymupdf

from pdf_to_markdown import convert_pdf, text_to_markdown


class PdfToMarkdownTests(unittest.TestCase):
    def test_text_to_markdown_preserves_paragraphs(self) -> None:
        markdown = text_to_markdown("Hello world\n\nSecond paragraph")
        self.assertEqual(markdown, "Hello world\n\nSecond paragraph")

    def test_convert_pdf_creates_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            pdf_path = directory / "sample.pdf"
            markdown_path = directory / "sample.md"

            document = pymupdf.open()
            page = document.new_page()
            page.insert_text((72, 72), "Hello from the PDF")
            document.save(pdf_path)
            document.close()

            convert_pdf(pdf_path, markdown_path, ocr="never")

            markdown = markdown_path.read_text(encoding="utf-8")
            self.assertIn("# sample", markdown)
            self.assertIn("## Page 1", markdown)
            self.assertIn("Hello from the PDF", markdown)


if __name__ == "__main__":
    unittest.main()
