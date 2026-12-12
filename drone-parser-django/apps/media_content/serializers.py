"""
Media Content serializers for REST API.
"""

from rest_framework import serializers
from .models import MusicTrack, SocialMediaLink


class SocialMediaLinkSerializer(serializers.ModelSerializer):
    """Serializer for SocialMediaLink model."""
    platform_display = serializers.CharField(source='get_platform_display', read_only=True)

    class Meta:
        model = SocialMediaLink
        fields = ['id', 'platform', 'platform_display', 'url', 'title', 'thumbnail_url']


class MusicTrackSerializer(serializers.ModelSerializer):
    """Serializer for MusicTrack list view."""
    genre_display = serializers.CharField(source='get_genre_display', read_only=True)
    duration_display = serializers.CharField(read_only=True)
    cover_art_url = serializers.SerializerMethodField()

    class Meta:
        model = MusicTrack
        fields = [
            'id', 'title', 'slug', 'genre', 'genre_display',
            'duration_seconds', 'duration_display', 'cover_art', 'cover_art_url',
            'spotify_url', 'soundcloud_url', 'release_date'
        ]

    def get_cover_art_url(self, obj):
        request = self.context.get('request')
        if obj.cover_art and request:
            return request.build_absolute_uri(obj.cover_art.url)
        return None


class MusicTrackDetailSerializer(serializers.ModelSerializer):
    """Serializer for MusicTrack detail view."""
    genre_display = serializers.CharField(source='get_genre_display', read_only=True)
    duration_display = serializers.CharField(read_only=True)
    cover_art_url = serializers.SerializerMethodField()
    related_session_slug = serializers.CharField(
        source='related_session.slug',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = MusicTrack
        fields = [
            'id', 'title', 'slug', 'description', 'genre', 'genre_display',
            'duration_seconds', 'duration_display', 'bpm',
            'cover_art', 'cover_art_url', 'audio_file',
            'spotify_url', 'soundcloud_url', 'apple_music_url', 'youtube_url',
            'release_date', 'related_session_slug',
            'created_at'
        ]

    def get_cover_art_url(self, obj):
        request = self.context.get('request')
        if obj.cover_art and request:
            return request.build_absolute_uri(obj.cover_art.url)
        return None
