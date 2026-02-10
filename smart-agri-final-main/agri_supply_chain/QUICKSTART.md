# 🚀 Quick Start Guide

## Farm-to-Market Intelligence Platform

### ⚡ 3-Minute Setup

#### Step 1: Initialize Database
```bash
python create_db.py
```

**What this does:**
- ✅ Creates all database tables
- ✅ Seeds 90 days of historical price data
- ✅ Adds 6 market locations
- ✅ Creates default users

#### Step 2: Start the Server
```bash
python app.py
```

#### Step 3: Open Browser
Navigate to: **http://localhost:5000**

---

## 🎮 Try It Out

### As a Farmer 🚜

1. **Login:**
   - Email: `farmer@test.com`
   - Password: `farmer123`
   - Role: Farmer

2. **Add a Crop:**
   - Select crop (e.g., Tomato)
   - Enter quantity (e.g., 500 kg)
   - Set price (e.g., ₹20/kg)
   - Choose harvest date
   - Click "Activate Intelligence Tracking"

3. **View Intelligence:**
   - See 15-day price forecast chart
   - Check spoilage risk alerts
   - View best markets to sell
   - Get profit calculations
   - See interactive market map

### As a Buyer 🛒

1. **Login:**
   - Email: `buyer@test.com`
   - Password: `buyer123`
   - Role: Buyer

2. **Browse Crops:**
   - View available crops with intelligence
   - Check price forecasts
   - See freshness indicators
   - Compare market demand

3. **Make Purchase:**
   - Click "Purchase Now" on any crop
   - Transaction recorded automatically

### As an Admin 👑

1. **Login:**
   - Email: `admin@agrichain.com`
   - Password: `admin123`
   - Role: Admin

2. **View Analytics:**
   - Platform statistics
   - Revenue tracking
   - User management
   - Transaction history
   - Market intelligence network

---

## 🎯 Key Features to Test

### 1. Price Forecasting
- Add a crop and see the 15-day forecast chart
- Notice confidence scores decreasing over time
- Identify peak price dates

### 2. Spoilage Alerts
- Add a crop with an old harvest date
- See CRITICAL or HIGH risk alerts
- Get immediate selling recommendations

### 3. Market Intelligence
- View top 3 recommended markets
- Check profit calculations
- See demand levels across locations
- Explore interactive map

### 4. Smart Recommendations
- Compare "GOOD DEAL" vs "ABOVE AVERAGE" indicators
- See when to buy vs wait
- Understand price vs forecast comparisons

---

## 📊 Sample Data

The system comes pre-loaded with:
- **90 days** of price history
- **8 crop types** (Tomato, Potato, Wheat, Onion, Rice, Apple, Carrot, Mango)
- **6 markets** (Delhi, Chandigarh, Mumbai, Bangalore, Kolkata, Chennai)
- **3 user accounts** (admin, farmer, buyer)

---

## 🔧 Troubleshooting

### Database Error?
```bash
# Delete old database and recreate
rm database.db
python create_db.py
```

### Port Already in Use?
```bash
# Change port in app.py (last line)
app.run(debug=True, port=5001)  # Use 5001 instead
```

### Module Not Found?
```bash
pip install flask
```

---

## 🎨 What to Look For

### Farmer Dashboard
- ✅ Real-time spoilage alerts
- ✅ Interactive price charts
- ✅ Market recommendations with scores
- ✅ Profit calculations
- ✅ Interactive maps

### Buyer Dashboard
- ✅ 7-day price trends
- ✅ Freshness indicators
- ✅ Smart buying recommendations
- ✅ Market demand badges
- ✅ Expected profit data

### Admin Dashboard
- ✅ Platform statistics
- ✅ Revenue analytics
- ✅ Category distribution chart
- ✅ Transaction history
- ✅ Market intelligence table

---

## 🌟 Pro Tips

1. **Test Spoilage Risk:**
   - Add a crop with harvest date 6 days ago
   - See how recommendations change

2. **Compare Markets:**
   - Notice how distance affects transport costs
   - See how demand varies by location

3. **Price Volatility:**
   - Try Mango (25% volatility) vs Rice (4% volatility)
   - See different forecast patterns

4. **API Testing:**
   - Visit: `http://localhost:5000/api/forecast/Tomato`
   - Try: `http://localhost:5000/api/markets`
   - Test: `http://localhost:5000/api/analytics`

---

## 📱 Next Steps

After testing the platform:
1. ✅ Read the full [README.md](README.md)
2. ✅ Explore the code in [app.py](app.py)
3. ✅ Check database schema in [create_db.py](create_db.py)
4. ✅ Customize crops and markets
5. ✅ Add your own features

---

## 🎯 Success Checklist

- [ ] Database initialized successfully
- [ ] Server running on port 5000
- [ ] Logged in as farmer
- [ ] Added a crop with intelligence
- [ ] Viewed price forecast chart
- [ ] Checked market recommendations
- [ ] Logged in as buyer
- [ ] Browsed available crops
- [ ] Made a purchase
- [ ] Logged in as admin
- [ ] Viewed analytics dashboard

---

**Ready to revolutionize agriculture! 🌾**

*For detailed documentation, see [README.md](README.md)*
