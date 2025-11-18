"""
Simple example of using the invoice detection functions.
"""
import os
from core.ocr import pdf_to_text
from core.detection import detect_invoices, get_first_invoice_pages


def main():
    # Get API keys from environment
    google_key = os.getenv('GOOGLE_VISION_API_KEY')
    openai_key = os.getenv('OPENAI_API_KEY')

    if not google_key or not openai_key:
        print("Error: Set GOOGLE_VISION_API_KEY and OPENAI_API_KEY environment variables")
        return

    # Path to PDF
    pdf_path = 'data/11UC_C110116387_XINV.pdf'

    print("="*60)
    print("Transportation Invoice Detection Example")
    print("="*60)

    # Step 1: Extract text from PDF
    print(f"\n1. Extracting text from {pdf_path}...")
    full_text, page_texts = pdf_to_text(pdf_path, google_key)
    print(f"   ✓ Extracted {len(page_texts)} pages, {len(full_text):,} characters")

    # Step 2: Detect invoice boundaries
    print("\n2. Detecting invoice boundaries...")
    result = detect_invoices(full_text, openai_key, seed=42)
    print(f"   ✓ Found {result['total_invoices']} invoice(s)")

    # Step 3: Display results
    print("\n" + "="*60)
    print("RESULTS")
    print("="*60)

    print(f"\nTotal Pages: {result['total_pages']}")
    print(f"Total Invoices: {result['total_invoices']}")

    for invoice in result['invoices']:
        print(f"\nInvoice {invoice['invoice_number']}:")
        print(f"  Pages: {invoice['pages']}")
        print(f"  Page Range: {invoice['start_page']}-{invoice['end_page']}")
        print(f"  Invoice ID: {invoice.get('invoice_id', 'Not found')}")
        print(f"  Confidence: {invoice['confidence']}")

    # Alternative: Quick function to get first invoice
    print("\n" + "="*60)
    print("QUICK METHOD (first invoice only)")
    print("="*60)
    first_pages = get_first_invoice_pages(full_text, openai_key)
    print(f"\nFirst invoice is on pages: {first_pages}")

    print("\n" + "="*60)
    print("✓ Done!")
    print("="*60)


if __name__ == '__main__':
    main()
