"""
Sessions serializers for REST API.
"""

from rest_framework import serializers
from .models import PhotoSession, SessionPhoto


class SessionPhotoSerializer(serializers.ModelSerializer):
    """Serializer for SessionPhoto model."""
    display_image = serializers.SerializerMethodField()

    class Meta:
        model = SessionPhoto
        fields = [
            'id', 'caption', 'thumbnail', 'web_image', 'watermarked',
            'display_image', 'is_featured', 'is_for_sale', 'camera_settings',
            'taken_at', 'sort_order'
        ]

    def get_display_image(self, obj):
        request = self.context.get('request')
        image = obj.get_display_image()
        if image and request:
            return request.build_absolute_uri(image.url)
        return None


class PhotoSessionListSerializer(serializers.ModelSerializer):
    """Serializer for PhotoSession list view."""
    cover_image_url = serializers.SerializerMethodField()
    session_type_display = serializers.CharField(
        source='get_session_type_display',
        read_only=True
    )

    class Meta:
        model = PhotoSession
        fields = [
            'id', 'title', 'slug', 'session_date', 'session_type',
            'session_type_display', 'location_name', 'photo_count',
            'cover_image', 'cover_image_url'
        ]

    def get_cover_image_url(self, obj):
        request = self.context.get('request')
        if obj.cover_image and request:
            return request.build_absolute_uri(obj.cover_image.url)
        return None


class PhotoSessionDetailSerializer(serializers.ModelSerializer):
    """Serializer for PhotoSession detail view."""
    photos = SessionPhotoSerializer(many=True, read_only=True)
    session_type_display = serializers.CharField(
        source='get_session_type_display',
        read_only=True
    )
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = PhotoSession
        fields = [
            'id', 'title', 'slug', 'session_date', 'session_type',
            'session_type_display', 'location_name', 'location_coordinates',
            'notes', 'weather', 'equipment', 'photo_count', 'video_count',
            'cover_image', 'cover_image_url', 'is_published', 'published_at',
            'created_at', 'photos'
        ]

    def get_cover_image_url(self, obj):
        request = self.context.get('request')
        if obj.cover_image and request:
            return request.build_absolute_uri(obj.cover_image.url)
        return None
