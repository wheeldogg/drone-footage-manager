"""
Gallery admin configuration.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import GalleryCollection


@admin.register(GalleryCollection)
class GalleryCollectionAdmin(admin.ModelAdmin):
    """Admin for GalleryCollection model."""
    list_display = ['title', 'cover_preview', 'photo_count', 'is_published', 'sort_order', 'created_at']
    list_filter = ['is_published']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ['photos']
    readonly_fields = ['cover_preview', 'created_at', 'updated_at']

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'description')
        }),
        ('Images', {
            'fields': ('cover_image', 'cover_preview', 'photos')
        }),
        ('Display', {
            'fields': ('is_published', 'sort_order')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def cover_preview(self, obj):
        if obj.cover_image:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 150px;" />',
                obj.cover_image.url
            )
        return '-'
    cover_preview.short_description = 'Cover Preview'

    def photo_count(self, obj):
        return obj.photo_count
    photo_count.short_description = 'Photos'
