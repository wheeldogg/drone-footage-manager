"""
Orders Celery tasks.
"""

import logging
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


@shared_task
def send_order_confirmation(order_id):
    """
    Send order confirmation email to customer.

    Args:
        order_id: ID of the Order
    """
    from .models import Order

    try:
        order = Order.objects.prefetch_related('items').get(id=order_id)
    except Order.DoesNotExist:
        logger.error(f"Order {order_id} not found")
        return

    subject = f"Order Confirmation - {order.order_number}"

    # Plain text version
    message = f"""
Thank you for your order!

Order Number: {order.order_number}

Items:
"""
    for item in order.items.all():
        message += f"- {item.product_name} ({item.options_display}) x{item.quantity}: €{item.total_price}\n"

    message += f"""
Subtotal: €{order.subtotal}
Shipping: €{order.shipping_cost}
Tax: €{order.tax}
Total: €{order.total}

Shipping to:
{order.shipping_address}

We'll send you another email when your order ships.

Thank you for shopping with us!
"""

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.customer_email],
            fail_silently=False,
        )
        logger.info(f"Order confirmation sent to {order.customer_email}")
    except Exception as e:
        logger.exception(f"Failed to send order confirmation: {e}")


@shared_task
def send_shipping_notification(order_id):
    """
    Send shipping notification email to customer.

    Args:
        order_id: ID of the Order
    """
    from .models import Order

    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        logger.error(f"Order {order_id} not found")
        return

    if not order.tracking_number:
        logger.warning(f"Order {order_id} has no tracking number")
        return

    subject = f"Your Order Has Shipped - {order.order_number}"

    message = f"""
Great news! Your order has been shipped.

Order Number: {order.order_number}
Tracking Number: {order.tracking_number}
"""

    if order.tracking_url:
        message += f"Track your package: {order.tracking_url}\n"

    message += f"""
Shipping to:
{order.shipping_address}

Thank you for shopping with us!
"""

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.customer_email],
            fail_silently=False,
        )
        logger.info(f"Shipping notification sent to {order.customer_email}")
    except Exception as e:
        logger.exception(f"Failed to send shipping notification: {e}")
