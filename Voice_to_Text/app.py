# Run on Windows:
#   python -m venv .venv
#   .venv\Scripts\activate
#   python -m pip install --upgrade pip
#   pip install -r requirements.txt
#   streamlit run app.py
"""Transcribe uploaded or recorded audio with Faster-Whisper."""

import os
import tempfile

import streamlit as st
from faster_whisper import WhisperModel


MODEL_SIZES = ["tiny", "base", "small", "medium"]
LANGUAGES = {
    "Auto-detect": None,
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Dutch": "nl",
    "Russian": "ru",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese": "zh",
    "Arabic": "ar",
    "Hindi": "hi",
    "Other (auto-detect)": None,
}

st.set_page_config(page_title="Voice to Text", page_icon="🎙️", layout="centered")
st.title("Voice to Text")
st.write(
    "Transcribe speech from an audio upload or a browser recording. Faster-Whisper "
    "runs locally; its selected model is downloaded the first time you use it."
)


@st.cache_resource(show_spinner="Downloading/loading the Whisper model...")
def load_whisper_model(model_size):
    return WhisperModel(model_size, device="cpu", compute_type="int8")


uploaded_audio = st.file_uploader(
    "Upload an audio file",
    type=["mp3", "wav", "m4a", "ogg", "flac", "aac", "wma", "webm"],
    help="Common audio formats are supported. Large uploads may take longer to process.",
)
recorded_audio = st.audio_input("Or record audio in your browser")

model_size = st.selectbox("Whisper model", MODEL_SIZES, index=1)
language_name = st.selectbox("Spoken language", list(LANGUAGES))
custom_language = ""
if language_name == "Other (auto-detect)":
    custom_language = st.text_input(
        "Optional language code",
        placeholder="e.g. pl (leave blank to auto-detect)",
        help="Use a Whisper language code, or leave blank for automatic detection.",
    )
selected_audio = uploaded_audio if uploaded_audio is not None else recorded_audio

if uploaded_audio is not None and recorded_audio is not None:
    st.caption("The uploaded file will be transcribed; the browser recording is ignored.")

if selected_audio is not None:
    st.audio(selected_audio.getvalue())
    if st.button("Transcribe audio", type="primary"):
        audio_bytes = selected_audio.getvalue()
        if not audio_bytes:
            st.warning("The selected audio file is empty. Choose or record another file.")
        elif len(audio_bytes) > 100 * 1024 * 1024:
            st.error("The audio file is larger than 100 MB. Please use a smaller file.")
        else:
            suffix = os.path.splitext(getattr(selected_audio, "name", "") or "")[1]
            if not suffix:
                suffix = ".wav"
            temp_path = None
            try:
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as audio_file:
                    audio_file.write(audio_bytes)
                    temp_path = audio_file.name

                language_code = LANGUAGES[language_name]
                if language_name == "Other (auto-detect)" and custom_language.strip():
                    language_code = custom_language.strip().lower()

                model = load_whisper_model(model_size)
                with st.spinner("Transcribing audio..."):
                    segments, info = model.transcribe(
                        temp_path,
                        language=language_code,
                        vad_filter=True,
                    )
                    transcription = " ".join(
                        segment.text.strip() for segment in segments if segment.text.strip()
                    )

                if not transcription:
                    st.warning("No speech was detected. Try a clearer or longer recording.")
                else:
                    st.subheader("Transcription")
                    st.text_area("Recognized speech", value=transcription, height=220)
                    detected = info.language or "unknown"
                    st.caption(
                        f"Detected language: {detected} "
                        f"(probability {info.language_probability:.1%})"
                    )
                    st.download_button(
                        "Download transcription",
                        data=transcription,
                        file_name="transcription.txt",
                        mime="text/plain",
                    )
            except Exception as exc:
                st.error(
                    "Transcription failed. Check that the audio is supported and that "
                    f"you have an internet connection for the model download. Details: {exc}"
                )
            finally:
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except OSError as exc:
                        st.warning(f"Could not remove the temporary audio file: {exc}")
else:
    st.info("Upload an audio file or record one above to get started.")
