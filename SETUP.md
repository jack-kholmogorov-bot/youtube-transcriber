# YouTube Transcriber - Setup Guide

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Export cookies from your browser (see below)

# 3. Run transcription
python youtube_transcriber.py "https://www.youtube.com/watch?v=..."
```

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg python3-pip
```

**macOS:**
```bash
brew install ffmpeg yt-dlp
```

**Windows:**
- Download FFmpeg from https://ffmpeg.org/download.html
- Add to PATH

### 3. Export YouTube Cookies (IMPORTANT)

YouTube has aggressive bot detection. You MUST export cookies from a browser where you're signed into YouTube.

#### Method 1: Using Browser Extension (Recommended)

1. Install "Get cookies.txt LOCALLY" extension:
   - Chrome: https://chrome.google.com/webstore/detail/get-cookiestxt-locally/cclelndahbllnbklnjkdbejbbnnnlgml
   - Firefox: https://addons.mozilla.org/en-US/firefox/addon/cookies-txt/

2. Go to YouTube.com and sign in

3. Click the extension icon → "Export" → save as `cookies.txt`

4. Place `cookies.txt` in one of these locations:
   - Current directory (where you run the script)
   - `~/.config/youtube-transcriber/cookies.txt`
   - `~/.youtube-transcriber/cookies.txt`

#### Method 2: Using yt-dlp Browser Integration

```bash
# Let yt-dlp extract cookies from your browser
python youtube_transcriber.py "https://..." --browser firefox

# Supported browsers: chrome, chromium, firefox, edge, safari, opera, brave
```

#### Method 3: Using .env File

```bash
# Copy example
cp .env.example .env

# Edit .env file
nano .env
```

Set either:
```env
YOUTUBE_COOKIES_PATH=/path/to/your/cookies.txt
```

OR:
```env
YOUTUBE_COOKIES_BROWSER=firefox
```

## Usage Examples

### Basic Usage
```bash
python youtube_transcriber.py "https://www.youtube.com/watch?v=lXMOppp4byE"
```

### Save to File
```bash
python youtube_transcriber.py "https://..." -o transcript.txt
```

### Use Specific Model
```bash
# Larger models = better accuracy but slower
python youtube_transcriber.py "https://..." --model large
```

### Specify Language
```bash
python youtube_transcriber.py "https://..." --language en
```

### Use Cookies from Browser
```bash
python youtube_transcriber.py "https://..." --browser chrome
```

### Use Cookies File
```bash
python youtube_transcriber.py "https://..." --cookies ~/cookies.txt
```

### Keep Downloaded Audio
```bash
python youtube_transcriber.py "https://..." --keep-audio
```

## Troubleshooting

### "Sign in to confirm you're not a bot"
**Solution:** Export cookies from a browser where you're signed into YouTube. See Method 1 above.

### "HTTP Error 403: Forbidden"
**Solution:** Your cookies may have expired. Re-export fresh cookies from YouTube.

### "yt-dlp not found"
**Solution:** 
```bash
pip install yt-dlp
```

### "No module named 'faster_whisper'"
**Solution:**
```bash
pip install faster-whisper
```

### Slow Transcription
**Solution:** Use GPU acceleration (if available):
```bash
pip install ctranslate2[cuda]
CUDA_VISIBLE_DEVICES=0 python youtube_transcriber.py "https://..."
```

### Poor Transcription Quality
**Solution:** Use a larger model:
```bash
# Quality ranking: tiny < base < small < medium < large
python youtube_transcriber.py "https://..." --model large-v3
```

## Model Sizes & Speed/Memory

| Model  | Parameters | Relative Speed | Required VRAM | RAM |
|--------|-----------|----------------|---------------|-----|
| tiny   | 39 M      | ~32x           | ~1 GB         | ~2 GB |
| base   | 74 M      | ~16x           | ~1 GB         | ~2 GB |
| small  | 244 M     | ~6x            | ~2 GB         | ~4 GB |
| medium | 769 M     | ~2x            | ~5 GB         | ~8 GB |
| large  | 1550 M    | 1x             | ~10 GB        | ~16 GB |

**Recommendation:** Start with `base` model. Use `small` or `medium` for better accuracy when needed.

## Alternative: YouTube Data API

If you only need auto-generated captions (not audio transcription), you can use YouTube's official API which doesn't require cookies:

1. Get API key from https://console.cloud.google.com/
2. Enable YouTube Data API v3
3. Use:
```bash
python youtube_transcriber_api.py "https://..." --api-key YOUR_API_KEY
```

Note: Only works if the video has auto-generated or manual captions available.
