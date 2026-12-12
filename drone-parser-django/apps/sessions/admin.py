"""
Sessions admin configuration.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import PhotoSession, SessionPhoto


class SessionPhotoInline(admin.TabularInline):
    """Inline admin for session photos."""
    model = SessionPhoto
    extra = 0
    fields = ['thumbnail_preview', 'caption', 'is_featured', 'is_for_sale', 'sort_order']
    readonly_fields = ['thumbnail_preview']
    ordering = ['sort_order']

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html(
                '<img src="{}" style="max-height: 50px; max-width: 80px;" />',
                obj.thumbnail.url
            )
        return '-'
    thumbnail_preview.short_description = 'Preview'


@admin.register(PhotoSession)
class PhotoSessionAdmin(admin.ModelAdmin):
    """Admin for PhotoSession model."""
    list_display = [
        'title', 'session_date', 'session_type', 'location_name',
        'photo_count', 'is_published', 'created_at'
    ]
    list_filter = ['session_type', 'is_published', 'session_date']
    search_fields = ['title', 'location_name', 'notes']
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'session_date'
    readonly_fields = ['photo_count', 'video_count', 'created_at', 'updated_at']

    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'session_date', 'session_type')
        }),
        ('Location', {
            'fields': ('location_name', 'location_coordinates', 'weather')
        }),
        ('Folder Paths', {
            'fields': ('raw_photos_path', 'raw_videos_path', 'processed_photos_path'),
            'classes': ('collapse',)
        }),
        ('Details', {
            'fields': ('notes', 'equipment', 'cover_image')
        }),
        ('Publishing', {
            'fields': ('is_published', 'published_at')
        }),
        ('Statistics', {
            'fields': ('photo_count', 'video_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    inlines = [SessionPhotoInline]

    actions = ['publish_sessions', 'unpublish_sessions', 'update_photo_counts']

    @admin.action(description='Publish selected sessions')
    def publish_sessions(self, request, queryset):
        count = queryset.update(is_published=True)
        self.message_user(request, f'{count} session(s) published.')

    @admin.action(description='Unpublish selected sessions')
    def unpublish_sessions(self, request, queryset):
        count = queryset.update(is_published=False)
        self.message_user(request, f'{count} session(s) unpublished.')

    @admin.action(description='Update photo counts')
    def update_photo_counts(self, request, queryset):
        for session in queryset:
            session.update_counts()
        self.message_user(request, f'Photo counts updated for {queryset.count()} session(s).')


@admin.register(SessionPhoto)
class SessionPhotoAdmin(admin.ModelAdmin):
    """Admin for SessionPhoto model."""
    list_display = [
        'thumbnail_preview', 'session', 'caption', 'is_featured',
        'is_for_sale', 'sort_order', 'created_at'
    ]
    list_filter = ['session', 'is_featured', 'is_for_sale']
    search_fields = ['caption', 'session__title', 'original_path']
    list_editable = ['is_featured', 'is_for_sale', 'sort_order']
    readonly_fields = ['thumbnail_preview', 'created_at', 'updated_at']
    raw_id_fields = ['session']

    fieldsets = (
        (None, {
            'fields': ('session', 'caption')
        }),
        ('Files', {
            'fields': ('original_path', 'web_image', 'thumbnail', 'watermarked')
        }),
        ('Metadata', {
            'fields': ('camera_settings', 'taken_at'),
            'classes': ('collapse',)
        }),
        ('Display', {
            'fields': ('is_featured', 'is_for_sale', 'sort_order')
        }),
        ('Preview', {
            'fields': ('thumbnail_preview',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def thumbnail_preview(self, obj):
        if obj.thumbnail:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 150px;" />',
                obj.thumbnail.url
            )
        elif obj.web_image:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 150px;" />',
                obj.web_image.url
            )
        return '-'
    thumbnail_preview.short_description = 'Preview'
