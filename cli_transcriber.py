#!/usr/bin/env python3
"""
Command-line lyrics transcriber using OpenAI Whisper
Supports local audio files and YouTube URLs
"""

import argparse
import whisper
import os
import sys
from pathlib import Path
from youtube_extractor import is_youtube_url, transcribe_youtube_video, get_youtube_info

def transcribe_file(model_path, audio_file, output_file=None, language=None):
    """Transcribe an audio file to text"""
    try:
        # Load the Whisper model
        print(f"Loading Whisper model: {model_path}")
        model = whisper.load_model(model_path)
        
        # Transcribe the audio
        print(f"Transcribing: {audio_file}")
        result = model.transcribe(audio_file, language=language)
        
        # Get the transcribed text
        text = result["text"]
        
        # Save to file if output file specified
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Transcription saved to: {output_file}")
        else:
            print("\nTranscribed Lyrics:")
            print("-" * 50)
            print(text)
            print("-" * 50)
        
        return text
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Transcribe audio files or YouTube videos to lyrics using OpenAI Whisper")
    parser.add_argument("input", help="Path to audio file or YouTube URL to transcribe")
    parser.add_argument("-m", "--model", default="base", 
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper model size (default: base)")
    parser.add_argument("-o", "--output", help="Output file path (optional)")
    parser.add_argument("-l", "--language", help="Language code (e.g., 'en', 'es', 'fr')")
    parser.add_argument("--info", action="store_true", help="Show video info for YouTube URLs")
    
    args = parser.parse_args()
    
    # Check if input is a YouTube URL
    if is_youtube_url(args.input):
        print(f"🎵 Processing YouTube URL: {args.input}")
        
        if args.info:
            try:
                print("Getting video information...")
                info = get_youtube_info(args.input)
                print(f"Title: {info['title']}")
                print(f"Duration: {info['duration']} seconds")
                print(f"Uploader: {info['uploader']}")
                print(f"Views: {info['view_count']:,}")
                if info['description']:
                    print(f"Description: {info['description']}")
            except Exception as e:
                print(f"Error getting video info: {e}")
                sys.exit(1)
        
        try:
            print("Extracting and transcribing audio...")
            text = transcribe_youtube_video(args.input, args.model, args.language)
            
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(text)
                print(f"Transcription saved to: {args.output}")
            else:
                print("\nTranscribed Lyrics:")
                print("-" * 50)
                print(text)
                print("-" * 50)
                
        except Exception as e:
            print(f"Error transcribing YouTube video: {e}")
            sys.exit(1)
    
    else:
        # Handle local audio file
        if not os.path.exists(args.input):
            print(f"Error: Audio file '{args.input}' not found")
            sys.exit(1)
        
        # Transcribe the file
        transcribe_file(args.model, args.input, args.output, args.language)

if __name__ == "__main__":
    main()
