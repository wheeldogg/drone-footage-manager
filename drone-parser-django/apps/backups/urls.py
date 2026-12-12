"""
Backups URL configuration.
"""

from django.urls import path
from . import views

app_name = 'backups'

urlpatterns = [
    path('', views.BackupListView.as_view(), name='backup-list'),
    path('run/', views.RunBackupView.as_view(), name='run-backup'),
    path('run/<int:schedule_id>/', views.run_scheduled_backup, name='run-scheduled'),
]
