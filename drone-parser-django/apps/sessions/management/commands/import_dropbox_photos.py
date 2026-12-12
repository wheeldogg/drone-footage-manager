"""
Management command to scan Dropbox DroneFootage folders and populate
PhotoSession + SessionPhoto models with thumbnails and web images.
"""

import os
import re
import shutil
from datetime import date, datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.sessions.models import PhotoSession, SessionPhoto

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


DROPBOX_BASE = Path(os.path.expanduser("~/Dropbox/DroneFootage"))
MEDIA_ROOT = Path(settings.MEDIA_ROOT)

# Regex to pull a date from folder names like "2025-11-15_GAP_OF_DUNLOE"
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


def extract_date(folder_name: str):
    """Pull the first YYYY-MM-DD from a folder name."""
    m = DATE_RE.search(folder_name)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def extract_location(folder_name: str) -> str:
    """Try to pull a human-readable location from the folder name."""
    # Remove all date patterns (YYYY-MM-DD)
    cleaned = DATE_RE.sub("", folder_name)
    # Remove common suffixes and noise
    cleaned = cleaned.replace("_Drone_Footage", "").replace("Drone_Footage", "")
    cleaned = cleaned.replace("_to_", " ").replace("_", " ").strip()
    # Remove leading/trailing dashes, spaces, "to" fragments
    cleaned = cleaned.strip("- ")
    # If it's just "to" or empty after cleaning, use default
    if not cleaned or cleaned.lower() in ("to", "to to"):
        return "Kerry"
    return cleaned


def make_thumbnail(src_path: Path, dest_path: Path, size=(400, 400)):
    """Create a thumbnail from source image."""
    if not HAS_PIL:
        return False
    try:
        img = Image.open(src_path)
        img.thumbnail(size, Image.LANCZOS)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(dest_path, "JPEG", quality=85)
        return True
    except Exception as e:
        print(f"    Thumbnail failed for {src_path.name}: {e}")
        return False


def make_web_image(src_path: Path, dest_path: Path, max_size=1600):
    """Create a web-optimized version (max 1600px wide)."""
    if not HAS_PIL:
        return False
    try:
        img = Image.open(src_path)
        # Only resize if bigger than max_size
        if img.width > max_size:
            ratio = max_size / img.width
            new_h = int(img.height * ratio)
            img = img.resize((max_size, new_h), Image.LANCZOS)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(dest_path, "JPEG", quality=85)
        return True
    except Exception as e:
        print(f"    Web image failed for {src_path.name}: {e}")
        return False


class Command(BaseCommand):
    help = "Scan Dropbox DroneFootage and import sessions + photos into the database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be imported without writing anything",
        )
        parser.add_argument(
            "--year",
            type=int,
            help="Only import from a specific year",
        )
        parser.add_argument(
            "--instagram-only",
            action="store_true",
            help="Only import photos from INSTAGRAM folders (curated picks)",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        year_filter = options.get("year")
        instagram_only = options.get("instagram_only", False)

        if not DROPBOX_BASE.exists():
            self.stderr.write(f"Dropbox base not found: {DROPBOX_BASE}")
            return

        if not HAS_PIL:
            self.stderr.write("WARNING: Pillow not installed, skipping thumbnail generation")

        # Ensure media dirs exist
        if not dry_run:
            (MEDIA_ROOT / "photos" / "web").mkdir(parents=True, exist_ok=True)
            (MEDIA_ROOT / "photos" / "thumbs").mkdir(parents=True, exist_ok=True)

        total_sessions = 0
        total_photos = 0

        # Walk year folders
        for year_dir in sorted(DROPBOX_BASE.iterdir()):
            if not year_dir.is_dir() or not year_dir.name.isdigit():
                continue
            year = int(year_dir.name)
            if year_filter and year != year_filter:
                continue

            # Walk month folders
            for month_dir in sorted(year_dir.iterdir()):
                if not month_dir.is_dir():
                    continue

                # Walk session folders
                for session_dir in sorted(month_dir.iterdir()):
                    if not session_dir.is_dir():
                        continue

                    photos_dir = session_dir / "PHOTOS"
                    if not photos_dir.exists():
                        continue

                    session_date = extract_date(session_dir.name)
                    if not session_date:
                        self.stdout.write(f"  Skipping (no date): {session_dir.name}")
                        continue

                    location = extract_location(session_dir.name)
                    title = f"{location} - {session_date.strftime('%d %b %Y')}" if location else session_dir.name

                    # Find photo files
                    photo_files = []

                    # Curated folders in priority order — these are your selected/best picks
                    CURATED_DIRS = [
                        "INSTAGRAM",
                        "INSTAGRAM_READY",
                        "SELECTED",
                        "WHEELDOGG_READY",
                    ]

                    if instagram_only:
                        # Only INSTAGRAM folders
                        for ig_name in ("INSTAGRAM", "INSTAGRAM_READY"):
                            ig_dir = photos_dir / ig_name
                            if ig_dir.exists():
                                photo_files.extend(sorted(ig_dir.glob("*.JPG")))
                                photo_files.extend(sorted(ig_dir.glob("*.jpg")))
                    else:
                        # Import from curated folders first
                        for curated_name in CURATED_DIRS:
                            curated_dir = photos_dir / curated_name
                            if curated_dir.exists():
                                jpgs = sorted(curated_dir.glob("*.JPG")) + sorted(curated_dir.glob("*.jpg"))
                                photo_files.extend(jpgs)

                        # If curated folders exist but are empty, fall back to RAW
                        # (session created but not yet sorted)
                        has_curated_dirs = any(
                            (photos_dir / d).exists() for d in CURATED_DIRS
                        )
                        if has_curated_dirs and not photo_files:
                            raw_dir = photos_dir / "RAW"
                            if raw_dir.exists():
                                photo_files.extend(sorted(raw_dir.glob("*.JPG")))
                                photo_files.extend(sorted(raw_dir.glob("*.jpg")))

                    # Deduplicate
                    seen = set()
                    unique_photos = []
                    for p in photo_files:
                        if p.name not in seen:
                            seen.add(p.name)
                            unique_photos.append(p)
                    photo_files = unique_photos

                    if not photo_files:
                        continue

                    self.stdout.write(
                        f"\n{'[DRY RUN] ' if dry_run else ''}"
                        f"Session: {title} ({len(photo_files)} photos)"
                    )

                    if dry_run:
                        total_sessions += 1
                        total_photos += len(photo_files)
                        continue

                    # Create or update session
                    slug = slugify(f"{session_date}-{location}"[:200])
                    session, created = PhotoSession.objects.update_or_create(
                        slug=slug,
                        defaults={
                            "title": title,
                            "session_date": session_date,
                            "session_type": "drone",
                            "location_name": location or "Kerry",
                            "raw_photos_path": str(photos_dir.relative_to(DROPBOX_BASE)),
                            "equipment": "DJI Mini 3 Pro",
                            "is_published": True,
                            "photo_count": len(photo_files),
                        },
                    )
                    status = "Created" if created else "Updated"
                    self.stdout.write(f"  {status} session: {session.title}")

                    # Import photos
                    for i, photo_path in enumerate(photo_files):
                        # Check if already imported
                        original_rel = str(photo_path)
                        if SessionPhoto.objects.filter(
                            session=session, original_path=original_rel
                        ).exists():
                            continue

                        # Generate web image + thumbnail
                        safe_name = f"{slug}_{i:03d}.jpg"
                        web_rel = f"photos/web/{safe_name}"
                        thumb_rel = f"photos/thumbs/{safe_name}"
                        web_path = MEDIA_ROOT / web_rel
                        thumb_path = MEDIA_ROOT / thumb_rel

                        web_ok = make_web_image(photo_path, web_path)
                        thumb_ok = make_thumbnail(photo_path, thumb_path)

                        # Determine if from instagram folder (curated = featured)
                        is_instagram = "INSTAGRAM" in str(photo_path.parent.name).upper()

                        SessionPhoto.objects.create(
                            session=session,
                            original_path=original_rel,
                            web_image=web_rel if web_ok else "",
                            thumbnail=thumb_rel if thumb_ok else "",
                            caption="",
                            is_featured=is_instagram,
                            is_for_sale=True,
                            sort_order=i,
                        )

                    total_sessions += 1
                    total_photos += len(photo_files)
                    self.stdout.write(f"  Imported {len(photo_files)} photos")

        self.stdout.write(
            self.style.SUCCESS(
                f"\n{'[DRY RUN] ' if dry_run else ''}"
                f"Done! {total_sessions} sessions, {total_photos} photos"
            )
        )
