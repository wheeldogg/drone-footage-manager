"""
Orders API - REST endpoints for orders, cart, and checkout.
"""

import logging
import stripe
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from rest_framework import viewsets, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderDetailSerializer
from .tasks import send_order_confirmation

logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for orders.
    Orders can only be viewed, not created directly (use checkout flow).
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Users can only see their own orders
        if self.request.user.is_staff:
            return Order.objects.all()
        return Order.objects.filter(customer_email=self.request.user.email)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return OrderDetailSerializer
        return OrderSerializer


class CartView(APIView):
    """
    API endpoint for cart operations.
    Cart is stored client-side, this validates and calculates totals.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Validate cart items and return calculated totals."""
        from apps.sessions.models import SessionPhoto
        from apps.shop.models import Product, PrintSize, PrintMaterial, FrameOption

        items = request.data.get('items', [])
        validated_items = []
        subtotal = 0

        for item in items:
            try:
                photo = SessionPhoto.objects.get(
                    pk=item.get('photo_id'),
                    is_for_sale=True,
                    session__is_published=True
                )
                product = Product.objects.get(pk=item.get('product_id'), is_active=True)

                size = None
                material = None
                frame = None

                if item.get('size_id'):
                    size = PrintSize.objects.get(pk=item['size_id'], is_active=True)
                if item.get('material_id'):
                    material = PrintMaterial.objects.get(pk=item['material_id'], is_active=True)
                if item.get('frame_id'):
                    frame = FrameOption.objects.get(pk=item['frame_id'], is_active=True)

                price = product.calculate_price(size=size, material=material, frame=frame)
                quantity = item.get('quantity', 1)

                validated_items.append({
                    'photo_id': photo.id,
                    'photo_caption': photo.caption or 'Photo',
                    'product_id': product.id,
                    'product_name': product.title,
                    'size': size.name if size else None,
                    'material': material.name if material else None,
                    'frame': frame.name if frame else None,
                    'quantity': quantity,
                    'unit_price': str(price),
                    'total_price': str(price * quantity),
                })
                subtotal += price * quantity

            except (SessionPhoto.DoesNotExist, Product.DoesNotExist,
                    PrintSize.DoesNotExist, PrintMaterial.DoesNotExist,
                    FrameOption.DoesNotExist) as e:
                logger.warning(f"Invalid cart item: {e}")
                continue

        return Response({
            'items': validated_items,
            'subtotal': str(subtotal),
            'item_count': len(validated_items),
        })


class CheckoutView(APIView):
    """
    API endpoint for creating Stripe checkout sessions.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Create a Stripe checkout session."""
        from apps.sessions.models import SessionPhoto
        from apps.shop.models import Product, PrintSize, PrintMaterial, FrameOption
        from decimal import Decimal

        items = request.data.get('items', [])
        customer_email = request.data.get('email')
        success_url = request.data.get('success_url', 'http://localhost:8080/order-success')
        cancel_url = request.data.get('cancel_url', 'http://localhost:8080/cart')

        if not items:
            return Response(
                {'error': 'No items in cart'},
                status=status.HTTP_400_BAD_REQUEST
            )

        line_items = []
        order_items_data = []

        for item in items:
            try:
                photo = SessionPhoto.objects.get(pk=item.get('photo_id'), is_for_sale=True)
                product = Product.objects.get(pk=item.get('product_id'), is_active=True)

                size = None
                material = None
                frame = None

                if item.get('size_id'):
                    size = PrintSize.objects.get(pk=item['size_id'])
                if item.get('material_id'):
                    material = PrintMaterial.objects.get(pk=item['material_id'])
                if item.get('frame_id'):
                    frame = FrameOption.objects.get(pk=item['frame_id'])

                price = product.calculate_price(size=size, material=material, frame=frame)
                quantity = item.get('quantity', 1)

                # Build product description
                description_parts = [size.name if size else '']
                if material:
                    description_parts.append(material.name)
                if frame:
                    description_parts.append(f"Frame: {frame.name}")
                description = ', '.join(filter(None, description_parts))

                line_items.append({
                    'price_data': {
                        'currency': 'eur',
                        'unit_amount': int(price * 100),  # Stripe uses cents
                        'product_data': {
                            'name': f"{photo.caption or 'Photo'} - {product.title}",
                            'description': description,
                        },
                    },
                    'quantity': quantity,
                })

                order_items_data.append({
                    'photo': photo,
                    'product_name': product.title,
                    'product_type': product.product_type,
                    'size': size.name if size else '',
                    'material': material.name if material else '',
                    'frame': frame.name if frame else '',
                    'quantity': quantity,
                    'unit_price': price,
                    'photo_file_path': photo.original_path,
                })

            except Exception as e:
                logger.error(f"Error processing cart item: {e}")
                continue

        if not line_items:
            return Response(
                {'error': 'No valid items in cart'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Create Stripe checkout session
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                success_url=success_url + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=cancel_url,
                customer_email=customer_email,
                shipping_address_collection={
                    'allowed_countries': ['IE', 'GB', 'US', 'CA', 'AU', 'DE', 'FR', 'ES', 'IT', 'NL'],
                },
                metadata={
                    'order_items': str(len(order_items_data)),
                },
            )

            return Response({
                'checkout_url': checkout_session.url,
                'session_id': checkout_session.id,
            })

        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(APIView):
    """
    Stripe webhook handler for payment events.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            logger.error("Invalid Stripe webhook payload")
            return HttpResponse(status=400)
        except stripe.error.SignatureVerificationError:
            logger.error("Invalid Stripe webhook signature")
            return HttpResponse(status=400)

        # Handle the event
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            self.handle_checkout_completed(session)
        elif event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            logger.info(f"Payment succeeded: {payment_intent['id']}")

        return HttpResponse(status=200)

    def handle_checkout_completed(self, session):
        """Handle successful checkout."""
        from decimal import Decimal

        # Get shipping details from session
        shipping = session.get('shipping', {})
        address = shipping.get('address', {})

        # Create order
        order = Order.objects.create(
            stripe_session_id=session['id'],
            stripe_payment_intent_id=session.get('payment_intent', ''),
            customer_email=session.get('customer_email', ''),
            customer_name=shipping.get('name', session.get('customer_details', {}).get('name', '')),
            shipping_address_line1=address.get('line1', ''),
            shipping_address_line2=address.get('line2', ''),
            shipping_city=address.get('city', ''),
            shipping_state=address.get('state', ''),
            shipping_postal_code=address.get('postal_code', ''),
            shipping_country=address.get('country', 'Ireland'),
            subtotal=Decimal(session['amount_subtotal']) / 100,
            total=Decimal(session['amount_total']) / 100,
            status='paid',
        )
        order.mark_as_paid()

        # Send confirmation email
        send_order_confirmation.delay(order.id)

        logger.info(f"Order created: {order.order_number}")
