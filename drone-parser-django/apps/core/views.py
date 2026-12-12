"""
Core views - Home, About, Contact, Living Frames, error handlers.
"""

from django.shortcuts import render, redirect
from django.contrib import messages

from .forms import ContactForm
from .feature_flags import is_enabled


def home(request):
    """Public landing page / storefront."""
    from apps.sessions.models import PhotoSession, SessionPhoto

    sessions = PhotoSession.objects.filter(is_published=True)
    photos = SessionPhoto.objects.filter(session__is_published=True, is_for_sale=True)

    featured_photos = photos.filter(is_featured=True).exclude(
        web_image=""
    ).select_related("session")[:8]

    if featured_photos.count() < 4:
        featured_photos = photos.exclude(web_image="").select_related("session")[:8]

    recent_sessions = sessions.order_by("-session_date")[:6]
    for s in recent_sessions:
        s.cover_photo = s.photos.exclude(web_image="").first()

    return render(request, "home.html", {
        "session_count": sessions.count(),
        "photo_count": photos.count(),
        "featured_photos": featured_photos,
        "recent_sessions": recent_sessions,
    })


def about(request):
    return render(request, "about.html")


def contact(request):
    if not is_enabled('contact_form'):
        from django.http import Http404
        raise Http404

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! Your enquiry has been sent. I'll get back to you within 24 hours.")
            return redirect('contact')
    else:
        form = ContactForm()

    return render(request, "contact.html", {"form": form})


def living_frames(request):
    if not is_enabled('living_frames'):
        from django.http import Http404
        raise Http404

    scenes = [
        {'name': 'Rossbeigh Waves', 'emoji': '🌊', 'tag': 'Calming', 'gradient': 'from-blue-500 to-cyan-600'},
        {'name': 'Gap of Dunloe', 'emoji': '⛰️', 'tag': 'Majestic', 'gradient': 'from-emerald-600 to-green-800'},
        {'name': 'Cromane Sunset', 'emoji': '🌅', 'tag': 'Warm', 'gradient': 'from-orange-400 to-rose-500'},
        {'name': 'Dingle Bay Morning', 'emoji': '🌤️', 'tag': 'Fresh', 'gradient': 'from-sky-400 to-blue-500'},
        {'name': 'Killorglin Snow', 'emoji': '❄️', 'tag': 'Serene', 'gradient': 'from-slate-400 to-gray-600'},
        {'name': 'Caher Mountain', 'emoji': '🏔️', 'tag': 'Epic', 'gradient': 'from-gray-700 to-gray-900'},
        {'name': 'Atlantic Storm', 'emoji': '⛈️', 'tag': 'Dramatic', 'gradient': 'from-gray-600 to-blue-900'},
        {'name': 'Beach at Dingle', 'emoji': '🏖️', 'tag': 'Peaceful', 'gradient': 'from-teal-400 to-emerald-500'},
    ]

    return render(request, "living_frames.html", {"scenes": scenes})


def frame_player(request):
    """Full-screen Living Frame video player. Works on any device."""
    return render(request, "frame_player.html")


def custom_404(request, exception):
    return render(request, '404.html', status=404)


def custom_500(request):
    return render(request, '500.html', status=500)
