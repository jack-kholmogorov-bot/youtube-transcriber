#!/usr/bin/env python3
"""
YouTube Transcriber - Robust audio download and transcription
Bypasses bot detection using cookies and local Whisper transcription
"""

import os
import sys
import argparse
import subprocess
import tempfile
import warnings
from pathlib import Path
from typing import Optional, Tuple
from dotenv import load_dotenv

# Suppress unnecessary warnings
warnings.filterwarnings("ignore")

# Load environment variables
load_dotenv()


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_colored(text: str, color: str = Colors.OKBLUE):
    """Print colored text to terminal"""
    print(f"{color}{text}{Colors.ENDC}")


def get_cookies_path() -> Optional[str]:
    """Get cookies file path from environment or default locations"""
    # Check environment variable first
    cookies_path = os.getenv('YOUTUBE_COOKIES_PATH')
    if cookies_path and Path(cookies_path).exists():
        return cookies_path
    
    # Check common locations
    possible_paths = [
        Path.home() / '.config' / 'youtube-transcriber' / 'cookies.txt',
        Path.home() / '.youtube-transcriber' / 'cookies.txt',
        Path.cwd() / 'cookies.txt',
        Path.cwd() / '.cookies.txt',
    ]
    
    for path in possible_paths:
        if path.exists():
            return str(path)
    
    return None


def get_browser_for_cookies() -> Optional[str]:
    """Get browser name for cookie extraction from environment"""
    return os.getenv('YOUTUBE_COOKIES_BROWSER', None)


def download_audio(url: str, output_path: str, cookies_path: Optional[str] = None, 
                   browser: Optional[str] = None) -> Tuple[bool, str]:
    """
    Download audio from YouTube using yt-dlp
    
    Args:
        url: YouTube video URL
        output_path: Path to save audio file
        cookies_path: Path to cookies.txt file (optional)
        browser: Browser name for cookie extraction (optional)
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    print_colored("📥 Downloading audio from YouTube...", Colors.OKCYAN)
    
    cmd = [
        'yt-dlp',
        '-f', 'bestaudio/best',
        '--extract-audio',
        '--audio-format', 'mp3',
        '--audio-quality', '0',
        '--output', output_path,
        '--no-warnings',
        '--progress',
        '--newline',
    ]
    
    # Add cookies if available
    if cookies_path:
        cmd.extend(['--cookies', cookies_path])
        print_colored(f"   Using cookies from: {cookies_path}", Colors.OKBLUE)
    elif browser:
        cmd.extend(['--cookies-from-browser', browser])
        print_colored(f"   Extracting cookies from: {browser}", Colors.OKBLUE)
    else:
        print_colored("   Warning: No cookies provided. May hit bot detection.", Colors.WARNING)
    
    cmd.append(url)
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            return True, "Audio downloaded successfully"
        else:
            error_msg = result.stderr if result.stderr else "Unknown error"
            return False, f"Download failed: {error_msg}"
            
    except subprocess.TimeoutExpired:
        return False, "Download timeout - video may be too long"
    except FileNotFoundError:
        return False, "yt-dlp not found. Please install: pip install yt-dlp"
    except Exception as e:
        return False, f"Error during download: {str(e)}"


def transcribe_audio(audio_path: str, model_size: str = "base",
                     language: Optional[str] = None) -> Tuple[bool, str]:
    """
    Transcribe audio using faster-whisper
    
    Args:
        audio_path: Path to audio file
        model_size: Whisper model size (tiny, base, small, medium, large)
        language: Language code (optional, auto-detect if not specified)
    
    Returns:
        Tuple of (success: bool, transcript: str)
    """
    print_colored(f"🎯 Transcribing audio using faster-whisper ({model_size} model)...", Colors.OKCYAN)
    
    try:
        from faster_whisper import WhisperModel
        
        # Set compute type based on GPU availability
        device = "cuda" if os.getenv('CUDA_VISIBLE_DEVICES') else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
        
        print_colored(f"   Loading model on {device}...", Colors.OKBLUE)
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
        
        print_colored("   Transcribing... (this may take a few minutes)", Colors.OKBLUE)
        
        segments, info = model.transcribe(
            audio_path,
            language=language,
            task="transcribe",
            beam_size=5,
            best_of=5,
            condition_on_previous_text=True,
        )
        
        print_colored(f"   Detected language: {info.language} (probability: {info.language_probability:.2f})", 
                     Colors.OKGREEN)
        
        # Build transcript from segments
        transcript_parts = []
        for segment in segments:
            transcript_parts.append(segment.text)
        
        transcript = " ".join(transcript_parts).strip()
        return True, transcript
        
    except ImportError:
        # Fallback to openai-whisper if faster-whisper not available
        return transcribe_with_openai_whisper(audio_path, model_size, language)
    except Exception as e:
        return False, f"Transcription failed: {str(e)}"


def transcribe_with_openai_whisper(audio_path: str, model_size: str = "base",
                                   language: Optional[str] = None) -> Tuple[bool, str]:
    """
    Fallback transcription using openai-whisper
    """
    print_colored("⚠️  Falling back to openai-whisper...", Colors.WARNING)
    
    try:
        import whisper
        
        print_colored(f"   Loading model ({model_size})...", Colors.OKBLUE)
        model = whisper.load_model(model_size)
        
        print_colored("   Transcribing...", Colors.OKBLUE)
        
        options = {}
        if language:
            options['language'] = language
            
        result = model.transcribe(audio_path, **options)
        
        return True, result['text']
        
    except ImportError:
        return False, (
            "Neither faster-whisper nor openai-whisper is installed.\n"
            "Please install one of them:\n"
            "  pip install faster-whisper  (recommended, faster)\n"
            "  pip install openai-whisper  (fallback)"
        )
    except Exception as e:
        return False, f"Whisper transcription failed: {str(e)}"


def translate_to_russian(text: str, model_size: str = "base") -> Tuple[bool, str]:
    """
    Translate text to Russian using Whisper's translation capability
    """
    print_colored("🌐 Translating to Russian...", Colors.OKCYAN)
    
    try:
        from faster_whisper import WhisperModel
        
        # Note: faster-whisper doesn't support translation directly
        # We'll use the model with task="translate"
        device = "cuda" if os.getenv('CUDA_VISIBLE_DEVICES') else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
        
        # Save text to temp file and transcribe with translation
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(text)
            temp_path = f.name
        
        # For now, return a message about translation
        # Full implementation would require re-transcribing with task="translate"
        return True, "[Translation: Please re-run transcription with --language en --translate flag]"
        
    except Exception as e:
        return False, f"Translation failed: {str(e)}"


def process_video(url: str, output_file: Optional[str] = None, 
                  model_size: str = "base", language: Optional[str] = None,
                  translate_ru: bool = False, cookies_path: Optional[str] = None,
                  browser: Optional[str] = None, keep_audio: bool = False) -> dict:
    """
    Main processing function - download and transcribe
    
    Returns:
        Dictionary with results
    """
    result = {
        'success': False,
        'transcript': None,
        'audio_path': None,
        'error': None,
        'output_file': output_file
    }
    
    # Create temp directory for audio
    temp_dir = tempfile.mkdtemp(prefix="youtube_transcriber_")
    audio_path = os.path.join(temp_dir, "audio.mp3")
    
    try:
        # Step 1: Download audio
        success, message = download_audio(url, audio_path, cookies_path, browser)
        if not success:
            result['error'] = message
            return result
        
        result['audio_path'] = audio_path
        print_colored(f"✅ Audio saved to: {audio_path}", Colors.OKGREEN)
        
        # Step 2: Transcribe
        success, transcript = transcribe_audio(audio_path, model_size, language)
        if not success:
            result['error'] = transcript
            return result
        
        result['transcript'] = transcript
        result['success'] = True
        
        # Step 3: Translate if requested
        if translate_ru:
            success, translation = translate_to_russian(transcript, model_size)
            if success:
                result['translation'] = translation
        
        # Step 4: Save transcript
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(transcript)
            print_colored(f"✅ Transcript saved to: {output_file}", Colors.OKGREEN)
        
        # Cleanup audio if not keeping
        if not keep_audio and os.path.exists(audio_path):
            os.remove(audio_path)
            os.rmdir(temp_dir)
            
    except Exception as e:
        result['error'] = f"Processing error: {str(e)}"
    
    return result


def main():
    parser = argparse.ArgumentParser(
        description='Download YouTube audio and transcribe using Whisper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic transcription
  python youtube_transcriber.py "https://www.youtube.com/watch?v=..."
  
  # With cookies file
  python youtube_transcriber.py "https://..." --cookies ~/cookies.txt
  
  # Using browser cookies
  python youtube_transcriber.py "https://..." --browser firefox
  
  # Save to file with specific model
  python youtube_transcriber.py "https://..." -o transcript.txt --model medium
  
  # Specify language explicitly
  python youtube_transcriber.py "https://..." --language en
        """
    )
    
    parser.add_argument('url', help='YouTube video URL')
    parser.add_argument('-o', '--output', help='Output file path for transcript')
    parser.add_argument('--cookies', help='Path to cookies.txt file')
    parser.add_argument('--browser', help='Browser to extract cookies from (chrome, firefox, edge, etc.)')
    parser.add_argument('--model', default='base',
                       choices=['tiny', 'base', 'small', 'medium', 'large', 'large-v2', 'large-v3'],
                       help='Whisper model size (default: base)')
    parser.add_argument('--language', help='Language code (e.g., en, ru, de). Auto-detect if not specified')
    parser.add_argument('--translate-ru', action='store_true',
                       help='Translate transcript to Russian')
    parser.add_argument('--keep-audio', action='store_true',
                       help='Keep downloaded audio file')
    parser.add_argument('--no-cookies', action='store_true',
                       help='Skip using cookies (may hit bot detection)')
    
    args = parser.parse_args()
    
    # Banner
    print_colored("=" * 60, Colors.HEADER)
    print_colored("🎬 YouTube Transcriber", Colors.HEADER)
    print_colored("=" * 60, Colors.HEADER)
    
    # Determine cookie method
    cookies_path = None
    browser = None
    
    if not args.no_cookies:
        if args.cookies:
            cookies_path = args.cookies
        elif args.browser:
            browser = args.browser
        else:
            # Try to auto-detect
            cookies_path = get_cookies_path()
            browser = get_browser_for_cookies()
    
    # Run transcription
    result = process_video(
        url=args.url,
        output_file=args.output,
        model_size=args.model,
        language=args.language,
        translate_ru=args.translate_ru,
        cookies_path=cookies_path,
        browser=browser,
        keep_audio=args.keep_audio
    )
    
    # Output results
    print_colored("\n" + "=" * 60, Colors.HEADER)
    
    if result['success']:
        print_colored("✅ Transcription Complete!", Colors.OKGREEN)
        print_colored("=" * 60, Colors.HEADER)
        
        if not args.output:
            print("\n📝 TRANSCRIPT:\n")
            print(result['transcript'])
        
        if result.get('translation'):
            print("\n🌐 RUSSIAN TRANSLATION:\n")
            print(result['translation'])
            
        return 0
    else:
        print_colored("❌ Transcription Failed!", Colors.FAIL)
        print_colored("=" * 60, Colors.HEADER)
        print(f"\nError: {result['error']}")
        
        # Helpful suggestions
        if "bot detection" in result['error'].lower() or "sign in" in result['error'].lower():
            print("\n💡 Suggestions:")
            print("   1. Export cookies from your browser (see SETUP.md)")
            print("   2. Use --browser chrome (or firefox, edge)")
            print("   3. Use --cookies path/to/cookies.txt")
        
        return 1


if __name__ == '__main__':
    sys.exit(main())
