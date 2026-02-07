# API Reference Guide

## Overview

The Recommendation Engine API provides RESTful endpoints for managing users, products, interactions, and generating personalized recommendations.

**Base URL**: `http://localhost:8000/api/v1`

## Authentication

All protected endpoints require JWT authentication.

### Get Access Token

```http
POST /token
Content-Type: application/x-www-form-urlencoded

username=john_doe&password=secure_password
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using Token

Include the token in subsequent requests:

```http
GET /users/1/profile
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## Endpoints

### Users

#### Create User

```http
POST /users
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure_password",
  "full_name": "John Doe",
  "age": 30,
  "gender": "Male",
  "location": "New York"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "age": 30,
  "gender": "Male",
  "location": "New York",
  "created_at": "2026-01-30T10:00:00",
  "is_active": true
}
```

#### Get User Profile

```http
GET /users/{user_id}/profile
Authorization: Bearer <token>
```

**Response:** `200 OK`
```json
{
  "user": {
    "id": 1,
    "username": "john_doe",
    ...
  },
  "statistics": {
    "total_interactions": 150,
    "total_purchases": 25,
    "total_ratings": 30
  }
}
```

### Products

#### Create Product

```http
POST /products
Authorization: Bearer <token>
Content-Type: application/json

{
  "product_id": "PROD-001",
  "name": "Samsung Galaxy S24",
  "description": "Latest flagship smartphone...",
  "category": "Electronics",
  "subcategory": "Smartphones",
  "brand": "Samsung",
  "price": 899.99,
  "original_price": 999.99,
  "stock_quantity": 100,
  "image_url": "https://example.com/image.jpg"
}
```

**Response:** `201 Created`

#### Get Product

```http
GET /products/{product_id}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "product_id": "PROD-001",
  "name": "Samsung Galaxy S24",
  "description": "Latest flagship smartphone...",
  "category": "Electronics",
  "price": 899.99,
  "discount_percentage": 10.0,
  "is_active": true,
  ...
}
```

### Recommendations

#### Get Personalized Recommendations

```http
POST /recommendations
Content-Type: application/json

{
  "user_id": 1,
  "num_recommendations": 10,
  "filter_category": "Electronics",
  "filter_price_min": 50.0,
  "filter_price_max": 1000.0,
  "exclude_purchased": true,
  "include_explanations": true
}
```

**Parameters:**
- `user_id` (required): User ID
- `num_recommendations` (optional): Number of recommendations (1-100, default: 10)
- `filter_category` (optional): Filter by category
- `filter_price_min` (optional): Minimum price filter
- `filter_price_max` (optional): Maximum price filter
- `exclude_purchased` (optional): Exclude already purchased items (default: true)
- `include_explanations` (optional): Include recommendation explanations (default: false)

**Response:** `200 OK`
```json
{
  "user_id": 1,
  "recommendations": [
    {
      "product_id": 123,
      "product_name": "Samsung Galaxy Phone",
      "category": "Electronics",
      "price": 699.99,
      "score": 0.95,
      "explanation": "Based on products you've shown interest in",
      "image_url": "https://example.com/image.jpg"
    },
    ...
  ],
  "model_version": "1.0.0",
  "timestamp": "2026-01-30T10:00:00",
  "metadata": {
    "filters_applied": true
  }
}
```

#### Get Similar Products

```http
GET /products/{product_id}/similar?top_k=10&method=hybrid
```

**Parameters:**
- `top_k` (optional): Number of similar products (default: 10)
- `method` (optional): Algorithm to use (collaborative, content, hybrid; default: hybrid)

**Response:** `200 OK`
```json
{
  "similar_products": [
    {
      "product_id": 456,
      "product_name": "Apple iPhone 15",
      "category": "Electronics",
      "price": 899.99,
      "similarity_score": 0.87,
      "image_url": "https://example.com/image.jpg"
    },
    ...
  ]
}
```

### Interactions

#### Record Interaction

```http
POST /interactions
Content-Type: application/json

{
  "user_id": 1,
  "product_id": 123,
  "interaction_type": "view",
  "interaction_value": 1.0,
  "session_id": "abc123",
  "device_type": "mobile"
}
```

**Interaction Types:**
- `view`: Product page view
- `click`: Product click
- `cart_add`: Add to cart
- `cart_remove`: Remove from cart
- `wishlist_add`: Add to wishlist
- `rating`: Rate product
- `purchase`: Purchase product

**Response:** `201 Created`
```json
{
  "status": "success",
  "message": "Interaction recorded"
}
```

### Ratings

#### Submit Rating

```http
POST /ratings
Content-Type: application/json

{
  "user_id": 1,
  "product_id": 123,
  "rating": 4.5,
  "review_text": "Great product! Highly recommended."
}
```

**Response:** `201 Created`
```json
{
  "status": "success",
  "message": "Rating submitted"
}
```

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Username or email already registered"
}
```

### 401 Unauthorized

```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found

```json
{
  "detail": "User not found"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Failed to generate recommendations"
}
```

## Rate Limiting

API requests are rate-limited to prevent abuse:
- 100 requests per minute per IP
- 1000 requests per hour per user

Exceeded limits return `429 Too Many Requests`.

## Caching

Recommendation responses are cached for performance:
- Recommendations: 1 hour TTL
- User profiles: 30 minutes TTL
- Product features: 2 hours TTL

Cache is automatically invalidated when user interactions are recorded.

## Pagination

List endpoints support pagination:

```http
GET /products?page=1&per_page=20
```

Response includes pagination metadata:

```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "per_page": 20,
  "pages": 5
}
```

## Webhooks

Configure webhooks for real-time notifications:

```http
POST /webhooks
Content-Type: application/json

{
  "url": "https://your-app.com/webhook",
  "events": ["interaction.created", "rating.submitted"]
}
```

## Best Practices

1. **Always use HTTPS** in production
2. **Store tokens securely** (never in localStorage)
3. **Implement proper error handling**
4. **Use appropriate timeout values**
5. **Respect rate limits**
6. **Cache responses when possible**
7. **Include request IDs for debugging**

## Code Examples

### Python

```python
import requests

# Login
response = requests.post(
    "http://localhost:8000/token",
    data={"username": "john_doe", "password": "secure_password"}
)
token = response.json()["access_token"]

# Get recommendations
headers = {"Authorization": f"Bearer {token}"}
response = requests.post(
    "http://localhost:8000/recommendations",
    json={"user_id": 1, "num_recommendations": 10},
    headers=headers
)
recommendations = response.json()
```

### JavaScript

```javascript
// Login
const loginResponse = await fetch('http://localhost:8000/token', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: 'username=john_doe&password=secure_password'
});
const { access_token } = await loginResponse.json();

// Get recommendations
const recResponse = await fetch('http://localhost:8000/recommendations', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    user_id: 1,
    num_recommendations: 10
  })
});
const recommendations = await recResponse.json();
```

### cURL

```bash
# Login
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=secure_password"

# Get recommendations
curl -X POST http://localhost:8000/recommendations \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "num_recommendations": 10}'
```
