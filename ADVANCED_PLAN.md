# Instagram Photo Optimization - Advanced Plan

## Problem
Your drone photos are too large for Instagram:
- Current: 8064×4536 pixels, ~23MB each
- Instagram will compress these aggressively, losing quality
- Need: 1080px width, 1-2MB files for optimal quality

## Solution Overview
Create optimized versions while keeping originals intact.

## Directory Structure
```
PHOTOS/
├── INSTAGRAM/           # Your selected originals (keep as-is)
└── INSTAGRAM_READY/     # Optimized for upload
    ├── landscape/       # 1080×608 (maintains 16:9)
    ├── square/          # 1080×1080 (optional, classic grid)
    └── portrait/        # 1080×1350 (optional, for stories)
```

## Instagram Requirements (2025)

### File Specifications
- **Max file size:** 30MB (but >8MB triggers compression)
- **Optimal size:** 2-5MB for high quality
- **Format:** JPEG at 95-100% quality
- **Color space:** sRGB

### Dimensions (Updated for Quality)
Instagram actually supports up to 4096px now! Here are the recommended settings:

**⭐ RECOMMENDED - Maximum Quality Without Compression:**
- **3584px @ 98% quality → 4-5MB files**
- **This is the sweet spot!** All files stay under Instagram's 8MB compression threshold
- 3584×2016 pixels (landscape) - 3.5x larger than typical 1080px uploads
- Near-lossless visual quality from originals
- Command: `./drone-instagram-optimize.sh --size 3584 --quality 98`

**For Very High Quality:**
- 4096px max dimension @ 95% quality → ~3-4MB files
- Excellent quality, slightly smaller files
- Command: `./drone-instagram-optimize.sh` (default)

**For Balanced Quality/Size:**
- 3072px max dimension @ 95% quality → ~2MB files
- Great balance of quality and upload speed
- Command: `./drone-instagram-optimize.sh --size 3072`

**For Quick Uploads:**
- 2048px max dimension @ 90% quality → ~1MB files
- Still much better than 1080px
- Command: `./drone-instagram-optimize.sh --size 2048 --quality 90`

**⚠️ NOT Recommended:**
- 4096px @ 100% quality → ~9MB files (Instagram will compress these)

## Optimization Process

### What the Script Does
1. Reads photos from `PHOTOS/INSTAGRAM/`
2. Creates `PHOTOS/INSTAGRAM_READY/` directory
3. Resizes to 1080px width (maintains aspect ratio)
4. Compresses to JPEG 85% quality
5. Reduces file size by ~95% (23MB → 1.5MB)
6. Preserves originals

### Expected Results (with Quality Options)

| Setting | Resolution | File Size | Quality | Instagram Compression? |
|---------|------------|-----------|---------|----------------------|
| **⭐ Recommended** | **3584×2016** | **4-5MB** | **98%** | **No (under 8MB)** |
| Original | 8064×4536 | ~23MB | 100% | Yes (over 8MB) |
| Default | 4096×2304 | ~3.5MB | 95% | No |
| Balanced | 3072×1728 | ~2MB | 95% | No |
| Fast Upload | 2048×1152 | ~1MB | 90% | No |
| Max (not recommended) | 4096×2304 | ~9MB | 100% | Yes (over 8MB) |

## Usage

### Basic Usage
```bash
# ⭐ RECOMMENDED: Maximum quality without Instagram compression
./drone-instagram-optimize.sh --size 3584 --quality 98

# Default: Very high quality (also good)
./drone-instagram-optimize.sh
```

### Quality Presets
```bash
# ⭐ BEST: Maximum quality under 8MB limit (RECOMMENDED)
./drone-instagram-optimize.sh --size 3584 --quality 98
# → 3584×2016px, 4-5MB files, 98% quality, no Instagram compression

# Very high quality (default)
./drone-instagram-optimize.sh
# → 4096×2304px, 3.5MB files, 95% quality

# Balanced quality/size
./drone-instagram-optimize.sh --size 3072
# → 3072×1728px, 2MB files, 95% quality

# Fast uploads
./drone-instagram-optimize.sh --size 2048 --quality 90
# → 2048×1152px, 1MB files, 90% quality
```

### Format Options
```bash
# Create multiple aspect ratios
./drone-instagram-optimize.sh --all-formats

# Create only square crops
./drone-instagram-optimize.sh --square

# Create only portrait crops
./drone-instagram-optimize.sh --portrait
```

## Instagram Upload Tips

### ⭐ Recommended Workflow
1. **Select photos** and copy to `PHOTOS/INSTAGRAM/` folder
2. **Run optimization:** `./drone-instagram-optimize.sh --size 3584 --quality 98`
3. **Upload from** `PHOTOS/INSTAGRAM_READY/landscape/` folder
4. **Result:** Maximum quality photos that Instagram won't compress further!

### Best Practices
1. **Upload timing:** 6-9 PM local time typically best
2. **Batch processing:** Upload 1-3 photos per post max
3. **Caption length:** 125-150 characters optimal
4. **Hashtags:** 5-10 relevant tags (not 30)
5. **File size sweet spot:** 4-7MB (under 8MB to avoid compression)

### Why 3584px @ 98% is Optimal
- **8MB Threshold:** Instagram compresses any file over 8MB
- **3584×2016px:** Largest resolution that stays under 8MB at high quality
- **98% Quality:** Visually lossless compared to 100%
- **4-5MB Files:** Fast uploads, no additional compression
- **3.5x Better:** Than typical 1080px Instagram photos

### Quality Checks
Before uploading, verify:
- File size under 8MB (ideally 4-5MB for optimal quality)
- Width 3584px for maximum quality (or 3072-4096px range)
- JPEG format
- sRGB color space

## Advanced Features (Future)

### Potential Enhancements
1. **Auto-tagging:** Add location from GPS data
2. **Batch captions:** Generate from EXIF data
3. **Smart cropping:** AI-based composition for squares
4. **Preset filters:** Match Instagram aesthetic
5. **Direct upload:** Via Instagram API

### Metadata Preservation
Consider keeping:
- GPS coordinates (for location tags)
- Capture time (for scheduling posts)
- Camera settings (for photography accounts)

## Troubleshooting

### Common Issues
1. **"File too large"**: Ensure under 2MB
2. **"Unsupported format"**: Convert to JPEG
3. **Quality loss**: Check original is sRGB
4. **Crop issues**: Use manual crop for key subjects

### ImageMagick Commands Used
```bash
# Basic resize maintaining aspect ratio
convert input.jpg -resize 1080x -quality 85 output.jpg

# Square crop (center)
convert input.jpg -resize 1080x1080^ -gravity center -crop 1080x1080+0+0 output.jpg

# Portrait crop (top-weighted for sky shots)
convert input.jpg -resize 1080x1350^ -gravity north -crop 1080x1350+0+0 output.jpg
```

## File Naming Convention
```
Original: DJI_20251115165441_0090_D.JPG
Optimized: DJI_20251115165441_0090_D_instagram.jpg
Square: DJI_20251115165441_0090_D_square.jpg
Portrait: DJI_20251115165441_0090_D_portrait.jpg
```

This preserves the original timestamp and shot number for easy reference.