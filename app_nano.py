import streamlit as st
import whisper
import tempfile
import os
import numpy as np
import soundfile as sf
from pydub import AudioSegment
import io
import time
from youtube_extractor import extract_audio_from_youtube, get_youtube_info, is_youtube_url, transcribe_youtube_video

# Configure Streamlit page
st.set_page_config(
    page_title="Lyrics Transcriber - Jetson Nano",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styles */
    .main {
        padding-top: 2rem;
    }
    
    /* Header Styling */
    .main-header {
        text-align: center;
        margin-bottom: 3rem;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        color: white;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }
    
    .main-header h1 {
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        font-size: 3rem;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        font-family: 'Inter', sans-serif;
        font-weight: 300;
        font-size: 1.2rem;
        opacity: 0.9;
    }
    
    /* Nano-specific styling */
    .nano-badge {
        background: linear-gradient(135deg, #00d4aa 0%, #00a8cc 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 500;
        display: inline-block;
        margin-bottom: 1rem;
    }
    
    /* Card Styling */
    .feature-card {
        background: white;
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.2);
        transition: all 0.3s ease;
        margin-bottom: 2rem;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.15);
    }
    
    .feature-card h3 {
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        color: #2d3748;
        margin-bottom: 1rem;
        font-size: 1.5rem;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }
    
    /* Text Area Styling */
    .stTextArea > div > div > textarea {
        border-radius: 12px;
        border: 2px solid #e2e8f0;
        font-family: 'Inter', sans-serif;
        line-height: 1.8;
        font-size: 1.1rem;
        padding: 1.5rem;
        background: linear-gradient(135deg, #fafafa 0%, #f5f5f5 100%);
    }
    
    /* Lyrics-specific styling */
    .lyrics-text {
        font-family: 'Inter', sans-serif;
        line-height: 2.2;
        font-size: 1.2rem;
        color: #2d3748;
        text-align: left;
        white-space: pre-line;
        letter-spacing: 0.5px;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        border-radius: 12px;
        padding: 1rem;
        border: none;
    }
    
    .stError {
        background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
        color: white;
        border-radius: 12px;
        padding: 1rem;
        border: none;
    }
    
    /* Results Section */
    .results-section {
        background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
        border-radius: 20px;
        padding: 2rem;
        margin-top: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    
    /* Animation Classes */
    .fade-in {
        animation: fadeIn 0.6s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'model' not in st.session_state:
    st.session_state.model = None
if 'transcribed_text' not in st.session_state:
    st.session_state.transcribed_text = ""

@st.cache_resource
def load_whisper_model():
    """Load the Whisper model optimized for Jetson Nano"""
    with st.spinner("🚀 Loading Whisper model on Jetson Nano..."):
        # Use smaller model for Nano's memory constraints
        model = whisper.load_model("base")
    return model

def process_audio_file(audio_file):
    """Process uploaded audio file"""
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
            tmp_file.write(audio_file.read())
            tmp_file_path = tmp_file.name
        
        # Load audio with librosa
        audio, sr = sf.read(tmp_file_path)
        
        # Convert to mono if stereo
        if len(audio.shape) > 1:
            audio = np.mean(audio, axis=1)
        
        # Resample to 16kHz if needed (Whisper works best at 16kHz)
        if sr != 16000:
            audio_segment = AudioSegment.from_wav(tmp_file_path)
            audio_segment = audio_segment.set_frame_rate(16000)
            audio_segment.export(tmp_file_path, format="wav")
            audio, sr = sf.read(tmp_file_path)
        
        # Clean up temporary file
        os.unlink(tmp_file_path)
        
        return audio, sr
    except Exception as e:
        st.error(f"Error processing audio file: {str(e)}")
        return None, None

def transcribe_audio(audio, model):
    """Transcribe audio using Whisper"""
    try:
        # Transcribe with Whisper
        result = model.transcribe(audio)
        return result["text"]
    except Exception as e:
        st.error(f"Error during transcription: {str(e)}")
        return None

def format_lyrics(text):
    """Format transcribed text as proper song lyrics"""
    if not text:
        return ""
    
    # Split into lines and clean up
    lines = text.split('\n')
    formatted_lines = []
    
    for line in lines:
        line = line.strip()
        if line:
            # Capitalize first letter of each line
            formatted_line = line[0].upper() + line[1:] if len(line) > 1 else line.upper()
            formatted_lines.append(formatted_line)
    
    # Join with proper line breaks for lyrics formatting
    lyrics_text = '\n'.join(formatted_lines)
    
    # Add extra spacing between verses
    lyrics_lines = lyrics_text.split('\n')
    formatted_lyrics = []
    
    for i, line in enumerate(lyrics_lines):
        formatted_lyrics.append(line)
        
        # Add spacing every 4-6 lines for natural verse breaks
        if i < len(lyrics_lines) - 1 and (i + 1) % 5 == 0:
            formatted_lyrics.append('')  # Add empty line for spacing
    
    return '\n'.join(formatted_lyrics)

# Main Header
st.markdown("""
<div class="main-header fade-in">
    <div class="nano-badge">🚀 Powered by Jetson Nano</div>
    <h1>🎵 Lyrics Transcriber</h1>
    <p>AI-powered transcription running on Jetson Nano GPU</p>
</div>
""", unsafe_allow_html=True)

# Load model with progress
if st.session_state.model is None:
    with st.spinner("🚀 Loading AI model on Jetson Nano... This may take a moment on first run."):
        st.session_state.model = load_whisper_model()

# Enhanced Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("---")
    
    # Model selection optimized for Nano
    model_options = {
        "tiny": "⚡ Tiny (Fastest)",
        "base": "🎯 Base (Recommended for Nano)", 
        "small": "🔍 Small (Better Quality)"
    }
    
    model_size = st.selectbox(
        "**Model Size**",
        list(model_options.keys()),
        index=1,
        format_func=lambda x: model_options[x],
        help="Optimized for Jetson Nano's GPU memory"
    )
    
    # Language selection
    language_options = {
        "auto": "🌍 Auto-detect",
        "en": "🇺🇸 English",
        "es": "🇪🇸 Spanish", 
        "fr": "🇫🇷 French",
        "de": "🇩🇪 German",
        "it": "🇮🇹 Italian",
        "pt": "🇵🇹 Portuguese",
        "ru": "🇷🇺 Russian",
        "ja": "🇯🇵 Japanese",
        "ko": "🇰🇷 Korean",
        "zh": "🇨🇳 Chinese"
    }
    
    language = st.selectbox(
        "**Language**",
        list(language_options.keys()),
        format_func=lambda x: language_options[x],
        help="Select the language for better transcription accuracy"
    )
    
    st.markdown("---")
    st.markdown("### 🚀 Jetson Nano Info")
    st.info(f"**Current Model:** {model_options[model_size]}")
    st.info(f"**Language:** {language_options[language]}")
    st.info("**GPU:** NVIDIA Tegra X1")
    
    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.markdown("""
    - **Nano Optimized:** Uses smaller models for better performance
    - **GPU Acceleration:** Leverages Jetson's GPU for faster processing
    - **Memory Efficient:** Optimized for Nano's 4GB shared memory
    - **File formats:** Supports MP3, WAV, M4A, FLAC, OGG
    """)

# Main content area with modern cards
st.markdown("### 🎯 Choose Your Input Method")

col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    st.markdown("""
    <div class="feature-card fade-in">
        <h3>📁 Upload Audio File</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Choose an audio file",
        type=['wav', 'mp3', 'm4a', 'flac', 'ogg'],
        help="Supported formats: WAV, MP3, M4A, FLAC, OGG"
    )
    
    if uploaded_file is not None:
        st.audio(uploaded_file, format='audio/wav')
        
        if st.button("🎤 Transcribe Uploaded File", type="primary", key="upload_btn"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                status_text.text("🔄 Processing audio file...")
                progress_bar.progress(25)
                
                audio, sr = process_audio_file(uploaded_file)
                
                if audio is not None:
                    status_text.text("🤖 Jetson Nano is transcribing your audio...")
                    progress_bar.progress(75)
                    
                    transcribed = transcribe_audio(audio, st.session_state.model)
                    
                    if transcribed:
                        progress_bar.progress(100)
                        status_text.text("✅ Transcription completed!")
                        st.session_state.transcribed_text = transcribed
                        st.success("🎉 Your lyrics are ready!")
            except Exception as e:
                st.error(f"❌ Error processing file: {str(e)}")

with col2:
    st.markdown("""
    <div class="feature-card fade-in">
        <h3>🎙️ Record Audio</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Audio recording
    audio_bytes = st.audio_input("Record audio for transcription")
    
    if audio_bytes is not None:
        st.audio(audio_bytes, format='audio/wav')
        
        if st.button("🎤 Transcribe Recording", type="primary", key="record_btn"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                status_text.text("🔄 Processing your recording...")
                progress_bar.progress(25)
                
                # Process recorded audio
                audio_data = np.frombuffer(audio_bytes, dtype=np.int16)
                audio_float = audio_data.astype(np.float32) / 32768.0
                
                status_text.text("🤖 Jetson Nano is transcribing your recording...")
                progress_bar.progress(75)
                
                transcribed = transcribe_audio(audio_float, st.session_state.model)
                
                if transcribed:
                    progress_bar.progress(100)
                    status_text.text("✅ Transcription completed!")
                    st.session_state.transcribed_text = transcribed
                    st.success("🎉 Your lyrics are ready!")
            except Exception as e:
                st.error(f"❌ Error processing recording: {str(e)}")

with col3:
    st.markdown("""
    <div class="feature-card fade-in">
        <h3>📺 YouTube URL</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # YouTube URL input
    youtube_url = st.text_input(
        "Enter YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
        help="Paste a YouTube video URL to extract and transcribe audio"
    )
    
    if youtube_url:
        if is_youtube_url(youtube_url):
            try:
                # Get video info
                with st.spinner("🔍 Getting video information..."):
                    video_info = get_youtube_info(youtube_url)
                
                # Display video info
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%); 
                           padding: 1rem; border-radius: 12px; margin: 1rem 0;">
                    <h4 style="margin: 0; color: #0369a1;">✅ Video Found</h4>
                    <p style="margin: 0.5rem 0; font-weight: 500;">{video_info['title']}</p>
                    <p style="margin: 0; font-size: 0.9rem; color: #64748b;">
                        Duration: {video_info['duration']}s | Uploader: {video_info['uploader']}
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("🎤 Transcribe YouTube Video", type="primary", key="youtube_btn"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    try:
                        status_text.text("📥 Extracting audio from YouTube...")
                        progress_bar.progress(30)
                        
                        # Extract and transcribe
                        transcribed = transcribe_youtube_video(
                            youtube_url, 
                            model_size=model_size,
                            language=language if language != "auto" else None
                        )
                        
                        if transcribed:
                            progress_bar.progress(100)
                            status_text.text("✅ YouTube transcription completed!")
                            st.session_state.transcribed_text = transcribed
                            st.success("🎉 Your lyrics are ready!")
                    except Exception as e:
                        st.error(f"❌ Error transcribing YouTube video: {str(e)}")
                        
            except Exception as e:
                st.error(f"❌ Error getting YouTube video info: {str(e)}")
        else:
            st.warning("⚠️ Please enter a valid YouTube URL")

# Display results with modern design
if st.session_state.transcribed_text:
    st.markdown("""
    <div class="results-section fade-in">
        <h2 style="text-align: center; margin-bottom: 2rem; color: #2d3748;">
            🎉 Your Transcribed Lyrics
        </h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Formatted lyrics
    formatted_lyrics = format_lyrics(st.session_state.transcribed_text)
    
    # Enhanced text area for editing
    st.markdown("### ✨ Edit Your Lyrics")
    st.markdown("*The lyrics are automatically formatted with proper verse spacing.*")
    
    edited_lyrics = st.text_area(
        "Your Lyrics",
        value=formatted_lyrics,
        height=400,
        help="Edit your lyrics here. The text is automatically formatted with proper verse spacing.",
        key="lyrics_editor"
    )
    
    # Preview section
    st.markdown("### 👀 Lyrics Preview")
    st.markdown("*This is how your lyrics will look when formatted:*")
    
    # Display formatted lyrics preview
    st.markdown(f"""
    <div class="lyrics-text" style="background: white; padding: 2rem; border-radius: 12px; 
                border: 2px solid #e2e8f0; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
        {edited_lyrics.replace(chr(10), '<br>')}
    </div>
    """, unsafe_allow_html=True)
    
    # Action buttons
    col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
    
    with col1:
        st.download_button(
            label="📥 Download as Text",
            data=edited_lyrics,
            file_name="lyrics.txt",
            mime="text/plain",
            help="Download your lyrics as a plain text file"
        )
    
    with col2:
        st.download_button(
            label="📄 Download as Markdown",
            data=f"# Lyrics\n\n{edited_lyrics}",
            file_name="lyrics.md",
            mime="text/markdown",
            help="Download your lyrics as a Markdown file"
        )
    
    with col3:
        if st.button("🔄 Clear Results", help="Clear all transcribed text"):
            st.session_state.transcribed_text = ""
            st.rerun()
    
    with col4:
        if st.button("📋 Copy to Clipboard", help="Copy lyrics to clipboard"):
            st.code(edited_lyrics, language=None)
            st.success("📋 Lyrics copied! (Use Ctrl+C to copy from the code block above)")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 2rem 0; color: #64748b;">
    <p style="margin: 0; font-size: 0.9rem;">
        <strong>🎵 Lyrics Transcriber</strong> - Powered by OpenAI Whisper | Running on Jetson Nano
    </p>
    <p style="margin: 0.5rem 0 0 0; font-size: 0.8rem;">
        GPU-accelerated AI transcription on NVIDIA Tegra X1
    </p>
</div>
""", unsafe_allow_html=True)


