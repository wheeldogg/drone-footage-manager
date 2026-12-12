"""
Core models - Base classes and abstract models for the CMS.
"""

from django.db import models


class ContactEnquiry(models.Model):
    """Stores contact form submissions from the public."""

    ENQUIRY_TYPES = [
        ('print_order', 'Print Order'),
        ('custom_aerial', 'Custom Aerial Photography'),
        ('bulk_order', 'Business/Airbnb Bulk Order'),
        ('living_frame', 'Living Frame Enquiry'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    enquiry_type = models.CharField(max_length=50, choices=ENQUIRY_TYPES, default='other')
    location = models.CharField(
        max_length=200, blank=True,
        help_text='Location for custom drone shoot requests'
    )
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Contact Enquiry'
        verbose_name_plural = 'Contact Enquiries'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} — {self.get_enquiry_type_display()}"


class TimeStampedModel(models.Model):
    """Abstract base class with created and modified timestamps."""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PublishableModel(models.Model):
    """Abstract base class for content that can be published."""
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        abstract = True

    def publish(self):
        """Mark the content as published."""
        from django.utils import timezone
        self.is_published = True
        if not self.published_at:
            self.published_at = timezone.now()
        self.save()

    def unpublish(self):
        """Unpublish the content."""
        self.is_published = False
        self.save()


class SortableModel(models.Model):
    """Abstract base class for sortable content."""
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        abstract = True
        ordering = ['sort_order']


class SluggedModel(models.Model):
    """Abstract base class with title and slug."""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, max_length=200)

    class Meta:
        abstract = True

    def __str__(self):
        return self.title


class ContactEnquiry(TimeStampedModel):
    """Customer contact enquiry."""
    ENQUIRY_TYPES = [
        ('print_order', 'Print Order'),
        ('custom_shoot', 'Custom Aerial Photography'),
        ('business', 'Business / Airbnb Bulk Order'),
        ('living_frame', 'Living Frame Enquiry'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    enquiry_type = models.CharField(max_length=30, choices=ENQUIRY_TYPES, default='other')
    location = models.CharField(max_length=200, blank=True, help_text="For custom drone shoots")
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    notes = models.TextField(blank=True, help_text="Internal notes")

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Contact Enquiry'
        verbose_name_plural = 'Contact Enquiries'

    def __str__(self):
        return f"{self.name} - {self.get_enquiry_type_display()} ({self.created_at:%d/%m/%Y})"
