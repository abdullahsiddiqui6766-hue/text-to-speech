"""
🎙️ Multi-Language Text-to-Speech Generator
Professional Streamlit app using Microsoft Edge's free TTS engine (edge-tts)
Supports Urdu, English, Hindi, Arabic, and many more languages — 100% FREE.
"""

import streamlit as st
import asyncio
import edge_tts
import io
import base64
from datetime import datetime

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="TTS Studio | Multi-Language Voice Generator",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------
# CUSTOM CSS (professional look)
# ----------------------------------------------------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
    }
    .subtitle {
        color: #6B7280;
        font-size: 1.05rem;
        margin-top: -6px;
        margin-bottom: 1.5rem;
    }
    .stButton>button {
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.4rem;
        transition: 0.2s;
    }
    .stButton>button:hover {
        opacity: 0.9;
        transform: translateY(-1px);
    }
    .voice-card {
        background: #F9FAFB;
        border: 1px solid #E5E7EB;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.6rem;
    }
    .footer-note {
        color: #9CA3AF;
        font-size: 0.85rem;
        text-align: center;
        margin-top: 3rem;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------
# LANGUAGE / VOICE DATABASE
# (edge-tts free neural voices — no API key required)
# ----------------------------------------------------------------------
VOICES = {
    "Urdu 🇵🇰": {
        "Asad (Male)": "ur-PK-AsadNeural",
        "Uzma (Female)": "ur-PK-UzmaNeural",
    },
    "English (US) 🇺🇸": {
        "Aria (Female)": "en-US-AriaNeural",
        "Guy (Male)": "en-US-GuyNeural",
        "Jenny (Female)": "en-US-JennyNeural",
    },
    "English (UK) 🇬🇧": {
        "Sonia (Female)": "en-GB-SoniaNeural",
        "Ryan (Male)": "en-GB-RyanNeural",
    },
    "Hindi 🇮🇳": {
        "Madhur (Male)": "hi-IN-MadhurNeural",
        "Swara (Female)": "hi-IN-SwaraNeural",
    },
    "Arabic 🇸🇦": {
        "Hamed (Male)": "ar-SA-HamedNeural",
        "Zariyah (Female)": "ar-SA-ZariyahNeural",
    },
    "French 🇫🇷": {
        "Denise (Female)": "fr-FR-DeniseNeural",
        "Henri (Male)": "fr-FR-HenriNeural",
    },
    "German 🇩🇪": {
        "Katja (Female)": "de-DE-KatjaNeural",
        "Conrad (Male)": "de-DE-ConradNeural",
    },
    "Spanish 🇪🇸": {
        "Elvira (Female)": "es-ES-ElviraNeural",
        "Alvaro (Male)": "es-ES-AlvaroNeural",
    },
    "Turkish 🇹🇷": {
        "Emel (Female)": "tr-TR-EmelNeural",
        "Ahmet (Male)": "tr-TR-AhmetNeural",
    },
    "Chinese (Mandarin) 🇨🇳": {
        "Xiaoxiao (Female)": "zh-CN-XiaoxiaoNeural",
        "Yunxi (Male)": "zh-CN-YunxiNeural",
    },
    "Japanese 🇯🇵": {
        "Nanami (Female)": "ja-JP-NanamiNeural",
        "Keita (Male)": "ja-JP-KeitaNeural",
    },
}

# ----------------------------------------------------------------------
# SESSION STATE
# ----------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

# ----------------------------------------------------------------------
# TTS GENERATION FUNCTION
# ----------------------------------------------------------------------
async def generate_speech(text, voice, rate, pitch, volume):
    rate_str = f"{'+' if rate >= 0 else ''}{rate}%"
    pitch_str = f"{'+' if pitch >= 0 else ''}{pitch}Hz"
    volume_str = f"{'+' if volume >= 0 else ''}{volume}%"

    communicate = edge_tts.Communicate(
        text, voice, rate=rate_str, pitch=pitch_str, volume=volume_str
    )

    audio_bytes = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_bytes.write(chunk["data"])
    audio_bytes.seek(0)
    return audio_bytes.read()


def run_tts(text, voice, rate, pitch, volume):
    """Runs the async edge-tts function safely inside Streamlit."""
    try:
        return asyncio.run(generate_speech(text, voice, rate, pitch, volume))
    except RuntimeError:
        # Fallback for environments where an event loop already exists
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(generate_speech(text, voice, rate, pitch, volume))
        loop.close()
        return result


# ----------------------------------------------------------------------
# SIDEBAR — VOICE SETTINGS
# ----------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Voice Settings")

    language = st.selectbox("🌍 Language", list(VOICES.keys()))
    voice_name = st.selectbox("🗣️ Voice", list(VOICES[language].keys()))
    voice_id = VOICES[language][voice_name]

    st.markdown("---")
    st.markdown("### 🎚️ Fine-tune")
    rate = st.slider("Speed (Rate %)", -50, 50, 0, step=5)
    pitch = st.slider("Pitch (Hz)", -50, 50, 0, step=5)
    volume = st.slider("Volume (%)", -50, 50, 0, step=5)

    st.markdown("---")
    st.info("💡 100% Free — powered by Microsoft Edge Neural Voices via `edge-tts`. No API key needed.")

# ----------------------------------------------------------------------
# MAIN UI
# ----------------------------------------------------------------------
st.markdown('<p class="main-title">🎙️ Multi-Language TTS Studio</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Urdu, English aur 10+ languages me professional awaaz banayein — bilkul free!</p>', unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])

with col1:
    text_input = st.text_area(
        "✍️ Apna text likhein (Type your text)",
        height=220,
        placeholder="یہاں اردو میں لکھیں... یا Write in English here...",
    )
    char_count = len(text_input)
    st.caption(f"Characters: {char_count} / 5000")

    generate_btn = st.button("🎧 Generate Speech", use_container_width=True)

with col2:
    st.markdown('<div class="voice-card">', unsafe_allow_html=True)
    st.markdown(f"**Selected Voice:**")
    st.markdown(f"🌍 {language}")
    st.markdown(f"🗣️ {voice_name}")
    st.markdown(f"⚡ Speed: {rate}% | 🎵 Pitch: {pitch}Hz | 🔊 Volume: {volume}%")
    st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------------------------------------------------
# GENERATE & PLAY AUDIO
# ----------------------------------------------------------------------
if generate_btn:
    if not text_input.strip():
        st.warning("⚠️ Pehle kuch text likhein!")
    elif char_count > 5000:
        st.error("❌ Text 5000 characters se zyada hai. Chota karein.")
    else:
        with st.spinner("🎙️ Awaaz generate ho rahi hai..."):
            try:
                audio_data = run_tts(text_input, voice_id, rate, pitch, volume)

                st.success("✅ Awaaz taiyaar hai!")
                st.audio(audio_data, format="audio/mp3")

                filename = f"tts_{voice_name.split()[0]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"

                st.download_button(
                    label="⬇️ Download MP3",
                    data=audio_data,
                    file_name=filename,
                    mime="audio/mp3",
                    use_container_width=True,
                )

                # Save to session history
                st.session_state.history.insert(0, {
                    "text": text_input[:60] + ("..." if len(text_input) > 60 else ""),
                    "voice": f"{language} - {voice_name}",
                    "audio": audio_data,
                    "filename": filename,
                    "time": datetime.now().strftime("%H:%M:%S"),
                })
                st.session_state.history = st.session_state.history[:5]

            except Exception as e:
                st.error(f"❌ Error: {e}")
                st.info("Internet connection check karein — edge-tts ko active internet chahiye.")

# ----------------------------------------------------------------------
# HISTORY SECTION
# ----------------------------------------------------------------------
if st.session_state.history:
    st.markdown("---")
    st.markdown("### 🕓 Recent Generations")
    for i, item in enumerate(st.session_state.history):
        with st.expander(f"{item['time']} — {item['voice']} — \"{item['text']}\""):
            st.audio(item["audio"], format="audio/mp3")
            st.download_button(
                "⬇️ Download",
                data=item["audio"],
                file_name=item["filename"],
                mime="audio/mp3",
                key=f"hist_dl_{i}",
            )

# ----------------------------------------------------------------------
# FOOTER
# ----------------------------------------------------------------------
st.markdown(
    '<p class="footer-note">Made with ❤️ using Streamlit + edge-tts (Free & Open Source)</p>',
    unsafe_allow_html=True,
)