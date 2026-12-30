# PDF to Markdown CLI

Convert one or more PDFs to Markdown using text extraction, with optional OCR for scanned pages.

## Setup

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-pdf.txt
```

Install Tesseract OCR for scanned PDFs:

```powershell
winget install --id UB-Mannheim.TesseractOCR --exact
```

## Usage

Convert one PDF:

```powershell
.\.venv\Scripts\python.exe pdf_to_markdown.py keyboard_layout.pdf
```

Specify an output file:

```powershell
.\.venv\Scripts\python.exe pdf_to_markdown.py keyboard_layout.pdf -o keyboard.md
```

Convert multiple PDFs into a directory:

```powershell
.\.venv\Scripts\python.exe pdf_to_markdown.py page1.pdf page2.pdf -o converted
```

OCR options:

```powershell
--ocr auto    # OCR only pages with little extracted text (default)
--ocr always  # OCR every page
--ocr never   # Text extraction only
--dpi 300     # OCR render resolution
--lang eng    # Tesseract language
```
