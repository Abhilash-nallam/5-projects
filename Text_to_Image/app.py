# Run on Windows:
#   python -m venv .venv
#   .venv\Scripts\activate
#   python -m pip install --upgrade pip
#   pip install -r requirements.txt
#   streamlit run app.py
# Image generation requires a free Hugging Face access token. Create one at
# https://huggingface.co/settings/tokens and enter it in the app or set HF_TOKEN.
"""Generate and download an image through Hugging Face Inference."""

import os
from io import BytesIO

import streamlit as st
from huggingface_hub import InferenceClient
from PIL import Image


DEFAULT_MODEL = "black-forest-labs/FLUX.1-schnell"

st.set_page_config(page_title="Text to Image", page_icon="🎨", layout="centered")
st.title("Text to Image")
st.write(
    "Create an image from a description using a Hugging Face-hosted model. "
    "Inference availability and free usage limits depend on Hugging Face."
)

token_from_environment = os.environ.get("HF_TOKEN", "")
token = st.text_input(
    "Hugging Face access token",
    value=token_from_environment,
    type="password",
    help="Use a token with permission to call Inference Providers. It is not saved by this app.",
)
prompt = st.text_area(
    "Describe the image",
    placeholder="A small red cabin beside a lake at sunrise, soft watercolor style",
    max_chars=1000,
    height=120,
)
model_id = st.text_input(
    "Model ID",
    value=DEFAULT_MODEL,
    help="The model must be available through Hugging Face Inference Providers.",
)
width = st.select_slider("Image width", options=[512, 640, 768, 896, 1024], value=768)
height = st.select_slider("Image height", options=[512, 640, 768, 896, 1024], value=768)

if st.button("Generate image", type="primary"):
    if not prompt.strip():
        st.warning("Enter a description before generating an image.")
    elif not token.strip():
        st.error(
            "A Hugging Face token is required. Create a free token at "
            "https://huggingface.co/settings/tokens and enter it above, or set HF_TOKEN."
        )
    elif not model_id.strip():
        st.warning("Enter a Hugging Face model ID.")
    else:
        try:
            with st.spinner("Requesting image generation from Hugging Face..."):
                client = InferenceClient(model=model_id.strip(), token=token.strip())
                result = client.text_to_image(
                    prompt.strip(),
                    width=width,
                    height=height,
                )
            if not isinstance(result, Image.Image):
                st.error("The service returned no usable image. No image was generated.")
            else:
                image = result.convert("RGB")
                image_buffer = BytesIO()
                image.save(image_buffer, format="PNG")
                image_bytes = image_buffer.getvalue()
                st.image(image, caption="Generated image", use_container_width=True)
                st.download_button(
                    "Download image",
                    data=image_bytes,
                    file_name="generated_image.png",
                    mime="image/png",
                )
        except Exception as exc:
            st.error(
                "Image generation failed; no image is available to download. "
                "Check your token, model access, network connection, and free "
                f"service quota. Details: {exc}"
            )
else:
    st.info("Enter a prompt and a Hugging Face token, then select Generate image.")
