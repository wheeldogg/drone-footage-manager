"""
Shop serializers for REST API.
"""

from rest_framework import serializers
from .models import Product, PrintSize, PrintMaterial, FrameOption


class PrintSizeSerializer(serializers.ModelSerializer):
    """Serializer for PrintSize model."""
    dimensions = serializers.CharField(read_only=True)

    class Meta:
        model = PrintSize
        fields = ['id', 'name', 'width_cm', 'height_cm', 'dimensions', 'price_modifier']


class PrintMaterialSerializer(serializers.ModelSerializer):
    """Serializer for PrintMaterial model."""

    class Meta:
        model = PrintMaterial
        fields = ['id', 'name', 'description', 'price_multiplier']


class FrameOptionSerializer(serializers.ModelSerializer):
    """Serializer for FrameOption model."""

    class Meta:
        model = FrameOption
        fields = ['id', 'name', 'description', 'price']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for Product list view."""
    product_type_display = serializers.CharField(source='get_product_type_display', read_only=True)
    price_range = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'title', 'product_type', 'product_type_display',
            'description', 'base_price', 'price_range', 'requires_frame'
        ]

    def get_price_range(self, obj):
        return obj.get_price_range()


class ProductDetailSerializer(serializers.ModelSerializer):
    """Serializer for Product detail view with all options."""
    product_type_display = serializers.CharField(source='get_product_type_display', read_only=True)
    price_range = serializers.SerializerMethodField()
    available_sizes = PrintSizeSerializer(many=True, read_only=True)
    available_materials = PrintMaterialSerializer(many=True, read_only=True)
    available_frames = FrameOptionSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'title', 'product_type', 'product_type_display',
            'description', 'base_price', 'price_range', 'requires_frame',
            'available_sizes', 'available_materials', 'available_frames'
        ]

    def get_price_range(self, obj):
        return obj.get_price_range()
