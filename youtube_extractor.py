import yt_dlp
import tempfile
import os
import whisper
from pathlib import Path

# Set FFmpeg path - use system FFmpeg if available, fallback to static binary
import shutil

# Try to find system FFmpeg first
system_ffmpeg = shutil.which('ffmpeg')
system_ffprobe = shutil.which('ffprobe')

if system_ffmpeg and system_ffprobe:
    FFMPEG_PATH = system_ffmpeg
    FFPROBE_PATH = system_ffprobe
    print(f"Using system FFmpeg: {FFMPEG_PATH}")
else:
    # Fallback to static binary
    FFMPEG_PATH = os.path.join(os.path.dirname(__file__), 'ffmpeg-7.0.2-amd64-static', 'ffmpeg')
    FFPROBE_PATH = os.path.join(os.path.dirname(__file__), 'ffmpeg-7.0.2-amd64-static', 'ffprobe')
    print(f"Using static FFmpeg: {FFMPEG_PATH}")

def extract_audio_from_youtube(url, output_dir=None):
    """
    Extract audio from YouTube URL and return the path to the audio file
    
    Args:
        url (str): YouTube URL
        output_dir (str): Directory to save the audio file (optional)
    
    Returns:
        str: Path to the extracted audio file
    """
    if output_dir is None:
        output_dir = tempfile.mkdtemp()
    
    # Configure yt-dlp options
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'extractaudio': True,
        'audioformat': 'wav',
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
                'ffmpeg_location': os.path.dirname(FFMPEG_PATH) if system_ffmpeg else os.path.dirname(FFMPEG_PATH),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info first to get the title
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'unknown')
            
            # Download the audio
            ydl.download([url])
            
            # Find the downloaded file
            for file in os.listdir(output_dir):
                if file.endswith(('.wav', '.mp3', '.m4a', '.webm', '.ogg')):
                    return os.path.join(output_dir, file)
            
            raise Exception("Audio file not found after download")
            
    except Exception as e:
        raise Exception(f"Failed to extract audio from YouTube: {str(e)}")

def get_youtube_info(url):
    """
    Get information about a YouTube video
    
    Args:
        url (str): YouTube URL
    
    Returns:
        dict: Video information including title, duration, etc.
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title', 'Unknown'),
                'duration': info.get('duration', 0),
                'uploader': info.get('uploader', 'Unknown'),
                'view_count': info.get('view_count', 0),
                'description': info.get('description', '')[:200] + '...' if info.get('description') else ''
            }
    except Exception as e:
        raise Exception(f"Failed to get YouTube info: {str(e)}")

def transcribe_youtube_video(url, model_size="base", language=None):
    """
    Transcribe a YouTube video directly
    
    Args:
        url (str): YouTube URL
        model_size (str): Whisper model size
        language (str): Language code for transcription
    
    Returns:
        str: Transcribed text
    """
    try:
        # Extract audio
        audio_file = extract_audio_from_youtube(url)
        
        # Load Whisper model
        model = whisper.load_model(model_size)
        
        # Transcribe
        result = model.transcribe(audio_file, language=language)
        
        # Clean up temporary file
        try:
            os.unlink(audio_file)
            os.rmdir(os.path.dirname(audio_file))
        except:
            pass
        
        return result["text"]
        
    except Exception as e:
        raise Exception(f"Failed to transcribe YouTube video: {str(e)}")

def is_youtube_url(url):
    """
    Check if the URL is a valid YouTube URL
    
    Args:
        url (str): URL to check
    
    Returns:
        bool: True if it's a YouTube URL
    """
    youtube_domains = [
        'youtube.com',
        'www.youtube.com',
        'youtu.be',
        'm.youtube.com',
        'music.youtube.com'
    ]
    
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        return any(domain in parsed.netloc for domain in youtube_domains)
    except:
        return False
