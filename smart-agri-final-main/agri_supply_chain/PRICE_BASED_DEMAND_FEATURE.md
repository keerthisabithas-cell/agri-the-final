# Price-Based Demand Feature Implementation

## Overview
The demand signals on the map are now **dynamically calculated based on the crop price** entered by the farmer, rather than being randomly generated.

## How It Works

### 1. Price Ratio Calculation
When a farmer enters a crop price, the system compares it to the base market price:

```
Price Ratio = Farmer's Price / Base Market Price
```

### 2. Demand Level Determination
Based on the price ratio, demand is categorized:

| Price Ratio | Demand Level | Color | Description |
|------------|--------------|-------|-------------|
| ≤ 0.7 (30%+ below) | **Very High** 🔥 | Green (#10b981) | Excellent deal - High buyer interest |
| 0.7 - 0.9 (10-30% below) | **High** | Blue (#3498db) | Good price - Strong demand |
| 0.9 - 1.1 (±10% of market) | **Moderate** | Orange (#f59e0b) | Fair price - Normal demand |
| 1.1 - 1.3 (10-30% above) | **Low** ⚠️ | Light Red (#ff7675) | Expensive - Weak demand |
| > 1.3 (30%+ above) | **Very Low** | Red (#e74c3c) | Overpriced - Very weak demand |

### 3. Distance Factor
Demand is also influenced by distance from the farm:
- **Closer markets** = Higher demand scores
- **Farther markets** = Lower demand scores

Formula:
```
Distance Factor = 1 - (Distance in km / 2500)
Final Demand Score = Base Demand + (Distance Factor × 10)
```

### 4. Market Locations
Four major markets are tracked:

| Market | Location | Distance from Farm |
|--------|----------|-------------------|
| Central Mandi | Delhi | 250 km |
| North Hub | Chandigarh | 150 km |
| Export Junction | Mumbai | 1400 km |
| Local Coop | Bangalore | 2100 km |

## Visual Features

### Farmer Dashboard
- **Color-coded map markers** showing demand levels
- **Demand score percentage** (0-100%)
- **Price vs Market indicator** showing if your price is competitive
- **Interactive popups** with detailed demand information

### Buyer Marketplace
- **Price comparison badge** with emoji indicators (🔥 for great deals, ⚠️ for expensive)
- **Color-coded demand tags** for each market location
- **Demand scores** showing exact percentage

## Example Scenarios

### Scenario 1: Competitive Pricing
- **Base Price:** ₹25/kg (Tomato)
- **Farmer's Price:** ₹18/kg (72% of base)
- **Result:** "Very High" demand across all markets
- **Visual:** Green markers on map

### Scenario 2: Market Price
- **Base Price:** ₹25/kg (Tomato)
- **Farmer's Price:** ₹24/kg (96% of base)
- **Result:** "Moderate" demand
- **Visual:** Orange markers on map

### Scenario 3: Premium Pricing
- **Base Price:** ₹25/kg (Tomato)
- **Farmer's Price:** ₹35/kg (140% of base)
- **Result:** "Very Low" demand
- **Visual:** Red markers on map

## Code Changes

### Modified Files:
1. **[`app.py`](app.py:44-119)** - Updated `calculate_insights()` function
   - Added price ratio calculation
   - Implemented demand level logic
   - Added distance-based scoring

2. **[`templates/farmer.html`](templates/farmer.html:252-311)** - Enhanced farmer dashboard
   - Color-coded circle markers instead of standard markers
   - Added demand score display
   - Added price vs market indicator

3. **[`templates/buyer.html`](templates/buyer.html:219-262)** - Enhanced buyer marketplace
   - Added price comparison badge
   - Color-coded demand tags
   - Added demand score percentages

## Benefits

✅ **Realistic Market Simulation** - Demand reflects actual market behavior  
✅ **Price Discovery** - Farmers can see how their pricing affects demand  
✅ **Visual Feedback** - Instant color-coded indicators  
✅ **Data-Driven Decisions** - Helps farmers optimize pricing strategy  
✅ **Buyer Transparency** - Buyers can identify good deals quickly  

## Testing

To test the feature:

1. **Run the application:**
   ```bash
   python app.py
   ```

2. **Login as a farmer** and add crops with different prices:
   - Try a low price (e.g., ₹15 for Tomato - base is ₹20)
   - Try a market price (e.g., ₹20 for Tomato)
   - Try a high price (e.g., ₹30 for Tomato)

3. **Observe the map** - markers will change color based on demand

4. **Login as a buyer** - see the demand indicators and price comparisons

## Future Enhancements

- Real-time market data integration
- Historical price trends
- Seasonal demand variations
- Weather-based demand adjustments
- Supply-demand equilibrium predictions
