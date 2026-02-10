# 🌾 Farm-to-Market Intelligence Platform - User Guide

## 🎯 What This Platform Does

This is a **smart decision-making system** that helps farmers and traders make data-driven decisions about:
- **When to sell** their crops (optimal timing)
- **Where to sell** (best market selection)
- **What price to expect** (15-day forecasting)
- **How to minimize losses** (spoilage risk management)

---

## 🚀 Getting Started

### Step 1: Access the Platform

Your application is now running! Open your web browser and go to:
```
http://localhost:5000
```

### Step 2: Login with Default Accounts

| Role | Email | Password | Purpose |
|------|-------|----------|---------|
| **Farmer** | farmer@test.com | farmer123 | Add crops, view intelligence |
| **Buyer** | buyer@test.com | buyer123 | Browse and purchase crops |
| **Admin** | admin@agrichain.com | admin123 | View analytics and manage platform |

---

## 👨‍🌾 FARMER DASHBOARD - Complete Guide

### What Farmers Can Do:

#### 1. **Add New Crops**
When you login as a farmer, you'll see a form to register your produce:

**Required Information:**
- **Crop Name**: Select from 8 supported crops (Tomato, Potato, Wheat, Onion, Rice, Apple, Carrot, Mango)
- **Quantity**: How many kilograms you have
- **Base Price**: Your asking price per kg
- **Location**: Where the crop is stored
- **Harvest Date**: When you harvested it (CRITICAL for spoilage tracking)

**Example:**
```
Crop: Tomato
Quantity: 500 kg
Price: ₹22/kg
Location: Farm A, Village XYZ
Harvest Date: 2026-02-01
```

#### 2. **View Intelligent Insights for Each Crop**

Once you add a crop, the system automatically generates:

##### 📊 **Price Forecast (15 Days)**
- Daily price predictions
- Confidence scores (95% for tomorrow, decreasing over time)
- Peak price identification
- Interactive chart showing trends

**What This Tells You:**
- "Should I wait for better prices?"
- "When will prices peak?"
- "Is the trend going up or down?"

##### ⏰ **Optimal Selling Window**
The system calculates:
- **Days since harvest**: How long ago you harvested
- **Remaining shelf life**: Days before spoilage
- **Spoilage risk level**: CRITICAL, HIGH, MODERATE, or LOW
- **Recommendation**: When to sell

**Example Recommendations:**
- 🔴 **CRITICAL**: "SELL IMMEDIATELY" (0 days left)
- 🟠 **HIGH**: "SELL WITHIN 24 HOURS" (< 30% shelf life)
- 🟡 **MODERATE**: "SELL WITHIN 3 DAYS" (< 60% shelf life)
- 🟢 **LOW**: "WAIT UNTIL 2026-02-10" (best price ahead)

##### 🏪 **Market Recommendations**

The system analyzes **6 major markets** and ranks them based on:

**Scoring Factors:**
1. **Demand Score (35%)** - How much buyers want your crop
2. **Distance Score (25%)** - Closer markets score higher
3. **Infrastructure Score (20%)** - Market facilities quality
4. **Crowd Score (20%)** - Less competition is better

**For Each Market You See:**
- Overall score (0-100)
- Expected profit after transport costs
- Profit margin percentage
- Distance in kilometers
- Demand level (Very High, High, Moderate, Low, Very Low)
- Transportation cost

**Example:**
```
🥇 Central Mandi (Delhi)
   Score: 87.5/100
   Distance: 250 km
   Transport Cost: ₹3,125
   Expected Profit: ₹7,875
   Profit Margin: 71.6%
   Demand: Very High
```

##### 📍 **Interactive Map**
- See all 6 markets on a map
- Visual representation of distances
- Click markers for details

#### 3. **Understand Spoilage Risk**

Each crop has a different shelf life:

| Crop | Shelf Life | Risk Level |
|------|------------|------------|
| 🥭 Mango | 5 days | VERY HIGH |
| 🍅 Tomato | 7 days | HIGH |
| 🍎 Apple | 14 days | MODERATE |
| 🥕 Carrot | 21 days | MODERATE |
| 🥔 Potato | 30 days | LOW |
| 🧅 Onion | 45 days | LOW |
| 🌾 Wheat | 180 days | VERY LOW |
| 🌾 Rice | 365 days | VERY LOW |

**The System Balances:**
- ✅ Waiting for higher prices
- ❌ Risk of crop spoiling

---

## 🛒 BUYER DASHBOARD - Complete Guide

### What Buyers Can Do:

#### 1. **Browse Available Crops**
- See all crops currently for sale
- View farmer details
- Check freshness indicators

#### 2. **View Intelligence for Each Crop**

##### 📈 **7-Day Price Trend**
- Historical price chart
- Current price vs average
- Price movement indicators

##### 🎯 **Smart Purchase Indicators**

The system tells you if it's a good deal:
- 🟢 **"GOOD DEAL"** - Price below forecast average (buy now!)
- 🟡 **"FAIR PRICE"** - Price near average
- 🔴 **"ABOVE AVERAGE"** - Consider waiting

##### 🌡️ **Freshness Indicators**
- Days since harvest
- Remaining shelf life
- Spoilage risk level

##### 📊 **Market Demand Analysis**
- Current demand level
- Price volatility
- Expected price movement

#### 3. **Purchase Crops**
- One-click purchasing
- Transaction automatically recorded
- Farmer notified

---

## 👑 ADMIN DASHBOARD - Complete Guide

### What Admins Can See:

#### 1. **Platform Analytics**

**Key Metrics:**
- Total crops registered
- Available vs sold crops
- Total transactions
- Total revenue generated

#### 2. **Visual Analytics**

##### 📊 **Crop Category Distribution (Pie Chart)**
- Vegetables vs Grains vs Fruits vs Tubers
- Percentage breakdown

##### 📊 **Crop Status Overview (Bar Chart)**
- Available crops
- Sold crops
- Pending crops

#### 3. **Data Tables**

##### 🌾 **All Crops**
- Complete crop database
- Filter by status
- View farmer details

##### 👥 **All Users**
- Farmers, buyers, admins
- Registration dates
- Activity tracking

##### 💰 **Recent Transactions**
- Last 50 transactions
- Farmer-buyer connections
- Revenue per transaction
- Market locations

##### 🏪 **Market Intelligence Network**
- All 6 market locations
- Infrastructure ratings
- Transport costs
- Crowd factors

---

## 🔌 API Endpoints (For Developers)

### 1. Price Forecast API
```
GET http://localhost:5000/api/forecast/Tomato
```

**Response:**
```json
{
  "crop": "Tomato",
  "forecast": [
    {"date": "2026-02-04", "price": 21.5, "confidence": 95},
    {"date": "2026-02-05", "price": 22.1, "confidence": 92}
  ],
  "generated_at": "2026-02-04T11:55:00"
}
```

### 2. Market Intelligence API
```
GET http://localhost:5000/api/markets
```

### 3. Crop Insights API
```
GET http://localhost:5000/api/crop/1/insights
```

### 4. Platform Analytics API
```
GET http://localhost:5000/api/analytics
```

---

## 🧠 How the Intelligence Works

### 1. **Price Forecasting Algorithm**

**Data Sources:**
- 90 days of historical price data
- Seasonal patterns
- Market demand levels
- Weather conditions

**Analysis Methods:**
- **Moving Averages**: 7-day window for trend detection
- **Trend Direction**: Identifies upward, downward, or stable trends
- **Seasonal Factors**: Applies seasonal variation (±10%)
- **Volatility Modeling**: Crop-specific price volatility
- **Confidence Scoring**: Decreases with forecast distance (95% → 50%)

**Formula (Simplified):**
```
Predicted Price = Current Price × Trend Factor × Seasonal Factor × Random Volatility
```

### 2. **Optimal Selling Window Calculator**

**Decision Logic:**
```
IF remaining_shelf_life == 0:
    → SELL IMMEDIATELY (CRITICAL)
ELSE IF remaining_shelf_life <= 30% of shelf_life:
    → SELL WITHIN 24 HOURS (HIGH RISK)
ELSE IF remaining_shelf_life <= 60% of shelf_life:
    → SELL WITHIN 3 DAYS (MODERATE RISK)
ELSE:
    → Find best price within safe window
    → WAIT UNTIL [best_price_date]
```

### 3. **Market Recommendation Engine**

**Scoring Formula:**
```
Overall Score = (Demand Score × 0.35) + 
                (Distance Score × 0.25) + 
                (Infrastructure Score × 0.20) + 
                (Crowd Score × 0.20)
```

**Demand Calculation:**
```
Price Ratio = Current Price / Base Price

IF ratio <= 0.7:  Demand = "Very High" (90 points)
IF ratio <= 0.9:  Demand = "High" (75 points)
IF ratio <= 1.1:  Demand = "Moderate" (60 points)
IF ratio <= 1.3:  Demand = "Low" (40 points)
ELSE:             Demand = "Very Low" (20 points)
```

**Profit Calculation:**
```
Transport Cost = Quantity × Distance × Cost_per_kg
Expected Revenue = Quantity × Current Price
Expected Profit = Revenue - Transport Cost
Profit Margin = (Profit / Revenue) × 100%
```

---

## 🎯 Real-World Use Cases

### Use Case 1: Perishable Crop Management
**Scenario:** Farmer has 500 kg of tomatoes harvested 5 days ago

**System Analysis:**
- Shelf life: 7 days
- Remaining: 2 days
- Spoilage risk: HIGH
- Recommendation: "SELL WITHIN 24 HOURS"
- Best market: Central Mandi (closest, high demand)

**Outcome:** Farmer sells quickly, avoids spoilage loss

### Use Case 2: Price Optimization
**Scenario:** Farmer has 1000 kg of wheat harvested yesterday

**System Analysis:**
- Shelf life: 180 days
- Remaining: 179 days
- Spoilage risk: LOW
- Price forecast: Peak in 7 days (₹28/kg vs current ₹25/kg)
- Recommendation: "WAIT UNTIL 2026-02-11"

**Outcome:** Farmer waits, earns ₹3,000 extra profit

### Use Case 3: Market Selection
**Scenario:** Farmer has 800 kg of onions, multiple market options

**System Analysis:**
```
Market A (Delhi):
  - Distance: 250 km
  - Transport: ₹5,000
  - Demand: High
  - Profit: ₹9,400
  - Score: 85/100

Market B (Mumbai):
  - Distance: 1400 km
  - Transport: ₹33,600
  - Demand: Very High
  - Profit: ₹800
  - Score: 62/100
```

**Recommendation:** Market A (Delhi)
**Outcome:** Farmer maximizes profit despite lower demand

---

## 💡 Tips for Best Results

### For Farmers:
1. **Always enter accurate harvest dates** - This is critical for spoilage tracking
2. **Check intelligence daily** - Prices and recommendations update
3. **Balance risk vs reward** - Don't always wait for peak prices
4. **Consider transport costs** - Distant markets may not be worth it
5. **Act on CRITICAL alerts** - Sell immediately to avoid total loss

### For Buyers:
1. **Look for "GOOD DEAL" indicators** - Best value purchases
2. **Check freshness** - Avoid crops near spoilage
3. **Monitor demand levels** - High demand = competitive pricing
4. **Plan ahead** - Use forecasts for future purchases

### For Admins:
1. **Monitor transaction patterns** - Identify trends
2. **Track market performance** - Which markets are most active
3. **Analyze crop categories** - What's selling best
4. **Review user activity** - Ensure platform health

---

## 🔧 Troubleshooting

### Issue: "No crops showing"
**Solution:** Login as farmer and add crops first

### Issue: "Forecast not accurate"
**Solution:** System needs more historical data (automatically improves over time)

### Issue: "Market recommendations seem wrong"
**Solution:** Check if you entered correct quantity and price

### Issue: "Can't purchase crop"
**Solution:** Make sure you're logged in as a buyer

---

## 📞 Support

For questions or issues:
1. Check this user guide
2. Review the README.md file
3. Check the API documentation (API_DOCUMENTATION.md)
4. Verify database initialization (run `python create_db.py`)

---

## 🌟 Key Benefits

✅ **Reduces Spoilage Losses** - Smart alerts prevent waste  
✅ **Maximizes Farmer Income** - Optimal timing and market selection  
✅ **Saves Time** - No need to visit multiple markets  
✅ **Data-Driven Decisions** - Based on real market intelligence  
✅ **Transparent Pricing** - Buyers see fair market value  
✅ **Complete Traceability** - Admin can track all transactions  

---

**Built with ❤️ for Indian Farmers**

*Empowering agriculture through data-driven intelligence*
