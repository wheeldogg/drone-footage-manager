from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import numpy as np
from pathlib import Path
from processors.basic import BasicProcessor

class InstagramOptimizer:
    """Instagram-specific photo optimization with presets"""

    def __init__(self):
        self.processor = BasicProcessor()

        # Instagram presets optimized for engagement
        self.presets = {
            'instagram_bright': {
                'name': 'Bright & Airy',
                'description': 'Clean, bright aesthetic popular on Instagram',
                'adjustments': {
                    'brightness': 25,
                    'contrast': 10,
                    'saturation': 15,
                    'highlights': 20,
                    'shadows': 15,
                    'temperature': 5,
                    'sharpness': 20
                }
            },
            'moody_landscape': {
                'name': 'Moody Landscape',
                'description': 'Dramatic tones for landscape shots',
                'adjustments': {
                    'brightness': -10,
                    'contrast': 35,
                    'saturation': -15,
                    'highlights': -20,
                    'shadows': -25,
                    'temperature': -15,
                    'sharpness': 25
                }
            },
            'golden_hour': {
                'name': 'Golden Hour',
                'description': 'Warm, golden tones for sunset/sunrise',
                'adjustments': {
                    'brightness': 15,
                    'contrast': 20,
                    'saturation': 25,
                    'highlights': 10,
                    'shadows': 20,
                    'temperature': 45,
                    'tint': 10,
                    'sharpness': 15
                }
            },
            'vibrant_nature': {
                'name': 'Vibrant Nature',
                'description': 'Enhanced colors for nature photography',
                'adjustments': {
                    'brightness': 10,
                    'contrast': 20,
                    'saturation': 40,
                    'highlights': 5,
                    'shadows': 10,
                    'temperature': 10,
                    'sharpness': 30
                }
            },
            'minimal_clean': {
                'name': 'Minimal Clean',
                'description': 'Subtle, clean edits for minimalist aesthetic',
                'adjustments': {
                    'brightness': 15,
                    'contrast': 5,
                    'saturation': -10,
                    'highlights': 10,
                    'shadows': 5,
                    'temperature': 0,
                    'sharpness': 15
                }
            },
            'vintage_film': {
                'name': 'Vintage Film',
                'description': 'Film-inspired look with faded colors',
                'adjustments': {
                    'brightness': 5,
                    'contrast': -15,
                    'saturation': -25,
                    'highlights': -10,
                    'shadows': 20,
                    'temperature': 20,
                    'tint': -5,
                    'sharpness': 0
                }
            },
            'dramatic_aerial': {
                'name': 'Dramatic Aerial',
                'description': 'High-impact edits for drone shots',
                'adjustments': {
                    'brightness': 0,
                    'contrast': 40,
                    'saturation': 20,
                    'highlights': -15,
                    'shadows': -20,
                    'temperature': -10,
                    'sharpness': 35
                }
            },
            'soft_pastel': {
                'name': 'Soft Pastel',
                'description': 'Soft, dreamy pastel tones',
                'adjustments': {
                    'brightness': 30,
                    'contrast': -20,
                    'saturation': -30,
                    'highlights': 25,
                    'shadows': 30,
                    'temperature': 15,
                    'tint': 15,
                    'sharpness': 0
                }
            }
        }

        # Instagram optimal dimensions
        self.instagram_sizes = {
            'square': (1080, 1080, '1:1'),
            'landscape': (1080, 608, '1.91:1'),
            'portrait': (1080, 1350, '4:5'),
            'story': (1080, 1920, '9:16'),
            'reel': (1080, 1920, '9:16')
        }

    def apply_preset(self, image_path, preset_name):
        """Apply a specific preset to an image"""
        if preset_name not in self.presets:
            raise ValueError(f"Preset '{preset_name}' not found")

        preset = self.presets[preset_name]
        adjustments = preset['adjustments']

        # Apply adjustments
        processed_path = self.processor.process(
            image_path,
            brightness=adjustments.get('brightness', 0),
            contrast=adjustments.get('contrast', 0),
            saturation=adjustments.get('saturation', 0),
            sharpness=adjustments.get('sharpness', 0),
            highlights=adjustments.get('highlights', 0),
            shadows=adjustments.get('shadows', 0),
            temperature=adjustments.get('temperature', 0),
            tint=adjustments.get('tint', 0)
        )

        # Apply additional Instagram optimizations
        img = Image.open(processed_path)

        # Optimize for Instagram compression
        img = self._optimize_for_instagram(img)

        # Save with Instagram-optimized settings
        path = Path(processed_path)
        output_path = path.parent / f"{path.stem}_{preset_name}{path.suffix}"
        img.save(output_path, 'JPEG', quality=98, optimize=True, progressive=True)

        return str(output_path)

    def _optimize_for_instagram(self, img):
        """Apply Instagram-specific optimizations"""
        # Instagram applies its own compression, so we pre-optimize

        # Ensure RGB mode
        if img.mode != 'RGB':
            img = img.convert('RGB')

        # Apply subtle sharpening to compensate for Instagram compression
        img = img.filter(ImageFilter.UnsharpMask(radius=1, percent=50, threshold=3))

        return img

    def optimize_for_format(self, image_path, format_type='square'):
        """Optimize image for specific Instagram format"""
        if format_type not in self.instagram_sizes:
            raise ValueError(f"Format '{format_type}' not supported")

        width, height, ratio = self.instagram_sizes[format_type]

        img = Image.open(image_path)

        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')

        # Calculate best fit
        img_ratio = img.width / img.height
        target_ratio = width / height

        if img_ratio > target_ratio:
            # Image is wider than target
            new_width = int(img.height * target_ratio)
            left = (img.width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img.height))
        else:
            # Image is taller than target
            new_height = int(img.width / target_ratio)
            top = (img.height - new_height) // 2
            img = img.crop((0, top, img.width, top + new_height))

        # Resize to Instagram dimensions
        img = img.resize((width, height), Image.Resampling.LANCZOS)

        # Apply Instagram optimization
        img = self._optimize_for_instagram(img)

        # Save
        path = Path(image_path)
        output_path = path.parent / f"{path.stem}_{format_type}{path.suffix}"
        img.save(output_path, 'JPEG', quality=98, optimize=True, progressive=True)

        return str(output_path)

    def create_carousel(self, image_paths, preset_name=None):
        """Process multiple images for Instagram carousel with consistent editing"""
        results = []

        for image_path in image_paths:
            try:
                if preset_name:
                    processed = self.apply_preset(image_path, preset_name)
                else:
                    # Auto-enhance
                    processed = self.processor.auto_enhance(image_path)

                # Ensure square format for carousel
                final = self.optimize_for_format(processed, 'square')

                results.append({
                    'original': image_path,
                    'processed': final,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'original': image_path,
                    'error': str(e),
                    'status': 'failed'
                })

        return results

    def add_watermark(self, image_path, watermark_text, position='bottom-right'):
        """Add subtle watermark to image"""
        from PIL import ImageDraw, ImageFont

        img = Image.open(image_path)

        # Create drawing context
        draw = ImageDraw.Draw(img)

        # Try to load a nice font, fallback to default
        try:
            font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', size=30)
        except:
            font = ImageFont.load_default()

        # Get text bbox
        bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Calculate position
        margin = 20
        positions = {
            'bottom-right': (img.width - text_width - margin, img.height - text_height - margin),
            'bottom-left': (margin, img.height - text_height - margin),
            'top-right': (img.width - text_width - margin, margin),
            'top-left': (margin, margin),
            'center': ((img.width - text_width) // 2, (img.height - text_height) // 2)
        }

        x, y = positions.get(position, positions['bottom-right'])

        # Add semi-transparent text
        draw.text((x, y), watermark_text, fill=(255, 255, 255, 180), font=font)

        # Save
        path = Path(image_path)
        output_path = path.parent / f"{path.stem}_watermarked{path.suffix}"
        img.save(output_path, quality=95, optimize=True)

        return str(output_path)

    def analyze_for_instagram(self, image_path):
        """Analyze image and provide Instagram optimization suggestions"""
        img = Image.open(image_path)
        suggestions = []

        # Check dimensions
        if img.width < 1080 or img.height < 1080:
            suggestions.append({
                'issue': 'Low resolution',
                'suggestion': 'Image should be at least 1080px on shortest side',
                'priority': 'high'
            })

        # Check aspect ratio
        ratio = img.width / img.height
        if ratio > 1.91 or ratio < 0.8:
            suggestions.append({
                'issue': 'Aspect ratio not optimal',
                'suggestion': 'Consider cropping to 1:1, 4:5, or 1.91:1 for best display',
                'priority': 'medium'
            })

        # Analyze brightness
        img_array = np.array(img)
        mean_brightness = np.mean(img_array)

        if mean_brightness < 80:
            suggestions.append({
                'issue': 'Image too dark',
                'suggestion': 'Increase brightness for better mobile viewing',
                'priority': 'high'
            })
        elif mean_brightness > 200:
            suggestions.append({
                'issue': 'Image overexposed',
                'suggestion': 'Reduce brightness to prevent highlight clipping',
                'priority': 'medium'
            })

        # Check file size (Instagram max is 30MB but smaller is better)
        path = Path(image_path)
        file_size_mb = path.stat().st_size / (1024 * 1024)

        if file_size_mb > 5:
            suggestions.append({
                'issue': 'Large file size',
                'suggestion': 'Consider optimizing to under 5MB for faster upload',
                'priority': 'low'
            })

        return {
            'dimensions': f"{img.width}x{img.height}",
            'aspect_ratio': f"{ratio:.2f}:1",
            'file_size_mb': f"{file_size_mb:.2f}",
            'suggestions': suggestions,
            'recommended_preset': self._recommend_preset(img_array, mean_brightness)
        }

    def _recommend_preset(self, img_array, mean_brightness):
        """Recommend best preset based on image analysis"""
        std_dev = np.std(img_array)

        if mean_brightness < 100:
            if std_dev < 50:
                return 'instagram_bright'
            else:
                return 'dramatic_aerial'
        elif mean_brightness > 180:
            return 'soft_pastel'
        else:
            if std_dev < 40:
                return 'vibrant_nature'
            elif std_dev > 80:
                return 'moody_landscape'
            else:
                return 'instagram_bright'