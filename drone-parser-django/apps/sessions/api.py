"""
Sessions API - REST endpoints for photo sessions.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import PhotoSession, SessionPhoto
from .serializers import PhotoSessionListSerializer, PhotoSessionDetailSerializer


class PhotoSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for photo sessions.

    list: Get all published sessions
    retrieve: Get session detail with photos
    """
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        qs = PhotoSession.objects.filter(is_published=True)

        # Optional filters
        session_type = self.request.query_params.get('type')
        if session_type:
            qs = qs.filter(session_type=session_type)

        year = self.request.query_params.get('year')
        if year:
            qs = qs.filter(session_date__year=year)

        return qs.prefetch_related('photos')

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PhotoSessionDetailSerializer
        return PhotoSessionListSerializer

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get sessions with featured photos."""
        sessions = self.get_queryset().filter(
            photos__is_featured=True
        ).distinct()[:6]
        serializer = PhotoSessionListSerializer(sessions, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def types(self, request):
        """Get available session types."""
        return Response([
            {'value': t[0], 'label': t[1]}
            for t in PhotoSession.SESSION_TYPES
        ])
