"""
Shop admin configuration.
"""

from django.contrib import admin

from .models import PrintSize, PrintMaterial, FrameOption, Product


@admin.register(PrintSize)
class PrintSizeAdmin(admin.ModelAdmin):
    """Admin for PrintSize model."""
    list_display = ['name', 'dimensions', 'price_modifier', 'is_active', 'sort_order']
    list_filter = ['is_active']
    list_editable = ['price_modifier', 'is_active', 'sort_order']
    search_fields = ['name']

    def dimensions(self, obj):
        return obj.dimensions
    dimensions.short_description = 'Dimensions'


@admin.register(PrintMaterial)
class PrintMaterialAdmin(admin.ModelAdmin):
    """Admin for PrintMaterial model."""
    list_display = ['name', 'price_multiplier', 'is_active', 'sort_order']
    list_filter = ['is_active']
    list_editable = ['price_multiplier', 'is_active', 'sort_order']
    search_fields = ['name']


@admin.register(FrameOption)
class FrameOptionAdmin(admin.ModelAdmin):
    """Admin for FrameOption model."""
    list_display = ['name', 'price', 'is_active', 'sort_order']
    list_filter = ['is_active']
    list_editable = ['price', 'is_active', 'sort_order']
    search_fields = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for Product model."""
    list_display = ['title', 'product_type', 'base_price', 'price_range_display', 'is_active', 'sort_order']
    list_filter = ['product_type', 'is_active']
    list_editable = ['is_active', 'sort_order']
    search_fields = ['title', 'description']
    filter_horizontal = ['available_sizes', 'available_materials', 'available_frames']

    fieldsets = (
        (None, {
            'fields': ('title', 'product_type', 'description')
        }),
        ('Pricing', {
            'fields': ('base_price',)
        }),
        ('Available Options', {
            'fields': ('available_sizes', 'available_materials', 'available_frames')
        }),
        ('Settings', {
            'fields': ('is_active', 'requires_frame', 'sort_order')
        }),
    )

    def price_range_display(self, obj):
        price_range = obj.get_price_range()
        if price_range['min'] == price_range['max']:
            return f"€{price_range['min']}"
        return f"€{price_range['min']} - €{price_range['max']}"
    price_range_display.short_description = 'Price Range'
