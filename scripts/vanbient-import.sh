#!/bin/bash

# vanbient-import.sh - Import Zoom H6E audio recordings to Dropbox
# Automatically organizes WAV files by recording date
# Usage: ./scripts/vanbient-import.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Configuration
DROPBOX_BASE="$HOME/Dropbox/Vanbient"
SD_PATH="/Volumes/ZOOM_H6E"

# Function to print colored messages
print_msg() {
    local color=$1
    local msg=$2
    echo -e "${color}${msg}${NC}"
}

# Check if Zoom H6E is mounted
if [ ! -d "$SD_PATH" ]; then
    print_msg $RED "Error: Zoom H6E not found at $SD_PATH!"
    print_msg $NC "Make sure the SD card is inserted and mounted."
    exit 1
fi

print_msg $CYAN "========================================="
print_msg $CYAN "  Vanbient Audio Import (Zoom H6E)"
print_msg $CYAN "========================================="

# Find all session folders (format: YYMMDD_HHMMSS)
SESSION_DIRS=$(find "$SD_PATH" -maxdepth 1 -type d -name "[0-9][0-9][0-9][0-9][0-9][0-9]_[0-9][0-9][0-9][0-9][0-9][0-9]" 2>/dev/null | sort)

if [ -z "$SESSION_DIRS" ]; then
    print_msg $RED "No recording sessions found on Zoom H6E!"
    exit 1
fi

# Get unique dates from session folders
UNIQUE_DATES=""
TOTAL_FILES=0
TOTAL_SIZE=0

for dir in $SESSION_DIRS; do
    folder_name=$(basename "$dir")
    date_prefix=${folder_name:0:6}  # YYMMDD
    yy=${date_prefix:0:2}
    mm=${date_prefix:2:2}
    dd=${date_prefix:4:2}
    full_date="20${yy}-${mm}-${dd}"

    # Add to unique dates list
    echo "$full_date" >> /tmp/vanbient_dates_$$
done

DATES=$(sort -u /tmp/vanbient_dates_$$)
rm -f /tmp/vanbient_dates_$$
DATE_COUNT=$(echo "$DATES" | wc -l | tr -d ' ')

# Display summary per date
print_msg $GREEN "\nFound recordings from $DATE_COUNT date(s):"

for date in $DATES; do
    # Extract YYMMDD for matching
    yy=${date:2:2}
    mm=${date:5:2}
    dd=${date:8:2}
    date_prefix="${yy}${mm}${dd}"

    sessions=0
    files=0
    size=0

    for dir in $SESSION_DIRS; do
        folder_name=$(basename "$dir")
        if [[ "$folder_name" == ${date_prefix}_* ]]; then
            sessions=$((sessions + 1))
            wav_count=$(find "$dir" -maxdepth 1 -name "*.WAV" 2>/dev/null | wc -l | tr -d ' ')
            wav_size=$(find "$dir" -maxdepth 1 -name "*.WAV" -exec stat -f%z {} + 2>/dev/null | awk '{s+=$1} END {print s+0}')
            files=$((files + wav_count))
            size=$((size + wav_size))
        fi
    done

    size_mb=$((size / 1048576))
    TOTAL_FILES=$((TOTAL_FILES + files))
    TOTAL_SIZE=$((TOTAL_SIZE + size))
    print_msg $NC "  $date: $sessions session(s), $files WAV files (~${size_mb}MB)"
done

total_mb=$((TOTAL_SIZE / 1048576))
print_msg $BLUE "\nTotal: $TOTAL_FILES WAV files (~${total_mb}MB)"

# Confirm import
echo ""
read -p "$(echo -e ${YELLOW}"Import all audio to Dropbox? [Y/n] "${NC})" -n 1 -r
echo ""

if [[ $REPLY =~ ^[Nn]$ ]]; then
    print_msg $YELLOW "Import cancelled."
    exit 0
fi

# Import files by date
print_msg $BLUE "\nStarting import..."

for date in $DATES; do
    dest_dir="$DROPBOX_BASE/$date/AUDIO"
    mkdir -p "$dest_dir"

    # Extract YYMMDD from date for matching
    yy=${date:2:2}
    mm=${date:5:2}
    dd=${date:8:2}
    date_prefix="${yy}${mm}${dd}"

    print_msg $CYAN "\n--- $date ---"

    copied=0
    for dir in $SESSION_DIRS; do
        folder_name=$(basename "$dir")
        if [[ "$folder_name" == ${date_prefix}_* ]]; then
            # Copy WAV files from this session
            for wav in "$dir"/*.WAV; do
                [ -f "$wav" ] || continue
                filename=$(basename "$wav")
                print_msg $NC "  Copying $filename..."
                cp "$wav" "$dest_dir/"
                copied=$((copied + 1))
            done
        fi
    done

    print_msg $GREEN "  -> $copied files copied to $dest_dir"
done

# Verify backup by comparing file counts and sizes
print_msg $BLUE "\nVerifying backup..."

VERIFY_OK=true
for date in $DATES; do
    yy=${date:2:2}
    mm=${date:5:2}
    dd=${date:8:2}
    date_prefix="${yy}${mm}${dd}"

    dest_dir="$DROPBOX_BASE/$date/AUDIO"
    src_count=0
    src_size=0
    dest_count=0
    dest_size=0

    for dir in $SESSION_DIRS; do
        folder_name=$(basename "$dir")
        if [[ "$folder_name" == ${date_prefix}_* ]]; then
            count=$(find "$dir" -maxdepth 1 -name "*.WAV" 2>/dev/null | wc -l | tr -d ' ')
            size=$(find "$dir" -maxdepth 1 -name "*.WAV" -exec stat -f%z {} + 2>/dev/null | awk '{s+=$1} END {print s+0}')
            src_count=$((src_count + count))
            src_size=$((src_size + size))
        fi
    done

    dest_count=$(find "$dest_dir" -maxdepth 1 -name "*.WAV" 2>/dev/null | wc -l | tr -d ' ')
    dest_size=$(find "$dest_dir" -maxdepth 1 -name "*.WAV" -exec stat -f%z {} + 2>/dev/null | awk '{s+=$1} END {print s+0}')

    if [ "$src_count" -eq "$dest_count" ] && [ "$src_size" -eq "$dest_size" ]; then
        print_msg $GREEN "  $date: OK ($dest_count files, sizes match)"
    else
        print_msg $RED "  $date: MISMATCH! Source: $src_count files ($src_size bytes) vs Dest: $dest_count files ($dest_size bytes)"
        VERIFY_OK=false
    fi
done

# Final summary
print_msg $GREEN "\n========================================="
print_msg $GREEN "  IMPORT COMPLETE!"
print_msg $GREEN "========================================="
print_msg $NC "\nFiles imported to:"
for date in $DATES; do
    file_count=$(find "$DROPBOX_BASE/$date/AUDIO" -name "*.WAV" 2>/dev/null | wc -l | tr -d ' ')
    print_msg $NC "  $DROPBOX_BASE/$date/AUDIO/ ($file_count files)"
done

# Offer SD card cleanup if backup verified
if [ "$VERIFY_OK" = true ]; then
    echo ""
    print_msg $GREEN "Backup verified - all files match source."
    echo ""
    read -p "$(echo -e ${YELLOW}"Wipe session folders from Zoom H6E SD card? [y/N] "${NC})" -n 1 -r
    echo ""

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_msg $BLUE "\nCleaning SD card..."
        for dir in $SESSION_DIRS; do
            folder_name=$(basename "$dir")
            print_msg $NC "  Removing $folder_name/"
            rm -rf "$dir"
        done
        # Also clean TRASH folder if present
        if [ -d "$SD_PATH/TRASH" ]; then
            trash_count=$(find "$SD_PATH/TRASH" -type f 2>/dev/null | wc -l | tr -d ' ')
            if [ "$trash_count" -gt 0 ]; then
                print_msg $NC "  Emptying TRASH/ ($trash_count files)"
                rm -rf "$SD_PATH/TRASH"/*
            fi
        fi
        print_msg $GREEN "\nSD card wiped! Ready for next recording session."
    else
        print_msg $YELLOW "\nSD card left as-is."
        print_msg $NC "You can format it manually when ready."
    fi
else
    print_msg $RED "\nBackup verification FAILED - SD card will NOT be wiped."
    print_msg $NC "Check the mismatched files above and re-run the import."
fi
