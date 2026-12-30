# PDF to Markdown Converter

A lightweight Python command-line tool that converts one or more PDF
files into Markdown (`.md`) files.

It uses **PyMuPDF** to extract text from regular PDFs and can use
**Tesseract OCR** to read scanned pages or pages that contain very
little extractable text. The converter also adds page headings and
performs basic text cleanup to make the output easier to read.

## Features

-   Convert a single PDF or multiple PDFs in one command.
-   Extract selectable text directly from PDFs using PyMuPDF.
-   Automatically use OCR on pages with little or no extractable text.
-   Choose whether OCR is automatic, always enabled, or disabled.
-   Configure OCR resolution (DPI) and language.
-   Add a heading for each page in the generated Markdown file.
-   Create the output directory when it does not already exist.
-   Includes unit tests for text formatting and PDF conversion.

## Requirements

-   Python 3.10 or later (the code uses modern type annotations).
-   Python packages listed in
    [`requirements-pdf.txt`](requirements-pdf.txt).
-   Tesseract OCR installed separately if you want to process scanned
    PDFs or use OCR.

### Python dependencies

``` text
PyMuPDF
pytesseract
Pillow
```

## Installation

Clone the repository and move into the project directory:

``` bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

Create and activate a virtual environment (recommended):

**Windows PowerShell**

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the Python dependencies:

``` bash
python -m pip install -r requirements-pdf.txt
```

### Install Tesseract OCR

Tesseract is an external application; installing the Python packages
alone does not install it.

**Windows (using winget):**

``` powershell
winget install --id UB-Mannheim.TesseractOCR --exact
```

After installation, make sure Tesseract is available. On Windows, the
script checks common installation locations automatically. If Tesseract
is installed elsewhere, configure
`pytesseract.pytesseract.tesseract_cmd` in `pdf_to_markdown.py` with the
path to your `tesseract.exe`.

For Linux or macOS, install Tesseract using the package manager for your
operating system and ensure the `tesseract` executable is on your system
`PATH`.

## Usage

### Convert one PDF

``` bash
python pdf_to_markdown.py input.pdf
```

This creates `input.md` in the same directory as the PDF.

### Choose an output file

``` bash
python pdf_to_markdown.py input.pdf -o output.md
```

### Convert multiple PDFs

``` bash
python pdf_to_markdown.py first.pdf second.pdf third.pdf -o converted
```

Each PDF is converted into a separate Markdown file inside the
`converted` directory. If no output directory is supplied for multiple
PDFs, the files are written to the current working directory.

## Command-line options

  -----------------------------------------------------------------------
  Argument                Description             Default
  ----------------------- ----------------------- -----------------------
  `pdf`                   One or more input PDF   Required
                          files                   

  `-o`, `--output`        Output Markdown file    Same location as input
                          for one PDF, or output  (single PDF); current
                          directory for multiple  directory (multiple
                          PDFs                    PDFs)

  `--ocr`                 OCR mode: `auto`,       `auto`
                          `always`, or `never`    

  `--dpi`                 Resolution used when    `300`
                          rendering pages for OCR 

  `--lang`                Tesseract language      `eng`
                          code, such as `eng`     
  -----------------------------------------------------------------------

### OCR modes

-   **`auto`** --- The default. First attempts normal text extraction.
    If a page contains fewer than 40 extracted characters, it uses OCR
    for that page.
-   **`always`** --- Renders every page and uses OCR, even if selectable
    text is available.
-   **`never`** --- Uses PDF text extraction only. Tesseract is not
    configured or called.

Examples:

``` bash
# Automatically OCR pages with little extractable text
python pdf_to_markdown.py document.pdf --ocr auto

# OCR every page at 300 DPI
python pdf_to_markdown.py scanned_document.pdf --ocr always

# Extract selectable text only; do not use OCR
python pdf_to_markdown.py document.pdf --ocr never

# Use a different OCR resolution and language
python pdf_to_markdown.py document.pdf --ocr always --dpi 400 --lang eng
```

## Output format

The generated Markdown file starts with a heading based on the PDF
filename. Each non-empty page is represented by a second-level heading.

For example:

``` markdown
# sample

## Page 1

Text extracted from the first page.

## Page 2

Text extracted from the second page.
```

The converter performs basic cleanup, including normalizing line
endings, removing excess whitespace, and grouping extracted lines into
paragraphs. It does not attempt to reproduce the original PDF layout,
tables, fonts, or images exactly.

## Running tests

The project includes unit tests in `test_pdf_to_markdown.py`.

Run the tests from the project directory:

``` bash
python -m unittest -v
```

The tests check paragraph formatting and verify that a sample PDF can be
converted into a Markdown file.

## Project files

``` text
.
├── pdf_to_markdown.py       # Main PDF-to-Markdown conversion script
├── requirements-pdf.txt     # Python dependencies
├── test_pdf_to_markdown.py  # Unit tests
└── README.md                # Project documentation
```

## Limitations

-   OCR quality depends on scan clarity, page resolution, and the
    selected Tesseract language.
-   Tesseract must be installed separately for OCR-based conversion.
-   The output is text-focused Markdown; complex PDF layouts, tables,
    images, and formatting are not preserved exactly.
-   The default OCR language is English (`eng`). Other languages require
    the corresponding Tesseract language data to be installed.

## License

No license is currently specified. Add a license file if you intend to
distribute or reuse this project publicly.
