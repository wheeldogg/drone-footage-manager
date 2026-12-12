"""
Media Content admin configuration.
"""

from django.contrib import admin
from django.contrib.contenttypes.admin import GenericTabularInline
from django.utils.html import format_html

from .models import MusicTrack, SocialMediaLink


class SocialMediaLinkInline(GenericTabularInline):
    """Generic inline for social media links."""
    model = SocialMediaLink
    extra = 0
    fields = ['platform', 'url', 'title', 'sort_order']


@admin.register(MusicTrack)
class MusicTrackAdmin(admin.ModelAdmin):
    """Admin for MusicTrack model."""
    list_display = [
        'title', 'cover_preview', 'genre', 'duration_display',
        'has_streaming', 'is_published', 'release_date', 'sort_order'
    ]
    list_filter = ['genre', 'is_published', 'release_date']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'release_date'
    list_editable = ['is_published', 'sort_order']
    readonly_fields = ['cover_preview', 'created_at', 'updated_at']

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'description')
        }),
        ('Media', {
            'fields': ('audio_file', 'cover_art', 'cover_preview')
        }),
        ('Streaming Links', {
            'fields': ('spotify_url', 'soundcloud_url', 'apple_music_url', 'youtube_url')
        }),
        ('Metadata', {
            'fields': ('genre', 'duration_seconds', 'bpm', 'release_date')
        }),
        ('Related Content', {
            'fields': ('related_session',)
        }),
        ('Publishing', {
            'fields': ('is_published', 'published_at', 'sort_order')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def cover_preview(self, obj):
        if obj.cover_art:
            return format_html(
                '<img src="{}" style="max-height: 60px; max-width: 60px;" />',
                obj.cover_art.url
            )
        return '-'
    cover_preview.short_description = 'Cover'

    def has_streaming(self, obj):
        return obj.has_streaming_link
    has_streaming.boolean = True
    has_streaming.short_description = 'Streaming'


@admin.register(SocialMediaLink)
class SocialMediaLinkAdmin(admin.ModelAdmin):
    """Admin for SocialMediaLink model."""
    list_display = ['platform', 'title', 'url_display', 'content_type', 'object_id', 'sort_order']
    list_filter = ['platform', 'content_type']
    search_fields = ['title', 'url', 'description']
    list_editable = ['sort_order']

    fieldsets = (
        (None, {
            'fields': ('platform', 'url', 'title', 'description')
        }),
        ('Embed', {
            'fields': ('embed_code', 'thumbnail_url'),
            'classes': ('collapse',)
        }),
        ('Attached To', {
            'fields': ('content_type', 'object_id')
        }),
        ('Display', {
            'fields': ('sort_order',)
        }),
    )

    def url_display(self, obj):
        return format_html(
            '<a href="{}" target="_blank">{}</a>',
            obj.url, obj.url[:50] + '...' if len(obj.url) > 50 else obj.url
        )
    url_display.short_description = 'URL'
