"""
Core services - Shared utilities and script integration.
"""

import subprocess
import logging
from pathlib import Path
from django.conf import settings

logger = logging.getLogger(__name__)


def run_script(script_name: str, args: list = None) -> subprocess.CompletedProcess:
    """
    Run a bash script from the scripts/ folder.

    Args:
        script_name: Name of the script file (e.g., 'drone-import-smart.sh')
        args: Optional list of arguments to pass to the script

    Returns:
        CompletedProcess instance with stdout, stderr, and returncode
    """
    script_path = settings.SCRIPTS_PATH / script_name

    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")

    cmd = [str(script_path)]
    if args:
        cmd.extend(args)

    logger.info(f"Running script: {' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout
        )

        if result.returncode != 0:
            logger.error(f"Script failed with code {result.returncode}: {result.stderr}")
        else:
            logger.info(f"Script completed successfully: {script_name}")

        return result

    except subprocess.TimeoutExpired:
        logger.error(f"Script timed out: {script_name}")
        raise
    except Exception as e:
        logger.exception(f"Error running script {script_name}: {e}")
        raise


def get_dropbox_path(*parts: str) -> Path:
    """
    Get a path relative to the Dropbox base directory.

    Args:
        *parts: Path components to join

    Returns:
        Full path as Path object
    """
    base = Path(settings.DROPBOX_BASE_PATH)
    return base.joinpath(*parts)


def format_file_size(size_bytes: int) -> str:
    """
    Format a file size in bytes to human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted string (e.g., "1.5 GB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def generate_unique_slug(model_class, base_slug: str, instance=None) -> str:
    """
    Generate a unique slug for a model instance.

    Args:
        model_class: The Django model class
        base_slug: The base slug to start with
        instance: Optional existing instance (to exclude from uniqueness check)

    Returns:
        A unique slug string
    """
    slug = base_slug
    counter = 1

    queryset = model_class.objects.all()
    if instance and instance.pk:
        queryset = queryset.exclude(pk=instance.pk)

    while queryset.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug
