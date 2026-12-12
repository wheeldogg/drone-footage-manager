"""
Gallery models.
The main photo models are in the sessions app (SessionPhoto).
This app provides additional gallery-specific functionality.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class GalleryCollection(TimeStampedModel):
    """
    A curated collection of photos for display.
    Allows grouping photos from different sessions.
    """
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='collections/covers/', null=True, blank=True)
    photos = models.ManyToManyField(
        'photo_sessions.SessionPhoto',
        related_name='collections',
        blank=True
    )
    is_published = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'title']
        verbose_name = 'Gallery Collection'
        verbose_name_plural = 'Gallery Collections'

    def __str__(self):
        return self.title

    @property
    def photo_count(self):
        return self.photos.count()
