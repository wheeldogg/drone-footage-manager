from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
from pathlib import Path
import os

class BasicProcessor:
    """Basic image processing functions for manual adjustments"""

    def __init__(self):
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}

    def process(self, image_path, brightness=0, contrast=0, saturation=0, sharpness=0,
                highlights=0, shadows=0, temperature=0, tint=0):
        """
        Process image with various adjustments

        Parameters:
        - brightness: -100 to 100 (0 = no change)
        - contrast: -100 to 100 (0 = no change)
        - saturation: -100 to 100 (0 = no change)
        - sharpness: 0 to 100 (0 = no change)
        - highlights: -100 to 100 (0 = no change)
        - shadows: -100 to 100 (0 = no change)
        - temperature: -100 to 100 (negative = cooler, positive = warmer)
        - tint: -100 to 100 (negative = green, positive = magenta)
        """

        # Open image
        img = Image.open(image_path)

        # Convert to RGB if necessary
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')

        # Apply brightness
        if brightness != 0:
            enhancer = ImageEnhance.Brightness(img)
            factor = 1 + (brightness / 100)
            img = enhancer.enhance(factor)

        # Apply contrast
        if contrast != 0:
            enhancer = ImageEnhance.Contrast(img)
            factor = 1 + (contrast / 100)
            img = enhancer.enhance(factor)

        # Apply saturation
        if saturation != 0:
            enhancer = ImageEnhance.Color(img)
            factor = 1 + (saturation / 100)
            img = enhancer.enhance(factor)

        # Apply sharpness
        if sharpness > 0:
            enhancer = ImageEnhance.Sharpness(img)
            factor = 1 + (sharpness / 50)  # More subtle sharpening
            img = enhancer.enhance(factor)

        # Apply highlights and shadows adjustments
        if highlights != 0 or shadows != 0:
            img = self._adjust_highlights_shadows(img, highlights, shadows)

        # Apply temperature and tint
        if temperature != 0 or tint != 0:
            img = self._adjust_color_temperature(img, temperature, tint)

        # Generate output path
        path = Path(image_path)
        output_path = path.parent / f"{path.stem}_processed{path.suffix}"

        # Save processed image
        img.save(output_path, quality=95, optimize=True)

        return str(output_path)

    def _adjust_highlights_shadows(self, img, highlights, shadows):
        """Adjust highlights and shadows using curves"""
        # Convert to numpy array
        img_array = np.array(img).astype(float)

        # Create adjustment curves
        if highlights != 0:
            # Adjust bright pixels more than dark ones
            highlight_factor = 1 + (highlights / 200)
            mask = img_array / 255.0
            adjustment = mask ** 2  # Quadratic curve for highlights
            img_array = img_array * (1 + adjustment * (highlight_factor - 1))

        if shadows != 0:
            # Adjust dark pixels more than bright ones
            shadow_factor = 1 + (shadows / 200)
            mask = 1 - (img_array / 255.0)
            adjustment = mask ** 2  # Quadratic curve for shadows
            img_array = img_array * (1 + adjustment * (shadow_factor - 1))

        # Clip values and convert back
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)
        return Image.fromarray(img_array)

    def _adjust_color_temperature(self, img, temperature, tint):
        """Adjust color temperature and tint"""
        # Convert to numpy array
        img_array = np.array(img).astype(float)

        if len(img_array.shape) == 3:
            # Temperature adjustment (blue-yellow axis)
            if temperature != 0:
                temp_factor = temperature / 100
                # Warmer: increase red, decrease blue
                # Cooler: decrease red, increase blue
                img_array[:, :, 0] *= (1 + temp_factor * 0.3)  # Red channel
                img_array[:, :, 2] *= (1 - temp_factor * 0.3)  # Blue channel

            # Tint adjustment (green-magenta axis)
            if tint != 0:
                tint_factor = tint / 100
                # Magenta: decrease green
                # Green: increase green
                img_array[:, :, 1] *= (1 - tint_factor * 0.2)  # Green channel

        # Clip values and convert back
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)
        return Image.fromarray(img_array)

    def auto_enhance(self, image_path):
        """Apply automatic enhancement based on image analysis"""
        img = Image.open(image_path)

        # Convert to RGB if necessary
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')

        # Analyze image
        img_array = np.array(img)
        mean_brightness = np.mean(img_array)
        std_dev = np.std(img_array)

        # Calculate adjustment parameters
        brightness_adj = 0
        contrast_adj = 0
        saturation_adj = 0

        # Adjust brightness if image is too dark or too bright
        if mean_brightness < 100:
            brightness_adj = 20
        elif mean_brightness > 180:
            brightness_adj = -15

        # Adjust contrast if image lacks contrast
        if std_dev < 50:
            contrast_adj = 25

        # Slight saturation boost for most images
        saturation_adj = 10

        # Apply adjustments
        return self.process(
            image_path,
            brightness=brightness_adj,
            contrast=contrast_adj,
            saturation=saturation_adj,
            sharpness=10  # Light sharpening
        )

    def resize_for_instagram(self, image_path, aspect_ratio='square'):
        """Resize image for Instagram with proper aspect ratio"""
        img = Image.open(image_path)

        # Instagram recommended sizes
        sizes = {
            'square': (1080, 1080),
            'landscape': (1080, 608),  # 1.91:1
            'portrait': (1080, 1350),  # 4:5
            'story': (1080, 1920)  # 9:16
        }

        target_size = sizes.get(aspect_ratio, sizes['square'])

        # Calculate resize maintaining aspect ratio
        img.thumbnail(target_size, Image.Resampling.LANCZOS)

        # Create new image with exact dimensions and paste
        new_img = Image.new('RGB', target_size, (255, 255, 255))

        # Center the image
        x = (target_size[0] - img.size[0]) // 2
        y = (target_size[1] - img.size[1]) // 2
        new_img.paste(img, (x, y))

        # Generate output path
        path = Path(image_path)
        output_path = path.parent / f"{path.stem}_{aspect_ratio}{path.suffix}"
        new_img.save(output_path, quality=95, optimize=True)

        return str(output_path)