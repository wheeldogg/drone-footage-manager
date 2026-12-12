"""
API URL Configuration for Drone Content Management System.
"""

from django.urls import path, include
from rest_framework import routers

from apps.sessions.api import PhotoSessionViewSet
from apps.gallery.api import SessionPhotoViewSet
from apps.shop.api import ProductViewSet, PrintSizeViewSet, PrintMaterialViewSet, FrameOptionViewSet
from apps.orders.api import OrderViewSet, CartView, CheckoutView, StripeWebhookView
from apps.media_content.api import MusicTrackViewSet

router = routers.DefaultRouter()
router.register(r'sessions', PhotoSessionViewSet, basename='session')
router.register(r'photos', SessionPhotoViewSet, basename='photo')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'print-sizes', PrintSizeViewSet, basename='print-size')
router.register(r'materials', PrintMaterialViewSet, basename='material')
router.register(r'frames', FrameOptionViewSet, basename='frame')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'music', MusicTrackViewSet, basename='music')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('rest_framework.urls', namespace='rest_framework')),
    path('cart/', CartView.as_view(), name='cart'),
    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('webhooks/stripe/', StripeWebhookView.as_view(), name='stripe-webhook'),
]
