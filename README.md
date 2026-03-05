# YouTube Transcriber 🎬📝

A robust Python solution for transcribing YouTube videos that bypasses bot detection using browser cookies and local Whisper transcription.

## Features

- ✅ **Bypasses bot detection** using browser cookies
- ✅ **Local transcription** with faster-whisper (no API costs)
- ✅ **No Google/YouTube API required** for most videos
- ✅ **Configurable** via `.env` file
- ✅ **Command-line interface** with flexible options
- ✅ **GPU acceleration** support for faster transcription
- ✅ **Multiple fallback methods** (browser cookies, yt-dlp browser integration)

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Export cookies from your browser (IMPORTANT!)n# See SETUP.md for detailed instructions

# 3. Transcribe a video
python youtube_transcriber.py "https://www.youtube.com/watch?v=..."

# Or use browser directly
python youtube_transcriber.py "https://..." --browser firefox
```

## Why This Works

Previous attempts failed because:
- YouTube bot detection blocks yt-dlp without authentication
- Sign-in requirements prevent anonymous downloads
- Third-party APIs (Invidious, downsub) are unreliable or blocked

This solution works by:
- Using **your authenticated session** via exported cookies
- Downloading audio locally via yt-dlp
- Transcribing with **local Whisper** (no cloud API needed)

## Installation

```bash
# Clone or copy the project
cd youtube-transcriber

# Install Python dependencies
pip install -r requirements.txt

# Install system dependencies (if needed)
# Ubuntu/Debian:
sudo apt install ffmpeg

# macOS:
brew install ffmpeg

# Export YouTube cookies (see SETUP.md for details)
```

## Usage

### Basic Usage

```bash
# Basic (requires cookies exported)
python youtube_transcriber.py "https://www.youtube.com/watch?v=lXMOppp4byE"

# Save to file
python youtube_transcriber.py "https://..." -o transcript.txt

# Use specific model (better quality, slower)
python youtube_transcriber.py "https://..." --model medium
```

### Cookie Methods

#### Method 1: Browser Cookie Extraction (Easiest)
```bash
# Let yt-dlp extract cookies from your browser
python youtube_transcriber.py "https://..." --browser firefox

# Supported browsers: chrome, firefox, edge, safari, brave, opera
```

#### Method 2: Cookies File
```bash
# Export cookies.txt using browser extension (see SETUP.md)
python youtube_transcriber.py "https://..." --cookies ~/cookies.txt
```

#### Method 3: .env Configuration
```bash
# Copy and edit config
cp .env.example .env
nano .env

# Set either:
YOUTUBE_COOKIES_PATH=/path/to/cookies.txt
# OR
YOUTUBE_COOKIES_BROWSER=firefox
```

### Advanced Options

```bash
# Specify language explicitly
python youtube_transcriber.py "https://..." --language en

# Use larger model for better accuracy
python youtube_transcriber.py "https://..." --model large-v3

# Keep downloaded audio file
python youtube_transcriber.py "https://..." --keep-audio

# GPU acceleration (if available)
CUDA_VISIBLE_DEVICES=0 python youtube_transcriber.py "https://..."
```

## Model Sizes

| Model  | Speed  | Quality | VRAM Required |
|--------|--------|---------|---------------|
| tiny   | ~32x   | Basic   | ~1 GB         |
| base   | ~16x   | Good    | ~1 GB         |
| small  | ~6x    | Better  | ~2 GB         |
| medium | ~2x    | Great   | ~5 GB         |
| large  | 1x     | Best    | ~10 GB        |

**Recommended:** Start with `base`, use `small` or `medium` for important content.

## Files

| File | Description |
|------|-------------|
| `youtube_transcriber.py` | Main transcription script (Method A) |
| `youtube_transcriber_api.py` | Alternative using YouTube API (Method B) |
| `cookies_helper.py` | Helper for finding/exporting cookies |
| `requirements.txt` | Python dependencies |
| `.env.example` | Configuration template |
| `SETUP.md` | Detailed setup instructions |

## Troubleshooting

### "Sign in to confirm you're not a bot"
**Solution:** You must export cookies from a browser where you're signed into YouTube.

```bash
# Quick fix with browser
python youtube_transcriber.py "URL" --browser firefox

# Or export cookies file (see SETUP.md)
```

### "HTTP Error 403: Forbidden"
**Solution:** Cookies expired. Re-export fresh cookies from YouTube.

### Slow Transcription
```bash
# Use smaller model for speed
python youtube_transcriber.py "URL" --model tiny

# Or use GPU
CUDA_VISIBLE_DEVICES=0 python youtube_transcriber.py "URL"
```

### Missing Dependencies
```bash
pip install -r requirements.txt

# If still missing:
pip install yt-dlp faster-whisper python-dotenv
```

## Helper Scripts

```bash
# Check available browsers for cookie extraction
python cookies_helper.py --detect

# Show detailed export instructions
python cookies_helper.py --instructions

# Use API method (requires API key)
python youtube_transcriber_api.py "URL" --use-yt-dlp
```

## How It Works

1. **Download Phase:**
   - yt-dlp downloads audio using your authenticated cookies
   - Uses best available audio format
   - Converts to MP3 for processing

2. **Transcription Phase:**
   - faster-whisper loads the specified model
   - Processes audio locally (no internet required)
   - Generates clean text transcript

3. **Output:**
   - Prints transcript to console
   - Optionally saves to file
   - Cleans up temporary files

## Security Notes

- **Keep cookies.txt private** - it contains your session
- **Never commit cookies.txt** to version control
- Cookies expire and need periodic refreshing
- All processing is local - your audio/transcripts stay private

## License

MIT License - Feel free to use and modify.

## Credits

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - YouTube downloadern- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) - Transcription engine
- [OpenAI Whisper](https://github.com/openai/whisper) - Original Whisper model
