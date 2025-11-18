"""
Streamlit web interface for invoice detection.
"""
import os
import json
import tempfile
import streamlit as st
from pathlib import Path
from pdf2image import convert_from_path

from core.ocr import pdf_to_text
from core.detection import detect_invoices


st.set_page_config(page_title="Invoice Detection", page_icon="📄", layout="wide")


def main():
    st.title("📄 Transportation Invoice Detection")
    st.write("Detect transportation invoices and exclude supporting documents.")

    # API Keys
    google_key = os.getenv('GOOGLE_VISION_API_KEY')
    openai_key = os.getenv('OPENAI_API_KEY')

    if not (google_key and openai_key):
        st.sidebar.header("API Keys")
        if not google_key:
            google_key = st.sidebar.text_input("Google Vision API Key", type="password")
        if not openai_key:
            openai_key = st.sidebar.text_input("OpenAI API Key", type="password")

    if not (google_key and openai_key):
        st.warning("Please provide API keys in the sidebar or set environment variables.")
        return

    # File upload
    st.sidebar.header("Select PDF")
    method = st.sidebar.radio("Method:", ["Upload", "Select from data/"])

    pdf_path = None

    if method == "Upload":
        uploaded = st.sidebar.file_uploader("Upload PDF", type=['pdf'])
        if uploaded:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as f:
                f.write(uploaded.read())
                pdf_path = f.name
    else:
        data_dir = Path('data')
        if data_dir.exists():
            pdfs = list(data_dir.glob('*.pdf'))
            if pdfs:
                selected = st.sidebar.selectbox("Select PDF:", pdfs, format_func=lambda x: x.name)
                pdf_path = str(selected)

    # Settings
    st.sidebar.divider()
    seed = st.sidebar.number_input("Random Seed", 0, 999999, 42, help="For deterministic results")

    # Process button
    if pdf_path and st.sidebar.button("🔍 Detect Invoices", type="primary", use_container_width=True):
        try:
            with st.spinner("Processing..."):
                # Extract text
                progress = st.progress(0, "Extracting text...")
                full_text, page_texts = pdf_to_text(pdf_path, google_key)
                progress.progress(50, "Detecting invoices...")

                # Detect invoices
                result = detect_invoices(full_text, openai_key, seed)
                progress.progress(100, "Done!")

                # Display results
                st.success("✓ Processing complete!")

                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Total Pages", result['total_pages'])
                with col2:
                    st.metric("Total Invoices", result['total_invoices'])

                st.divider()
                st.subheader("Invoices Found")

                for inv in result['invoices']:
                    with st.expander(
                        f"Invoice {inv['invoice_number']} - Pages {inv['pages']} ({inv['confidence']} confidence)",
                        expanded=True
                    ):
                        col1, col2 = st.columns([1, 2])

                        with col1:
                            st.write(f"**Pages:** {inv['pages']}")
                            st.write(f"**Range:** {inv['start_page']}-{inv['end_page']}")
                            st.write(f"**Invoice ID:** {inv.get('invoice_id', 'N/A')}")
                            st.write(f"**Confidence:** {inv['confidence']}")

                        with col2:
                            try:
                                images = convert_from_path(
                                    pdf_path,
                                    first_page=inv['start_page'],
                                    last_page=inv['end_page'],
                                    dpi=150
                                )
                                cols = st.columns(len(images))
                                for idx, (img, page_num) in enumerate(zip(images, inv['pages'])):
                                    with cols[idx]:
                                        st.image(img, f"Page {page_num}", use_container_width=True)
                            except Exception as e:
                                st.error(f"Preview error: {e}")

                # Export
                st.divider()
                col1, col2 = st.columns(2)

                with col1:
                    json_str = json.dumps(result, indent=2)
                    st.download_button(
                        "📥 Download JSON",
                        json_str,
                        "results.json",
                        "application/json"
                    )

                with col2:
                    st.download_button(
                        "📥 Download Text",
                        full_text,
                        "extracted_text.txt",
                        "text/plain"
                    )

        except Exception as e:
            st.error(f"Error: {e}")
            st.exception(e)


if __name__ == "__main__":
    main()
