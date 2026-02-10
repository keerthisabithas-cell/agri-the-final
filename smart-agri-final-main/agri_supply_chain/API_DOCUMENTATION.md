# 🔌 API Documentation

## Farm-to-Market Intelligence Platform API

Base URL: `http://localhost:5000`

---

## 📊 Endpoints

### 1. Price Forecast API

**Endpoint:** `/api/forecast/<crop_name>`  
**Method:** `GET`  
**Description:** Get 30-day price forecast for a specific crop

#### Parameters
- `crop_name` (path parameter) - Name of the crop (Tomato, Potato, Wheat, Onion, Rice, Apple, Carrot, Mango)

#### Example Request
```bash
curl http://localhost:5000/api/forecast/Tomato
```

#### Example Response
```json
{
  "crop": "Tomato",
  "forecast": [
    {
      "date": "2026-02-04",
      "price": 21.45,
      "confidence": 95
    },
    {
      "date": "2026-02-05",
      "price": 22.13,
      "confidence": 92
    },
    {
      "date": "2026-02-06",
      "price": 21.87,
      "confidence": 89
    }
    // ... 27 more days
  ],
  "generated_at": "2026-02-04T11:12:00.123456"
}
```

#### Response Fields
- `crop` - Name of the crop
- `forecast` - Array of daily predictions
  - `date` - Forecast date (YYYY-MM-DD)
  - `price` - Predicted price in ₹/kg
  - `confidence` - Confidence score (50-95%)
- `generated_at` - Timestamp of forecast generation

---

### 2. Market Intelligence API

**Endpoint:** `/api/markets`  
**Method:** `GET`  
**Description:** Get all active market locations with intelligence data

#### Example Request
```bash
curl http://localhost:5000/api/markets
```

#### Example Response
```json
{
  "markets": [
    {
      "id": 1,
      "market_name": "Central Mandi",
      "location": "Delhi",
      "latitude": 28.6139,
      "longitude": 77.2090,
      "distance_km": 250,
      "transport_cost_per_kg": 0.025,
      "crowd_factor": 1.2,
      "infrastructure_rating": 8,
      "active": 1,
      "created_at": "2026-02-04 11:00:00"
    },
    {
      "id": 2,
      "market_name": "North Hub",
      "location": "Chandigarh",
      "latitude": 30.7333,
      "longitude": 76.7794,
      "distance_km": 150,
      "transport_cost_per_kg": 0.020,
      "crowd_factor": 0.9,
      "infrastructure_rating": 7,
      "active": 1,
      "created_at": "2026-02-04 11:00:00"
    }
    // ... 4 more markets
  ],
  "count": 6
}
```

#### Response Fields
- `markets` - Array of market objects
  - `id` - Market ID
  - `market_name` - Name of the market
  - `location` - City/region
  - `latitude` - GPS latitude
  - `longitude` - GPS longitude
  - `distance_km` - Distance from reference point
  - `transport_cost_per_kg` - Cost per kg per km (₹)
  - `crowd_factor` - Competition level (0.5-2.0)
  - `infrastructure_rating` - Facilities rating (1-10)
  - `active` - Market status (1=active, 0=inactive)
- `count` - Total number of markets

---

### 3. Crop Insights API

**Endpoint:** `/api/crop/<crop_id>/insights`  
**Method:** `GET`  
**Description:** Get comprehensive intelligence insights for a specific crop

#### Parameters
- `crop_id` (path parameter) - ID of the crop

#### Example Request
```bash
curl http://localhost:5000/api/crop/1/insights
```

#### Example Response
```json
{
  "crop_id": 1,
  "crop_name": "Tomato",
  "insights": {
    "forecast": [
      {
        "date": "2026-02-04",
        "price": 21.45,
        "confidence": 95
      }
      // ... 14 more days
    ],
    "selling_window": {
      "spoilage_risk": "MODERATE",
      "remaining_shelf_life": 4,
      "recommendation": "SELL WITHIN 3 DAYS",
      "best_price_date": "2026-02-06",
      "best_price": 23.87,
      "days_since_harvest": 3
    },
    "market_recommendations": [
      {
        "market_name": "North Hub",
        "location": "Chandigarh",
        "latitude": 30.7333,
        "longitude": 76.7794,
        "distance_km": 150,
        "transport_cost": 750.0,
        "demand_level": "High",
        "demand_score": 75.0,
        "overall_score": 82.5,
        "expected_profit": 9250.0,
        "profit_margin": 92.5,
        "infrastructure_rating": 7,
        "crowd_factor": 0.9
      }
      // ... more markets
    ],
    "price_stats": {
      "current": 20.0,
      "avg_forecast": 21.85,
      "max_forecast": 23.87,
      "min_forecast": 19.42,
      "volatility": 20.4
    },
    "timestamp": "2026-02-04 11:12:00"
  }
}
```

#### Response Fields
- `crop_id` - ID of the crop
- `crop_name` - Name of the crop
- `insights` - Intelligence data object
  - `forecast` - 15-day price predictions
  - `selling_window` - Optimal selling recommendations
    - `spoilage_risk` - Risk level (CRITICAL, HIGH, MODERATE, LOW)
    - `remaining_shelf_life` - Days until spoilage
    - `recommendation` - Action recommendation
    - `best_price_date` - Date of peak price
    - `best_price` - Maximum predicted price
    - `days_since_harvest` - Age of the crop
  - `market_recommendations` - Ranked list of markets
    - `market_name` - Market name
    - `location` - City
    - `latitude/longitude` - GPS coordinates
    - `distance_km` - Distance from farm
    - `transport_cost` - Total transport cost (₹)
    - `demand_level` - Demand category
    - `demand_score` - Demand rating (0-100)
    - `overall_score` - Combined market score (0-100)
    - `expected_profit` - Estimated profit (₹)
    - `profit_margin` - Profit percentage
    - `infrastructure_rating` - Facilities (1-10)
    - `crowd_factor` - Competition level
  - `price_stats` - Price statistics
    - `current` - Current listing price
    - `avg_forecast` - Average predicted price
    - `max_forecast` - Peak predicted price
    - `min_forecast` - Lowest predicted price
    - `volatility` - Price volatility percentage
  - `timestamp` - Analysis timestamp

---

### 4. Platform Analytics API

**Endpoint:** `/api/analytics`  
**Method:** `GET`  
**Description:** Get platform-wide statistics and metrics

#### Example Request
```bash
curl http://localhost:5000/api/analytics
```

#### Example Response
```json
{
  "total_crops": 15,
  "total_users": 8,
  "total_transactions": 5,
  "total_revenue": 125000.50,
  "timestamp": "2026-02-04T11:12:00.123456"
}
```

#### Response Fields
- `total_crops` - Total number of crops registered
- `total_users` - Total number of users
- `total_transactions` - Total completed transactions
- `total_revenue` - Total revenue in ₹
- `timestamp` - Data timestamp

---

## 🔐 Authentication

Currently, the API endpoints are **open** (no authentication required). For production use, implement:

1. **JWT Tokens** - For secure API access
2. **API Keys** - For external integrations
3. **Rate Limiting** - To prevent abuse
4. **CORS** - For cross-origin requests

---

## 📝 Usage Examples

### Python
```python
import requests

# Get price forecast
response = requests.get('http://localhost:5000/api/forecast/Tomato')
data = response.json()
print(f"Forecast for {data['crop']}: {len(data['forecast'])} days")

# Get market intelligence
response = requests.get('http://localhost:5000/api/markets')
markets = response.json()
print(f"Found {markets['count']} active markets")

# Get crop insights
response = requests.get('http://localhost:5000/api/crop/1/insights')
insights = response.json()
print(f"Spoilage Risk: {insights['insights']['selling_window']['spoilage_risk']}")
```

### JavaScript (Node.js)
```javascript
const axios = require('axios');

// Get price forecast
axios.get('http://localhost:5000/api/forecast/Tomato')
  .then(response => {
    console.log(`Forecast: ${response.data.forecast.length} days`);
  });

// Get analytics
axios.get('http://localhost:5000/api/analytics')
  .then(response => {
    console.log(`Total Revenue: ₹${response.data.total_revenue}`);
  });
```

### cURL
```bash
# Get all markets
curl -X GET http://localhost:5000/api/markets | jq

# Get crop insights
curl -X GET http://localhost:5000/api/crop/1/insights | jq

# Get analytics
curl -X GET http://localhost:5000/api/analytics | jq
```

---

## 🚀 Integration Examples

### Mobile App Integration
```javascript
// React Native example
const fetchForecast = async (cropName) => {
  try {
    const response = await fetch(`http://localhost:5000/api/forecast/${cropName}`);
    const data = await response.json();
    return data.forecast;
  } catch (error) {
    console.error('Error fetching forecast:', error);
  }
};
```

### Dashboard Integration
```javascript
// Vue.js example
export default {
  data() {
    return {
      analytics: {}
    }
  },
  async mounted() {
    const response = await fetch('http://localhost:5000/api/analytics');
    this.analytics = await response.json();
  }
}
```

### IoT Device Integration
```python
# Raspberry Pi example
import requests
import time

def check_crop_status(crop_id):
    url = f'http://localhost:5000/api/crop/{crop_id}/insights'
    response = requests.get(url)
    data = response.json()
    
    risk = data['insights']['selling_window']['spoilage_risk']
    if risk == 'CRITICAL':
        # Trigger alert LED/buzzer
        print("ALERT: Sell immediately!")
    
    return data

# Check every hour
while True:
    check_crop_status(1)
    time.sleep(3600)
```

---

## 📊 Response Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 404 | Crop/Resource not found |
| 500 | Internal server error |

---

## 🔄 Rate Limits

Currently **unlimited**. For production:
- Implement rate limiting (e.g., 100 requests/hour)
- Use Redis for distributed rate limiting
- Return 429 status for exceeded limits

---

## 🌐 CORS Configuration

For cross-origin requests, add to [`app.py`](app.py):

```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
```

---

## 📈 Future API Endpoints

Planned additions:
- `POST /api/crop` - Create new crop
- `PUT /api/crop/<id>` - Update crop
- `DELETE /api/crop/<id>` - Delete crop
- `GET /api/weather/<location>` - Weather data
- `POST /api/alert` - Create price alert
- `GET /api/recommendations/<farmer_id>` - Personalized recommendations

---

## 🛠️ Testing

Use tools like:
- **Postman** - GUI for API testing
- **Insomnia** - REST client
- **curl** - Command-line testing
- **HTTPie** - User-friendly CLI

---

## 📞 Support

For API issues:
1. Check endpoint URL and parameters
2. Verify server is running
3. Check response status codes
4. Review error messages

---

**API Version:** 1.0  
**Last Updated:** 2026-02-04
