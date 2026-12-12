"""
Backups views - Web interface for backup management.
"""

from django.views.generic import ListView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse_lazy

from .models import BackupJob, BackupSchedule
from .tasks import run_backup


class BackupListView(LoginRequiredMixin, ListView):
    """List all backup jobs."""
    model = BackupJob
    template_name = 'backups/backup_list.html'
    context_object_name = 'backups'
    paginate_by = 20

    def get_queryset(self):
        qs = BackupJob.objects.all()

        # Filter by status
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)

        # Filter by type
        backup_type = self.request.GET.get('type')
        if backup_type:
            qs = qs.filter(backup_type=backup_type)

        return qs

    def get_template_names(self):
        if self.request.htmx:
            return ['backups/partials/backup_table.html']
        return [self.template_name]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['backup_types'] = BackupJob.BACKUP_TYPES
        context['statuses'] = BackupJob.STATUSES
        context['schedules'] = BackupSchedule.objects.filter(is_active=True)
        return context


class RunBackupView(LoginRequiredMixin, CreateView):
    """Trigger a new backup job."""
    model = BackupJob
    template_name = 'backups/run_backup.html'
    fields = ['backup_type', 'source_path', 'destination_path']
    success_url = reverse_lazy('backups:backup-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        # Queue the backup task
        run_backup.delay(self.object.id)
        messages.success(self.request, f'Backup job {self.object.id} has been queued.')
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['schedules'] = BackupSchedule.objects.filter(is_active=True)
        return context


def run_scheduled_backup(request, schedule_id):
    """Run a backup from a schedule."""
    if not request.user.is_authenticated:
        return redirect('login')

    try:
        schedule = BackupSchedule.objects.get(id=schedule_id)
        job = schedule.create_job()
        run_backup.delay(job.id)
        messages.success(request, f'Backup "{schedule.name}" has been queued.')
    except BackupSchedule.DoesNotExist:
        messages.error(request, 'Schedule not found.')

    return redirect('backups:backup-list')
