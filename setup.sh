#!/bin/bash

# Lyrics Transcriber Setup Script

echo "🎵 Setting up Lyrics Transcriber..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python $required_version or higher is required. Current version: $python_version"
    exit 1
fi

echo "✅ Python version check passed: $python_version"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3."
    exit 1
fi

echo "✅ pip3 found"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Python dependencies installed successfully"
else
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "⚠️  FFmpeg is not installed. This is required for audio processing."
    echo "Please install FFmpeg:"
    echo "  Ubuntu/Debian: sudo apt update && sudo apt install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    echo "  Windows: Download from https://ffmpeg.org/download.html"
    echo ""
    echo "Continuing setup without FFmpeg..."
else
    echo "✅ FFmpeg found"
fi

# Make CLI script executable
chmod +x cli_transcriber.py

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "To run the web app:"
echo "  streamlit run app.py"
echo ""
echo "To use the command-line version:"
echo "  python3 cli_transcriber.py <audio_file_or_youtube_url>"
echo ""
echo "Examples:"
echo "  python3 cli_transcriber.py song.mp3 -o lyrics.txt"
echo "  python3 cli_transcriber.py 'https://www.youtube.com/watch?v=dQw4w9WgXcQ' -o lyrics.txt"
echo ""
echo "To test the installation:"
echo "  python3 test_installation.py"
