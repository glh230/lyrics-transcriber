# 🎵 Lyrics Transcriber

An AI-powered application that transcribes song lyrics from audio files, recordings, and YouTube videos using OpenAI's Whisper model. Features both web interface and command-line tools, with optimized support for Jetson Nano deployment.

## ✨ Features

- 🎤 **Audio File Upload**: Support for MP3, WAV, M4A, FLAC, OGG formats
- 🎙️ **Live Recording**: Record audio directly in the browser
- 📺 **YouTube Integration**: Extract and transcribe audio from YouTube videos
- 🤖 **AI-Powered**: Uses OpenAI Whisper for accurate transcription
- 🎨 **Modern UI**: Beautiful, responsive web interface with Streamlit
- 🚀 **Jetson Nano Optimized**: Specialized version for GPU-accelerated processing
- 📱 **Cross-Platform**: Works on Windows, macOS, and Linux
- 💻 **CLI Support**: Command-line interface for batch processing

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- FFmpeg installed on your system
- Internet connection (for YouTube processing)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/lyrics-transcriber.git
   cd lyrics-transcriber
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run app.py
   ```

4. **Access the web interface**
   Open your browser to `http://localhost:8501`

## 📖 Usage

### Web Interface

1. **Upload Audio File**
   - Click "Upload Audio File"
   - Select your audio file (MP3, WAV, M4A, FLAC, OGG)
   - Click "Transcribe Uploaded File"

2. **Record Audio**
   - Click "Record Audio"
   - Allow microphone access
   - Record your audio
   - Click "Transcribe Recording"

3. **YouTube URL**
   - Paste a YouTube URL in the text field
   - Click "Transcribe YouTube Video"

### Command Line Interface

```bash
# Transcribe an audio file
python cli_transcriber.py audio_file.mp3

# Transcribe a YouTube video
python cli_transcriber.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Get YouTube video info
python cli_transcriber.py --info "https://www.youtube.com/watch?v=VIDEO_ID"
```

## 🛠️ Jetson Nano Deployment

This project includes specialized support for NVIDIA Jetson Nano deployment, solving CUDA memory issues by offloading AI processing to dedicated GPU hardware.

### Prerequisites for Jetson Nano

- Jetson Nano with Ubuntu 20.04+
- Direct Ethernet connection to host machine
- Internet sharing configured

### Jetson Nano Setup

1. **Network Configuration**
   ```bash
   # Configure direct Ethernet connection
   sudo nmcli connection add type ethernet ifname eth0 con-name "Host-Direct" ip4 192.168.1.101/24 ipv4.method manual connection.autoconnect yes
   sudo nmcli connection up "Host-Direct"
   ```

2. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install -y ffmpeg python3-pip
   pip3 install -r requirements.txt
   ```

3. **Run Nano-Optimized App**
   ```bash
   streamlit run app_nano.py --server.port 8501 --server.address 0.0.0.0
   ```

4. **Access from Host Machine**
   Open browser to `http://192.168.1.101:8501`

### Network Setup Documentation

For detailed network configuration instructions, see [JETSON_NANO_NETWORK_SETUP.md](JETSON_NANO_NETWORK_SETUP.md).

## 🏗️ Project Structure

```
lyrics_transcriber/
├── app.py                 # Main Streamlit web application
├── app_nano.py           # Jetson Nano optimized version
├── cli_transcriber.py    # Command-line interface
├── youtube_extractor.py  # YouTube audio extraction module
├── requirements.txt      # Python dependencies
├── setup.sh             # Installation script
├── test_installation.py # Dependency verification
├── README.md            # This file
├── JETSON_NANO_NETWORK_SETUP.md # Network configuration guide
└── .streamlit/
    └── config.toml      # Streamlit configuration
```

## 🔧 Configuration

### Model Selection

The application supports different Whisper model sizes:

- **tiny**: Fastest, least accurate
- **base**: Balanced (recommended for Jetson Nano)
- **small**: Better accuracy
- **medium**: High accuracy
- **large**: Best accuracy (requires more memory)

### Language Support

Supports 99+ languages including:
- English, Spanish, French, German, Italian
- Portuguese, Russian, Japanese, Korean, Chinese
- Auto-detection available

## 🐛 Troubleshooting

### Common Issues

1. **FFmpeg Not Found**
   ```bash
   # Ubuntu/Debian
   sudo apt install ffmpeg
   
   # macOS
   brew install ffmpeg
   
   # Windows
   # Download from https://ffmpeg.org/download.html
   ```

2. **CUDA Out of Memory**
   - Use Jetson Nano deployment
   - Select smaller model size
   - Process shorter audio segments

3. **YouTube Processing Fails**
   - Ensure internet connection
   - Check if video is publicly available
   - Verify FFmpeg installation

4. **Network Connection Issues (Jetson Nano)**
   - See [JETSON_NANO_NETWORK_SETUP.md](JETSON_NANO_NETWORK_SETUP.md)
   - Verify Ethernet cable connection
   - Check IP configuration

### Performance Optimization

- **Jetson Nano**: Use `base` model for optimal performance
- **Desktop**: Use `small` or `medium` models for better accuracy
- **Batch Processing**: Use CLI for multiple files

## 📊 Performance Benchmarks

| Platform | Model | Processing Time (1 min audio) | Memory Usage |
|----------|-------|------------------------------|--------------|
| Desktop CPU | base | ~2 minutes | ~1GB RAM |
| Desktop GPU | base | ~30 seconds | ~2GB VRAM |
| Jetson Nano | base | ~1 minute | ~1GB shared |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) for the transcription model
- [Streamlit](https://streamlit.io/) for the web framework
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for YouTube processing
- [NVIDIA Jetson](https://developer.nvidia.com/embedded/jetson-nano) for GPU acceleration

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/lyrics-transcriber/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/lyrics-transcriber/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/lyrics-transcriber/wiki)

## 🗺️ Roadmap

- [ ] Real-time transcription
- [ ] Batch processing interface
- [ ] Audio format conversion
- [ ] Cloud deployment options
- [ ] Mobile app support
- [ ] Multi-language detection
- [ ] Custom model training

---

**Made with ❤️ for music lovers and AI enthusiasts**