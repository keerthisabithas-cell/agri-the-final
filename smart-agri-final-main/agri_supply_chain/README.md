# 🌾 Farm-to-Market Intelligence & Price Forecasting Platform

## 🎯 Project Overview

A comprehensive **AI-powered agricultural intelligence platform** that helps farmers make data-driven decisions about when, where, and how to sell their crops for maximum profit while minimizing spoilage losses.

### Key Features

✅ **Advanced Price Forecasting** - 15-day price predictions using historical data, seasonal patterns, and market trends  
✅ **Optimal Selling Window** - Smart recommendations considering spoilage risk and price forecasts  
✅ **Market Intelligence** - Multi-factor market scoring with demand analysis and profit calculations  
✅ **Spoilage Risk Management** - Real-time alerts based on shelf life and harvest dates  
✅ **Transportation Cost Analysis** - Distance-based cost calculations for different markets  
✅ **Live Market Monitoring** - Real-time demand signals across multiple market locations  
✅ **Interactive Visualizations** - Charts, graphs, and maps for data-driven insights  
✅ **Transaction Analytics** - Complete admin dashboard with platform statistics

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone or download the project**
```bash
cd agri_supply_chain
```

2. **Install dependencies**
```bash
pip install flask
```

3. **Initialize the database**
```bash
python create_db.py
```

This will:
- Create all necessary database tables
- Seed 90 days of historical price data
- Add 6 market locations with intelligence data
- Create default users (admin, farmer, buyer)

4. **Run the application**
```bash
python app.py
```

5. **Access the platform**
Open your browser and navigate to: `http://localhost:5000`

---

## 👥 Default User Accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@agrichain.com | admin123 |
| Farmer | farmer@test.com | farmer123 |
| Buyer | buyer@test.com | buyer123 |

---

## 📊 Platform Architecture

### Database Schema

#### **Users Table**
- Stores user credentials and roles (farmer, buyer, admin)
- Tracks registration timestamps

#### **Crops Table**
- Crop details (name, category, quantity, price)
- Harvest dates and spoilage thresholds
- Location and status tracking

#### **Price History Table**
- 90 days of historical price data
- Market location and demand levels
- Seasonal and weather conditions

#### **Market Intelligence Table**
- 6 major market locations across India
- Distance, transport costs, infrastructure ratings
- Crowd factors and operational status

#### **Price Forecasts Table**
- AI-generated price predictions
- Confidence scores and recommendations
- Market-specific forecasts

#### **Transactions Table**
- Complete transaction history
- Buyer-farmer connections
- Revenue tracking and analytics

---

## 🧠 Intelligence Features

### 1. **Advanced Price Forecasting**

**Algorithm Components:**
- **Historical Data Analysis** - Analyzes 90 days of price history
- **Moving Averages** - 7-day moving average for trend detection
- **Trend Direction** - Identifies upward, downward, or stable trends
- **Seasonal Patterns** - Applies seasonal variation factors
- **Volatility Modeling** - Crop-specific price volatility
- **Confidence Scoring** - Decreases with forecast distance (95% to 50%)

**Output:**
- 15-day price forecast with daily predictions
- Confidence scores for each prediction
- Peak price identification

### 2. **Optimal Selling Window Calculator**

**Factors Considered:**
- Days since harvest
- Remaining shelf life
- Spoilage risk level (CRITICAL, HIGH, MODERATE, LOW)
- Forecasted price trends
- Safe selling window

**Recommendations:**
- "SELL IMMEDIATELY" - Critical spoilage risk
- "SELL WITHIN 24 HOURS" - High risk
- "SELL WITHIN 3 DAYS" - Moderate risk
- "WAIT UNTIL [DATE]" - Low risk, better price ahead

### 3. **Market Recommendation Engine**

**Scoring Factors (Weighted):**
- **Demand Score (35%)** - Based on price ratio vs base price
- **Distance Score (25%)** - Closer markets score higher
- **Infrastructure Score (20%)** - Market facilities rating
- **Crowd Score (20%)** - Lower competition is better

**Calculations:**
- Total transport cost = Quantity × Distance × Cost per kg
- Expected profit = Revenue - Transport cost
- Profit margin percentage

**Output:**
- Ranked list of best markets
- Overall score (0-100)
- Expected profit and margin
- Demand levels and distances

### 4. **Spoilage Risk Analysis**

**Crop Shelf Life Configuration:**
```python
Tomato: 7 days
Potato: 30 days
Wheat: 180 days
Onion: 45 days
Rice: 365 days
Apple: 14 days
Carrot: 21 days
Mango: 5 days
```

**Risk Calculation:**
- Tracks days since harvest
- Calculates remaining shelf life
- Provides real-time alerts
- Adjusts recommendations accordingly

---

## 🎨 User Interfaces

### 🚜 **Farmer Dashboard**

**Features:**
- Register new produce with harvest details
- View all active crops with intelligence tracking
- Real-time spoilage alerts
- 15-day price forecast charts
- Market recommendations with profit calculations
- Interactive maps showing market locations
- Best selling window recommendations

**Intelligence Cards:**
- Current price vs forecast average
- Peak price and date
- Price volatility percentage
- Remaining shelf life
- Top 3 recommended markets

### 🛒 **Buyer Dashboard**

**Features:**
- Browse available crops with intelligence
- View 7-day price trend charts
- Spoilage risk indicators
- Market demand analysis
- Purchase recommendations
- Expected profit calculations
- One-click purchasing

**Smart Indicators:**
- "GOOD DEAL" - Price below forecast average
- "ABOVE AVERAGE" - Consider waiting
- Freshness indicators
- Market demand badges

### 👑 **Admin Dashboard**

**Analytics:**
- Total crops, available, and sold
- Total revenue from transactions
- Crop category distribution (pie chart)
- Status overview (bar chart)
- Recent transactions table
- All registered crops
- Platform users
- Market intelligence network

---

## 🔌 API Endpoints

### Price Forecast API
```
GET /api/forecast/<crop_name>
```
Returns 30-day price forecast with confidence scores

**Example Response:**
```json
{
  "crop": "Tomato",
  "forecast": [
    {"date": "2026-02-04", "price": 21.5, "confidence": 95},
    {"date": "2026-02-05", "price": 22.1, "confidence": 92}
  ],
  "generated_at": "2026-02-04T11:12:00"
}
```

### Market Intelligence API
```
GET /api/markets
```
Returns all active market locations with details

### Crop Insights API
```
GET /api/crop/<crop_id>/insights
```
Returns comprehensive intelligence for a specific crop

### Platform Analytics API
```
GET /api/analytics
```
Returns platform-wide statistics

---

## 🌍 Market Locations

The platform monitors 6 major agricultural markets:

1. **Central Mandi** (Delhi) - 250 km
2. **North Hub** (Chandigarh) - 150 km
3. **Export Junction** (Mumbai) - 1400 km
4. **Local Coop** (Bangalore) - 2100 km
5. **Eastern Market** (Kolkata) - 1800 km
6. **Southern Hub** (Chennai) - 2200 km

Each market has:
- GPS coordinates for mapping
- Infrastructure rating (1-10)
- Transport cost per kg
- Crowd factor (competition level)

---

## 📈 Supported Crops

| Crop | Category | Base Price | Shelf Life | Volatility |
|------|----------|------------|------------|------------|
| 🍅 Tomato | Vegetable | ₹20/kg | 7 days | 15% |
| 🥔 Potato | Tuber | ₹15/kg | 30 days | 5% |
| 🌾 Wheat | Grain | ₹25/kg | 180 days | 8% |
| 🧅 Onion | Vegetable | ₹18/kg | 45 days | 12% |
| 🌾 Rice | Grain | ₹30/kg | 365 days | 4% |
| 🍎 Apple | Fruit | ₹45/kg | 14 days | 10% |
| 🥕 Carrot | Vegetable | ₹12/kg | 21 days | 7% |
| 🥭 Mango | Fruit | ₹60/kg | 5 days | 25% |

---

## 🛠️ Technology Stack

- **Backend:** Flask (Python)
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, JavaScript
- **Charts:** Chart.js
- **Maps:** Leaflet.js
- **Styling:** Custom CSS with glassmorphism design

---

## 📁 Project Structure

```
agri_supply_chain/
├── app.py                      # Main Flask application
├── create_db.py                # Database initialization
├── database.db                 # SQLite database
├── README.md                   # This file
├── templates/
│   ├── login.html             # Login page
│   ├── register.html          # Registration page
│   ├── farmer.html            # Farmer dashboard
│   ├── buyer.html             # Buyer marketplace
│   └── admin.html             # Admin analytics
└── static/
    ├── style.css              # Global styles
    └── *.jpg                  # Images
```

---

## 🎯 Use Cases

### For Farmers
1. **Price Optimization** - Know when prices will peak
2. **Spoilage Prevention** - Get alerts before crops spoil
3. **Market Selection** - Choose the most profitable market
4. **Profit Maximization** - Calculate expected profits
5. **Risk Management** - Balance price vs spoilage risk

### For Buyers
1. **Smart Purchasing** - Buy when prices are favorable
2. **Quality Assessment** - Check freshness indicators
3. **Market Intelligence** - Understand demand patterns
4. **Price Forecasting** - Plan future purchases
5. **Supplier Discovery** - Find farmers with available crops

### For Administrators
1. **Platform Monitoring** - Track all activities
2. **Revenue Analytics** - Monitor transaction volumes
3. **User Management** - Oversee farmers and buyers
4. **Market Intelligence** - Manage market network
5. **Data Insights** - Analyze trends and patterns

---

## 🔮 Future Enhancements

- [ ] Machine Learning integration (scikit-learn, TensorFlow)
- [ ] Weather API integration for better forecasting
- [ ] SMS/Email notifications for price alerts
- [ ] Mobile app (React Native)
- [ ] Blockchain for transaction transparency
- [ ] Multi-language support
- [ ] Payment gateway integration
- [ ] Real-time chat between farmers and buyers
- [ ] Crop disease detection using computer vision
- [ ] Government scheme integration

---

## 🤝 Contributing

This is an educational project demonstrating agricultural intelligence concepts. Feel free to:
- Add new crops and markets
- Improve forecasting algorithms
- Enhance UI/UX
- Add new features
- Fix bugs

---

## 📄 License

This project is open-source and available for educational purposes.

---

## 📞 Support

For questions or issues:
1. Check the documentation above
2. Review the code comments
3. Test with default user accounts
4. Verify database initialization

---

## 🌟 Key Achievements

✅ **90 days** of historical price data for ML-ready forecasting  
✅ **6 market locations** with comprehensive intelligence  
✅ **8 crop types** with unique characteristics  
✅ **4 API endpoints** for external integrations  
✅ **3 user roles** with specialized dashboards  
✅ **Real-time analytics** with interactive visualizations  
✅ **Spoilage risk management** with smart alerts  
✅ **Multi-factor market scoring** for optimal decisions  

---

**Built with ❤️ for Indian Farmers**

*Empowering agriculture through data-driven intelligence*
