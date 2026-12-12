"""
Gallery API - REST endpoints for photos.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sessions.models import SessionPhoto
from apps.sessions.serializers import SessionPhotoSerializer


class SessionPhotoViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for photos.

    list: Get all for-sale photos
    retrieve: Get photo detail with product options
    """
    serializer_class = SessionPhotoSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = SessionPhoto.objects.filter(
            session__is_published=True,
            is_for_sale=True
        ).select_related('session')

        # Optional filters
        session = self.request.query_params.get('session')
        if session:
            qs = qs.filter(session__slug=session)

        featured = self.request.query_params.get('featured')
        if featured:
            qs = qs.filter(is_featured=True)

        return qs

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured photos."""
        photos = self.get_queryset().filter(is_featured=True)[:12]
        serializer = self.get_serializer(photos, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def related(self, request, pk=None):
        """Get related photos from the same session."""
        photo = self.get_object()
        related = SessionPhoto.objects.filter(
            session=photo.session,
            is_for_sale=True
        ).exclude(pk=photo.pk)[:6]
        serializer = self.get_serializer(related, many=True)
        return Response(serializer.data)
