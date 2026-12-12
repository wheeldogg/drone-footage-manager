"""
Shop API - REST endpoints for products and pricing.
"""

from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Product, PrintSize, PrintMaterial, FrameOption
from .serializers import (
    ProductSerializer, ProductDetailSerializer,
    PrintSizeSerializer, PrintMaterialSerializer, FrameOptionSerializer
)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for products.

    list: Get all active products
    retrieve: Get product detail with available options
    """
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Product.objects.filter(is_active=True).prefetch_related(
            'available_sizes', 'available_materials', 'available_frames'
        )

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer

    @action(detail=True, methods=['post'])
    def calculate_price(self, request, pk=None):
        """Calculate price for a product with selected options."""
        product = self.get_object()

        size_id = request.data.get('size_id')
        material_id = request.data.get('material_id')
        frame_id = request.data.get('frame_id')

        size = None
        material = None
        frame = None

        if size_id:
            try:
                size = product.available_sizes.get(pk=size_id, is_active=True)
            except PrintSize.DoesNotExist:
                pass

        if material_id:
            try:
                material = product.available_materials.get(pk=material_id, is_active=True)
            except PrintMaterial.DoesNotExist:
                pass

        if frame_id:
            try:
                frame = product.available_frames.get(pk=frame_id, is_active=True)
            except FrameOption.DoesNotExist:
                pass

        price = product.calculate_price(size=size, material=material, frame=frame)

        return Response({
            'price': str(price),
            'size': size.name if size else None,
            'material': material.name if material else None,
            'frame': frame.name if frame else None,
        })


class PrintSizeViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for print sizes."""
    queryset = PrintSize.objects.filter(is_active=True)
    serializer_class = PrintSizeSerializer
    permission_classes = [permissions.AllowAny]


class PrintMaterialViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for print materials."""
    queryset = PrintMaterial.objects.filter(is_active=True)
    serializer_class = PrintMaterialSerializer
    permission_classes = [permissions.AllowAny]


class FrameOptionViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for frame options."""
    queryset = FrameOption.objects.filter(is_active=True)
    serializer_class = FrameOptionSerializer
    permission_classes = [permissions.AllowAny]
