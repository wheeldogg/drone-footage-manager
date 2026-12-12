"""
Sessions views - Web interface for photo sessions.
"""

from django.views.generic import ListView, DetailView
from django.shortcuts import get_object_or_404

from .models import PhotoSession, SessionPhoto


class SessionListView(ListView):
    """List all published photo sessions."""
    model = PhotoSession
    template_name = 'sessions/session_list.html'
    context_object_name = 'sessions'
    paginate_by = 12

    def get_queryset(self):
        qs = PhotoSession.objects.filter(is_published=True)

        # Filter by type
        session_type = self.request.GET.get('type')
        if session_type:
            qs = qs.filter(session_type=session_type)

        # Filter by year
        year = self.request.GET.get('year')
        if year:
            qs = qs.filter(session_date__year=year)

        return qs.prefetch_related('photos')

    def get_template_names(self):
        if self.request.htmx:
            return ['sessions/partials/session_grid.html']
        return [self.template_name]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['session_types'] = PhotoSession.SESSION_TYPES
        context['years'] = PhotoSession.objects.filter(
            is_published=True
        ).dates('session_date', 'year', order='DESC')
        return context


class SessionDetailView(DetailView):
    """Detail view for a single photo session."""
    model = PhotoSession
    template_name = 'sessions/session_detail.html'
    context_object_name = 'session'

    def get_queryset(self):
        if self.request.user.is_staff:
            return PhotoSession.objects.all()
        return PhotoSession.objects.filter(is_published=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['photos'] = self.object.photos.all()
        context['featured_photos'] = self.object.photos.filter(is_featured=True)
        return context
