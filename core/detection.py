"""
Invoice detection functions using GPT-4o to identify transportation invoices.
"""
import json
from openai import OpenAI


def detect_invoices(full_text, openai_api_key, seed=42):
    """
    Detect transportation invoice boundaries in extracted PDF text.

    Args:
        full_text: Text extracted from PDF (with page separators)
        openai_api_key: OpenAI API key
        seed: Random seed for deterministic results (default 42)

    Returns:
        dict with keys:
            - total_pages: Total number of pages
            - total_invoices: Number of invoices found
            - invoices: List of invoice dicts with 'pages', 'invoice_id', 'confidence'

    Example:
        result = detect_invoices(full_text, 'your-openai-key')
        print(f"Found {result['total_invoices']} invoices")
        print(f"First invoice pages: {result['invoices'][0]['pages']}")
    """
    # Count pages
    pages = full_text.split("\n--- PAGE BREAK ---\n")
    total_pages = len(pages)

    # Build prompt
    prompt = f"""You are analyzing a PDF with {total_pages} pages. Below is the full text with "--- PAGE BREAK ---" separating pages.

TASK: Identify ONLY transportation/freight billing invoices. EXCLUDE supporting documents.

INCLUDE: Transportation Invoices
- Invoice number and date
- "Bill-to" customer
- "Amount Due" / "Payment Due"
- Transportation charges (Ocean Freight, Drayage, Customs Entry, etc.)
- From logistics/freight companies (e.g., C.H. Robinson)

EXCLUDE: Supporting Documents
- Bills of Lading (containers, vessels, B/L numbers)
- Customs forms (DEPARTMENT OF HOMELAND SECURITY)
- Packing Lists (Net Weight, Gross Weight)
- Commercial invoices from manufacturers
- Government forms

Transportation invoices are typically 1-2 pages at the start of the document.

Respond with JSON in this EXACT format:
{{
    "total_invoices": <number>,
    "invoices": [
        {{
            "invoice_number": 1,
            "start_page": <page>,
            "end_page": <page>,
            "pages": [list of page numbers],
            "invoice_id": "<invoice ID or null>",
            "confidence": "high|medium|low"
        }}
    ]
}}

Document text:

{full_text}

JSON OUTPUT ONLY:"""

    # Call GPT-4o
    client = OpenAI(api_key=openai_api_key)

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "You are a transportation invoice analysis system. Identify ONLY billing invoices, exclude supporting documents."
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0,
        top_p=1,
        seed=seed,
        response_format={"type": "json_object"}
    )

    # Parse response
    result = json.loads(response.choices[0].message.content)
    result['total_pages'] = total_pages

    return result


def get_first_invoice_pages(full_text, openai_api_key, seed=42):
    """
    Quick function to get just the first invoice's page numbers.

    Args:
        full_text: Text extracted from PDF
        openai_api_key: OpenAI API key
        seed: Random seed for deterministic results

    Returns:
        list: Page numbers of first invoice (e.g., [1, 2])

    Example:
        pages = get_first_invoice_pages(full_text, 'your-key')
        print(f"First invoice: pages {pages}")
    """
    result = detect_invoices(full_text, openai_api_key, seed)

    if not result['invoices']:
        raise RuntimeError("No invoices detected")

    return result['invoices'][0]['pages']
