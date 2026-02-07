# Frontend - Recommendation Engine

A modern, responsive web interface for the Recommendation Engine API.

## Features

✨ **User Authentication**
- Email/password login
- JWT token management
- Secure session handling

🎯 **Personalized Recommendations**
- Get ML-powered product recommendations
- Adjustable result count
- Real-time ratings and scores

💬 **User Feedback System**
- Submit product feedback
- Rate recommendations (1-5 stars)
- Track feedback history
- View engagement analytics

🧪 **A/B Testing Dashboard**
- Create experimental tests
- Compare algorithm variants
- Monitor CTR metrics
- Track test performance

📊 **Analytics & Insights**
- View recommendation engagement
- Track feedback types
- Monitor average ratings
- Analyze user behavior

## Quick Start

### Option 1: Python HTTP Server (Recommended)

```bash
# Navigate to project directory
cd c:\Users\HP\Desktop\OneDrive\Documents\Recommendation engine

# Start Python HTTP server
python -m http.server 8080 --directory frontend

# Open browser to:
http://localhost:8080
```

### Option 2: Node.js http-server

```bash
npx http-server frontend -p 8080 -c-1
```

### Option 3: VS Code Live Server

1. Install "Live Server" extension
2. Right-click `frontend/index.html`
3. Select "Open with Live Server"

### Option 4: Direct File Access

Simply open `frontend/index.html` directly in your browser:
```
file:///c:/Users/HP/Desktop/OneDrive/Documents/Recommendation engine/frontend/index.html
```

## Usage

### 1. Login

Default test credentials:
- **Email**: `sam@example.com`
- **Password**: `pass12345`

Click "Login" to authenticate and get a JWT token.

### 2. Get Recommendations

1. Click "Get Recommendations" tab
2. Set desired number of results (default: 5)
3. Click "Get Recommendations"
4. View personalized product suggestions with scores

### 3. Submit Feedback

1. Click "Submit Feedback" tab
2. Enter product ID
3. Select feedback type (Relevant, Irrelevant, Loved, Hated)
4. Add optional rating and comments
5. Click "Submit Feedback"

### 4. Create A/B Test

1. Click "A/B Testing" tab
2. Enter test name (e.g., "test-v1-vs-v2")
3. Specify variant algorithms
4. Add optional description
5. Click "Create Test"
6. Monitor test metrics (CTR for each variant)

### 5. View Analytics

1. Click "Analytics" tab
2. Click "Load Analytics"
3. View:
   - Total feedback submitted
   - Relevant vs Irrelevant counts
   - Average rating
   - Feedback type distribution

## API Integration

The frontend connects to the Recommendation Engine API at:
```
http://127.0.0.1:8000
```

To connect to a different API (AWS/GCP):

Edit `index.html` around line 390:
```javascript
const API_BASE = 'https://your-api-domain.com';
```

## Browser Compatibility

✅ Chrome (latest)
✅ Firefox (latest)
✅ Safari (latest)
✅ Edge (latest)

## Configuration

### Change API Endpoint

In `index.html`, line ~390:
```javascript
const API_BASE = 'http://127.0.0.1:8000';  // Local development
const API_BASE = 'https://api.yourdomain.com';  // Production
```

### Customize Colors

Edit CSS gradients starting at line 30:
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Update Company Branding

Edit header content around line 65:
```html
<h1>🤖 Recommendation Engine</h1>
<p>Your Company Name</p>
```

## Features Walkthrough

### Recommendations Tab
- Fetches personalized product recommendations
- Uses hybrid ML model combining collaborative filtering and content-based
- Shows product name, description, and confidence score
- One-click feedback submission from recommendations

### Feedback System
- Tracks 4 feedback types: Relevant, Irrelevant, Loved, Hated
- Optional 1-5 star ratings
- Free-text comments
- Displays feedback history
- Real-time feedback list update

### A/B Testing
- Create experiments comparing two algorithm variants
- Automatically calculates Click-Through Rate (CTR)
- Tracks variant performance metrics
- Useful for model optimization

### Analytics Dashboard
- Aggregates all user feedback
- Shows engagement metrics
- Displays feedback distribution
- Tracks average ratings

## Troubleshooting

### Frontend shows blank page
- Open browser DevTools (F12)
- Check Console tab for errors
- Verify API is running on port 8000
- Clear browser cache (Ctrl+Shift+Delete)

### API calls failing
- Verify API server is running: `curl http://127.0.0.1:8000/health`
- Check browser console for error messages
- Verify correct API URL in code
- Check CORS headers in API response

### Login not working
- Verify email and password are correct
- Check if user exists in database
- Review API logs for authentication errors
- Clear localStorage and try again

### Recommendations not showing
- Ensure user has interaction history
- Verify model is trained with data
- Check API response in Network tab
- Review server logs for model errors

## Local Data

The frontend stores the JWT token in browser localStorage:
```javascript
localStorage.setItem('token', data.access_token);
```

To clear:
```javascript
localStorage.removeItem('token');
```

## Performance Tips

1. **Reduce API calls**: Cache results when possible
2. **Lazy load**: Load tabs content only when needed
3. **Optimize images**: Compress product images
4. **Enable compression**: Use gzip on server
5. **Content Delivery**: Use CDN for frontend static files

## Security Notes

⚠️ This is a development frontend. For production:

1. Use HTTPS only
2. Store tokens in httpOnly cookies
3. Implement CSRF protection
4. Add input validation
5. Enable Content Security Policy
6. Use environment variables for API URLs

## Development

### Project Structure
```
frontend/
├── index.html          # Main application (self-contained)
├── README.md          # This file
└── assets/ (optional)
    ├── logo.png
    ├── favicon.ico
    └── styles/
```

### Single File Architecture

The frontend is a single HTML file with embedded CSS and JavaScript for easy deployment.

To split into multiple files (optional):
1. Extract CSS to `styles/main.css`
2. Extract JS to `scripts/app.js`
3. Link in HTML `<link rel="stylesheet" href="styles/main.css">`

### Testing

Open DevTools (F12) and test:
1. Network tab: Verify API calls
2. Console: Check for JavaScript errors
3. Application: Review localStorage tokens
4. Mobile: Test responsive design (Ctrl+Shift+M)

## Deployment Options

### AWS S3 + CloudFront
```bash
aws s3 sync . s3://your-bucket/
```

### GCP Cloud Storage
```bash
gsutil -m cp -r . gs://your-bucket/
gsutil web set -m index.html gs://your-bucket/
```

### GitHub Pages
```bash
git checkout -b gh-pages
git add .
git push origin gh-pages
```

### Traditional Web Server
```bash
scp -r frontend/* user@server:/var/www/html/
```

## Support

For issues or questions:
1. Check the [Frontend Guide](../docs/FRONTEND_GUIDE.md)
2. Review [API Documentation](../docs/API_REFERENCE.md)
3. Check browser console for errors
4. Review server logs

## License

MIT License - See LICENSE file in project root

---

**Version**: 1.0 | **Status**: Production Ready ✅
