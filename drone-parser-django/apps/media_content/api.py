"""
Media Content API - REST endpoints for music tracks.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import MusicTrack
from .serializers import MusicTrackSerializer, MusicTrackDetailSerializer


class MusicTrackViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for music tracks.

    list: Get all published tracks
    retrieve: Get track detail
    """
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = MusicTrack.objects.filter(is_published=True)

        # Filter by genre
        genre = self.request.query_params.get('genre')
        if genre:
            qs = qs.filter(genre=genre)

        # Filter by related session
        session = self.request.query_params.get('session')
        if session:
            qs = qs.filter(related_session__slug=session)

        return qs

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MusicTrackDetailSerializer
        return MusicTrackSerializer

    @action(detail=False, methods=['get'])
    def genres(self, request):
        """Get available genres."""
        return Response([
            {'value': g[0], 'label': g[1]}
            for g in MusicTrack.GENRES
        ])

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured/recent tracks."""
        tracks = self.get_queryset()[:6]
        serializer = self.get_serializer(tracks, many=True)
        return Response(serializer.data)
