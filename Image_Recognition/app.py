# Run on Windows:
#   python -m venv .venv
#   .venv\Scripts\activate
#   python -m pip install --upgrade pip
#   pip install -r requirements.txt
#   streamlit run app.py
"""Classify an uploaded image with a pretrained Hugging Face model."""

import pandas as pd
import streamlit as st
from PIL import Image, UnidentifiedImageError
from transformers import pipeline


MODEL_ID = "google/vit-base-patch16-224"

st.set_page_config(page_title="Image Recognition", page_icon="🖼️", layout="centered")
st.title("Image Recognition")
st.write(
    "Upload a JPG, JPEG, or PNG image. A pretrained ImageNet classifier will "
    "identify the most likely subject and show its top predictions."
)


@st.cache_resource(show_spinner="Downloading/loading the image model (first run may take a few minutes)...")
def load_classifier():
    return pipeline(
        "image-classification",
        model=MODEL_ID,
        device=-1,
    )


uploaded_file = st.file_uploader(
    "Choose an image",
    type=["jpg", "jpeg", "png"],
    help="Supported formats: JPG, JPEG, PNG.",
)

if uploaded_file is not None:
    try:
        image = Image.open(uploaded_file)
        image.verify()
        uploaded_file.seek(0)
        image = Image.open(uploaded_file).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        st.error("This file is not a valid JPG, JPEG, or PNG image. Please choose another image.")
    else:
        st.image(image, caption=uploaded_file.name, use_container_width=True)
        if st.button("Recognize objects", type="primary"):
            try:
                classifier = load_classifier()
                with st.spinner("Analyzing the image..."):
                    predictions = classifier(image, top_k=5)
                if not predictions:
                    st.warning("The model did not return any predictions for this image.")
                else:
                    primary = predictions[0]
                    st.subheader("Main subject")
                    st.success(
                        f"{primary['label']} — {primary['score']:.1%} confidence"
                    )
                    st.subheader("Top predictions")
                    st.dataframe(
                        pd.DataFrame(
                            [
                                {
                                    "Predicted label": item["label"],
                                    "Confidence": f"{item['score']:.1%}",
                                }
                                for item in predictions
                            ]
                        ),
                        hide_index=True,
                        use_container_width=True,
                    )
            except Exception as exc:
                st.error(
                    "Image recognition could not be completed. Check your internet "
                    f"connection and try again. Details: {exc}"
                )
else:
    st.info("Choose an image above to get started.")
