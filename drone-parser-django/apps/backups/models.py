"""
Backups models - Backup job and schedule management.
"""

from django.db import models
from django.utils import timezone

from apps.core.models import TimeStampedModel
from apps.core.services import format_file_size


class BackupJob(TimeStampedModel):
    """
    Record of a backup operation.
    Tracks status, progress, and results of backup jobs.
    """
    BACKUP_TYPES = [
        ('photos', 'Photos'),
        ('videos', 'Videos'),
        ('code', 'Code'),
        ('database', 'Database'),
        ('full', 'Full Backup'),
    ]

    STATUSES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    backup_type = models.CharField(max_length=20, choices=BACKUP_TYPES)
    status = models.CharField(max_length=20, choices=STATUSES, default='pending')

    # Paths
    source_path = models.CharField(max_length=500)
    destination_path = models.CharField(max_length=500)

    # Statistics
    files_count = models.PositiveIntegerField(default=0)
    total_size_bytes = models.BigIntegerField(default=0)
    files_processed = models.PositiveIntegerField(default=0)

    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Execution details
    error_message = models.TextField(blank=True)
    celery_task_id = models.CharField(max_length=100, blank=True)
    stdout = models.TextField(blank=True)
    stderr = models.TextField(blank=True)

    # Related schedule (optional)
    schedule = models.ForeignKey(
        'BackupSchedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='jobs'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Backup Job'
        verbose_name_plural = 'Backup Jobs'

    def __str__(self):
        return f"{self.get_backup_type_display()} - {self.get_status_display()} ({self.created_at})"

    @property
    def duration(self):
        """Calculate the duration of the backup job."""
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        elif self.started_at:
            return timezone.now() - self.started_at
        return None

    @property
    def formatted_size(self):
        """Get human-readable file size."""
        return format_file_size(self.total_size_bytes)

    @property
    def progress_percent(self):
        """Calculate progress percentage."""
        if self.files_count > 0:
            return int((self.files_processed / self.files_count) * 100)
        return 0

    def start(self):
        """Mark job as started."""
        self.status = 'running'
        self.started_at = timezone.now()
        self.save(update_fields=['status', 'started_at'])

    def complete(self):
        """Mark job as completed."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'completed_at'])

    def fail(self, error_message):
        """Mark job as failed with error message."""
        self.status = 'failed'
        self.completed_at = timezone.now()
        self.error_message = error_message
        self.save(update_fields=['status', 'completed_at', 'error_message'])

    def cancel(self):
        """Cancel the job."""
        self.status = 'cancelled'
        self.completed_at = timezone.now()
        self.save(update_fields=['status', 'completed_at'])


class BackupSchedule(TimeStampedModel):
    """
    Scheduled backup configuration.
    Defines recurring backup jobs.
    """
    FREQUENCIES = [
        ('hourly', 'Hourly'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]

    name = models.CharField(max_length=100)
    backup_type = models.CharField(
        max_length=20,
        choices=BackupJob.BACKUP_TYPES
    )
    source_path = models.CharField(max_length=500)
    destination_path = models.CharField(max_length=500)
    frequency = models.CharField(max_length=20, choices=FREQUENCIES)

    # Cron-style scheduling (optional, for advanced scheduling)
    cron_expression = models.CharField(
        max_length=100,
        blank=True,
        help_text="Optional cron expression (overrides frequency)"
    )

    # Status
    is_active = models.BooleanField(default=True)
    last_run = models.DateTimeField(null=True, blank=True)
    next_run = models.DateTimeField(null=True, blank=True)

    # Settings
    keep_copies = models.PositiveIntegerField(
        default=5,
        help_text="Number of backup copies to keep"
    )
    notify_on_failure = models.BooleanField(default=True)
    notify_email = models.EmailField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Backup Schedule'
        verbose_name_plural = 'Backup Schedules'

    def __str__(self):
        return f"{self.name} ({self.get_frequency_display()})"

    def calculate_next_run(self):
        """Calculate the next scheduled run time."""
        from datetime import timedelta

        now = timezone.now()
        if self.frequency == 'hourly':
            delta = timedelta(hours=1)
        elif self.frequency == 'daily':
            delta = timedelta(days=1)
        elif self.frequency == 'weekly':
            delta = timedelta(weeks=1)
        elif self.frequency == 'monthly':
            delta = timedelta(days=30)
        else:
            delta = timedelta(days=1)

        self.next_run = (self.last_run or now) + delta
        self.save(update_fields=['next_run'])

    def create_job(self):
        """Create a new backup job from this schedule."""
        return BackupJob.objects.create(
            backup_type=self.backup_type,
            source_path=self.source_path,
            destination_path=self.destination_path,
            schedule=self
        )
