"""
Sessions URL configuration.
"""

from django.urls import path
from . import views

app_name = 'sessions'

urlpatterns = [
    path('', views.SessionListView.as_view(), name='session-list'),
    path('<slug:slug>/', views.SessionDetailView.as_view(), name='session-detail'),
]
