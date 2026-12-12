"""
Orders models - Order management.
"""

import uuid
from django.db import models
from django.utils import timezone
from decimal import Decimal

from apps.core.models import TimeStampedModel


def generate_order_number():
    """Generate a unique order number."""
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"


class Order(TimeStampedModel):
    """Customer order."""
    STATUSES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('processing', 'Processing'),
        ('printing', 'Printing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    order_number = models.CharField(
        max_length=20,
        unique=True,
        default=generate_order_number
    )
    status = models.CharField(max_length=20, choices=STATUSES, default='pending')

    # Customer info
    customer_email = models.EmailField()
    customer_name = models.CharField(max_length=200)
    customer_phone = models.CharField(max_length=50, blank=True)

    # Shipping address
    shipping_address_line1 = models.CharField(max_length=200)
    shipping_address_line2 = models.CharField(max_length=200, blank=True)
    shipping_city = models.CharField(max_length=100)
    shipping_state = models.CharField(max_length=100, blank=True)
    shipping_postal_code = models.CharField(max_length=20)
    shipping_country = models.CharField(max_length=100, default='Ireland')

    # Pricing
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    tax = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    total = models.DecimalField(max_digits=10, decimal_places=2)

    # Stripe
    stripe_session_id = models.CharField(max_length=200, blank=True)
    stripe_payment_intent_id = models.CharField(max_length=200, blank=True)

    # Timestamps
    paid_at = models.DateTimeField(null=True, blank=True)
    shipped_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)

    # Tracking
    tracking_number = models.CharField(max_length=100, blank=True)
    tracking_url = models.URLField(blank=True)

    # Notes
    customer_notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'

    def __str__(self):
        return f"{self.order_number} - {self.customer_name}"

    @property
    def shipping_address(self):
        """Get formatted shipping address."""
        lines = [self.shipping_address_line1]
        if self.shipping_address_line2:
            lines.append(self.shipping_address_line2)
        lines.append(f"{self.shipping_city}, {self.shipping_postal_code}")
        if self.shipping_state:
            lines[-1] = f"{self.shipping_city}, {self.shipping_state} {self.shipping_postal_code}"
        lines.append(self.shipping_country)
        return '\n'.join(lines)

    def calculate_totals(self):
        """Calculate subtotal, tax, and total from items."""
        self.subtotal = sum(
            item.total_price for item in self.items.all()
        )
        # Tax calculation (e.g., 23% VAT for Ireland)
        self.tax = (self.subtotal * Decimal('0.23')).quantize(Decimal('0.01'))
        self.total = self.subtotal + self.shipping_cost + self.tax
        self.save(update_fields=['subtotal', 'tax', 'total'])

    def mark_as_paid(self):
        """Mark order as paid."""
        self.status = 'paid'
        self.paid_at = timezone.now()
        self.save(update_fields=['status', 'paid_at'])

    def mark_as_shipped(self, tracking_number=None, tracking_url=None):
        """Mark order as shipped."""
        self.status = 'shipped'
        self.shipped_at = timezone.now()
        if tracking_number:
            self.tracking_number = tracking_number
        if tracking_url:
            self.tracking_url = tracking_url
        self.save(update_fields=['status', 'shipped_at', 'tracking_number', 'tracking_url'])

    def cancel(self, reason=''):
        """Cancel the order."""
        self.status = 'cancelled'
        if reason:
            self.internal_notes += f"\nCancelled: {reason}"
        self.save(update_fields=['status', 'internal_notes'])


class OrderItem(TimeStampedModel):
    """Individual item in an order."""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    photo = models.ForeignKey(
        'photo_sessions.SessionPhoto',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Product snapshot (in case product changes)
    product_name = models.CharField(max_length=200)
    product_type = models.CharField(max_length=50)

    # Options snapshot
    size = models.CharField(max_length=100)
    material = models.CharField(max_length=100, blank=True)
    frame = models.CharField(max_length=100, blank=True)

    # Pricing
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    # Photo reference for printing
    photo_file_path = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        return f"{self.product_name} - {self.size}"

    @property
    def total_price(self):
        """Calculate total price for this item."""
        return self.unit_price * self.quantity

    @property
    def options_display(self):
        """Get formatted options string."""
        parts = [self.size]
        if self.material:
            parts.append(self.material)
        if self.frame:
            parts.append(f"Frame: {self.frame}")
        return ', '.join(parts)
