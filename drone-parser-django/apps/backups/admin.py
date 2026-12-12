"""
Backups admin configuration.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import BackupJob, BackupSchedule
from .tasks import run_backup


class BackupJobInline(admin.TabularInline):
    """Inline admin for backup jobs related to a schedule."""
    model = BackupJob
    extra = 0
    fields = ['status', 'started_at', 'completed_at', 'files_count', 'formatted_size']
    readonly_fields = ['status', 'started_at', 'completed_at', 'files_count', 'formatted_size']
    ordering = ['-created_at']
    max_num = 10

    def formatted_size(self, obj):
        return obj.formatted_size
    formatted_size.short_description = 'Size'


@admin.register(BackupJob)
class BackupJobAdmin(admin.ModelAdmin):
    """Admin for BackupJob model."""
    list_display = [
        'id', 'backup_type', 'status_badge', 'source_path',
        'files_count', 'formatted_size', 'duration_display', 'created_at'
    ]
    list_filter = ['backup_type', 'status', 'created_at']
    search_fields = ['source_path', 'destination_path', 'error_message']
    readonly_fields = [
        'status', 'started_at', 'completed_at', 'files_count',
        'files_processed', 'total_size_bytes', 'formatted_size',
        'celery_task_id', 'stdout', 'stderr', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'created_at'

    fieldsets = (
        (None, {
            'fields': ('backup_type', 'status', 'schedule')
        }),
        ('Paths', {
            'fields': ('source_path', 'destination_path')
        }),
        ('Statistics', {
            'fields': ('files_count', 'files_processed', 'total_size_bytes', 'formatted_size')
        }),
        ('Timing', {
            'fields': ('started_at', 'completed_at')
        }),
        ('Execution', {
            'fields': ('celery_task_id', 'stdout', 'stderr', 'error_message'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    actions = ['run_selected_backups', 'cancel_selected_backups']

    def status_badge(self, obj):
        colors = {
            'pending': 'bg-yellow-100 text-yellow-800',
            'running': 'bg-blue-100 text-blue-800',
            'completed': 'bg-green-100 text-green-800',
            'failed': 'bg-red-100 text-red-800',
            'cancelled': 'bg-gray-100 text-gray-800',
        }
        color = colors.get(obj.status, 'bg-gray-100 text-gray-800')
        return format_html(
            '<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium {}">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def formatted_size(self, obj):
        return obj.formatted_size
    formatted_size.short_description = 'Size'

    def duration_display(self, obj):
        if obj.duration:
            total_seconds = int(obj.duration.total_seconds())
            hours, remainder = divmod(total_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            if hours > 0:
                return f"{hours}h {minutes}m {seconds}s"
            elif minutes > 0:
                return f"{minutes}m {seconds}s"
            return f"{seconds}s"
        return '-'
    duration_display.short_description = 'Duration'

    @admin.action(description='Run selected backup jobs')
    def run_selected_backups(self, request, queryset):
        pending_jobs = queryset.filter(status='pending')
        for job in pending_jobs:
            run_backup.delay(job.id)
        self.message_user(request, f'{pending_jobs.count()} backup job(s) queued.')

    @admin.action(description='Cancel selected backup jobs')
    def cancel_selected_backups(self, request, queryset):
        count = 0
        for job in queryset.filter(status__in=['pending', 'running']):
            job.cancel()
            count += 1
        self.message_user(request, f'{count} backup job(s) cancelled.')


@admin.register(BackupSchedule)
class BackupScheduleAdmin(admin.ModelAdmin):
    """Admin for BackupSchedule model."""
    list_display = [
        'name', 'backup_type', 'frequency', 'is_active',
        'last_run', 'next_run', 'created_at'
    ]
    list_filter = ['backup_type', 'frequency', 'is_active']
    search_fields = ['name', 'source_path', 'destination_path']
    readonly_fields = ['last_run', 'next_run', 'created_at', 'updated_at']

    fieldsets = (
        (None, {
            'fields': ('name', 'backup_type', 'is_active')
        }),
        ('Paths', {
            'fields': ('source_path', 'destination_path')
        }),
        ('Schedule', {
            'fields': ('frequency', 'cron_expression', 'last_run', 'next_run')
        }),
        ('Settings', {
            'fields': ('keep_copies', 'notify_on_failure', 'notify_email')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    inlines = [BackupJobInline]

    actions = ['run_backup_now', 'enable_schedules', 'disable_schedules']

    @admin.action(description='Run backup now')
    def run_backup_now(self, request, queryset):
        for schedule in queryset:
            job = schedule.create_job()
            run_backup.delay(job.id)
        self.message_user(request, f'{queryset.count()} backup(s) queued.')

    @admin.action(description='Enable selected schedules')
    def enable_schedules(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f'{count} schedule(s) enabled.')

    @admin.action(description='Disable selected schedules')
    def disable_schedules(self, request, queryset):
        count = queryset.update(is_active=False)
        self.message_user(request, f'{count} schedule(s) disabled.')
