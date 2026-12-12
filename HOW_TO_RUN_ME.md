# 🚁 Drone Footage Manager - Quick Start Guide

## 📋 Quick Summary
This system imports DJI drone footage from SD cards to Dropbox with automatic organization, backup verification, and safe cleanup. It also creates multi-platform videos for YouTube and Instagram.

---

## 🎯 STREAMLINED VIDEO CREATION WORKFLOW

**The complete process from flying to upload:**

### Step 1: Import Footage
```bash
cd ~/Documents/workspace/projects/drone-footage-manager
./scripts/drone-import-smart.sh
# Wait for Dropbox sync (check menu bar icon → "Up to date")
```

### Step 2: Curate Your Content
```bash
cd ~/Dropbox/DroneFootage/2026/MM-Month/YOUR_PROJECT/

# Folders are auto-created:
# VIDEO/RAW/       - All original videos
# VIDEO/SELECTED/  - Copy your best clips here
# PHOTOS/RAW/      - All original photos
# PHOTOS/SELECTED/ - Copy your best photos here
# PHOTOS/INSTAGRAM/- Photos for Instagram (subset of SELECTED)
# MUSIC/           - Add your music track here
```

### Step 3: Create TRIMS.txt (Optional but Recommended)
Create `VIDEO/TRIMS.txt` to specify trim points for each video:
```
# VIDEO/TRIMS.txt
# Format: VIDEO_NUMBER START_SECONDS [END_SECONDS]
# Default trims 2 seconds off start of all videos

DEFAULT=2

# Custom trims (override default):
# Just trim start:
187 4
193 2

# Trim start AND end (use specific segment):
205 2 135
241 25 35
257 6 110
```

### Step 4: Run Video Creator
```bash
# Process with photos:
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh

# Videos only (no photos):
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh --no-photos

# 4K output (best quality):
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh --4k --no-photos
```

**Creates 3 outputs automatically:**
| Output | Format | Duration | Use |
|--------|--------|----------|-----|
| `wheeldogg_youtube.mp4` | 1920x1080 | Full song | YouTube main video |
| `wheeldogg_instagram.mp4` | 1920x1080 | 60 sec | Instagram Reels |
| `wheeldogg_short.mp4` | 1080x1920 | 60 sec | YouTube Shorts |

### Step 5: Upload to Platforms

**YouTube:**
1. Upload `wheeldogg_youtube.mp4` to main channel
2. Upload `wheeldogg_short.mp4` as a Short
3. Title: Song name (e.g., "Today")
4. Description: Location, date filmed, music credit

**Instagram:**
1. Upload `wheeldogg_instagram.mp4` as a Reel
2. Use photos from `PHOTOS/WHEELDOGG_READY/instagram/`

### Step 6: Clean SD Card (After Backup Verified)
```bash
./scripts/drone-cleanup-sd.sh            # View files by date
./scripts/drone-cleanup-sd.sh YYYYMMDD   # Delete specific date
```

---

## ⚡ Quick Commands (Most Common Workflow)

```bash
# 1. After flying - insert SD card and navigate to project
cd ~/Documents/workspace/projects/drone-footage-manager

# 2. Import footage (auto-detects dates, creates organized folders)
./scripts/drone-import-smart.sh
# Choose option:
#   1 = Use auto-detected name
#   2 = Separate folders per date (recommended for multi-day)
#   3 = Custom name

# 3. Wait for Dropbox sync
# Check Dropbox menu bar icon → Should show "Up to date"

# 4. Clean SD card (ONLY after Dropbox sync complete!)
./scripts/drone-cleanup-sd.sh            # View what's on card
./scripts/drone-cleanup-sd.sh 20251117   # Delete specific date
```

## 📁 File Organization Structure

Your footage will be organized as:
```
~/Dropbox/DroneFootage/
└── YYYY/
    └── MM-MonthName/
        └── YYYY-MM-DD_Drone_Footage/
            ├── VIDEO/
            │   ├── RAW/      (MP4/MOV files)
            │   └── SRT/      (GPS telemetry)
            ├── PHOTOS/
            │   ├── RAW/      (Original JPG files)
            │   └── PANORAMA/ (Panorama sets)
            └── METADATA/     (Checksums, file lists)
```

## 🎯 Common Scenarios

### Scenario 1: Regular Import After Flying
```bash
./scripts/drone-import-smart.sh
# → Automatically detects dates from filenames
# → Offers naming options
# → Copies to Dropbox with organization
```

### Scenario 2: Low Disk Space (Direct to Dropbox)
```bash
./scripts/drone-import-dropbox.sh "2025-11-17_Beach_Flight"
# → Copies directly to Dropbox one file at a time
# → Avoids filling local disk
```

### Scenario 3: Mixed Dates on SD Card
```bash
./scripts/drone-import-smart.sh
# → Choose option 2 to separate by date
# → Creates individual folders per flight date
```

### Scenario 4: Check Project Summary
```bash
./scripts/drone-summary.sh
# → Shows all projects, sizes, and Dropbox sync status
```

## ❓ Why Are Some Files Still on SD Card?

**LRF Files (Low-Resolution Files)**
- These are DJI preview/proxy files (`.LRF` extension)
- Used for fast playback on drone's screen
- NOT needed for editing or final footage
- Safe to delete without importing

**Files from older dates**
- The import script only imports MP4, MOV, JPG, JPEG, SRT files
- Older LRF files may remain from previous flights
- Use cleanup script to remove all files by date

## 🧹 SD Card Cleanup

**IMPORTANT:** Only clean after verifying Dropbox backup!

```bash
# Step 1: Check what's on the card
./scripts/drone-cleanup-sd.sh

# Output shows:
#   2025-11-10: 5 files (old LRF files)
#   2025-11-15: 1 files (old LRF file)
#   2025-11-16: 66 files (imported to Dropbox)
#   2025-11-17: 53 files (imported to Dropbox)

# Step 2: Clean specific dates
./scripts/drone-cleanup-sd.sh 20251116   # Remove Nov 16
./scripts/drone-cleanup-sd.sh 20251117   # Remove Nov 17
./scripts/drone-cleanup-sd.sh 20251110   # Remove old Nov 10 LRFs
./scripts/drone-cleanup-sd.sh 20251115   # Remove old Nov 15 LRF
```

## 📸 Instagram Optimization

Optimize photos for Instagram with automatic resizing:

```bash
# 1. Copy photos you want to optimize to INSTAGRAM folder
cd ~/Dropbox/DroneFootage/2025/12-December/YOUR_PROJECT/
mkdir -p PHOTOS/INSTAGRAM
cp PHOTOS/YOUR_FOLDER/*.JPG PHOTOS/INSTAGRAM/

# 2. Run the optimizer (recommended settings for max quality)
~/Documents/workspace/projects/drone-footage-manager/drone-instagram-optimize.sh --size 3584 --quality 98

# 3. Find optimized photos in PHOTOS/INSTAGRAM_READY/landscape/
```

**Settings:**
- `--size 3584 --quality 98` - Best quality under 8MB (recommended)
- `--size 2048 --quality 90` - Smaller files for faster uploads
- `--all-formats` - Create landscape, square, and portrait versions

## 🐕 wheeldogg Multi-Platform Batch Resizer

**One command creates ALL sizes for Instagram AND YouTube!**

```bash
# Navigate to your project folder
cd ~/Dropbox/DroneFootage/2025/12-December/YOUR_PROJECT/

# Run the batch resizer on any photo folder
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-batch.sh "PHOTOS/YOUR_FOLDER"
```

**Creates 6 sizes per photo:**

| Platform | Format | Size | Use Case |
|----------|--------|------|----------|
| Instagram | Feed Square | 1080x1080 | Feed posts (1:1) |
| Instagram | Feed Portrait | 1080x1350 | Feed posts (4:5) |
| Instagram | Stories/Reels | 1080x1920 | Vertical content (9:16) |
| YouTube | Thumbnail | 1280x720 | Video thumbnails (16:9) |
| YouTube | Thumbnail HD | 1920x1080 | High-res thumbnails |
| YouTube | Community | 1200x1200 | Community posts (1:1) |

**Output structure:**
```
PHOTOS/WHEELDOGG_READY/
├── instagram/
│   ├── feed_square/
│   ├── feed_portrait/
│   └── stories_reels/
└── youtube/
    ├── thumbnails/
    ├── thumbnails_hd/
    └── community/
```

**Important:** Files must be downloaded locally (not Dropbox "online-only") for processing. Right-click folder → "Make Available Offline" first if needed.

## 🎬 wheeldogg Video Creator (Multi-Platform)

**One command creates YouTube video, Instagram clip, AND YouTube Short!**

### Quick Start (Recommended)

```bash
# 1. Set up your project folder structure:
cd ~/Dropbox/DroneFootage/2025/12-December/YOUR_PROJECT/

# 2. Create/use these folders:
#    VIDEO/USE THESE/  - Your selected video clips (mp4, mov)
#    PHOTOS/INSTAGRAM/ - Your selected photos (jpg)
#    MUSIC/            - Single music file (mp3, wav)

# 3. Run the script - it auto-detects everything!
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh
```

### Folder Structure

The script auto-detects these nested folder patterns:

```
YOUR_PROJECT/
├── VIDEO/                       # Video folder
│   ├── RAW/                     # Original clips
│   └── USE THESE/               # ← Selected clips (auto-detected!)
├── PHOTOS/                      # Photos folder
│   ├── RAW/                     # Original photos
│   └── INSTAGRAM/               # ← Selected photos (auto-detected!)
├── MUSIC/                       # Music folder
│   └── track.mp3                # Single music file
└── OUTPUT/                      # Created automatically
    ├── wheeldogg_youtube.mp4    # 1920x1080, full song (~3-4 min)
    ├── wheeldogg_instagram.mp4  # 1920x1080, 60 seconds
    └── wheeldogg_short.mp4      # 1080x1920 vertical, 60 seconds
```

**Auto-detection priority:**
- Videos: `VIDEO/USE THESE/` → `VIDEO/` → `VIDEOS/`
- Photos: `PHOTOS/INSTAGRAM/` → `PHOTOS/USE THESE/` → `PHOTOS/`
- Music: First audio file found in `MUSIC/` folder

### What it does automatically:
- Videos play forward, then reversed (doubles your footage!)
- Photos get Ken Burns effect (zoom/pan motion)
- Clips combined with smooth transitions
- Loops content if shorter than music
- Audio fade-out on short clips
- **Creates 3 outputs in one run:**
  - YouTube full video (full song duration)
  - Instagram clip (60 sec landscape)
  - YouTube Short (60 sec vertical 9:16)

### Options

| Option | Description |
|--------|-------------|
| `--project <folder>` | Project folder (default: current directory) |
| `--videos <folder>` | Video clips folder |
| `--photos <folder>` | Photos folder |
| `--music <file>` | Music file or MUSIC/ folder |
| `--formats <list>` | Outputs: `all`, `youtube`, `instagram`, `short` |
| `--short-duration <s>` | Duration for clips (default: 60) |
| `--no-photos` | Skip photos, use only video clips |
| `--photo-duration <s>` | Seconds per photo (default: 4) |
| `--output <folder>` | Output folder (default: OUTPUT/) |

### Example Workflows

```bash
# Simple: auto-detect from project folder
cd ~/Dropbox/DroneFootage/2025/12-December/2025-12-20_Drone_Footage
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh

# Specify project folder
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh \
  --project ~/Dropbox/DroneFootage/2025/12-December/2025-12-20_Drone_Footage

# Videos only (no photos)
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh --no-photos

# Generate only YouTube Short
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh --formats short

# Custom short duration (45 seconds instead of 60)
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh --short-duration 45

# Legacy mode (single output file)
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh \
  --videos "VIDEO/RAW" \
  --photos "PHOTOS/RAW" \
  --music ~/Music/my_track.mp3 \
  --output single_video.mp4
```

## 🎵 Music Library

Your original music is stored in these locations:

### Primary Music Library (External Drive)
```
/Volumes/Transcend/Music/Recordings/Shane Whelan/
├── Ambicidel/          # Album tracks
├── Keplera/            # Keplera album
├── Newer Sets/         # Recent productions
├── Older Sets/         # Earlier work
└── (various tracks)    # Individual songs
```

### Mac Music Library
```
/Users/swhelan/Music/Recordings/Shane Whelan/
```
This is a copy/mirror of the external drive collection.

### Using Music in Projects
```bash
# Copy a track to your project's MUSIC folder
cp "/Volumes/Transcend/Music/Recordings/Shane Whelan/Ambicidel/DAMRAK.wav" \
   ~/Dropbox/DroneFootage/2025/12-December/YOUR_PROJECT/MUSIC/

# Or from Mac library
cp "/Users/swhelan/Music/Recordings/Shane Whelan/Today.mp3" \
   ~/Dropbox/DroneFootage/2025/12-December/YOUR_PROJECT/MUSIC/
```

## 💾 Storage Tips

### Free Up Mac Space (After Dropbox Sync)
```bash
# In Finder, navigate to Dropbox folder
# Right-click project folders
# Select "Make Available Online-only"
# Files stay in cloud, removed from local disk
```

### Check Storage Usage
```bash
# See all project sizes
./scripts/drone-summary.sh

# Check specific project
du -sh ~/Dropbox/DroneFootage/2025/11-November/2025-11-17_Drone_Footage
```

## 🚨 Troubleshooting

### Import Script Can't Find SD Card
- Ensure SD card is mounted at `/Volumes/DJI`
- Try ejecting and reinserting card
- Check card in Finder first

### Dropbox Not Syncing
- Check Dropbox app is running
- Check internet connection
- Check available Dropbox storage
- Try pausing/resuming sync

### Cleanup Script Won't Delete
- Script verifies backup exists first
- Check the specific date format (YYYYMMDD)
- Ensure Dropbox sync completed
- Files must exist in Dropbox before deletion allowed

## 📝 All Available Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `drone-import-smart.sh` | Smart import with date detection | `./scripts/drone-import-smart.sh` |
| `drone-import-dropbox.sh` | Direct to Dropbox (low disk space) | `./scripts/drone-import-dropbox.sh "Project_Name"` |
| `drone-import.sh` | Legacy import to external drive | `./scripts/drone-import.sh` |
| `drone-cleanup-sd.sh` | Safe SD card cleanup | `./scripts/drone-cleanup-sd.sh [YYYYMMDD]` |
| `drone-summary.sh` | View all projects and storage | `./scripts/drone-summary.sh` |
| `drone-archive.sh` | Archive old projects | `./scripts/drone-archive.sh` |
| `fix-mixed-dates.sh` | Fix folders with mixed dates | `./scripts/fix-mixed-dates.sh "folder_path"` |
| `drone-instagram-optimize.sh` | Instagram photo optimizer | `./drone-instagram-optimize.sh --size 3584 --quality 98` |
| `wheeldogg-batch.sh` | Multi-platform batch resizer (IG + YT) | `./scripts/wheeldogg-batch.sh "PHOTOS/folder"` |
| `wheeldogg-video-creator.sh` | Multi-platform video creator | `./scripts/wheeldogg-video-creator.sh` |
| `extract-short-clips.sh` | Extract Short & Instagram from edited video | `./scripts/extract-short-clips.sh -v video.mov -s 1:16` |
| `vanbient-import.sh` | Import Zoom H6E audio to Dropbox by date | `./scripts/vanbient-import.sh` |

### wheeldogg-video-creator.sh Quick Reference
```bash
# Auto-detect everything (most common)
./scripts/wheeldogg-video-creator.sh

# Videos only (no photos)
./scripts/wheeldogg-video-creator.sh --no-photos

# Specify project folder
./scripts/wheeldogg-video-creator.sh --project /path/to/project

# Generate only specific format
./scripts/wheeldogg-video-creator.sh --formats youtube   # or instagram, short

# Custom clip duration (default: 60 seconds)
./scripts/wheeldogg-video-creator.sh --short-duration 45
```

### extract-short-clips.sh Quick Reference

**Extract clips from your manually-edited final video for YouTube Shorts and Instagram.**

This is useful when you've done a custom edit in DaVinci Resolve, Premiere, etc., and want to extract a specific segment for social media.

```bash
# Extract 60-second clip starting at 1 minute 16 seconds
./scripts/extract-short-clips.sh --video final_video.mov --start 1:16

# Same thing using seconds
./scripts/extract-short-clips.sh --video final_video.mov --start 76

# Shorter 30-second clip with 5-second audio fade
./scripts/extract-short-clips.sh -v final_video.mov -s 2:00 -d 30 -f 5

# Only YouTube Short (vertical)
./scripts/extract-short-clips.sh -v final_video.mov -s 45 --formats youtube

# Only Instagram (horizontal)
./scripts/extract-short-clips.sh -v final_video.mov -s 45 --formats instagram

# Output to specific folder
./scripts/extract-short-clips.sh -v final_video.mov -s 1:30 -o ~/Desktop/uploads
```

**Options:**
| Flag | Description | Default |
|------|-------------|---------|
| `-v, --video` | Source video path | required |
| `-s, --start` | Start time (seconds or MM:SS) | required |
| `-d, --duration` | Clip duration in seconds | 60 |
| `-o, --output` | Output directory | same as video |
| `-f, --fade` | Audio fade-out seconds | 3 |
| `--formats` | `youtube`, `instagram`, or `all` | all |

**Output files:**
| File | Resolution | Aspect Ratio | Platform |
|------|------------|--------------|----------|
| `{name}_youtube_short.mp4` | 1080x1920 | 9:16 vertical | YouTube Shorts, TikTok |
| `{name}_instagram.mp4` | 1920x1080 | 16:9 horizontal | Instagram Reels, Feed |

## 🎵 Vanbient Audio Import (Zoom H6E)

Import audio recordings from a Zoom H6 Essential recorder to Dropbox, organized by date.

### Quick Start
```bash
# 1. Insert Zoom H6E SD card (mounts at /Volumes/ZOOM_H6E)
# 2. Run the import script
cd ~/Documents/workspace/projects/drone-footage-manager
./scripts/vanbient-import.sh
```

### What It Does
- Scans session folders on the Zoom H6E (format: `YYMMDD_HHMMSS/`)
- Groups sessions by recording date
- Shows summary: dates, session counts, file counts, sizes
- Copies WAV files to Dropbox organized by date

### Output Structure
```
~/Dropbox/Vanbient/
├── 2026-02-09/
│   └── AUDIO/
│       ├── 260209_170008_TrMic.WAV
│       ├── 260209_170008_TrLR.WAV
│       └── ...
└── 2026-02-13/
    └── AUDIO/
        ├── 260213_155902_TrMic.WAV
        └── ...
```

### After Import
1. Wait for Dropbox to sync
2. Right-click folders -> "Make Available Online-only" to save space
3. SD card can be safely formatted

---

## 🔒 Safety Features

1. **No Auto-Delete** - Manual confirmation required
2. **Backup Verification** - Checks Dropbox before allowing deletion
3. **MD5 Checksums** - Generated for imported files
4. **Date-Specific Cleanup** - Can't accidentally delete everything
5. **Import Confirmation** - Shows file counts before proceeding

## 📊 Current SD Card Status

As of last check:
- **125 total files** on SD card
- **119 files** imported (Nov 16 & 17)
- **6 LRF files** not imported (preview files, not needed)
  - 5 from Nov 10
  - 1 from Nov 15

## 🎯 Recommended Next Steps

1. ✅ Import completed for Nov 16 & 17
2. ⏳ Wait for Dropbox sync to complete
3. 🧹 Clean SD card after backup verified
4. 📸 Manually optimize any Instagram photos if needed
5. 💾 Make Dropbox files "online-only" to save space

## ✂️ Video Trimming (Quick Reference)

Trim seconds from start or end of any video:

```bash
# Trim first 5 seconds from video
ffmpeg -ss 5 -i input.mp4 -c copy output.mp4

# Trim last 3 seconds (get duration first, then calculate)
ffprobe -v error -show_entries format=duration -of csv=p=0 input.mp4
# If duration is 60s, use -t 57 to keep first 57 seconds:
ffmpeg -i input.mp4 -t 57 -c copy output.mp4

# Trim first 2 seconds AND keep only 60 seconds
ffmpeg -ss 2 -i input.mp4 -t 60 -c copy output.mp4
```

---

## 🔧 Dependencies

Required tools (install via Homebrew):
```bash
brew install ffmpeg
brew install imagemagick  # For photo processing
```

---
*Last updated: February 3, 2026*
*System version: DJI Drone Footage Management System v1.5*
*Features: Multi-platform video creation (YouTube + Instagram + Shorts), short-form clip extraction, photo batch resizing, forward/reverse video effect, Ken Burns photo effect*