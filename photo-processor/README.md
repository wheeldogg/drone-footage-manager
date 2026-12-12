# Drone Photo Processor - Instagram Optimizer

A web-based photo processing application designed specifically for optimizing drone footage for Instagram. Features AI-powered enhancements, manual adjustments, and Instagram-specific presets.

## Features

### Core Functionality
- **Drag & Drop Upload**: Easy file upload with drag-and-drop or folder path input
- **Batch Processing**: Process multiple images at once
- **Real-time Preview**: See changes instantly with before/after comparison
- **Export Management**: Automatic organization into `instagram-pre` and `instagram-post` folders

### AI-Powered Enhancements
- Natural language processing for photo adjustments
- Text prompts like "make it brighter" or "enhance sunset colors"
- Intelligent parameter mapping from descriptions to actual adjustments

### Manual Adjustments
Interactive sliders for fine-tuning:
- Brightness & Contrast
- Saturation & Vibrance
- Highlights & Shadows
- Temperature & Tint
- Sharpness

### Instagram Presets
Optimized presets for different styles:
- **Bright & Airy**: Clean, bright aesthetic
- **Moody Landscape**: Dramatic tones for landscapes
- **Golden Hour**: Warm sunset/sunrise tones
- **Vibrant Nature**: Enhanced colors for nature shots
- **Minimal Clean**: Subtle edits for minimalist aesthetic
- **Vintage Film**: Film-inspired look
- **Dramatic Aerial**: High-impact drone shots
- **Soft Pastel**: Dreamy pastel tones

## Installation

### Prerequisites
- Python 3.8 or higher
- Poetry (Python dependency management)

### Installing Poetry

If you don't have Poetry installed:
```bash
# Install Poetry (macOS/Linux)
curl -sSL https://install.python-poetry.org | python3 -

# Or using Homebrew (macOS)
brew install poetry
```

### Setup Steps

1. **Navigate to the photo-processor directory:**
```bash
cd /Users/swhelan/Documents/workspace/projects/drone-footage-manager/photo-processor
```

2. **Install dependencies with Poetry:**
```bash
# Install all dependencies
poetry install

# Or install with optional AI dependencies for OpenAI support
poetry install --with ai
```

3. **Create environment file:**
```bash
cp .env.example .env
```

4. **Edit .env file (optional):**
- Add OpenAI API key for advanced AI features
- Adjust paths and settings as needed

## Usage

### Starting the Application

#### Option 1: Using Poetry (Recommended)

```bash
# Run directly with Poetry
poetry run python app.py

# Or activate the Poetry shell first
poetry shell
python app.py
```

#### Option 2: Using Poetry Scripts

```bash
# Start the application using the defined script
poetry run start
```

#### Option 3: With Custom Port

```bash
# Set port via environment variable
PORT=5001 poetry run python app.py

# Or update .env file
echo "PORT=5001" >> .env
poetry run python app.py
```

3. **Open your browser:**
Navigate to `http://localhost:5000`

### Workflow

#### 1. Upload Images
- **Option A**: Drag and drop images onto the upload zone
- **Option B**: Enter folder path and click "Load" for batch processing
- **Default Path**: `/Users/swhelan/Dropbox/DroneFootage/2025/11-November/2025-11-15_GAP_OF_DUNLOE/PHOTOS/INSTAGRAM`

#### 2. Process Images

**Using AI Enhancement:**
1. Select an image from the uploaded files
2. Enter a description in the AI Enhancement box
3. Click "Apply AI Enhancement"

Example prompts:
- "Make it brighter and more vibrant"
- "Enhance the sunset colors"
- "Add more contrast for a dramatic effect"
- "Make it look more moody and atmospheric"

**Using Presets:**
1. Select an image
2. Click one of the preset buttons
3. Image is automatically processed with optimized settings

**Manual Adjustments:**
1. Select an image
2. Use the sliders to adjust individual parameters
3. Click "Apply Adjustments"

#### 3. Export Images
1. Review processed image (toggle between Original/Processed view)
2. Enter the folder date (e.g., "2025-11-15_GAP_OF_DUNLOE")
3. Click "Export to Dropbox"
4. Images are saved to the appropriate instagram-post folder

### Folder Structure

The app automatically organizes images:
```
~/Dropbox/DroneFootage/
└── YYYY/
    └── MM-MonthName/
        └── YYYY-MM-DD_Location/
            └── PHOTOS/
                ├── INSTAGRAM/           # Source images
                ├── instagram-pre/       # Original backups
                └── instagram-post/      # Processed images
```

## Advanced Features

### Batch Processing
Process multiple images with the same settings:
1. Load all images from a folder
2. Apply AI enhancement or preset to one image
3. Use the same settings for remaining images

### Custom Presets
The presets can be customized in `processors/instagram.py`:
- Modify existing preset values
- Add new presets to the `presets` dictionary

### AI Prompt Customization
Enhance AI understanding by modifying `processors/ai_enhance.py`:
- Add new keyword mappings
- Adjust intensity modifiers
- Create custom style presets

## Troubleshooting

### Common Issues

**Port Already in Use:**
```bash
# Change port in .env file or run with:
PORT=5001 poetry run python app.py
```

**Import Errors:**
```bash
# Ensure all dependencies are installed:
poetry install

# Or reinstall all dependencies:
poetry install --remove-untracked
```

**Poetry Not Found:**
```bash
# Add Poetry to PATH (macOS/Linux)
export PATH="$HOME/.local/bin:$PATH"

# Or reinstall Poetry
curl -sSL https://install.python-poetry.org | python3 -
```

**Image Processing Fails:**
- Check image format is supported (JPG, PNG, etc.)
- Ensure file size is under 100MB
- Verify Pillow is properly installed

**Folder Not Found:**
- Verify Dropbox path in config.py
- Ensure folder structure exists
- Check folder permissions

## Development

### Running in Debug Mode
Debug mode is enabled by default in development. To disable:
```bash
FLASK_DEBUG=False poetry run python app.py
```

### Installing Development Dependencies
```bash
# Install with dev dependencies
poetry install --with dev

# Run code formatter
poetry run black .

# Run linter
poetry run flake8 .

# Run type checker
poetry run mypy .
```

### Adding New Dependencies
```bash
# Add a new production dependency
poetry add package-name

# Add a development dependency
poetry add --group dev package-name

# Add an optional AI dependency
poetry add --group ai package-name
```

### Adding New Features

**New Image Processor:**
1. Create new module in `processors/`
2. Import in `app.py`
3. Add route handler
4. Update frontend UI

**New Preset:**
1. Edit `processors/instagram.py`
2. Add preset to `self.presets` dictionary
3. Add button in HTML template

## Performance Tips

- Process images in batches for better efficiency
- Use presets for consistent editing across multiple images
- Keep source images under 10MB for faster processing
- Close unused browser tabs to free memory

## Security Notes

- Never commit your `.env` file with real API keys
- Use strong SECRET_KEY in production
- Regularly clear the uploads folder
- Be cautious with folder path inputs

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Verify all dependencies are installed

## Future Enhancements

Planned features:
- Direct Instagram API integration
- Cloud storage support (Google Drive, iCloud)
- Mobile app companion
- Advanced AI with GPT-4 Vision
- Preset sharing and community library
- Video processing capabilities

## License

This project is part of the Drone Footage Management System.

---

Built for fast, efficient drone photo processing with Instagram optimization in mind.