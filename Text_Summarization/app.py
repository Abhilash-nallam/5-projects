# Run on Windows:
#   python -m venv .venv
#   .venv\Scripts\activate
#   python -m pip install --upgrade pip
#   pip install -r requirements.txt
#   streamlit run app.py
"""Summarize typed text or PDF documents with a pretrained Hugging Face model."""

from io import BytesIO

import streamlit as st
import torch
from pypdf import PdfReader
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer


MODEL_ID = "sshleifer/distilbart-cnn-12-6"
SUMMARY_LENGTHS = {
    "Short": (45, 80),
    "Medium": (90, 150),
    "Detailed": (160, 240),
}

st.set_page_config(page_title="Text Summarization", page_icon="📝", layout="wide")
st.title("Text Summarization")
st.write(
    "Summarize typed text or an uploaded PDF locally with a pretrained "
    "Hugging Face model. The first run downloads the model."
)


@st.cache_resource(show_spinner="Downloading/loading the summarization model...")
def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID)
    model.eval()
    return tokenizer, model


def extract_pdf_text(pdf_bytes):
    reader = PdfReader(BytesIO(pdf_bytes))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages.append(page_text)
    extracted = "\n\n".join(pages).strip()
    if not extracted:
        raise ValueError(
            "No selectable text was found. This may be a scanned PDF; OCR is not included."
        )
    return extracted


def split_into_chunks(text, tokenizer, chunk_size=850):
    token_ids = tokenizer.encode(text, add_special_tokens=False)
    return [
        tokenizer.decode(token_ids[start : start + chunk_size], skip_special_tokens=True)
        for start in range(0, len(token_ids), chunk_size)
    ]


def summarize_chunk(chunk, tokenizer, model, min_new_tokens, max_new_tokens):
    encoded = tokenizer(
        chunk,
        return_tensors="pt",
        truncation=True,
        max_length=1024,
    )
    input_token_count = encoded["input_ids"].shape[1]
    effective_min_tokens = min(min_new_tokens, max(1, input_token_count // 4))
    with torch.inference_mode():
        output_ids = model.generate(
            **encoded,
            min_new_tokens=effective_min_tokens,
            max_new_tokens=max_new_tokens,
            num_beams=4,
            early_stopping=True,
        )
    return tokenizer.decode(output_ids[0], skip_special_tokens=True)


def summarize_text(text, tokenizer, model, min_new_tokens, max_new_tokens, progress):
    chunks = split_into_chunks(text, tokenizer)
    if not chunks:
        raise ValueError("There is no readable text to summarize.")

    summaries = []
    for index, chunk in enumerate(chunks, start=1):
        summaries.append(
            summarize_chunk(chunk, tokenizer, model, min_new_tokens, max_new_tokens)
        )
        progress.progress(index / len(chunks), text=f"Summarizing section {index} of {len(chunks)}")

    combined = " ".join(summary.strip() for summary in summaries if summary.strip())
    if len(summaries) > 1:
        final_chunks = split_into_chunks(combined, tokenizer)
        if len(final_chunks) > 1:
            reduced = []
            for chunk in final_chunks:
                reduced.append(
                    summarize_chunk(
                        chunk, tokenizer, model, min_new_tokens, max_new_tokens
                    )
                )
            combined = " ".join(reduced)
        elif final_chunks:
            combined = summarize_chunk(
                combined, tokenizer, model, min_new_tokens, max_new_tokens
            )
    return combined


source_choice = st.radio("Text source", ["Type or paste text", "Upload a PDF"], horizontal=True)
source_text = ""
if source_choice == "Type or paste text":
    source_text = st.text_area(
        "Text to summarize",
        height=250,
        placeholder="Paste an article, report, or other text here...",
    )
else:
    pdf_file = st.file_uploader("Choose a PDF document", type=["pdf"])
    if pdf_file is not None:
        try:
            source_text = extract_pdf_text(pdf_file.getvalue())
            st.success(f"Extracted text from PDF ({len(source_text):,} characters).")
        except Exception as exc:
            st.error(f"Could not extract text from this PDF. Details: {exc}")

summary_style = st.radio("Summary length", list(SUMMARY_LENGTHS), horizontal=True)
min_tokens, max_tokens = SUMMARY_LENGTHS[summary_style]

if st.button("Summarize", type="primary"):
    if not source_text.strip():
        st.warning("Provide text or upload a PDF with selectable text before summarizing.")
    else:
        try:
            tokenizer, model = load_model()
            progress = st.progress(0.0, text="Preparing the text...")
            with st.spinner("Generating summary..."):
                summary = summarize_text(
                    source_text,
                    tokenizer,
                    model,
                    min_tokens,
                    max_tokens,
                    progress,
                )
            progress.empty()
            if not summary.strip():
                st.warning("The model returned an empty summary. Try a different text.")
            else:
                st.subheader("Summary")
                st.text_area("Summarized output", value=summary, height=180)
                st.download_button(
                    "Download summary",
                    data=summary,
                    file_name="summary.txt",
                    mime="text/plain",
                )
                with st.expander("View original text"):
                    st.text_area("Original text", value=source_text, height=300)
        except Exception as exc:
            st.error(
                "Summarization failed. Check your internet connection and try again. "
                f"Details: {exc}"
            )
elif source_text.strip():
    with st.expander("Preview original text"):
        st.text_area("Original text", value=source_text, height=240)
