# Quick Fix Guide - Getting Live Data to Show

Based on your screenshot, here's what's working and what needs to be configured:

## ✅ What's Working:
- **Route to Nearest Market**: 18.6 km ✓
- **Google Maps**: Should display the map (scroll down to see it)
- **Market recommendations**: Working
- **Price forecasts**: Working

## ❌ What's Not Working (and how to fix):

### 1. Live Weather - "Not available"

**Problem**: Missing OpenWeather API key

**Solution**:
1. Go to https://openweathermap.org/api
2. Sign up for a FREE account
3. Get your API key from the dashboard
4. Open the `.env` file in your project
5. Replace this line:
   ```
   OPENWEATHER_API_KEY=your_openweather_api_key_here
   ```
   With your actual key:
   ```
   OPENWEATHER_API_KEY=abc123your_actual_key_here
   ```
6. Restart the Flask application

**After fixing**: The Live Weather box will show:
- Temperature (e.g., "28°C")
- Weather description (e.g., "Clear sky")
- Humidity and wind speed

---

### 2. Live Mandi Price - "Not available"

**Problem**: Missing Data.gov.in API credentials

**Solution**:
1. Go to https://data.gov.in/
2. Register for an account
3. Get API key and AGMARKNET resource ID
4. Open the `.env` file
5. Add your credentials:
   ```
   DATAGOVIN_API_KEY=your_actual_datagovin_key
   AGMARKNET_RESOURCE_ID=your_actual_resource_id
   ```
6. Restart the Flask application

**After fixing**: The Live Mandi Price box will show:
- Current market price
- Market name
- Arrival date

---

## 🗺️ Google Maps

The Google Maps API is already configured with your key: `AIzaSyBcs7i8wWajgphPXMd5iBf_zq2NZ5KSGrQ`

**To see the map**:
1. Make sure you're logged in as a farmer
2. Add a crop to your inventory
3. Scroll down to the "Market Distance Map" section
4. The map should display with:
   - Your location (green marker)
   - Nearby markets (colored markers)
   - Route to nearest market (green line)

**If the map doesn't show**:
- Check browser console for errors (F12 → Console tab)
- Verify the API key is active in Google Cloud Console
- Make sure the API key has "Maps JavaScript API" enabled

---

## 🔄 How to Restart the Application

After updating the `.env` file:

1. Stop the current Flask server (Ctrl+C in terminal)
2. Run again:
   ```bash
   python app.py
   ```

---

## 📊 Summary

| Feature | Status | Action Needed |
|---------|--------|---------------|
| Google Maps | ✅ Configured | None - should work |
| Route Distance | ✅ Working | None |
| Market Recommendations | ✅ Working | None |
| Price Forecasts | ✅ Working | None |
| Live Weather | ❌ Not configured | Add OpenWeather API key |
| Live Mandi Price | ❌ Not configured | Add Data.gov.in credentials |

---

## 🆓 Free API Keys

Both APIs have FREE tiers:

- **OpenWeather**: 1,000 calls/day free
- **Data.gov.in**: Free for government data

You don't need to pay anything to get these features working!

---

## ✅ Verification Steps

After adding the API keys:

1. Restart the application
2. Login as a farmer
3. Check the dashboard
4. The "Live Weather" box should show temperature
5. The "Live Mandi Price" box should show market prices
6. The map should display with markers and routes

---

## 🆘 Still Having Issues?

If the map still doesn't show after adding the API key:

1. Open browser console (F12)
2. Look for errors related to Google Maps
3. Common issues:
   - API key not activated
   - Billing not enabled in Google Cloud
   - API restrictions blocking localhost
   - Browser blocking the script

**Quick test**: Open this URL in your browser:
```
https://maps.googleapis.com/maps/api/js?key=AIzaSyBcs7i8wWajgphPXMd5iBf_zq2NZ5KSGrQ
```

If it loads without errors, the API key is working!
