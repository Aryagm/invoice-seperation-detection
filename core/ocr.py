"""
OCR functions for extracting text from PDFs using Google Cloud Vision API.
"""
import io
import base64
import requests
from pdf2image import convert_from_path
from PIL import Image


def pdf_to_text(pdf_path, google_api_key, dpi=300):
    """
    Extract text from a PDF file using Google Vision OCR.

    Args:
        pdf_path: Path to PDF file
        google_api_key: Google Cloud Vision API key
        dpi: Image resolution (default 300)

    Returns:
        tuple: (full_text_with_separators, list_of_page_texts)

    Example:
        full_text, pages = pdf_to_text('invoice.pdf', 'your-api-key')
        print(f"Extracted {len(pages)} pages")
    """
    # Convert PDF to images
    images = convert_from_path(pdf_path, dpi=dpi)

    page_texts = []
    for i, image in enumerate(images, 1):
        print(f"Processing page {i}/{len(images)}...")
        try:
            text = _ocr_image(image, google_api_key)
            page_texts.append(text)
        except Exception as e:
            print(f"Error on page {i}: {e}")
            page_texts.append('')

    # Combine with separators
    full_text = "\n--- PAGE BREAK ---\n".join(page_texts)

    return full_text, page_texts


def _ocr_image(image, api_key):
    """OCR a single PIL image using Google Vision API."""
    # Convert image to bytes
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    image_bytes = img_byte_arr.read()

    # Encode to base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')

    # Call API
    payload = {
        "requests": [{
            "image": {"content": image_b64},
            "features": [{"type": "DOCUMENT_TEXT_DETECTION"}]
        }]
    }

    url = f"https://vision.googleapis.com/v1/images:annotate?key={api_key}"
    response = requests.post(url, json=payload, timeout=30)
    response.raise_for_status()

    result = response.json()

    if "responses" not in result or not result["responses"]:
        raise RuntimeError("No response from Vision API")

    response_data = result["responses"][0]

    if "error" in response_data:
        raise RuntimeError(f"Vision API error: {response_data['error']}")

    # Extract text
    if "fullTextAnnotation" not in response_data:
        return ""

    return response_data["fullTextAnnotation"].get("text", "")
