#!/bin/bash

# Create reversed versions of all videos in a folder
# Scales to 1080p during reverse to reduce memory usage
# Usage: ./create-reverse-clips.sh [folder]

FOLDER="${1:-$(pwd)}"
RESOLUTION="1920:1080"  # Scale to 1080p to reduce memory

cd "$FOLDER" || exit 1

echo "Creating reversed clips in: $FOLDER"
echo "(Scaling to 1080p for memory efficiency)"
echo ""

shopt -s nullglob
for video in *.MP4 *.mp4; do
    [ -f "$video" ] || continue

    basename="${video%.*}"
    ext="${video##*.}"
    output="${basename}_reverse.${ext}"

    # Skip if already a reverse file
    if [[ "$basename" == *_reverse ]]; then
        continue
    fi

    # Skip if output exists and has size > 0
    if [ -f "$output" ] && [ -s "$output" ]; then
        echo "Skipping (exists): $output"
        continue
    fi

    # Remove any 0-byte failed files
    [ -f "$output" ] && rm "$output"

    echo "Reversing: $video"

    # Scale to 1080p and reverse (much less memory than 4K reverse)
    ffmpeg -y -i "$video" \
        -vf "scale=${RESOLUTION}:force_original_aspect_ratio=decrease,pad=${RESOLUTION}:(ow-iw)/2:(oh-ih)/2,reverse" \
        -af areverse \
        -c:v libx264 -preset fast -crf 18 \
        -c:a aac -b:a 192k \
        "$output" 2>/dev/null

    if [ -f "$output" ] && [ -s "$output" ]; then
        size=$(du -h "$output" | cut -f1)
        echo "  ✓ Created: $output ($size)"
    else
        echo "  ✗ Failed: $output"
        [ -f "$output" ] && rm "$output"
    fi
done

echo ""
echo "=== Reversed Clips Created ==="
ls -lh *_reverse.* 2>/dev/null | awk '{print $9, $5}' || echo "No reversed clips found"
