#!/usr/bin/env python3
"""
Test script for Lyrics Transcriber
"""

import sys
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import streamlit
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import whisper
        print("✅ Whisper imported successfully")
    except ImportError as e:
        print(f"❌ Whisper import failed: {e}")
        return False
    
    try:
        import numpy
        print("✅ NumPy imported successfully")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    try:
        import soundfile
        print("✅ SoundFile imported successfully")
    except ImportError as e:
        print(f"❌ SoundFile import failed: {e}")
        return False
    
    try:
        from pydub import AudioSegment
        print("✅ PyDub imported successfully")
    except ImportError as e:
        print(f"❌ PyDub import failed: {e}")
        return False
    
    try:
        import yt_dlp
        print("✅ yt-dlp imported successfully")
    except ImportError as e:
        print(f"❌ yt-dlp import failed: {e}")
        return False
    
    return True

def test_whisper_model():
    """Test if Whisper model can be loaded"""
    print("\nTesting Whisper model loading...")
    
    try:
        import whisper
        print("Loading tiny model for testing...")
        model = whisper.load_model("tiny")
        print("✅ Whisper model loaded successfully")
        return True
    except Exception as e:
        print(f"❌ Whisper model loading failed: {e}")
        return False

def test_youtube_functionality():
    """Test YouTube URL validation"""
    print("\nTesting YouTube functionality...")
    
    try:
        from youtube_extractor import is_youtube_url
        
        # Test valid YouTube URLs
        test_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://music.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://m.youtube.com/watch?v=dQw4w9WgXcQ"
        ]
        
        for url in test_urls:
            if is_youtube_url(url):
                print(f"✅ Valid YouTube URL: {url}")
            else:
                print(f"❌ Failed to recognize YouTube URL: {url}")
                return False
        
        # Test invalid URLs
        invalid_urls = [
            "https://www.google.com",
            "not_a_url",
            "https://vimeo.com/123456"
        ]
        
        for url in invalid_urls:
            if not is_youtube_url(url):
                print(f"✅ Correctly rejected non-YouTube URL: {url}")
            else:
                print(f"❌ Incorrectly accepted non-YouTube URL: {url}")
                return False
        
        print("✅ YouTube URL validation working correctly")
        return True
        
    except Exception as e:
        print(f"❌ YouTube functionality test failed: {e}")
        return False

def main():
    print("🧪 Testing Lyrics Transcriber Installation")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    if not imports_ok:
        print("\n❌ Import tests failed. Please run: pip install -r requirements.txt")
        sys.exit(1)
    
    # Test Whisper model
    model_ok = test_whisper_model()
    
    if not model_ok:
        print("\n❌ Whisper model test failed. Check your internet connection.")
        sys.exit(1)
    
    # Test YouTube functionality
    youtube_ok = test_youtube_functionality()
    
    if not youtube_ok:
        print("\n❌ YouTube functionality test failed.")
        sys.exit(1)
    
    print("\n🎉 All tests passed! The Lyrics Transcriber is ready to use.")
    print("\nTo run the web app:")
    print("  streamlit run app.py")
    print("\nTo use the command-line version:")
    print("  python3 cli_transcriber.py <audio_file_or_youtube_url>")
    print("\nExample with YouTube:")
    print("  python3 cli_transcriber.py 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' -o lyrics.txt")

if __name__ == "__main__":
    main()
