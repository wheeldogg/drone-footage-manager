"""
Shop models - Products, pricing, and print options.
"""

from django.db import models
from decimal import Decimal

from apps.core.models import TimeStampedModel, SortableModel


class PrintSize(TimeStampedModel, SortableModel):
    """Available print sizes."""
    name = models.CharField(max_length=100)  # "A4", "50x70cm"
    width_cm = models.PositiveIntegerField()
    height_cm = models.PositiveIntegerField()
    price_modifier = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
        help_text="Additional price for this size"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'width_cm']
        verbose_name = 'Print Size'
        verbose_name_plural = 'Print Sizes'

    def __str__(self):
        return f"{self.name} ({self.width_cm}x{self.height_cm}cm)"

    @property
    def dimensions(self):
        return f"{self.width_cm}x{self.height_cm}cm"


class PrintMaterial(TimeStampedModel, SortableModel):
    """Available print materials."""
    name = models.CharField(max_length=100)  # "Matte Paper", "Glossy", "Canvas"
    description = models.TextField(blank=True)
    price_multiplier = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=Decimal('1.00'),
        help_text="Price multiplier (1.0 = base price, 1.5 = 50% more)"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'Print Material'
        verbose_name_plural = 'Print Materials'

    def __str__(self):
        return self.name


class FrameOption(TimeStampedModel, SortableModel):
    """Available frame options."""
    name = models.CharField(max_length=100)  # "Black Wood", "White", "Natural Oak"
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text="Additional price for frame"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'Frame Option'
        verbose_name_plural = 'Frame Options'

    def __str__(self):
        return f"{self.name} (+€{self.price})"


class Product(TimeStampedModel):
    """Product types available for photos."""
    PRODUCT_TYPES = [
        ('print', 'Print'),
        ('canvas', 'Canvas'),
        ('framed', 'Framed Print'),
        ('digital', 'Digital Download'),
    ]

    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        help_text="Base price before size/material/frame modifiers"
    )

    # Available options
    available_sizes = models.ManyToManyField(
        PrintSize,
        blank=True,
        related_name='products'
    )
    available_materials = models.ManyToManyField(
        PrintMaterial,
        blank=True,
        related_name='products'
    )
    available_frames = models.ManyToManyField(
        FrameOption,
        blank=True,
        related_name='products'
    )

    # Settings
    is_active = models.BooleanField(default=True)
    requires_frame = models.BooleanField(
        default=False,
        help_text="If true, customer must select a frame"
    )
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'title']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def __str__(self):
        return f"{self.title} ({self.get_product_type_display()})"

    def calculate_price(self, size=None, material=None, frame=None):
        """
        Calculate the total price for this product with options.

        Args:
            size: PrintSize instance
            material: PrintMaterial instance
            frame: FrameOption instance

        Returns:
            Decimal total price
        """
        price = self.base_price

        if size:
            price += size.price_modifier

        if material:
            price *= material.price_multiplier

        if frame:
            price += frame.price

        return price.quantize(Decimal('0.01'))

    def get_price_range(self):
        """Get min and max price for this product."""
        sizes = self.available_sizes.filter(is_active=True)
        materials = self.available_materials.filter(is_active=True)
        frames = self.available_frames.filter(is_active=True)

        min_price = self.base_price
        max_price = self.base_price

        # Add size range
        if sizes.exists():
            min_size = sizes.order_by('price_modifier').first()
            max_size = sizes.order_by('-price_modifier').first()
            min_price += min_size.price_modifier
            max_price += max_size.price_modifier

        # Apply material multiplier
        if materials.exists():
            min_material = materials.order_by('price_multiplier').first()
            max_material = materials.order_by('-price_multiplier').first()
            min_price *= min_material.price_multiplier
            max_price *= max_material.price_multiplier

        # Add frame price
        if frames.exists() and self.requires_frame:
            min_frame = frames.order_by('price').first()
            max_frame = frames.order_by('-price').first()
            min_price += min_frame.price
            max_price += max_frame.price
        elif frames.exists():
            max_frame = frames.order_by('-price').first()
            max_price += max_frame.price

        return {
            'min': min_price.quantize(Decimal('0.01')),
            'max': max_price.quantize(Decimal('0.01'))
        }
