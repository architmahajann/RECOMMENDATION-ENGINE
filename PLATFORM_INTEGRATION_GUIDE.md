# Recommendation Engine - Multi-Platform Integration & Deployment Guide

## 🎯 How Other Platforms Can Use This Project

### **Option 1: REST API (Any Platform, Any Language)**

Your API is already RESTful and platform-agnostic. Any platform can call it:

**Base URL:** `http://your-server:8000`

**Authentication:**
```
POST /token
Body: username=user&password=pass
Returns: {"access_token": "jwt-token-here"}
```

**Key Endpoints:**
- `POST /recommendations` - Get personalized recommendations
- `POST /feedback` - Submit user feedback
- `POST /ab-tests` - Create A/B tests
- `GET /ab-tests/{test_id}` - Get test metrics
- `POST /ab-tests/{test_id}/results` - Record test results

---

### **Option 2: Python SDK (Recommended for Python Projects)**

```python
pip install requests

from client_sdk import RecommendationEngineClient

# Connect to your engine
client = RecommendationEngineClient('http://your-server:8000')
client.authenticate('username', 'password')

# Get recommendations
recs = client.get_recommendations(user_id=123, num_recommendations=5)
for rec in recs:
    print(f"{rec.product_name}: {rec.score*100:.1f}%")

# Submit feedback
client.submit_feedback(
    user_id=123,
    product_id=1,
    feedback_type='loved',
    rating=5
)
```

---

### **Option 3: Node.js/JavaScript Integration**

```javascript
// Installation: npm install axios

const axios = require('axios');

class RecClient {
  constructor(baseUrl) {
    this.baseUrl = baseUrl;
    this.token = null;
  }
  
  async auth(username, password) {
    const res = await axios.post(
      `${this.baseUrl}/token`,
      `username=${username}&password=${password}`,
      { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
    );
    this.token = res.data.access_token;
  }
  
  async getRecommendations(userId, numRecs = 5) {
    const res = await axios.post(
      `${this.baseUrl}/recommendations`,
      { user_id: userId, num_recommendations: numRecs },
      { headers: { 'Authorization': `Bearer ${this.token}` } }
    );
    return res.data.recommendations;
  }
}

const client = new RecClient('http://localhost:8000');
await client.auth('user', 'pass');
const recs = await client.getRecommendations(123);
console.log(recs);
```

---

### **Option 4: Docker Container (Easy Deployment)**

**Dockerfile** (already exists in your project):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "api/main.py"]
```

**Deploy anywhere with Docker:**
```bash
# Build
docker build -t recommendation-engine .

# Run
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  recommendation-engine
```

---

### **Option 5: Direct Cloud Deployment**

#### **AWS Deployment (Using CloudFormation)**
Your `aws-cloudformation.yaml` file can deploy to:
- EC2 or Lambda for API
- RDS for PostgreSQL database
- CloudFront for caching

```bash
aws cloudformation create-stack \
  --stack-name rec-engine \
  --template-body file://aws-cloudformation.yaml
```

#### **GCP Deployment (Using Terraform)**
Your `terraform/` files can deploy to:
- Cloud Run for serverless API
- Cloud SQL for database
- Cloud Storage for models

```bash
cd terraform
terraform plan
terraform apply
```

#### **Azure Deployment**
```bash
# Deploy as App Service
az webapp create -g mygroup -p myplan -n rec-engine --runtime python
```

---

## 📱 Real-World Integration Examples

### **E-Commerce (Shopify/WooCommerce)**
```python
# On product page load
recs = client.get_recommendations(customer_id=user_id, num_recommendations=5)
# Display "You might also like" section with recommendations

# On purchase
client.submit_feedback(user_id, product_id, 'loved')
```

### **Streaming Platform (Netflix-like)**
```javascript
// Get content recommendations
const content = await client.getRecommendations(userId, 20);
// Display in feed

// Track watch time
await client.submitFeedback(userId, contentId, 'relevant', watchTimeSeconds/60);
```

### **Social Media Platform**
```python
# Personalized feed
feed_items = client.get_recommendations(user_id, 30)

# Track engagement
if user_likes_post:
    client.submit_feedback(user_id, post_id, 'loved', rating=5)
```

### **Mobile App (iOS/Android)**
```swift
// iOS Example
let url = URL(string: "http://api.yourserver.com/recommendations")
var request = URLRequest(url: url!)
request.httpMethod = "POST"
request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
// ... make request
```

---

## 🚀 Deployment Checklist

- [ ] **Local Testing** - Verify all endpoints work locally
- [ ] **Database Setup** - Configure PostgreSQL/MongoDB
- [ ] **Environment Variables** - Set API keys, database URLs
- [ ] **SSL/HTTPS** - Enable for production
- [ ] **Rate Limiting** - Protect API from abuse
- [ ] **Monitoring** - Set up logs and alerts
- [ ] **Scaling** - Configure auto-scaling if needed
- [ ] **Documentation** - Provide API docs to clients
- [ ] **Testing** - Unit and integration tests passing
- [ ] **Backup** - Database backup strategy

---

## 🔒 Security Best Practices

1. **API Authentication**
   - Use strong JWT tokens
   - Rotate secrets regularly
   - Implement token expiration

2. **Database**
   - Use encrypted connections
   - Hide credentials in environment variables
   - Regular backups

3. **API Rate Limiting**
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   
   @app.post("/recommendations")
   @limiter.limit("100/minute")
   async def get_recommendations(...):
       ...
   ```

4. **CORS Configuration** (for web clients)
   ```python
   from fastapi.middleware.cors import CORSMiddleware
   
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://your-domain.com"],
       allow_credentials=True,
   )
   ```

---

## 📊 Monitoring & Analytics

Track these metrics:
- API response time
- Number of recommendations requested
- Feedback submission rate
- A/B test conversion rates
- User engagement

Example integration with Prometheus:
```python
from prometheus_client import Counter, Histogram

recommendation_counter = Counter('recommendations_total', 'Total recommendations')
response_time = Histogram('api_response_seconds', 'API response time')

@app.post("/recommendations")
async def get_recommendations(...):
    recommendation_counter.inc()
    with response_time.time():
        # ... your code
```

---

## 💻 Summary: How Different Platforms Use It

| Platform | Integration Method | Example |
|----------|-------------------|---------|
| **Web App (React/Vue)** | REST API + JavaScript SDK | Fetch recommendations, display in UI |
| **Mobile App** | REST API + Native SDK | Call API from iOS/Android |
| **Backend Service** | Python SDK or REST API | Process recommendations in batch |
| **Microservice** | Docker Container | Deploy as independent service |
| **Serverless** | Lambda/Cloud Functions | Triggered endpoints |
| **CLI Tools** | Direct API calls | Command-line recommendation lookup |

---

## 🎓 Next Steps

1. **Deploy to production** - Use AWS/GCP templates
2. **Create SDKs for more languages** - Go, Java, Ruby, etc.
3. **Add caching layer** - Redis for faster responses
4. **Implement webhooks** - Notify clients of events
5. **Build admin dashboard** - Monitor and manage tests

Your recommendation engine is now ready for multi-platform integration! 🚀
