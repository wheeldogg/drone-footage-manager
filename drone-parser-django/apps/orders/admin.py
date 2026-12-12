"""
Orders admin configuration.
"""

from django.contrib import admin
from django.utils.html import format_html

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline admin for order items."""
    model = OrderItem
    extra = 0
    readonly_fields = ['photo', 'product_name', 'size', 'material', 'frame', 'quantity', 'unit_price', 'total_price']

    def total_price(self, obj):
        return f"€{obj.total_price}"
    total_price.short_description = 'Total'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model."""
    list_display = [
        'order_number', 'status_badge', 'customer_name', 'customer_email',
        'total_display', 'created_at', 'paid_at'
    ]
    list_filter = ['status', 'created_at', 'paid_at']
    search_fields = ['order_number', 'customer_name', 'customer_email']
    date_hierarchy = 'created_at'
    readonly_fields = [
        'order_number', 'subtotal', 'tax', 'total', 'stripe_session_id',
        'stripe_payment_intent_id', 'paid_at', 'shipped_at', 'delivered_at',
        'created_at', 'updated_at'
    ]

    fieldsets = (
        ('Order', {
            'fields': ('order_number', 'status')
        }),
        ('Customer', {
            'fields': ('customer_name', 'customer_email', 'customer_phone')
        }),
        ('Shipping Address', {
            'fields': (
                'shipping_address_line1', 'shipping_address_line2',
                'shipping_city', 'shipping_state', 'shipping_postal_code',
                'shipping_country'
            )
        }),
        ('Pricing', {
            'fields': ('subtotal', 'shipping_cost', 'tax', 'total')
        }),
        ('Payment', {
            'fields': ('stripe_session_id', 'stripe_payment_intent_id', 'paid_at'),
            'classes': ('collapse',)
        }),
        ('Shipping', {
            'fields': ('tracking_number', 'tracking_url', 'shipped_at', 'delivered_at')
        }),
        ('Notes', {
            'fields': ('customer_notes', 'internal_notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    inlines = [OrderItemInline]

    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered']

    def status_badge(self, obj):
        colors = {
            'pending': 'bg-yellow-100 text-yellow-800',
            'paid': 'bg-green-100 text-green-800',
            'processing': 'bg-blue-100 text-blue-800',
            'printing': 'bg-purple-100 text-purple-800',
            'shipped': 'bg-indigo-100 text-indigo-800',
            'delivered': 'bg-gray-100 text-gray-800',
            'cancelled': 'bg-red-100 text-red-800',
            'refunded': 'bg-orange-100 text-orange-800',
        }
        color = colors.get(obj.status, 'bg-gray-100 text-gray-800')
        return format_html(
            '<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium {}">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def total_display(self, obj):
        return f"€{obj.total}"
    total_display.short_description = 'Total'

    @admin.action(description='Mark as Processing')
    def mark_as_processing(self, request, queryset):
        count = queryset.filter(status='paid').update(status='processing')
        self.message_user(request, f'{count} order(s) marked as processing.')

    @admin.action(description='Mark as Shipped')
    def mark_as_shipped(self, request, queryset):
        for order in queryset.filter(status__in=['paid', 'processing', 'printing']):
            order.mark_as_shipped()
        self.message_user(request, f'Orders marked as shipped.')

    @admin.action(description='Mark as Delivered')
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        count = queryset.filter(status='shipped').update(
            status='delivered',
            delivered_at=timezone.now()
        )
        self.message_user(request, f'{count} order(s) marked as delivered.')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin for OrderItem model."""
    list_display = [
        'id', 'order', 'product_name', 'size', 'quantity',
        'unit_price', 'total_price_display'
    ]
    list_filter = ['product_type', 'created_at']
    search_fields = ['order__order_number', 'product_name']
    raw_id_fields = ['order', 'photo']

    def total_price_display(self, obj):
        return f"€{obj.total_price}"
    total_price_display.short_description = 'Total'
