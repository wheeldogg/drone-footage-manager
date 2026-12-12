#!/bin/bash

# extract-short-clips.sh - Extract YouTube Short and Instagram clips from edited video
# Outputs vertical 9:16 for YouTube Shorts and horizontal 16:9 for Instagram
# Usage: ./extract-short-clips.sh --video /path/to/video.mov --start 45

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Defaults
DURATION=60
FADE=3
FORMATS="all"
OUTPUT_DIR=""

# Function to print colored messages
print_msg() {
    local color=$1
    local msg=$2
    echo -e "${color}${msg}${NC}"
}

# Function to show usage
usage() {
    echo "Usage: $0 --video <path> --start <time> [options]"
    echo ""
    echo "Extract YouTube Short (vertical) and Instagram (horizontal) clips from a video."
    echo ""
    echo "Required arguments:"
    echo "  -v, --video     Source video path"
    echo "  -s, --start     Start time in seconds or MM:SS format"
    echo ""
    echo "Optional arguments:"
    echo "  -d, --duration  Clip duration in seconds (default: 60)"
    echo "  -o, --output    Output directory (default: same as video)"
    echo "  -f, --fade      Audio fade-out duration in seconds (default: 3)"
    echo "  --formats       Output formats: youtube, instagram, or all (default: all)"
    echo "  -h, --help      Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 --video final_video.mov --start 45"
    echo "  $0 --video final_video.mov --start 1:30 --duration 30"
    echo "  $0 -v video.mov -s 90 -d 45 --formats youtube"
    exit 1
}

# Function to convert MM:SS to seconds
time_to_seconds() {
    local time_str="$1"
    if [[ "$time_str" =~ ^([0-9]+):([0-9]+)$ ]]; then
        local minutes="${BASH_REMATCH[1]}"
        local seconds="${BASH_REMATCH[2]}"
        echo $((minutes * 60 + seconds))
    elif [[ "$time_str" =~ ^[0-9]+$ ]]; then
        echo "$time_str"
    else
        print_msg $RED "Error: Invalid time format '$time_str'. Use seconds or MM:SS format."
        exit 1
    fi
}

# Function to format seconds as MM:SS
seconds_to_time() {
    local secs=$1
    printf "%d:%02d" $((secs / 60)) $((secs % 60))
}

# Function to get file size in human-readable format
get_file_size() {
    local file="$1"
    if [[ -f "$file" ]]; then
        ls -lh "$file" | awk '{print $5}'
    else
        echo "N/A"
    fi
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -v|--video)
            VIDEO="$2"
            shift 2
            ;;
        -s|--start)
            START_INPUT="$2"
            shift 2
            ;;
        -d|--duration)
            DURATION="$2"
            shift 2
            ;;
        -o|--output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        -f|--fade)
            FADE="$2"
            shift 2
            ;;
        --formats)
            FORMATS="$2"
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        *)
            print_msg $RED "Error: Unknown option $1"
            usage
            ;;
    esac
done

# Validate required arguments
if [[ -z "$VIDEO" ]]; then
    print_msg $RED "Error: --video is required"
    usage
fi

if [[ -z "$START_INPUT" ]]; then
    print_msg $RED "Error: --start is required"
    usage
fi

# Convert start time to seconds
START=$(time_to_seconds "$START_INPUT")

# Validate video file exists
if [[ ! -f "$VIDEO" ]]; then
    print_msg $RED "Error: Video file not found: $VIDEO"
    exit 1
fi

# Check for ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    print_msg $RED "Error: ffmpeg is not installed"
    print_msg $YELLOW "Install with: brew install ffmpeg"
    exit 1
fi

# Validate formats
if [[ "$FORMATS" != "youtube" && "$FORMATS" != "instagram" && "$FORMATS" != "all" ]]; then
    print_msg $RED "Error: Invalid format '$FORMATS'. Use youtube, instagram, or all."
    exit 1
fi

# Set output directory
if [[ -z "$OUTPUT_DIR" ]]; then
    OUTPUT_DIR="$(dirname "$VIDEO")"
fi

# Create output directory if needed
mkdir -p "$OUTPUT_DIR"

# Get base name without extension
BASENAME=$(basename "$VIDEO")
NAME="${BASENAME%.*}"

# Calculate fade start time
FADE_START=$((DURATION - FADE))

# Output file paths
YOUTUBE_OUTPUT="$OUTPUT_DIR/${NAME}_youtube_short.mp4"
INSTAGRAM_OUTPUT="$OUTPUT_DIR/${NAME}_instagram.mp4"

# Print header
print_msg $CYAN "========================================="
print_msg $CYAN "Short-Form Content Extractor"
print_msg $CYAN "========================================="
echo ""
print_msg $BLUE "Source video: $VIDEO"
print_msg $BLUE "Start time:   $(seconds_to_time $START) ($START seconds)"
print_msg $BLUE "Duration:     ${DURATION}s"
print_msg $BLUE "Audio fade:   ${FADE}s (starts at ${FADE_START}s)"
print_msg $BLUE "Output dir:   $OUTPUT_DIR"
print_msg $BLUE "Formats:      $FORMATS"
echo ""

# Process YouTube Short (vertical 9:16)
if [[ "$FORMATS" == "youtube" || "$FORMATS" == "all" ]]; then
    print_msg $YELLOW "Creating YouTube Short (1080x1920 vertical)..."

    ffmpeg -y -ss "$START" -i "$VIDEO" -t "$DURATION" \
        -vf "crop=ih*9/16:ih,scale=1080:1920,setsar=1" \
        -af "afade=t=out:st=$FADE_START:d=$FADE" \
        -c:v libx264 -preset fast -crf 23 -c:a aac -b:a 192k \
        "$YOUTUBE_OUTPUT" 2>&1 | grep -E "^(frame|fps|size|time|bitrate|speed)" || true

    if [[ -f "$YOUTUBE_OUTPUT" ]]; then
        print_msg $GREEN "  Created: $YOUTUBE_OUTPUT"
    else
        print_msg $RED "  Failed to create YouTube Short"
    fi
    echo ""
fi

# Process Instagram clip (horizontal 16:9)
if [[ "$FORMATS" == "instagram" || "$FORMATS" == "all" ]]; then
    print_msg $YELLOW "Creating Instagram clip (1920x1080 horizontal)..."

    ffmpeg -y -ss "$START" -i "$VIDEO" -t "$DURATION" \
        -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1" \
        -af "afade=t=out:st=$FADE_START:d=$FADE" \
        -c:v libx264 -preset fast -crf 23 -c:a aac -b:a 192k \
        "$INSTAGRAM_OUTPUT" 2>&1 | grep -E "^(frame|fps|size|time|bitrate|speed)" || true

    if [[ -f "$INSTAGRAM_OUTPUT" ]]; then
        print_msg $GREEN "  Created: $INSTAGRAM_OUTPUT"
    else
        print_msg $RED "  Failed to create Instagram clip"
    fi
    echo ""
fi

# Print summary
print_msg $CYAN "========================================="
print_msg $GREEN "EXTRACTION COMPLETE!"
print_msg $CYAN "========================================="
echo ""

print_msg $BLUE "Output files:"
if [[ "$FORMATS" == "youtube" || "$FORMATS" == "all" ]]; then
    if [[ -f "$YOUTUBE_OUTPUT" ]]; then
        SIZE=$(get_file_size "$YOUTUBE_OUTPUT")
        print_msg $NC "  YouTube Short: $YOUTUBE_OUTPUT ($SIZE)"
    fi
fi

if [[ "$FORMATS" == "instagram" || "$FORMATS" == "all" ]]; then
    if [[ -f "$INSTAGRAM_OUTPUT" ]]; then
        SIZE=$(get_file_size "$INSTAGRAM_OUTPUT")
        print_msg $NC "  Instagram:     $INSTAGRAM_OUTPUT ($SIZE)"
    fi
fi

echo ""
print_msg $YELLOW "Verify with:"
if [[ "$FORMATS" == "youtube" || "$FORMATS" == "all" ]] && [[ -f "$YOUTUBE_OUTPUT" ]]; then
    print_msg $NC "  ffprobe -v error -select_streams v:0 -show_entries stream=width,height \"$YOUTUBE_OUTPUT\""
fi
if [[ "$FORMATS" == "instagram" || "$FORMATS" == "all" ]] && [[ -f "$INSTAGRAM_OUTPUT" ]]; then
    print_msg $NC "  ffprobe -v error -select_streams v:0 -show_entries stream=width,height \"$INSTAGRAM_OUTPUT\""
fi
