"""
Orders serializers for REST API.
"""

from rest_framework import serializers
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem model."""
    total_price = serializers.DecimalField(max_digits=8, decimal_places=2, read_only=True)
    options_display = serializers.CharField(read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product_name', 'product_type', 'size', 'material', 'frame',
            'quantity', 'unit_price', 'total_price', 'options_display'
        ]


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order list view."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'status', 'status_display',
            'customer_name', 'total', 'created_at', 'paid_at', 'item_count'
        ]

    def get_item_count(self, obj):
        return obj.items.count()


class OrderDetailSerializer(serializers.ModelSerializer):
    """Serializer for Order detail view."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'status', 'status_display',
            'customer_name', 'customer_email', 'customer_phone',
            'shipping_address', 'subtotal', 'shipping_cost', 'tax', 'total',
            'tracking_number', 'tracking_url',
            'created_at', 'paid_at', 'shipped_at', 'delivered_at',
            'items'
        ]
