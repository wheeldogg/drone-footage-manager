"""
Backups Celery tasks.
"""

import logging
from celery import shared_task
from django.utils import timezone

from apps.core.services import run_script

logger = logging.getLogger(__name__)


@shared_task(bind=True)
def run_backup(self, backup_job_id):
    """
    Execute a backup job.

    Args:
        backup_job_id: ID of the BackupJob to execute
    """
    from .models import BackupJob

    try:
        job = BackupJob.objects.get(id=backup_job_id)
    except BackupJob.DoesNotExist:
        logger.error(f"Backup job {backup_job_id} not found")
        return

    # Update job with task ID
    job.celery_task_id = self.request.id
    job.save(update_fields=['celery_task_id'])

    # Start the job
    job.start()

    try:
        # Determine which script to run based on backup type
        script_mapping = {
            'photos': 'wheeldogg-batch.sh',
            'videos': 'wheeldogg-video-creator.sh',
            'code': None,  # Not implemented
            'database': None,  # Not implemented
            'full': 'drone-import-smart.sh',
        }

        script_name = script_mapping.get(job.backup_type)

        if script_name:
            result = run_script(script_name, [job.source_path, job.destination_path])
            job.stdout = result.stdout
            job.stderr = result.stderr

            if result.returncode == 0:
                job.complete()
                logger.info(f"Backup job {backup_job_id} completed successfully")
            else:
                job.fail(f"Script exited with code {result.returncode}")
                logger.error(f"Backup job {backup_job_id} failed: {result.stderr}")
        else:
            job.fail(f"No script configured for backup type: {job.backup_type}")

    except FileNotFoundError as e:
        job.fail(str(e))
        logger.error(f"Backup script not found for job {backup_job_id}: {e}")
    except Exception as e:
        job.fail(str(e))
        logger.exception(f"Backup job {backup_job_id} failed with exception")

    # Update schedule if this job was from a schedule
    if job.schedule:
        job.schedule.last_run = timezone.now()
        job.schedule.calculate_next_run()


@shared_task
def run_drone_import():
    """
    Run the drone import script.
    This task can be scheduled to run periodically.
    """
    from .models import BackupJob

    job = BackupJob.objects.create(
        backup_type='full',
        source_path='/Volumes/SSD/DroneFootage',
        destination_path='/Users/swhelan/Dropbox/DroneFootage'
    )

    run_backup.delay(job.id)
    return job.id


@shared_task
def check_scheduled_backups():
    """
    Check for scheduled backups that need to run.
    Should be called periodically (e.g., every hour).
    """
    from .models import BackupSchedule

    now = timezone.now()
    due_schedules = BackupSchedule.objects.filter(
        is_active=True,
        next_run__lte=now
    )

    jobs_created = 0
    for schedule in due_schedules:
        job = schedule.create_job()
        run_backup.delay(job.id)
        jobs_created += 1

    return jobs_created


@shared_task
def generate_thumbnails(session_id):
    """
    Generate web, thumbnail, and watermarked versions of photos in a session.

    Args:
        session_id: ID of the PhotoSession
    """
    from PIL import Image
    from pathlib import Path
    from django.conf import settings
    from apps.sessions.models import PhotoSession, SessionPhoto

    try:
        session = PhotoSession.objects.get(id=session_id)
    except PhotoSession.DoesNotExist:
        logger.error(f"Session {session_id} not found")
        return

    photos = session.photos.all()
    processed = 0

    for photo in photos:
        try:
            # Skip if already processed
            if photo.thumbnail and photo.web_image:
                continue

            # Get original image path
            original_path = Path(photo.original_path)
            if not original_path.exists():
                logger.warning(f"Original file not found: {original_path}")
                continue

            # Open image
            with Image.open(original_path) as img:
                # Generate thumbnail (150x150)
                thumb = img.copy()
                thumb.thumbnail((150, 150))
                thumb_filename = f"thumb_{original_path.stem}.jpg"
                thumb_path = settings.MEDIA_ROOT / 'photos' / 'thumbs' / thumb_filename
                thumb_path.parent.mkdir(parents=True, exist_ok=True)
                thumb.save(thumb_path, 'JPEG', quality=85)
                photo.thumbnail = f'photos/thumbs/{thumb_filename}'

                # Generate web version (max 1920px)
                web = img.copy()
                web.thumbnail((1920, 1920))
                web_filename = f"web_{original_path.stem}.jpg"
                web_path = settings.MEDIA_ROOT / 'photos' / 'web' / web_filename
                web_path.parent.mkdir(parents=True, exist_ok=True)
                web.save(web_path, 'JPEG', quality=90)
                photo.web_image = f'photos/web/{web_filename}'

                photo.save(update_fields=['thumbnail', 'web_image'])
                processed += 1

        except Exception as e:
            logger.exception(f"Error processing photo {photo.id}: {e}")

    logger.info(f"Generated thumbnails for {processed} photos in session {session_id}")
    return processed
