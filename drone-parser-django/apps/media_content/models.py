"""
Media Content models - Music tracks and social media links.
"""

from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

from apps.core.models import TimeStampedModel, PublishableModel, SluggedModel


class MusicTrack(TimeStampedModel, PublishableModel, SluggedModel):
    """
    Music track for portfolio or background music.
    """
    GENRES = [
        ('ambient', 'Ambient'),
        ('electronic', 'Electronic'),
        ('chill', 'Chill'),
        ('cinematic', 'Cinematic'),
        ('house', 'House'),
        ('techno', 'Techno'),
        ('other', 'Other'),
    ]

    # File or external links
    audio_file = models.FileField(
        upload_to='music/',
        null=True,
        blank=True,
        help_text="Upload audio file (optional)"
    )
    spotify_url = models.URLField(blank=True, help_text="Spotify track URL")
    soundcloud_url = models.URLField(blank=True, help_text="SoundCloud track URL")
    apple_music_url = models.URLField(blank=True, help_text="Apple Music URL")
    youtube_url = models.URLField(blank=True, help_text="YouTube URL")

    # Metadata
    description = models.TextField(blank=True)
    genre = models.CharField(max_length=20, choices=GENRES, blank=True)
    duration_seconds = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duration in seconds"
    )
    bpm = models.PositiveIntegerField(null=True, blank=True, help_text="Beats per minute")

    # Cover art
    cover_art = models.ImageField(
        upload_to='music/covers/',
        null=True,
        blank=True
    )

    # Related content
    related_session = models.ForeignKey(
        'photo_sessions.PhotoSession',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='music_tracks',
        help_text="Photo session this track is associated with"
    )

    release_date = models.DateField(null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', '-release_date', '-created_at']
        verbose_name = 'Music Track'
        verbose_name_plural = 'Music Tracks'

    def __str__(self):
        return self.title

    @property
    def duration_display(self):
        """Get human-readable duration."""
        if not self.duration_seconds:
            return ''
        minutes, seconds = divmod(self.duration_seconds, 60)
        return f"{minutes}:{seconds:02d}"

    @property
    def has_streaming_link(self):
        """Check if track has any streaming links."""
        return any([
            self.spotify_url,
            self.soundcloud_url,
            self.apple_music_url,
            self.youtube_url
        ])


class SocialMediaLink(TimeStampedModel):
    """
    Social media link attached to any content.
    Uses Django's generic relations.
    """
    PLATFORMS = [
        ('youtube', 'YouTube'),
        ('instagram', 'Instagram'),
        ('tiktok', 'TikTok'),
        ('facebook', 'Facebook'),
        ('twitter', 'Twitter/X'),
        ('linkedin', 'LinkedIn'),
        ('vimeo', 'Vimeo'),
        ('other', 'Other'),
    ]

    platform = models.CharField(max_length=20, choices=PLATFORMS)
    url = models.URLField()
    title = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)

    # Embed data (for videos)
    embed_code = models.TextField(blank=True, help_text="Optional embed HTML")
    thumbnail_url = models.URLField(blank=True)

    # Generic relation to attach to any model
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        limit_choices_to={
            'app_label__in': ['photo_sessions', 'media_content', 'gallery']
        }
    )
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')

    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', '-created_at']
        verbose_name = 'Social Media Link'
        verbose_name_plural = 'Social Media Links'
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f"{self.get_platform_display()}: {self.title or self.url}"

    @property
    def platform_icon(self):
        """Get CSS class for platform icon."""
        icons = {
            'youtube': 'fab fa-youtube',
            'instagram': 'fab fa-instagram',
            'tiktok': 'fab fa-tiktok',
            'facebook': 'fab fa-facebook',
            'twitter': 'fab fa-twitter',
            'linkedin': 'fab fa-linkedin',
            'vimeo': 'fab fa-vimeo',
        }
        return icons.get(self.platform, 'fas fa-link')
