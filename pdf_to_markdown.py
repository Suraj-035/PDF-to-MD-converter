from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image
from io import BytesIO


MIN_TEXT_CHARACTERS = 40


def pixmap_to_image(pixmap: pymupdf.Pixmap) -> Image.Image:
    return Image.open(BytesIO(pixmap.tobytes("png")))


def configure_tesseract() -> None:
    if sys.platform == "win32":
        candidates = (
            Path(os.environ.get("ProgramFiles", "")) / "Tesseract-OCR" / "tesseract.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Tesseract-OCR" / "tesseract.exe",
        )
        for candidate in candidates:
            if candidate.is_file():
                pytesseract.pytesseract.tesseract_cmd = str(candidate)
                return


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[\t ]{2,}", " ", text)
    return text.strip()


def text_to_markdown(text: str) -> str:
    lines = [line.strip() for line in clean_text(text).splitlines()]
    paragraphs: list[str] = []
    buffer: list[str] = []

    for line in lines:
        if not line:
            if buffer:
                paragraphs.append(" ".join(buffer))
                buffer = []
            continue

        if buffer and len(buffer[-1]) >= 100:
            paragraphs.append(" ".join(buffer))
            buffer = []
        buffer.append(line)

    if buffer:
        paragraphs.append(" ".join(buffer))

    return "\n\n".join(paragraphs)


def extract_page_text(page: pymupdf.Page, dpi: int, lang: str) -> str:
    text = clean_text(page.get_text("text"))
    if len(text) >= MIN_TEXT_CHARACTERS:
        return text_to_markdown(text)

    scale = dpi / 72
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
    return clean_text(
        pytesseract.image_to_string(pixmap_to_image(pixmap), lang=lang)
    )


def convert_pdf(
    input_pdf: Path,
    output_md: Path,
    *,
    ocr: str = "auto",
    dpi: int = 300,
    lang: str = "eng",
) -> None:
    if ocr != "never":
        configure_tesseract()

    if not input_pdf.is_file():
        raise FileNotFoundError(f"PDF not found: {input_pdf}")
    if input_pdf.suffix.lower() != ".pdf":
        raise ValueError(f"Input must be a PDF: {input_pdf}")

    output_md.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open(input_pdf)
    sections: list[str] = []

    try:
        for page_number, page in enumerate(document, start=1):
            if ocr == "always":
                scale = dpi / 72
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
                text = clean_text(
                    pytesseract.image_to_string(
                        pixmap_to_image(pixmap), lang=lang
                    )
                )
                text = text_to_markdown(text)
            elif ocr == "never":
                text = text_to_markdown(clean_text(page.get_text("text")))
            else:
                text = extract_page_text(page, dpi, lang)

            if text:
                sections.append(f"## Page {page_number}\n\n{text}")
    finally:
        document.close()

    markdown = f"# {input_pdf.stem}\n\n" + "\n\n".join(sections)
    output_md.write_text(markdown.rstrip() + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert PDF text, or OCR its pages, into Markdown."
    )
    parser.add_argument("pdf", type=Path, nargs="+", help="PDF file(s) to convert")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output .md file (single input) or output directory (multiple inputs)",
    )
    parser.add_argument(
        "--ocr",
        choices=("auto", "always", "never"),
        default="auto",
        help="OCR scanned/low-text pages automatically, always, or never",
    )
    parser.add_argument("--dpi", type=int, default=300, help="OCR render resolution")
    parser.add_argument("--lang", default="eng", help="Tesseract language, for example eng")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if len(args.pdf) == 1:
        output = args.output
        if output is None:
            output = args.pdf[0].with_suffix(".md")
        elif output.is_dir() or not output.suffix:
            output.mkdir(parents=True, exist_ok=True)
            output = output / args.pdf[0].with_suffix(".md").name
        elif output.suffix.lower() != ".md":
            output = output.with_suffix(".md")

        convert_pdf(args.pdf[0], output, ocr=args.ocr, dpi=args.dpi, lang=args.lang)
        print(f"Wrote {output}")
        return 0

    if args.output is None:
        output_dir = Path.cwd()
    else:
        output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)

    for pdf in args.pdf:
        output = output_dir / pdf.with_suffix(".md").name
        convert_pdf(pdf, output, ocr=args.ocr, dpi=args.dpi, lang=args.lang)
        print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, ValueError, pymupdf.FileDataError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
