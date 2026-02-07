# Frontend Integration Guide

## Overview

The Recommendation Engine includes a fully functional HTML5/JavaScript frontend that provides an intuitive interface for interacting with the API. This guide covers setup, customization, and deployment.

## Features

✅ **Authentication**
- User login with email/password
- JWT token management
- Local storage persistence

✅ **Recommendations**
- Fetch personalized recommendations
- Configure number of results
- Click-through tracking

✅ **Feedback System**
- Submit feedback for products
- Rate recommendations
- Track feedback history

✅ **A/B Testing**
- Create and monitor tests
- Track variant performance
- View CTR metrics

✅ **Analytics Dashboard**
- View engagement metrics
- Track feedback types
- Monitor average ratings

## File Structure

```
frontend/
├── index.html              # Main application file
├── styles/                 # CSS stylesheets (optional)
│   └── main.css
├── scripts/               # JavaScript modules (optional)
│   ├── api.js
│   ├── auth.js
│   └── ui.js
└── README.md
```

## Local Development

### Prerequisites

- Python 3.8+ (for local server)
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Running Recommendation Engine API on localhost:8000

### Setup

1. **Clone Frontend Files**
```bash
mkdir frontend
cd frontend
# Copy index.html here
```

2. **Start Local Server**

Option A - Python built-in server:
```bash
python -m http.server 8080
```

Option B - Node.js http-server:
```bash
npx http-server -p 8080 -c-1
```

Option C - VS Code Live Server:
- Install "Live Server" extension
- Right-click index.html → "Open with Live Server"

3. **Access Application**
```
http://localhost:8080
```

### Environment Configuration

The frontend is configured to connect to:
- **API Base URL**: `http://127.0.0.1:8000`

For different environments, modify in `index.html`:
```javascript
// Line 390 (approximately)
const API_BASE = 'http://127.0.0.1:8000';  // Local
const API_BASE = 'https://api.yourdomain.com';  // Production
const API_BASE = 'https://<ALB_DNS>.elb.amazonaws.com';  // AWS
const API_BASE = 'https://<LOAD_BALANCER_IP>';  // GCP
```

## API Endpoints Reference

All endpoints require authentication except `/token`:

### Authentication
```javascript
POST /token
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=password
```

### Recommendations
```javascript
GET /recommendations/user/{user_id}?top_k=5
Authorization: Bearer <token>
```

### Feedback
```javascript
POST /feedback
Authorization: Bearer <token>
Content-Type: application/json

{
  "product_id": 1,
  "feedback_type": "relevant",
  "rating": 5,
  "feedback_text": "Great recommendation!"
}

GET /feedback/user/{user_id}
Authorization: Bearer <token>

GET /feedback/analytics/{user_id}
Authorization: Bearer <token>
```

### A/B Testing
```javascript
POST /ab-tests
Authorization: Bearer <token>
Content-Type: application/json

{
  "test_name": "test-v1",
  "variant_a": "collaborative",
  "variant_b": "hybrid",
  "description": "Testing variants"
}

GET /ab-tests/{test_id}
Authorization: Bearer <token>

POST /ab-tests/{test_id}/results
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": 1,
  "variant_selected": "variant_a",
  "clicked": true,
  "purchased": false,
  "dwell_time": 120
}

POST /ab-tests/{test_id}/end
Authorization: Bearer <token>
```

## Customization

### Update Color Scheme

Edit the gradient colors in CSS (around line 30):
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

Change to your brand colors:
```css
background: linear-gradient(135deg, #FF6B6B 0%, #4ECDC4 100%);
```

### Add Company Logo

```html
<!-- In the header section (line ~65) -->
<img src="logo.png" alt="Logo" style="height: 40px; margin-right: 15px;">
<h1>Your Company - Recommendation Engine</h1>
```

### Modify Tab Names

Edit nav-tab elements (around line 125):
```html
<button class="nav-tab active" onclick="switchTab('auth')">Custom Label</button>
```

### Add New Features

#### Example: Add a Product Search Tab

1. Add tab button:
```html
<button class="nav-tab" onclick="switchTab('search')">Search Products</button>
```

2. Add tab content:
```html
<div id="search" class="tab-content">
  <h2>🔍 Search Products</h2>
  <input type="text" id="searchQuery" placeholder="Search...">
  <button onclick="searchProducts()">Search</button>
  <div id="searchResults"></div>
</div>
```

3. Add JavaScript function:
```javascript
async function searchProducts() {
  const query = document.getElementById('searchQuery').value;
  if (!token) {
    alert('Please login first');
    return;
  }
  
  try {
    const response = await fetch(`${API_BASE}/products/search?q=${query}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    // Handle response...
  } catch (error) {
    console.error('Search failed:', error);
  }
}
```

## Deployment

### AWS S3 + CloudFront

```bash
# Upload to S3
aws s3 sync . s3://recommendation-engine-bucket/ \
  --delete \
  --cache-control "max-age=3600"

# Invalidate CloudFront
aws cloudfront create-invalidation \
  --distribution-id E123456 \
  --paths "/*"
```

### GCP Cloud Storage

```bash
# Upload files
gsutil -m cp -r . gs://recommendation-engine-frontend/

# Set static website
gsutil web set -m index.html gs://recommendation-engine-frontend/

# Set cache control
gsutil -h "Cache-Control:public, max-age=3600" -m cp -r . gs://recommendation-engine-frontend/
```

### GitHub Pages

```bash
# Push to gh-pages branch
git checkout -b gh-pages
git add .
git commit -m "Frontend update"
git push origin gh-pages
```

### Traditional Web Server

```bash
# Copy files to web root
sudo cp index.html /var/www/html/

# Set proper permissions
sudo chown -R www-data:www-data /var/www/html/
sudo chmod -R 755 /var/www/html/
```

## Performance Optimization

### Enable Caching

```html
<!-- Add to index.html head -->
<meta http-equiv="Cache-Control" content="max-age=3600">
```

### Minify CSS/JavaScript

Use an online minifier or build tool:
```bash
npm install -g terser
terser index.html -o index.min.html -c -m
```

### Load External Resources Asynchronously

```html
<!-- For future JavaScript libraries -->
<script async src="https://cdn.example.com/library.js"></script>
```

### Optimize Images

```bash
# If adding images
imagemin images/* --out-dir=images/optimized
```

## Error Handling

### CORS Issues

If you get CORS errors, ensure the API includes:
```python
# In FastAPI main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specify your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Network Errors

The frontend includes basic error handling. For production, add:
```javascript
// Retry logic
async function fetchWithRetry(url, options, retries = 3) {
  for (let i = 0; i < retries; i++) {
    try {
      return await fetch(url, options);
    } catch (error) {
      if (i === retries - 1) throw error;
      await new Promise(r => setTimeout(r, 1000 * (i + 1)));
    }
  }
}
```

## Testing

### Manual Testing Checklist

- [ ] Login with correct credentials
- [ ] Login fails with wrong password
- [ ] Get recommendations returns products
- [ ] Submit feedback saves successfully
- [ ] Create A/B test appears in list
- [ ] Analytics loads feedback summary
- [ ] UI responsive on mobile
- [ ] All tabs switchable
- [ ] Logout and login again

### Browser DevTools Testing

1. Open DevTools (F12)
2. Check Console for errors
3. Monitor Network tab for API calls
4. Test responsive design (Ctrl+Shift+M)

## Security Considerations

⚠️ **Important**: This is a development frontend. For production:

1. **Enable HTTPS Only**
```html
<meta http-equiv="Strict-Transport-Security" content="max-age=31536000">
```

2. **Implement Content Security Policy**
```html
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'">
```

3. **Store Tokens Securely**
```javascript
// Use httpOnly cookies instead of localStorage
// OR use IndexedDB with encryption
```

4. **Validate Input**
```javascript
// All user inputs are validated before sending to API
```

5. **Use Environment Variables**
```bash
# Never hardcode API URLs or keys
# Use build-time variables
```

## Troubleshooting

### Blank Page
- Check browser console for errors (F12)
- Verify all resources loaded in Network tab
- Clear browser cache

### API Calls Failing
- Verify API is running on localhost:8000
- Check CORS headers in API response
- Inspect Network tab for actual request/response

### Authentication Issues
- Verify correct email/password in database
- Check token expiration settings
- Clear localStorage and try again

### Recommendations Not Loading
- Ensure user exists in database
- Check if interactions recorded for user
- Verify model trained with data

## Advanced Customization

### Add Multi-Language Support

```javascript
const translations = {
  en: { title: "Recommendation Engine" },
  es: { title: "Motor de Recomendación" },
};

function t(key, lang = 'en') {
  return translations[lang][key];
}
```

### Add Dark Mode

```javascript
function toggleDarkMode() {
  document.body.style.background = isDark ? '#fff' : '#222';
  document.body.style.color = isDark ? '#000' : '#fff';
}
```

### Add Real-time Updates

```javascript
// Use WebSockets for live feedback
const ws = new WebSocket('ws://api.example.com/ws');
ws.onmessage = (event) => {
  updateUI(JSON.parse(event.data));
};
```

## Support

For issues with the frontend:
1. Check browser console (F12)
2. Review API logs on server
3. Verify API is accessible
4. Check network connectivity
5. Clear browser cache and localStorage

## Next Steps

1. Customize colors and branding
2. Deploy to production environment
3. Add SSL/TLS certificate
4. Monitor user interactions
5. Gather feedback for improvements
