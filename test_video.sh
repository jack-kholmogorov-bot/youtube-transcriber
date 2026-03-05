#!/bin/bash
# Test script for YouTube Transcriber
# Usage: ./test_video.sh "YOUTUBE_URL"

VIDEO_URL="${1:-https://www.youtube.com/watch?v=lXMOppp4byE}"

echo "==================================="
echo "YouTube Transcriber - Test Script"
echo "==================================="
echo ""
echo "Testing with URL: $VIDEO_URL"
echo ""

# Check dependencies
echo "[1/4] Checking dependencies..."
python3 -c "import yt_dlp" 2>/dev/null && echo "  ✓ yt-dlp installed" || echo "  ✗ yt-dlp missing: pip install yt-dlp"
python3 -c "import faster_whisper" 2>/dev/null && echo "  ✓ faster-whisper installed" || echo "  ✗ faster-whisper missing: pip install faster-whisper"
python3 -c "import dotenv" 2>/dev/null && echo "  ✓ python-dotenv installed" || echo "  ✗ python-dotenv missing: pip install python-dotenv"
echo ""

# Check for cookies
echo "[2/4] Checking for cookies..."
if [ -f "cookies.txt" ]; then
    echo "  ✓ cookies.txt found"
    COOKIE_OPT="--cookies cookies.txt"
elif [ -f "$HOME/.config/youtube-transcriber/cookies.txt" ]; then
    echo "  ✓ cookies.txt found in config dir"
    COOKIE_OPT="--cookies $HOME/.config/youtube-transcriber/cookies.txt"
else
    echo "  ⚠ No cookies.txt found. Will try browser extraction."
    echo "    Export cookies using browser extension (see SETUP.md)"
    COOKIE_OPT="--browser firefox"
fi
echo ""

# Download test
echo "[3/4] Testing download (with tiny model for speed)..."
echo ""

python3 youtube_transcriber.py "$VIDEO_URL" \
    --model tiny \
    $COOKIE_OPT \
    --output test_output.txt 2>&1 | tee test_log.txt

EXIT_CODE=${PIPESTATUS[0]}

echo ""
echo "[4/4] Results:"
if [ $EXIT_CODE -eq 0 ] && [ -f "test_output.txt" ]; then
    echo "  ✓ SUCCESS! Transcript saved to test_output.txt"
    echo ""
    echo "Preview:"
    echo "--------"
    head -c 500 test_output.txt
    echo "..."
    echo "--------"
else
    echo "  ✗ FAILED. See test_log.txt for details."
    echo ""
    echo "Common fixes:"
    echo "  1. Export fresh cookies from YouTube (see SETUP.md)"
    echo "  2. Try a different browser: --browser chrome"
    echo "  3. Check test_log.txt for specific errors"
fi

echo ""
echo "==================================="
