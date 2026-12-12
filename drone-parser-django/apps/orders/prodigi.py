"""
Prodigi Print API integration.
Docs: https://www.prodigi.com/print-api/docs/

Sandbox: https://api.sandbox.prodigi.com/v4.0
Production: https://api.prodigi.com/v4.0
"""

import logging
from typing import Optional

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

SANDBOX_URL = "https://api.sandbox.prodigi.com/v4.0"
PRODUCTION_URL = "https://api.prodigi.com/v4.0"

# Common Prodigi SKUs for prints/canvas:
# GLOBAL-FAP-A4       Fine art print A4
# GLOBAL-FAP-A3       Fine art print A3
# GLOBAL-FAP-A2       Fine art print A2
# GLOBAL-CAN-16x20    Canvas 16x20"
# GLOBAL-CAN-20x28    Canvas 20x28"
# GLOBAL-FRP-A3       Framed print A3


class ProdigiClient:
    """Client for Prodigi Print API v4."""

    def __init__(self):
        self.api_key = getattr(settings, 'PRODIGI_API_KEY', '')
        self.sandbox = getattr(settings, 'PRODIGI_SANDBOX', True)
        self.base_url = SANDBOX_URL if self.sandbox else PRODUCTION_URL

    @property
    def headers(self):
        return {
            'X-API-Key': self.api_key,
            'Content-Type': 'application/json',
        }

    def _request(self, method, endpoint, data=None):
        url = f"{self.base_url}/{endpoint}"
        try:
            resp = requests.request(method, url, headers=self.headers, json=data, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            logger.error(f"Prodigi API error: {e}")
            raise

    def create_order(self, photo_url: str, product_sku: str,
                     shipping_address: dict, quantity: int = 1,
                     shipping_method: str = "Standard") -> dict:
        """
        Create a print order via Prodigi API.

        Args:
            photo_url: Public URL of the high-res image to print
            product_sku: Prodigi product SKU (e.g. 'GLOBAL-FAP-A3')
            shipping_address: Dict with keys: name, line1, line2, city,
                            state, postcode, country_code
            quantity: Number of prints
            shipping_method: 'Budget', 'Standard', or 'Express'

        Returns:
            Prodigi order response dict
        """
        order_data = {
            "shippingMethod": shipping_method,
            "recipient": {
                "name": shipping_address.get('name', ''),
                "address": {
                    "line1": shipping_address.get('line1', ''),
                    "line2": shipping_address.get('line2', ''),
                    "postalOrZipCode": shipping_address.get('postcode', ''),
                    "townOrCity": shipping_address.get('city', ''),
                    "stateOrCounty": shipping_address.get('state', ''),
                    "countryCode": shipping_address.get('country_code', 'IE'),
                }
            },
            "items": [
                {
                    "sku": product_sku,
                    "copies": quantity,
                    "assets": [
                        {
                            "printArea": "default",
                            "url": photo_url,
                        }
                    ]
                }
            ]
        }

        return self._request('POST', 'orders', order_data)

    def get_order_status(self, order_id: str) -> dict:
        """Get the status of an existing order."""
        return self._request('GET', f'orders/{order_id}')

    def list_products(self, sku_prefix: Optional[str] = None) -> dict:
        """List available products."""
        endpoint = 'products'
        if sku_prefix:
            endpoint += f'?sku={sku_prefix}'
        return self._request('GET', endpoint)

    def get_quote(self, product_sku: str, country_code: str = 'IE',
                  quantity: int = 1) -> dict:
        """Get a price quote before ordering."""
        quote_data = {
            "shippingMethod": "Standard",
            "destinationCountryCode": country_code,
            "items": [
                {
                    "sku": product_sku,
                    "copies": quantity,
                    "assets": [{"printArea": "default", "url": "https://example.com/placeholder.jpg"}]
                }
            ]
        }
        return self._request('POST', 'quotes', quote_data)
