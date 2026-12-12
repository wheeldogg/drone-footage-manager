# Integrations & Operational Notes

_Updated: 2026-09-06_

## External systems

| System | Used by | Notes |
|---|---|---|
| Dropbox | `scripts/drone-import-dropbox.sh`, session `original_path` values | Source of truth for raw footage: `~/Dropbox/DroneFootage/YYYY/MM-Month/YYYY-MM-DD_LOCATION/` |
| Google Fonts | `drone-website` | Fraunces + Inter loaded from `fonts.googleapis.com`. Disclosed in `privacy.html`. Self-host to remove the third-party call. |
| Form provider | `drone-website` enquiry form | **Not yet chosen.** `SETUP.md` §2. |
| IAA | Operations | Operator registration and drone rules for Ireland. Site references but does not assert compliance. |

## Website operations

- **Static.** No server, no database, no build. Deploy by uploading `drone-website/`.
- **Local preview:** `cd drone-website && python3 -m http.server 8000`
- **Setup banner** renders only on `localhost`, `127.0.0.1`, `.local` or `file://`. It reads
  `data-setup` attributes plus the form `action`. Removing a `data-setup` attribute clears that
  item; the banner disappears entirely once none remain.
- **Images** are pre-generated at 4 widths in 2 formats. Regenerating requires ImageMagick —
  command in `SETUP.md` §6. `-strip` is mandatory: drone files carry GPS EXIF.

## Data sources used to write site copy

Both are gitignored (`media/` in `drone-parser-django/.gitignore`) and exist only locally:

- `drone-parser-django/db.sqlite3` — `photo_sessions_photosession` and
  `photo_sessions_sessionphoto`. Source for equipment, shoot counts, dates and locations.
- `drone-parser-django/media/photos/web/` (1600×900) and `photo-processor/static/uploads/`
  (8064×4536 originals). Source for every photograph on the site.

If those photographs are ever removed, the site keeps its own copies in `drone-website/images/` —
that directory is **not** gitignored and is part of the deployable site.

## Privacy-sensitive handling

- All published images are EXIF-stripped. Drone stills embed GPS; one catalogued session is
  literally titled "flying at home".
- Frames containing identifiable people were excluded from the site by hand, not by tooling.
  Anyone adding images must repeat that check.
