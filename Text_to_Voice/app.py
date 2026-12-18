# Run on Windows:
#   python -m venv .venv
#   .venv\Scripts\activate
#   python -m pip install --upgrade pip
#   pip install -r requirements.txt
#   streamlit run app.py
"""Create a playable and downloadable MP3 with Google Text-to-Speech."""

from io import BytesIO

import streamlit as st
from gtts import gTTS
from gtts.lang import tts_langs


st.set_page_config(page_title="Text to Voice", page_icon="🔊", layout="centered")
st.title("Text to Voice")
st.write(
    "Convert text into a real MP3 using gTTS. Audio generation uses the online "
    "Google Translate text-to-speech service and requires an internet connection."
)

text = st.text_area(
    "Text to speak",
    placeholder="Type or paste the text you want spoken...",
    max_chars=5000,
    height=180,
)
available_languages = tts_langs()
language_codes = sorted(
    available_languages,
    key=lambda code: (available_languages[code].lower(), code),
)
english_index = language_codes.index("en") if "en" in language_codes else 0
language_code = st.selectbox(
    "Language",
    language_codes,
    index=english_index,
    format_func=lambda code: f"{available_languages[code]} ({code})",
)
slow_speech = st.checkbox("Speak slowly")

if st.button("Generate speech", type="primary"):
    if not text.strip():
        st.warning("Enter some text before generating speech.")
    elif not language_code:
        st.error("Select a supported language.")
    else:
        try:
            with st.spinner("Generating MP3 audio..."):
                audio_buffer = BytesIO()
                gTTS(
                    text=text.strip(),
                    lang=language_code,
                    slow=slow_speech,
                ).write_to_fp(audio_buffer)
                audio_bytes = audio_buffer.getvalue()
            if not audio_bytes:
                st.error("The speech service returned an empty audio file.")
            else:
                st.success("Speech generated successfully.")
                st.audio(audio_bytes, format="audio/mp3")
                st.download_button(
                    "Download MP3",
                    data=audio_bytes,
                    file_name="generated_speech.mp3",
                    mime="audio/mpeg",
                )
        except Exception as exc:
            st.error(
                "Speech generation failed. Check your internet connection, text, and "
                f"selected language, then try again. Details: {exc}"
            )
else:
    st.info("Enter text and choose a language, then select Generate speech.")
