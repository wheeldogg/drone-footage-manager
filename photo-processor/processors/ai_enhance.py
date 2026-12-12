import json
import os
from pathlib import Path
from processors.basic import BasicProcessor
import re

class AIEnhancer:
    """AI-powered image enhancement using natural language prompts"""

    def __init__(self):
        self.processor = BasicProcessor()

        # Keyword mappings for prompt interpretation
        self.keyword_mappings = {
            'brightness': {
                'keywords': ['bright', 'brighter', 'lighten', 'lighter', 'illuminate'],
                'negative': ['dark', 'darker', 'dim', 'dimmer'],
                'adjustment': 'brightness'
            },
            'contrast': {
                'keywords': ['contrast', 'pop', 'punchy', 'dramatic', 'bold'],
                'negative': ['flat', 'soft', 'muted'],
                'adjustment': 'contrast'
            },
            'saturation': {
                'keywords': ['vibrant', 'colorful', 'saturate', 'vivid', 'rich'],
                'negative': ['desaturate', 'muted', 'subtle', 'pale'],
                'adjustment': 'saturation'
            },
            'sharpness': {
                'keywords': ['sharp', 'crisp', 'clear', 'detail', 'focus'],
                'negative': ['soft', 'blur', 'smooth'],
                'adjustment': 'sharpness'
            },
            'temperature': {
                'keywords': ['warm', 'golden', 'sunset', 'cozy'],
                'negative': ['cool', 'cold', 'blue', 'icy'],
                'adjustment': 'temperature'
            },
            'highlights': {
                'keywords': ['highlights', 'bright areas', 'whites'],
                'negative': ['reduce highlights', 'tone down'],
                'adjustment': 'highlights'
            },
            'shadows': {
                'keywords': ['shadows', 'dark areas', 'blacks', 'lift shadows'],
                'negative': ['darken shadows', 'deepen shadows'],
                'adjustment': 'shadows'
            }
        }

        # Preset style mappings
        self.style_presets = {
            'instagram': {
                'brightness': 10,
                'contrast': 15,
                'saturation': 20,
                'sharpness': 15
            },
            'moody': {
                'brightness': -10,
                'contrast': 25,
                'saturation': -10,
                'shadows': -20
            },
            'sunny': {
                'brightness': 20,
                'contrast': 10,
                'saturation': 25,
                'temperature': 30,
                'highlights': 10
            },
            'vintage': {
                'brightness': 5,
                'contrast': -10,
                'saturation': -20,
                'temperature': 20
            },
            'nature': {
                'brightness': 5,
                'contrast': 10,
                'saturation': 30,
                'sharpness': 20
            }
        }

    def enhance_from_prompt(self, image_path, prompt):
        """
        Enhance image based on natural language prompt
        Returns both the adjustments dict and the processed image path
        """
        # Parse prompt to extract adjustments
        adjustments = self._parse_prompt(prompt.lower())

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

        return adjustments, processed_path

    def _parse_prompt(self, prompt):
        """Parse natural language prompt into adjustment parameters"""
        adjustments = {}

        # Check for intensity modifiers
        intensity_modifiers = {
            'very': 1.5,
            'extremely': 2.0,
            'super': 1.8,
            'slightly': 0.5,
            'a bit': 0.5,
            'a little': 0.4,
            'more': 1.2,
            'much more': 1.6,
            'less': 0.8
        }

        # Check for style presets first
        for style, preset in self.style_presets.items():
            if style in prompt:
                adjustments.update(preset)

        # Parse individual adjustments
        for category, mapping in self.keyword_mappings.items():
            # Check positive keywords
            for keyword in mapping['keywords']:
                if keyword in prompt:
                    # Determine intensity
                    intensity = 1.0
                    for modifier, multiplier in intensity_modifiers.items():
                        pattern = f"{modifier}\\s+{keyword}|{keyword}.*{modifier}"
                        if re.search(pattern, prompt):
                            intensity = multiplier
                            break

                    base_value = 30  # Base adjustment value
                    adjustments[mapping['adjustment']] = int(base_value * intensity)

            # Check negative keywords
            for keyword in mapping.get('negative', []):
                if keyword in prompt:
                    # Determine intensity
                    intensity = 1.0
                    for modifier, multiplier in intensity_modifiers.items():
                        pattern = f"{modifier}\\s+{keyword}|{keyword}.*{modifier}"
                        if re.search(pattern, prompt):
                            intensity = multiplier
                            break

                    base_value = -30  # Negative adjustment
                    adjustments[mapping['adjustment']] = int(base_value * intensity)

        # Handle specific scenarios
        if 'sunset' in prompt or 'sunrise' in prompt:
            adjustments.update({
                'temperature': 40,
                'saturation': 20,
                'contrast': 15
            })

        if 'landscape' in prompt:
            adjustments.update({
                'saturation': 25,
                'contrast': 20,
                'sharpness': 25
            })

        if 'portrait' in prompt:
            adjustments.update({
                'brightness': 10,
                'contrast': 5,
                'saturation': -5,
                'temperature': 10
            })

        if 'black and white' in prompt or 'monochrome' in prompt:
            adjustments.update({
                'saturation': -100,
                'contrast': 30
            })

        if 'night' in prompt or 'evening' in prompt:
            adjustments.update({
                'brightness': -15,
                'shadows': 20,
                'temperature': -20
            })

        if 'enhance' in prompt and not any(adj for adj in adjustments):
            # Generic enhancement if no specific adjustments detected
            adjustments = self.processor.auto_enhance(prompt)

        return adjustments

    def suggest_adjustments(self, image_path):
        """Analyze image and suggest AI adjustments"""
        # This could be expanded to use actual image analysis
        # For now, returns basic suggestions

        from PIL import Image
        import numpy as np

        img = Image.open(image_path)
        img_array = np.array(img)

        suggestions = []
        adjustments = {}

        # Analyze brightness
        mean_brightness = np.mean(img_array)
        if mean_brightness < 100:
            suggestions.append("Image appears dark - suggesting brightness increase")
            adjustments['brightness'] = 30
        elif mean_brightness > 200:
            suggestions.append("Image appears overexposed - suggesting brightness decrease")
            adjustments['brightness'] = -20

        # Analyze contrast
        std_dev = np.std(img_array)
        if std_dev < 40:
            suggestions.append("Low contrast detected - suggesting contrast boost")
            adjustments['contrast'] = 30

        # Analyze color saturation
        if len(img_array.shape) == 3:
            # Calculate saturation as difference between max and min channels
            max_channel = np.max(img_array, axis=2)
            min_channel = np.min(img_array, axis=2)
            saturation = np.mean(max_channel - min_channel)

            if saturation < 50:
                suggestions.append("Low color saturation - suggesting vibrancy boost")
                adjustments['saturation'] = 25

        return {
            'suggestions': suggestions,
            'adjustments': adjustments
        }

    def batch_enhance(self, image_paths, prompt):
        """Apply the same AI enhancement to multiple images"""
        results = []

        # Parse prompt once for all images
        adjustments = self._parse_prompt(prompt.lower())

        for image_path in image_paths:
            try:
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

                results.append({
                    'original': image_path,
                    'processed': processed_path,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'original': image_path,
                    'error': str(e),
                    'status': 'failed'
                })

        return results