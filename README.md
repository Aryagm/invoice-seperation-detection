# Transportation Invoice Detection

Simple Python functions to extract text from PDFs and detect transportation invoice boundaries using Google Vision OCR and GPT-4o.

## What It Does

Takes a PDF with multiple documents (invoices, bills of lading, customs forms, etc.) and identifies which pages are **transportation invoices** (the actual billing documents).

**Example**: 27-page PDF → Returns pages 1-2 as the transportation invoice, excludes the rest.

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install poppler (required for pdf2image)
brew install poppler  # macOS
# or: sudo apt-get install poppler-utils  # Linux

# 3. Set API keys
export GOOGLE_VISION_API_KEY='your-google-vision-key'
export OPENAI_API_KEY='your-openai-key'
```

## Quick Start

```python
import os
from core.ocr import pdf_to_text
from core.detection import detect_invoices

# Extract text from PDF
full_text, pages = pdf_to_text('invoice.pdf', os.getenv('GOOGLE_VISION_API_KEY'))

# Detect invoices
result = detect_invoices(full_text, os.getenv('OPENAI_API_KEY'))

# Get results
print(f"Found {result['total_invoices']} invoice(s)")
print(f"First invoice pages: {result['invoices'][0]['pages']}")
```

## Functions

### `core/ocr.py`

#### `pdf_to_text(pdf_path, google_api_key, dpi=300)`

Extract text from a PDF using Google Vision OCR.

**Args:**
- `pdf_path`: Path to PDF file
- `google_api_key`: Google Cloud Vision API key
- `dpi`: Image resolution (default 300)

**Returns:**
- `tuple`: `(full_text_with_separators, list_of_page_texts)`

**Example:**
```python
from core.ocr import pdf_to_text

full_text, pages = pdf_to_text('invoice.pdf', 'your-api-key')
print(f"Extracted {len(pages)} pages")
print(f"Total text: {len(full_text)} characters")
```

---

### `core/detection.py`

#### `detect_invoices(full_text, openai_api_key, seed=42)`

Detect transportation invoice boundaries in extracted text.

**Args:**
- `full_text`: Text extracted from PDF (with "--- PAGE BREAK ---" separators)
- `openai_api_key`: OpenAI API key
- `seed`: Random seed for deterministic results (default 42)

**Returns:**
- `dict` with:
  - `total_pages`: Total number of pages
  - `total_invoices`: Number of invoices found
  - `invoices`: List of invoice dicts with `pages`, `invoice_id`, `confidence`

**Example:**
```python
from core.detection import detect_invoices

result = detect_invoices(full_text, 'your-openai-key')

for invoice in result['invoices']:
    print(f"Invoice {invoice['invoice_number']}:")
    print(f"  Pages: {invoice['pages']}")
    print(f"  Invoice ID: {invoice['invoice_id']}")
    print(f"  Confidence: {invoice['confidence']}")
```

**Output Structure:**
```python
{
    'total_pages': 27,
    'total_invoices': 1,
    'invoices': [
        {
            'invoice_number': 1,
            'start_page': 1,
            'end_page': 2,
            'pages': [1, 2],
            'invoice_id': '6233483251',
            'confidence': 'high'
        }
    ]
}
```

#### `get_first_invoice_pages(full_text, openai_api_key, seed=42)`

Quick function to get just the first invoice's page numbers.

**Args:**
- `full_text`: Text extracted from PDF
- `openai_api_key`: OpenAI API key
- `seed`: Random seed (default 42)

**Returns:**
- `list`: Page numbers (e.g., `[1, 2]`)

**Example:**
```python
from core.detection import get_first_invoice_pages

pages = get_first_invoice_pages(full_text, 'your-key')
print(f"First invoice: pages {pages}")
```

## Complete Example

See `example.py` for a complete working example:

```bash
python example.py
```

```python
import os
from core.ocr import pdf_to_text
from core.detection import detect_invoices, get_first_invoice_pages

# API keys
google_key = os.getenv('GOOGLE_VISION_API_KEY')
openai_key = os.getenv('OPENAI_API_KEY')

# Process PDF
pdf_path = 'data/invoice.pdf'

# Step 1: Extract text
full_text, page_texts = pdf_to_text(pdf_path, google_key)
print(f"Extracted {len(page_texts)} pages")

# Step 2: Detect invoices
result = detect_invoices(full_text, openai_key, seed=42)
print(f"Found {result['total_invoices']} invoices")

# Step 3: Use results
for inv in result['invoices']:
    print(f"Invoice {inv['invoice_number']}: Pages {inv['pages']}")

# Or just get first invoice
first_pages = get_first_invoice_pages(full_text, openai_key)
print(f"First invoice: {first_pages}")
```

## Web Interface

Launch the Streamlit app:

```bash
streamlit run streamlit_app.py
```

Features:
- Upload PDFs or select from `data/` folder
- Visual page previews
- Download results as JSON or text
- Adjustable seed for deterministic results

## What Gets Detected

### ✅ INCLUDES: Transportation Invoices
- Invoice number and date
- "Bill-to" customer information
- "Amount Due" / "Payment Due"
- Transportation charges (Ocean Freight, Drayage, Customs Entry, etc.)
- From logistics/freight companies (C.H. Robinson, freight forwarders, etc.)
- **Typically pages 1-2 of the PDF**

### ❌ EXCLUDES: Supporting Documents
- Bills of Lading (shipping contracts with container/vessel info)
- Customs Entry forms (government documents)
- Packing Lists (Net Weight, Gross Weight, item quantities)
- Commercial invoices from manufacturers/suppliers
- Proof of Release forms
- Other regulatory documents

## How It Works

1. **OCR**: Converts PDF pages to images → Google Vision API → Extract text
2. **Combine**: Joins pages with "--- PAGE BREAK ---" separator
3. **Detect**: Sends text to GPT-4o with prompt to identify invoices
4. **Parse**: Returns structured JSON with page numbers

## Deterministic Results

Uses `seed=42` by default for consistent results:

```python
# Same results every time with same seed
result1 = detect_invoices(text, api_key, seed=42)
result2 = detect_invoices(text, api_key, seed=42)
assert result1 == result2  # True

# Different seed may give different results
result3 = detect_invoices(text, api_key, seed=999)
```

## Common Use Cases

### Batch Processing

```python
from pathlib import Path

for pdf in Path('data').glob('*.pdf'):
    full_text, _ = pdf_to_text(str(pdf), google_key)
    result = detect_invoices(full_text, openai_key)
    print(f"{pdf.name}: {result['total_invoices']} invoice(s)")
```

### Error Handling

```python
try:
    full_text, pages = pdf_to_text(pdf_path, google_key)
    result = detect_invoices(full_text, openai_key)
except Exception as e:
    print(f"Error: {e}")
```

### Get Specific Pages

```python
# Get just the invoice pages for extraction
result = detect_invoices(full_text, openai_key)
invoice_pages = result['invoices'][0]['pages']  # e.g., [1, 2]

# Now you know which pages to extract/process
print(f"Process pages: {invoice_pages}")
```

## Requirements

- Python 3.8+
- Google Cloud Vision API key
- OpenAI API key
- poppler (for PDF conversion)

Dependencies in `requirements.txt`:
```
pdf2image>=1.17.0
Pillow>=10.0.0
requests>=2.31.0
openai>=1.0.0
streamlit>=1.30.0
```

## File Structure

```
.
├── core/
│   ├── ocr.py          # OCR functions
│   └── detection.py    # Invoice detection functions
├── streamlit_app.py    # Web interface
├── example.py          # Usage example
├── README.md           # This file
├── requirements.txt    # Dependencies
└── data/               # PDF files
```

## API Keys

### Google Cloud Vision API
1. Go to https://console.cloud.google.com/
2. Enable Vision API
3. Create credentials (API Key)
4. Set environment variable: `export GOOGLE_VISION_API_KEY='your-key'`

### OpenAI API
1. Go to https://platform.openai.com/
2. Create API key
3. Set environment variable: `export OPENAI_API_KEY='your-key'`

## Troubleshooting

**Import errors:**
```bash
pip install -r requirements.txt
```

**pdf2image errors:**
```bash
# Install poppler
brew install poppler  # macOS
sudo apt-get install poppler-utils  # Linux
```

**No invoices detected:**
- Check that PDF contains transportation/freight invoices
- The system looks for billing documents, not shipping documents
- Bills of lading, customs forms, etc. are intentionally excluded

**Different results each time:**
- Use the same `seed` parameter for consistent results
- Default is `seed=42`

## Support

For questions or issues, contact your team or check the function docstrings in `core/ocr.py` and `core/detection.py`.
