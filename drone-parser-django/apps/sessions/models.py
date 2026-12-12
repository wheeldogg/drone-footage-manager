"""
Sessions models - Photo session and related models.
"""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from apps.core.models import TimeStampedModel, PublishableModel, SluggedModel


class PhotoSession(TimeStampedModel, PublishableModel, SluggedModel):
    """
    A photo session representing a day's shooting.
    Links to raw photo folders and contains session metadata.
    """
    SESSION_TYPES = [
        ('drone', 'Drone'),
        ('portrait', 'Portrait'),
        ('landscape', 'Landscape'),
        ('event', 'Event'),
        ('product', 'Product'),
        ('other', 'Other'),
    ]

    session_date = models.DateField()
    session_type = models.CharField(max_length=20, choices=SESSION_TYPES, default='drone')

    # Folder paths (Dropbox structure)
    raw_photos_path = models.CharField(
        max_length=500,
        help_text="Path to raw photos folder relative to Dropbox base"
    )
    raw_videos_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Path to raw videos folder relative to Dropbox base"
    )
    processed_photos_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Path to processed/edited photos"
    )

    # Location and metadata
    location_name = models.CharField(max_length=200)
    location_coordinates = models.CharField(
        max_length=100,
        blank=True,
        help_text="GPS coordinates (lat, lng)"
    )
    notes = models.TextField(blank=True)
    weather = models.CharField(max_length=200, blank=True)
    equipment = models.CharField(
        max_length=200,
        blank=True,
        help_text="Camera/drone equipment used"
    )

    # Stats (auto-populated from photos)
    photo_count = models.PositiveIntegerField(default=0)
    video_count = models.PositiveIntegerField(default=0)

    # Featured image
    cover_image = models.ImageField(
        upload_to='sessions/covers/',
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-session_date', '-created_at']
        verbose_name = 'Photo Session'
        verbose_name_plural = 'Photo Sessions'

    def __str__(self):
        return f"{self.title} ({self.session_date})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.title}-{self.session_date}")
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('sessions:session-detail', kwargs={'slug': self.slug})

    def update_counts(self):
        """Update photo and video counts from related objects."""
        self.photo_count = self.photos.count()
        self.save(update_fields=['photo_count'])


class SessionPhoto(TimeStampedModel):
    """
    Individual photo within a session.
    Stores paths to original and processed versions.
    """
    session = models.ForeignKey(
        PhotoSession,
        on_delete=models.CASCADE,
        related_name='photos'
    )

    # File paths
    original_path = models.CharField(
        max_length=500,
        help_text="Path to original/raw file"
    )
    web_image = models.ImageField(
        upload_to='photos/web/',
        null=True,
        blank=True,
        help_text="Web-optimized version"
    )
    thumbnail = models.ImageField(
        upload_to='photos/thumbs/',
        null=True,
        blank=True,
        help_text="Small thumbnail"
    )
    watermarked = models.ImageField(
        upload_to='photos/watermarked/',
        null=True,
        blank=True,
        help_text="Watermarked preview version"
    )

    # Metadata
    caption = models.CharField(max_length=500, blank=True)
    camera_settings = models.JSONField(
        default=dict,
        blank=True,
        help_text="EXIF data: aperture, shutter speed, ISO, etc."
    )
    taken_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the photo was taken (from EXIF)"
    )

    # Display options
    is_featured = models.BooleanField(
        default=False,
        help_text="Show prominently in galleries"
    )
    is_for_sale = models.BooleanField(
        default=True,
        help_text="Available for purchase"
    )
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ['sort_order', 'taken_at', 'created_at']
        verbose_name = 'Session Photo'
        verbose_name_plural = 'Session Photos'

    def __str__(self):
        return f"Photo {self.pk} - {self.session.title}"

    @property
    def filename(self):
        """Extract filename from original path."""
        from pathlib import Path
        return Path(self.original_path).name

    def get_display_image(self):
        """Get the best available image for display."""
        if self.watermarked:
            return self.watermarked
        if self.web_image:
            return self.web_image
        if self.thumbnail:
            return self.thumbnail
        return None
