# Drone Parser Django

A Django-based content management system for drone footage and photo sales. This backend provides admin interfaces for managing photo sessions, a REST API for the frontend, backup job scheduling, and e-commerce functionality with Stripe integration.

## Overview

This project is the backend component of the Drone Content Management System, designed to:

- **Manage Photo Sessions**: Organize drone photography by shooting sessions with metadata
- **Process and Display Photos**: Handle thumbnails, watermarks, and web-optimized images
- **Run Backups**: Schedule and execute backup jobs using existing shell scripts
- **Sell Photo Prints**: E-commerce functionality with configurable products, sizes, materials, and frames
- **Track Orders**: Full order lifecycle from checkout to delivery
- **Manage Music Content**: Portfolio of music tracks with streaming links

## Tech Stack

- **Django 5.2** - Web framework
- **Django REST Framework** - API endpoints
- **Celery** - Async task processing
- **Redis** - Caching and message broker
- **HTMX** - Interactive admin enhancements
- **Alpine.js** - Frontend reactivity
- **Tailwind CSS** - Styling
- **Stripe** - Payment processing
- **SQLite/PostgreSQL** - Database

## Project Structure

```
drone-parser-django/
├── apps/                          # Django applications
│   ├── core/                      # Base models, utilities, services
│   │   ├── models.py              # TimeStampedModel, PublishableModel, etc.
│   │   ├── services.py            # Script runner, file utilities
│   │   └── views.py               # Error handlers
│   │
│   ├── sessions/                  # Photo session management
│   │   ├── models.py              # PhotoSession, SessionPhoto
│   │   ├── admin.py               # Rich admin with inlines
│   │   ├── api.py                 # DRF viewsets
│   │   ├── serializers.py         # API serializers
│   │   ├── views.py               # Web views
│   │   └── templates/             # HTMX templates
│   │
│   ├── backups/                   # Backup job management
│   │   ├── models.py              # BackupJob, BackupSchedule
│   │   ├── admin.py               # Admin with run actions
│   │   ├── tasks.py               # Celery tasks
│   │   └── templates/             # Backup UI
│   │
│   ├── gallery/                   # Public gallery display
│   │   ├── models.py              # GalleryCollection
│   │   ├── api.py                 # Photo API endpoints
│   │   └── templates/             # Gallery templates
│   │
│   ├── shop/                      # Products and pricing
│   │   ├── models.py              # Product, PrintSize, PrintMaterial, FrameOption
│   │   ├── admin.py               # Pricing management
│   │   ├── api.py                 # Product API
│   │   └── serializers.py         # Product serializers
│   │
│   ├── orders/                    # Order management
│   │   ├── models.py              # Order, OrderItem
│   │   ├── admin.py               # Order workflow admin
│   │   ├── api.py                 # Cart, Checkout, Stripe webhook
│   │   └── tasks.py               # Email notifications
│   │
│   └── media_content/             # Music and social links
│       ├── models.py              # MusicTrack, SocialMediaLink
│       └── api.py                 # Music API
│
├── config/                        # Project configuration
│   ├── settings/
│   │   ├── base.py                # Main settings
│   │   └── __init__.py            # Settings loader
│   ├── urls.py                    # URL routing
│   ├── api_urls.py                # API endpoint routing
│   ├── celery.py                  # Celery configuration
│   ├── wsgi.py                    # WSGI application
│   └── asgi.py                    # ASGI application
│
├── templates/                     # Project-wide templates
│   ├── base.html                  # Base template
│   ├── home.html                  # Dashboard
│   ├── 404.html                   # Error pages
│   └── registration/              # Auth templates
│
├── static/                        # Static assets
│   ├── css/main.css               # HTMX/Alpine animations
│   └── js/main.js                 # Frontend JavaScript
│
├── media/                         # Uploaded files (gitignored)
├── manage.py                      # Django CLI
├── pyproject.toml                 # Python dependencies
└── .env.example                   # Environment template
```

## Installation

### Prerequisites

- Python 3.10+
- Redis (for Celery)
- Node.js (optional, for frontend development)

### Setup

1. **Clone and navigate to the project:**
   ```bash
   cd drone-footage-manager/drone-parser-django
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -e .
   # Or with poetry:
   poetry install
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start development server:**
   ```bash
   python manage.py runserver
   ```

8. **Start Celery worker (in separate terminal):**
   ```bash
   celery -A config worker -l INFO
   ```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | Auto-generated |
| `DEBUG` | Debug mode | `True` |
| `ALLOWED_HOSTS` | Allowed hosts | `localhost,127.0.0.1` |
| `DB_ENGINE` | Database engine | SQLite |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `STRIPE_SECRET_KEY` | Stripe secret key | Required for checkout |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook secret | Required for webhooks |
| `DROPBOX_BASE_PATH` | Base path for Dropbox files | `/Users/.../Dropbox/DroneFootage` |
| `CORS_ALLOWED_ORIGINS` | Frontend URLs for CORS | `http://localhost:8080` |

### Database Options

**SQLite (default for development):**
```env
DB_ENGINE=
# Leave empty for SQLite
```

**PostgreSQL (recommended for production):**
```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=drone_cms
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

## API Endpoints

### Sessions
- `GET /api/sessions/` - List published photo sessions
- `GET /api/sessions/<slug>/` - Session detail with photos
- `GET /api/sessions/featured/` - Featured sessions
- `GET /api/sessions/types/` - Available session types

### Photos
- `GET /api/photos/` - List for-sale photos
- `GET /api/photos/<id>/` - Photo detail
- `GET /api/photos/featured/` - Featured photos
- `GET /api/photos/<id>/related/` - Related photos

### Products
- `GET /api/products/` - List active products
- `GET /api/products/<id>/` - Product with options
- `POST /api/products/<id>/calculate_price/` - Calculate price with options

### Print Options
- `GET /api/print-sizes/` - Available print sizes
- `GET /api/materials/` - Available materials
- `GET /api/frames/` - Available frame options

### Cart & Checkout
- `POST /api/cart/` - Validate cart and calculate totals
- `POST /api/checkout/` - Create Stripe checkout session
- `POST /api/webhooks/stripe/` - Stripe webhook handler

### Music
- `GET /api/music/` - List published music tracks
- `GET /api/music/<id>/` - Track detail
- `GET /api/music/genres/` - Available genres

## Data Models

### PhotoSession
Represents a photography shooting session (a day's work).

```python
class PhotoSession(TimeStampedModel, PublishableModel, SluggedModel):
    session_date = DateField()
    session_type = CharField(choices=['drone', 'portrait', 'landscape', 'event'])
    raw_photos_path = CharField()      # Path to raw files
    processed_photos_path = CharField() # Path to processed files
    location_name = CharField()
    weather = CharField()
    equipment = CharField()
    photo_count = PositiveIntegerField()  # Auto-calculated
```

### SessionPhoto
Individual photo within a session.

```python
class SessionPhoto(TimeStampedModel):
    session = ForeignKey(PhotoSession)
    original_path = CharField()        # Path to original file
    web_image = ImageField()           # Web-optimized version
    thumbnail = ImageField()           # Small thumbnail
    watermarked = ImageField()         # Watermarked preview
    caption = CharField()
    camera_settings = JSONField()      # EXIF data
    is_featured = BooleanField()
    is_for_sale = BooleanField()
```

### Product
Print product types with pricing.

```python
class Product(TimeStampedModel):
    product_type = CharField(choices=['print', 'canvas', 'framed', 'digital'])
    title = CharField()
    base_price = DecimalField()
    available_sizes = ManyToManyField(PrintSize)
    available_materials = ManyToManyField(PrintMaterial)
    available_frames = ManyToManyField(FrameOption)

    def calculate_price(self, size, material, frame):
        # Returns calculated price with all modifiers
```

### Order
Customer order with Stripe integration.

```python
class Order(TimeStampedModel):
    order_number = CharField(unique=True)  # Auto-generated
    status = CharField(choices=['pending', 'paid', 'processing', 'shipped', ...])
    customer_email = EmailField()
    customer_name = CharField()
    shipping_address = TextField()
    subtotal = DecimalField()
    total = DecimalField()
    stripe_session_id = CharField()
    stripe_payment_intent_id = CharField()
```

## Celery Tasks

### Backup Tasks
```python
@shared_task
def run_backup(backup_job_id):
    """Execute a backup job using shell scripts."""

@shared_task
def run_drone_import():
    """Run the drone import script."""

@shared_task
def check_scheduled_backups():
    """Check and execute due scheduled backups."""
```

### Image Processing
```python
@shared_task
def generate_thumbnails(session_id):
    """Generate web, thumbnail, and watermarked versions."""
```

### Notifications
```python
@shared_task
def send_order_confirmation(order_id):
    """Send confirmation email to customer."""

@shared_task
def send_shipping_notification(order_id):
    """Send shipping notification with tracking."""
```

## Admin Interface

Access the admin at `http://localhost:8000/admin/`

### Key Features:
- **Photo Sessions**: Inline photo editing, folder path browser
- **Backup Jobs**: Status filtering, run backup action
- **Orders**: Status workflow, fulfillment tracking
- **Products**: Pricing management with M2M relationships

## Script Integration

The system integrates with existing bash scripts in `../scripts/`:

```python
from apps.core.services import run_script

# Run a backup script
result = run_script('drone-import-smart.sh', [source_path, dest_path])

# Check result
if result.returncode == 0:
    print("Success:", result.stdout)
else:
    print("Error:", result.stderr)
```

## Development

### Running Tests
```bash
pytest
```

### Code Formatting
```bash
black apps/
isort apps/
```

### Type Checking
```bash
mypy apps/
```

## Deployment

### Production Checklist
1. Set `DEBUG=False`
2. Configure proper `SECRET_KEY`
3. Use PostgreSQL database
4. Set up Redis for production
5. Configure Stripe live keys
6. Set up email service
7. Configure static file serving (WhiteNoise/S3)
8. Set up SSL/HTTPS
9. Configure proper CORS origins

### Docker Deployment
See `docker-compose.yml` for containerized deployment.

## Related Projects

- **wheeldogg_photos_app** - Eleventy frontend for photo sales
- **drone-footage-manager/scripts/** - Bash scripts for imports and backups
- **django_skeleton** - Base project template

## License

Private project - All rights reserved.
