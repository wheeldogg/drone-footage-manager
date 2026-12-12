"""
Gallery views - Public photo gallery, image serving, and admin actions.
"""

import io
import json
import os
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView

from apps.sessions.models import SessionPhoto, PhotoSession
from .models import GalleryCollection

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

MEDIA_ROOT = Path(settings.MEDIA_ROOT)


class PhotoListView(ListView):
    """List all published photos available for sale."""
    model = SessionPhoto
    template_name = 'gallery/photo_list.html'
    context_object_name = 'photos'
    paginate_by = 40

    def get_queryset(self):
        qs = SessionPhoto.objects.filter(
            session__is_published=True,
            is_for_sale=True
        ).select_related('session')

        # Filter by session
        session_slug = self.request.GET.get('session')
        if session_slug:
            qs = qs.filter(session__slug=session_slug)

        # Filter by featured
        if self.request.GET.get('featured'):
            qs = qs.filter(is_featured=True)

        # Prioritize photos with images available
        from django.db.models import Case, When, Value, IntegerField
        qs = qs.annotate(
            has_image=Case(
                When(web_image='', thumbnail='', then=Value(1)),
                default=Value(0),
                output_field=IntegerField(),
            )
        ).order_by('has_image', '-session__session_date', 'sort_order')

        return qs

    def get_template_names(self):
        if self.request.htmx:
            return ['gallery/partials/photo_grid.html']
        return [self.template_name]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sessions'] = PhotoSession.objects.filter(
            is_published=True
        ).order_by('-session_date')
        context['collections'] = GalleryCollection.objects.filter(is_published=True)
        context['is_staff'] = self.request.user.is_staff
        return context


class PhotoDetailView(DetailView):
    """Detail view for a single photo with purchase options."""
    model = SessionPhoto
    template_name = 'gallery/photo_detail.html'
    context_object_name = 'photo'

    def get_queryset(self):
        return SessionPhoto.objects.filter(
            session__is_published=True,
            is_for_sale=True
        ).select_related('session')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_photos'] = SessionPhoto.objects.filter(
            session=self.object.session,
            is_for_sale=True
        ).exclude(pk=self.object.pk)[:8]
        context['is_staff'] = self.request.user.is_staff

        # Next/prev navigation
        session_photos = list(
            SessionPhoto.objects.filter(
                session=self.object.session, is_for_sale=True
            ).values_list('pk', flat=True).order_by('sort_order')
        )
        try:
            idx = session_photos.index(self.object.pk)
            context['prev_photo_pk'] = session_photos[idx - 1] if idx > 0 else None
            context['next_photo_pk'] = session_photos[idx + 1] if idx < len(session_photos) - 1 else None
        except ValueError:
            pass

        return context


class CollectionListView(ListView):
    """List all published collections."""
    model = GalleryCollection
    template_name = 'gallery/collection_list.html'
    context_object_name = 'collections'

    def get_queryset(self):
        return GalleryCollection.objects.filter(is_published=True)


class CollectionDetailView(DetailView):
    """Detail view for a collection."""
    model = GalleryCollection
    template_name = 'gallery/collection_detail.html'
    context_object_name = 'collection'

    def get_queryset(self):
        return GalleryCollection.objects.filter(is_published=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['photos'] = self.object.photos.filter(is_for_sale=True)
        return context


def _add_watermark(img, text="KERRYFROMABOVE.IE"):
    """Add a subtle diagonal watermark across the image."""
    if not HAS_PIL:
        return img

    # Create transparent overlay
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Scale font to image size
    font_size = max(20, int(img.width * 0.035))
    try:
        font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", font_size)
    except (OSError, IOError):
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except (OSError, IOError):
            font = ImageFont.load_default()

    # Get text size
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

    # Tile the watermark diagonally across the image
    spacing_x = tw + int(img.width * 0.15)
    spacing_y = th + int(img.height * 0.18)

    for y in range(-img.height, img.height * 2, spacing_y):
        for x in range(-img.width, img.width * 2, spacing_x):
            # Create a small image for the rotated text
            txt_img = Image.new('RGBA', (tw + 20, th + 20), (0, 0, 0, 0))
            txt_draw = ImageDraw.Draw(txt_img)
            txt_draw.text((10, 10), text, font=font, fill=(255, 255, 255, 35))
            rotated = txt_img.rotate(30, expand=True, resample=Image.BICUBIC)
            overlay.paste(rotated, (x, y), rotated)

    # Also add a single centered prominent watermark
    center_font_size = max(30, int(img.width * 0.05))
    try:
        center_font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", center_font_size)
    except (OSError, IOError):
        center_font = font

    center_bbox = draw.textbbox((0, 0), text, font=center_font)
    ctw = center_bbox[2] - center_bbox[0]
    cth = center_bbox[3] - center_bbox[1]
    cx = (img.width - ctw) // 2
    cy = (img.height - cth) // 2
    draw.text((cx, cy), text, font=center_font, fill=(255, 255, 255, 55))

    # Composite
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    watermarked = Image.alpha_composite(img, overlay)
    return watermarked.convert('RGB')


def serve_dropbox_photo(request, photo_id):
    """
    Serve a photo directly from Dropbox, with on-demand resize, watermark + cache.
    URL: /gallery/serve/<photo_id>/?size=thumb|web|full
    Staff users get unwatermarked images for review.
    """
    try:
        photo = SessionPhoto.objects.select_related('session').get(pk=photo_id)
    except SessionPhoto.DoesNotExist:
        raise Http404

    original = Path(photo.original_path)
    if not original.exists() or original.stat().st_size == 0:
        raise Http404("Photo not available locally")

    size = request.GET.get('size', 'web')
    is_staff = request.user.is_authenticated and request.user.is_staff

    # Staff get clean images, public get watermarked
    cache_prefix = "staff" if is_staff else "public"
    cache_dir = MEDIA_ROOT / "cache" / cache_prefix / size
    cache_file = cache_dir / f"{photo_id}.jpg"

    if cache_file.exists():
        with open(cache_file, 'rb') as f:
            resp = HttpResponse(f.read(), content_type='image/jpeg')
            resp['Cache-Control'] = 'public, max-age=86400'
            return resp

    if not HAS_PIL:
        with open(original, 'rb') as f:
            return HttpResponse(f.read(), content_type='image/jpeg')

    try:
        img = Image.open(original)
        img = ImageOps.exif_transpose(img)
    except Exception:
        raise Http404("Cannot read image")

    # Resize
    if size == 'thumb':
        img.thumbnail((400, 400), Image.LANCZOS)
    elif size == 'web':
        if img.width > 1600:
            ratio = 1600 / img.width
            img = img.resize((1600, int(img.height * ratio)), Image.LANCZOS)
    # 'full' stays original

    # Convert colour mode
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')

    # Watermark for public visitors (not staff, not thumbs)
    if not is_staff and size != 'thumb':
        img = _add_watermark(img)

    cache_dir.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=85, optimize=True)
    data = buf.getvalue()

    with open(cache_file, 'wb') as f:
        f.write(data)

    resp = HttpResponse(data, content_type='image/jpeg')
    resp['Cache-Control'] = 'public, max-age=86400'
    return resp


@require_POST
@login_required
def toggle_featured(request, photo_id):
    """HTMX endpoint: toggle a photo's featured status. Staff only."""
    if not request.user.is_staff:
        return HttpResponse(status=403)

    photo = get_object_or_404(SessionPhoto, pk=photo_id)
    photo.is_featured = not photo.is_featured
    photo.save(update_fields=['is_featured'])

    # Return updated star button HTML
    if photo.is_featured:
        html = f'''<button hx-post="/gallery/toggle-featured/{photo_id}/"
                          hx-swap="outerHTML"
                          hx-headers='{{"X-CSRFToken": "{request.META.get("CSRF_COOKIE", "")}"}}' 
                          class="text-yellow-400 hover:text-yellow-500 transition-colors"
                          title="Remove from featured">
                    <svg class="w-6 h-6 fill-current" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
                  </button>'''
    else:
        html = f'''<button hx-post="/gallery/toggle-featured/{photo_id}/"
                          hx-swap="outerHTML"
                          hx-headers='{{"X-CSRFToken": "{request.META.get("CSRF_COOKIE", "")}"}}' 
                          class="text-gray-300 hover:text-yellow-400 transition-colors"
                          title="Add to featured">
                    <svg class="w-6 h-6 fill-current" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
                  </button>'''
    return HttpResponse(html)


@require_POST
@login_required
def toggle_for_sale(request, photo_id):
    """HTMX endpoint: toggle a photo's for-sale status. Staff only."""
    if not request.user.is_staff:
        return HttpResponse(status=403)

    photo = get_object_or_404(SessionPhoto, pk=photo_id)
    photo.is_for_sale = not photo.is_for_sale
    photo.save(update_fields=['is_for_sale'])

    if photo.is_for_sale:
        html = f'''<button hx-post="/gallery/toggle-sale/{photo_id}/"
                          hx-swap="outerHTML"
                          class="text-green-500 hover:text-green-600 transition-colors"
                          title="Remove from shop">
                    <svg class="w-5 h-5 fill-current" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>
                  </button>'''
    else:
        html = f'''<button hx-post="/gallery/toggle-sale/{photo_id}/"
                          hx-swap="outerHTML"
                          class="text-gray-300 hover:text-green-500 transition-colors"
                          title="Add to shop">
                    <svg class="w-5 h-5 fill-current" viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>
                  </button>'''
    return HttpResponse(html)
