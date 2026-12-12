"""
Template tags for gallery photo URLs.
Always routes through the serve endpoint for consistent watermarking.
"""

from pathlib import Path

from django import template
from django.urls import reverse

register = template.Library()


def _original_exists(photo):
    """Check if the original file exists and has content."""
    try:
        p = Path(photo.original_path)
        return p.exists() and p.stat().st_size > 0
    except Exception:
        return False


@register.simple_tag
def photo_url(photo, size='web'):
    """
    Get the best available URL for a photo.
    Routes through serve endpoint for watermarking on public views.
    Falls back to pre-generated media images.
    """
    # If original exists on disk, use the serve endpoint (handles watermarks + caching)
    if _original_exists(photo):
        return reverse('gallery:serve-photo', args=[photo.pk]) + f'?size={size}'

    # Fall back to pre-generated images
    if size == 'thumb':
        if photo.thumbnail:
            return photo.thumbnail.url
        if photo.web_image:
            return photo.web_image.url
    else:
        if photo.web_image:
            return photo.web_image.url
        if photo.thumbnail:
            return photo.thumbnail.url

    return ''


@register.simple_tag
def photo_available(photo):
    """Check if a photo has any displayable image."""
    if photo.web_image or photo.thumbnail:
        return True
    return _original_exists(photo)
