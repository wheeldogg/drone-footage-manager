# API Documentation

This document describes the REST API endpoints provided by the Drone Parser Django backend.

## Base URL

- **Development**: `http://localhost:8000/api/`
- **Production**: `https://api.wheeldogg.com/api/`

## Authentication

Most endpoints are public (read-only). Admin endpoints require session authentication.

## Response Format

All responses are JSON. Paginated endpoints return:

```json
{
  "count": 100,
  "next": "http://api.example.com/endpoint/?page=2",
  "previous": null,
  "results": [...]
}
```

## Error Responses

```json
{
  "error": "Error message",
  "detail": "Detailed error description"
}
```

Common HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `500` - Server Error

---

## Photo Sessions

### List Sessions

Returns all published photo sessions.

```
GET /api/sessions/
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `session_type` | string | Filter by type: `drone`, `portrait`, `landscape`, `event` |
| `featured` | boolean | Filter featured sessions only |
| `page` | integer | Page number for pagination |

**Response:**
```json
{
  "count": 25,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Cliffs of Moher Sunrise",
      "slug": "cliffs-of-moher-sunrise",
      "session_date": "2024-06-15",
      "session_type": "drone",
      "session_type_display": "Drone",
      "location_name": "Cliffs of Moher, Co. Clare",
      "weather": "Clear, light breeze, 12°C",
      "equipment": "DJI Mini 4 Pro",
      "photo_count": 47,
      "is_featured": true,
      "cover_image_url": "https://cdn.example.com/sessions/1/cover.jpg",
      "photos": [...]
    }
  ]
}
```

### Get Session Detail

Returns a single session with all photos.

```
GET /api/sessions/{slug}/
```

**Response:**
```json
{
  "id": 1,
  "title": "Cliffs of Moher Sunrise",
  "slug": "cliffs-of-moher-sunrise",
  "session_date": "2024-06-15",
  "session_type": "drone",
  "session_type_display": "Drone",
  "location_name": "Cliffs of Moher, Co. Clare",
  "notes": "Beautiful golden hour shoot...",
  "weather": "Clear, light breeze, 12°C",
  "equipment": "DJI Mini 4 Pro",
  "photo_count": 47,
  "is_featured": true,
  "photos": [
    {
      "id": 101,
      "caption": "Sunrise over the Atlantic",
      "thumbnail": "https://cdn.example.com/photos/101/thumb.jpg",
      "web_image": "https://cdn.example.com/photos/101/web.jpg",
      "display_image": "https://cdn.example.com/photos/101/watermarked.jpg",
      "is_featured": true,
      "is_for_sale": true,
      "camera_settings": {
        "camera": "FC3582",
        "iso": "100",
        "aperture": "2.8",
        "shutter": "1/500"
      }
    }
  ]
}
```

### Featured Sessions

Returns featured sessions for homepage.

```
GET /api/sessions/featured/
```

**Response:** Array of session objects (not paginated)

### Session Types

Returns available session types.

```
GET /api/sessions/types/
```

**Response:**
```json
[
  {"value": "drone", "label": "Drone"},
  {"value": "portrait", "label": "Portrait"},
  {"value": "landscape", "label": "Landscape"},
  {"value": "event", "label": "Event"}
]
```

---

## Photos

### List Photos

Returns photos available for sale.

```
GET /api/photos/
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `session` | integer | Filter by session ID |
| `featured` | boolean | Featured photos only |
| `for_sale` | boolean | For-sale photos only (default: true) |

**Response:**
```json
{
  "count": 150,
  "results": [
    {
      "id": 101,
      "session": {
        "id": 1,
        "title": "Cliffs of Moher Sunrise",
        "slug": "cliffs-of-moher-sunrise",
        "location_name": "Cliffs of Moher, Co. Clare"
      },
      "caption": "Sunrise over the Atlantic",
      "thumbnail": "https://cdn.example.com/photos/101/thumb.jpg",
      "web_image": "https://cdn.example.com/photos/101/web.jpg",
      "display_image": "https://cdn.example.com/photos/101/watermarked.jpg",
      "is_featured": true,
      "is_for_sale": true,
      "camera_settings": {...}
    }
  ]
}
```

### Get Photo Detail

```
GET /api/photos/{id}/
```

**Response:** Single photo object with full details

### Featured Photos

```
GET /api/photos/featured/
```

**Response:** Array of featured photo objects (not paginated, max 12)

### Related Photos

Returns photos from the same session.

```
GET /api/photos/{id}/related/
```

**Response:** Array of related photo objects (max 8)

---

## Products

### List Products

Returns available print products.

```
GET /api/products/
```

**Response:**
```json
{
  "results": [
    {
      "id": 1,
      "product_type": "print",
      "title": "Photo Print",
      "description": "High-quality giclée print...",
      "base_price": "35.00",
      "available_sizes": [
        {"id": 1, "name": "A4", "width_cm": 21, "height_cm": 30, "price_modifier": "0.00"},
        {"id": 2, "name": "A3", "width_cm": 30, "height_cm": 42, "price_modifier": "15.00"}
      ],
      "available_materials": [
        {"id": 1, "name": "Matte Paper", "description": "...", "price_multiplier": "1.00"},
        {"id": 2, "name": "Lustre Paper", "description": "...", "price_multiplier": "1.10"}
      ],
      "available_frames": []
    }
  ]
}
```

### Get Product Detail

```
GET /api/products/{id}/
```

### Calculate Price

Calculates the final price based on selected options.

```
POST /api/products/{id}/calculate_price/
```

**Request Body:**
```json
{
  "size_id": 2,
  "material_id": 1,
  "frame_id": null
}
```

**Response:**
```json
{
  "price": "50.00",
  "breakdown": {
    "base_price": "35.00",
    "size_modifier": "15.00",
    "material_multiplier": "1.00",
    "frame_price": "0.00"
  }
}
```

---

## Print Options

### List Print Sizes

```
GET /api/print-sizes/
```

**Response:**
```json
[
  {"id": 1, "name": "A4", "width_cm": 21, "height_cm": 30, "price_modifier": "0.00"},
  {"id": 2, "name": "A3", "width_cm": 30, "height_cm": 42, "price_modifier": "15.00"}
]
```

### List Materials

```
GET /api/materials/
```

**Response:**
```json
[
  {"id": 1, "name": "Matte Paper", "description": "...", "price_multiplier": "1.00"},
  {"id": 2, "name": "Lustre Paper", "description": "...", "price_multiplier": "1.10"}
]
```

### List Frame Options

```
GET /api/frames/
```

**Response:**
```json
[
  {"id": 1, "name": "Black Wood", "description": "...", "price": "45.00"},
  {"id": 2, "name": "White Wood", "description": "...", "price": "45.00"}
]
```

---

## Cart & Checkout

### Validate Cart

Validates cart items and calculates totals.

```
POST /api/cart/
```

**Request Body:**
```json
{
  "items": [
    {
      "photo_id": 101,
      "product_id": 1,
      "size_id": 2,
      "material_id": 1,
      "frame_id": null,
      "quantity": 1
    }
  ]
}
```

**Response:**
```json
{
  "valid": true,
  "items": [
    {
      "photo_id": 101,
      "photo_caption": "Sunrise over the Atlantic",
      "product_name": "Photo Print",
      "size_name": "A3",
      "material_name": "Matte Paper",
      "frame_name": null,
      "unit_price": "50.00",
      "quantity": 1,
      "line_total": "50.00"
    }
  ],
  "subtotal": "50.00",
  "shipping": "5.00",
  "total": "55.00"
}
```

### Create Checkout Session

Creates a Stripe checkout session and returns the redirect URL.

```
POST /api/checkout/
```

**Request Body:**
```json
{
  "items": [
    {
      "photo_id": 101,
      "product_id": 1,
      "size_id": 2,
      "material_id": 1,
      "frame_id": null,
      "quantity": 1
    }
  ],
  "email": "customer@example.com",
  "success_url": "https://photos.wheeldogg.com/order-success/",
  "cancel_url": "https://photos.wheeldogg.com/cart/"
}
```

**Response:**
```json
{
  "checkout_url": "https://checkout.stripe.com/pay/cs_test_xxx",
  "session_id": "cs_test_xxx"
}
```

**Error Response:**
```json
{
  "error": "Invalid items in cart",
  "details": ["Photo 999 not found"]
}
```

---

## Webhooks

### Stripe Webhook

Handles Stripe payment events.

```
POST /api/webhooks/stripe/
```

**Headers:**
- `Stripe-Signature`: Webhook signature

**Handled Events:**
- `checkout.session.completed` - Payment successful
- `checkout.session.expired` - Session expired
- `payment_intent.payment_failed` - Payment failed

---

## Music

### List Music Tracks

```
GET /api/music/
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `genre` | string | Filter by genre |
| `featured` | boolean | Featured tracks only |

**Response:**
```json
{
  "results": [
    {
      "id": 1,
      "title": "Coastal Drift",
      "slug": "coastal-drift",
      "description": "Ambient electronic...",
      "genre": "ambient",
      "genre_display": "Ambient",
      "duration_seconds": 245,
      "duration_display": "4:05",
      "cover_art_url": "https://cdn.example.com/music/1/cover.jpg",
      "spotify_url": "https://open.spotify.com/track/xxx",
      "soundcloud_url": "https://soundcloud.com/wheeldogg/coastal-drift",
      "apple_music_url": null,
      "youtube_url": "https://youtube.com/watch?v=xxx",
      "release_date": "2024-03-15"
    }
  ]
}
```

### Get Track Detail

```
GET /api/music/{id}/
```

### Music Genres

```
GET /api/music/genres/
```

**Response:**
```json
[
  {"value": "ambient", "label": "Ambient"},
  {"value": "electronic", "label": "Electronic"},
  {"value": "downtempo", "label": "Downtempo"}
]
```

---

## Orders (Admin Only)

### List Orders

```
GET /api/orders/
```

Requires authentication. Returns orders for the authenticated user or all orders for staff.

### Get Order Detail

```
GET /api/orders/{order_number}/
```

---

## Rate Limiting

API requests are rate-limited:
- Anonymous: 100 requests/hour
- Authenticated: 1000 requests/hour

Rate limit headers:
- `X-RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining`: Requests remaining
- `X-RateLimit-Reset`: Unix timestamp when limit resets

---

## CORS

The API supports CORS for the following origins:
- `http://localhost:8080`
- `http://localhost:5173`
- `https://photos.wheeldogg.com`

---

## OpenAPI / Swagger

Interactive API documentation is available at:
- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`
- OpenAPI Schema: `/api/schema/`

---

## SDK Examples

### JavaScript (Fetch)

```javascript
// Fetch featured photos
const response = await fetch('https://api.wheeldogg.com/api/photos/featured/');
const photos = await response.json();

// Calculate price
const priceResponse = await fetch('https://api.wheeldogg.com/api/products/1/calculate_price/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    size_id: 2,
    material_id: 1,
    frame_id: null
  })
});
const { price } = await priceResponse.json();

// Create checkout
const checkoutResponse = await fetch('https://api.wheeldogg.com/api/checkout/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    items: [{ photo_id: 101, product_id: 1, size_id: 2, material_id: 1, quantity: 1 }],
    email: 'customer@example.com',
    success_url: window.location.origin + '/order-success/',
    cancel_url: window.location.origin + '/cart/'
  })
});
const { checkout_url } = await checkoutResponse.json();
window.location.href = checkout_url;
```

### Python (requests)

```python
import requests

API_URL = 'https://api.wheeldogg.com/api'

# List sessions
response = requests.get(f'{API_URL}/sessions/')
sessions = response.json()['results']

# Get photo details
photo_id = 101
response = requests.get(f'{API_URL}/photos/{photo_id}/')
photo = response.json()

# Calculate price
response = requests.post(
    f'{API_URL}/products/1/calculate_price/',
    json={'size_id': 2, 'material_id': 1}
)
price = response.json()['price']
```

---

## Changelog

### v1.0.0 (2024-01)
- Initial API release
- Photo sessions and gallery
- Product configurator
- Stripe checkout integration
- Music portfolio
