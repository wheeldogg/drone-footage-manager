# Drone Footage Management System

Automated workflow for managing DJI drone footage with smart organization, cloud backup, and SD card cleanup.

## Features

- 🎯 **Smart Date Detection** - Automatically detects dates from DJI files and organizes accordingly
- 📁 **Automatic Separation** - Videos, photos, panoramas, and telemetry organized into separate folders
- ☁️ **Dropbox Integration** - Automatic cloud backup with online-only option to save space
- 🧹 **Safe Cleanup** - Verifies backup before deleting from SD card
- 📊 **Project Tracking** - View all projects and storage usage at a glance
- 🎬 **Multi-Platform Video Creator** - One command creates YouTube, Instagram, and Shorts videos
- 📸 **Batch Photo Resizer** - Creates all social media sizes in one run

## Configuration

By default footage is imported to `~/Dropbox/DroneFootage`. To import somewhere
else (no Dropbox, an external drive, a local folder), create a `drone.conf` in
the repo root:

```bash
DRONE_DEST="$HOME/Movies/DroneFootage"
```

All scripts read their paths from `scripts/drone-config.sh`. Settings, highest
precedence first:

| Setting | Meaning | Default |
|---------|---------|---------|
| `DRONE_DEST` | Where imports land | `~/Dropbox/DroneFootage` |
| `DRONE_SD_ROOT` | SD card mount point | `/Volumes/DJI` |
| `DRONE_SD_PATH` | DJI folder on the card | `$DRONE_SD_ROOT/DCIM/DJI_001` |

Precedence: environment variable → `<repo>/drone.conf` → `~/.drone.conf` →
default. `drone.conf` is gitignored, so it stays machine-specific.

## Quick Start

### 1. Import Footage from SD Card
```bash
cd ~/Documents/workspace/github/drone-footage-manager
./scripts/drone-import-smart.sh
```
Choose option 1 to use the auto-detected date, or skip the prompt entirely and
give every flight date its own folder:
```bash
./scripts/drone-import-smart.sh --all-dates
./scripts/drone-import-smart.sh --date 20260718   # just one date
```
Imports use `rsync`, so an interrupted run can simply be re-run — files already
copied are skipped.

### 2. Verify the Copy
```bash
./scripts/drone-verify.sh
```
Checksums every file on the card against its imported copy. Do this before
deleting anything. (If importing to Dropbox, wait for the menu bar icon to say
"Up to date" first.)

### 3. Clean SD Card
```bash
./scripts/drone-cleanup-sd.sh 20251115  # Use the flight date YYYYMMDD
```

That's it! Your footage is backed up and SD card is ready for the next flight.

## Installation

### Prerequisites
- macOS (tested on Darwin 24.0.0)
- Dropbox account with desktop app installed
- DJI drone with SD card

### Setup
```bash
# Clone the repository
git clone https://github.com/wheeldogg/drone-footage-manager.git
cd drone-footage-manager

# Make scripts executable
chmod +x scripts/*.sh

# Optional: Install helpful tools
brew install terminal-notifier pv ffmpeg

# Optional: Run improvements setup
./setup-improvements.sh
```

## File Organization

Your footage will be organized under `$DRONE_DEST` like this:

```
$DRONE_DEST/
├── 2025/
│   └── 11-November/
│       └── 2025-11-15_Drone_Footage/
│           ├── VIDEO/
│           │   ├── RAW/        (MP4 files)
│           │   ├── SRT/        (GPS telemetry)
│           │   ├── LRF/        (Low-res proxies for fast editing)
│           │   └── HYPERLAPSE/ (Hyperlapse frame sets)
│           ├── PHOTOS/
│           │   ├── RAW/      (JPG files)
│           │   └── PANORAMA/ (Panorama sets)
│           └── METADATA/     (File lists, notes)
```

Hyperlapse and panorama sets live outside `DCIM/DJI_001` and have no date in
their folder name. They are matched back to the right flight date via the DJI
sequence index in the set name (`001_0567` → the date of clip `0567`).

## Available Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| **drone-import-smart.sh** | Smart import with auto date detection | `./scripts/drone-import-smart.sh [--all-dates\|--date YYYYMMDD]` |
| **drone-verify.sh** | Checksum imported files against the card | `./scripts/drone-verify.sh [YYYYMMDD]` |
| **drone-import-dropbox.sh** | Direct to Dropbox (low disk space) | `./scripts/drone-import-dropbox.sh "Name"` |
| **drone-cleanup-sd.sh** | Safely delete from SD card | `./scripts/drone-cleanup-sd.sh 20251115` |
| **drone-summary.sh** | View all projects and stats | `./scripts/drone-summary.sh` |
| **drone-extract-frames.sh** | Pull still photos out of a video | `./scripts/drone-extract-frames.sh 0669 [--at 1:23]` |
| **fix-mixed-dates.sh** | Separate mixed date folders | `./scripts/fix-mixed-dates.sh` |
| **wheeldogg-video-creator.sh** | Multi-platform video generator | `./scripts/wheeldogg-video-creator.sh` |
| **wheeldogg-batch.sh** | Batch photo resizer for social media | `./scripts/wheeldogg-batch.sh "PHOTOS/folder"` |
| **extract-short-clips.sh** | Extract YouTube Short & Instagram from edited video | `./scripts/extract-short-clips.sh --video final.mov --start 1:16` |
| **vanbient-import.sh** | Import Zoom H6E audio to Dropbox by date | `./scripts/vanbient-import.sh` |

## Extracting Photos From Video

Grab stills out of a clip — the last frames as the drone settles on a shot, or
any timestamp you liked while reviewing.

```bash
./scripts/drone-extract-frames.sh 0669                  # last 5 frames (default)
./scripts/drone-extract-frames.sh 0669 --last-frames 15
./scripts/drone-extract-frames.sh 0669 --last-seconds 2 # every frame in the final 2s
./scripts/drone-extract-frames.sh 0669 --at 0:05,1:23,00:02:10.5
./scripts/drone-extract-frames.sh 0669 --every 5        # contact sheet of the clip
./scripts/drone-extract-frames.sh 0669 --count 10       # 10 evenly spaced frames
```

The clip number (`0669`, or just `669`) is looked up in the current project
first, then anywhere under `$DRONE_DEST` — no need to type the full DJI
filename. A path to a video file works too.

Frames land in `<project>/PHOTOS/FROM_VIDEO/`, named by their timestamp
(`DJI_20260718153543_0669_D_t00-00-29-983.jpg` = 29.983s in), at full video
resolution — 4K video gives ~8MP stills, plenty for Instagram. Add `--png` for
lossless, `--quality 1` for the best JPEG, `--dry-run` to see the times first.

HDR clips (HLG/PQ) are tone mapped to SDR automatically, otherwise the stills
come out washed out. Override with `--tonemap` / `--no-tonemap`.

To post one: copy the keepers into `PHOTOS/INSTAGRAM/`, then run
`./drone-instagram-optimize.sh --size 3584 --quality 98`.

Requires `ffmpeg` (`brew install ffmpeg`).

## Documentation

- **HOW_TO_RUN_ME.md** - **Main guide with streamlined workflows** (start here!)
- **README.md** - This file (overview)
- **DRONE_SD_WORKFLOW.md** - Complete workflow guide
- **SPEC.md** - Technical specification
- **IMPROVEMENTS.md** - Suggested enhancements

## Common Scenarios

### Multiple Dates on One SD Card
The smart import will detect this and give you options:
1. Combine all dates into one folder
2. **Import each date separately** (recommended)
3. Enter custom name

### Mac Running Out of Space
Use direct Dropbox import:
```bash
./scripts/drone-import-dropbox.sh "ProjectName"
```

After Dropbox syncs, right-click folders and select "Make Available Online-only"

### Check What's on SD Card
```bash
./scripts/drone-cleanup-sd.sh
# Shows dates and file counts without deleting
```

### Fix Mixed Dates Bug
If files from multiple dates ended up in one folder:
```bash
./scripts/fix-mixed-dates.sh
# Choose option 1 to separate
```

## Video Creation (wheeldogg)

**One command creates 3 videos:** YouTube full, Instagram clip, and YouTube Short.

### Quick Start
```bash
cd ~/Dropbox/DroneFootage/2025/MM-Month/YOUR_PROJECT/

# 1. Create folders with your selected content:
mkdir -p "VIDEO/USE THESE"    # Your best video clips
mkdir -p "PHOTOS/INSTAGRAM"   # Your selected photos
mkdir MUSIC                   # One music file (mp3/wav)

# 2. Run video creator
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh

# Or skip photos:
~/Documents/workspace/projects/drone-footage-manager/scripts/wheeldogg-video-creator.sh --no-photos
```

### Output Files
| File | Format | Duration | Platform |
|------|--------|----------|----------|
| `wheeldogg_youtube.mp4` | 1920x1080 | Full song | YouTube |
| `wheeldogg_instagram.mp4` | 1920x1080 | 60 sec | Instagram Reels |
| `wheeldogg_short.mp4` | 1080x1920 | 60 sec | YouTube Shorts |

**Features:**
- Videos play forward then reversed (doubles footage)
- Photos get Ken Burns effect (zoom/pan)
- Loops content if shorter than music
- Audio fade-out on short clips

See **HOW_TO_RUN_ME.md** for full documentation.

## Short-Form Content Extraction

**Extract clips from your manually-edited final video** for YouTube Shorts and Instagram.

### Workflow
1. Edit your `final_video.mov` in your video editor (DaVinci Resolve, Premiere, etc.)
2. Find a good 60-second segment (note the start time)
3. Run the extraction script

### Quick Start
```bash
# Extract from 1 minute 16 seconds
./scripts/extract-short-clips.sh \
  --video ~/Dropbox/DroneFootage/2026/01-January/2026-01-17_Drone_Footage/VIDEO/final_video.mov \
  --start 1:16

# Or use seconds
./scripts/extract-short-clips.sh --video final_video.mov --start 76
```

### Options
| Flag | Description | Default |
|------|-------------|---------|
| `-v, --video` | Source video path | required |
| `-s, --start` | Start time (seconds or MM:SS) | required |
| `-d, --duration` | Clip duration in seconds | 60 |
| `-o, --output` | Output directory | same as video |
| `-f, --fade` | Audio fade-out seconds | 3 |
| `--formats` | `youtube`, `instagram`, or `all` | all |

### Output Files
| File | Resolution | Aspect | Platform |
|------|------------|--------|----------|
| `{name}_youtube_short.mp4` | 1080x1920 | 9:16 vertical | YouTube Shorts, TikTok |
| `{name}_instagram.mp4` | 1920x1080 | 16:9 horizontal | Instagram Reels, Feed |

### Examples
```bash
# Just YouTube Short
./scripts/extract-short-clips.sh -v video.mov -s 45 --formats youtube

# 30-second clips with 5-second fade
./scripts/extract-short-clips.sh -v video.mov -s 2:00 -d 30 -f 5

# Output to specific folder
./scripts/extract-short-clips.sh -v video.mov -s 1:30 -o ~/Desktop/uploads
```

## Storage Tips

### Free Up Mac Space
After Dropbox syncs:
1. Open Finder → `~/Dropbox/DroneFootage/`
2. Right-click `VIDEO/RAW/` folder
3. Select "Make Available Online-only"
4. Repeat for `PHOTOS/RAW/`

Files stay in cloud but don't use local disk space.

### SD Card Management
- **Import same day** as flight
- **Keep recent footage** on card as backup
- **Format weekly** for best performance
- **Never delete** before Dropbox shows "Up to date"

## Testing

Tested with:
- DJI Mini 3 Pro
- 119GB SD card
- macOS Sonoma (Darwin 24.0.0)
- Dropbox Plus (2TB)

Sample test import:
- 1 video (1.7GB)
- 34 photos
- 1 telemetry file
- Total import time: ~30 seconds
- Date correctly detected: 2025-11-15

## Troubleshooting

### SD Card Not Found
```bash
ls /Volumes/
# Should show "DJI"
```

If not mounted, unplug/replug SD card reader

### Import Failed - Low Disk Space
Use direct Dropbox import which processes files one at a time:
```bash
./scripts/drone-import-dropbox.sh "ProjectName"
```

### Wrong Date Detected
The script reads dates from DJI filenames (format: `DJI_YYYYMMDDHHMMSS_####_D.MP4`). If dates are wrong, check your drone's clock settings.

### Dropbox Not Syncing
```bash
# Check status
dropbox status

# Restart Dropbox
dropbox stop && dropbox start
```

## Contributing

Contributions welcome! See [IMPROVEMENTS.md](IMPROVEMENTS.md) for suggested enhancements.

## Workflow Summary

```
┌─────────────┐
│  Fly Drone  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  Insert SD Card │
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│ drone-import-smart.sh│ ← Auto-detects dates
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│  Wait for Dropbox    │
│      Sync            │
└──────────┬───────────┘
           │
     ┌─────┴─────┐
     │           │
     ▼           ▼
┌──────────┐ ┌────────────────────────┐
│  Cleanup │ │   Create Videos        │
│ SD Card  │ │  (optional)            │
└──────────┘ └───────────┬────────────┘
                         │
                         ▼
              ┌─────────────────────────┐
              │ wheeldogg-video-creator │
              │  → YouTube full video   │
              │  → Instagram clip       │
              │  → YouTube Short        │
              └───────────┬─────────────┘
                          │
                          ▼
              ┌─────────────────────────┐
              │   Manual Edit Video     │
              │  (DaVinci, Premiere)    │
              └───────────┬─────────────┘
                          │
                          ▼
              ┌─────────────────────────┐
              │ extract-short-clips.sh  │
              │  → YouTube Short (9:16) │
              │  → Instagram (16:9)     │
              └─────────────────────────┘
```

## License

MIT License - Free to use and modify

## Author

Created for efficient drone footage management. Tested and working as of February 2026.

## Support

For issues or questions, see the documentation files:
- **Main guide: `HOW_TO_RUN_ME.md`** (start here!)
- Full guide: `DRONE_SD_WORKFLOW.md`
- Technical details: `SPEC.md`