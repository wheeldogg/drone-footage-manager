"""
Gallery URL configuration.
"""

from django.urls import path
from . import views

app_name = 'gallery'

urlpatterns = [
    path('', views.PhotoListView.as_view(), name='photo-list'),
    path('photo/<int:pk>/', views.PhotoDetailView.as_view(), name='photo-detail'),
    path('serve/<int:photo_id>/', views.serve_dropbox_photo, name='serve-photo'),
    path('toggle-featured/<int:photo_id>/', views.toggle_featured, name='toggle-featured'),
    path('toggle-sale/<int:photo_id>/', views.toggle_for_sale, name='toggle-sale'),
    path('collections/', views.CollectionListView.as_view(), name='collection-list'),
    path('collections/<slug:slug>/', views.CollectionDetailView.as_view(), name='collection-detail'),
]
