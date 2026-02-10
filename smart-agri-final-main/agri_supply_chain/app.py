from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
from datetime import datetime, timedelta
import random
import math
from collections import defaultdict
import json
import os
import time
import urllib.parse
import urllib.request
from analytics import analytics
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'agri_smart_intelligence_2026')

# Initialize analytics
analytics.init_app(app)

# Database path - use /tmp for Vercel serverless or local path
DATABASE = os.path.join('/tmp', 'database.db') if os.environ.get('VERCEL') else 'database.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database if it doesn't exist (for Vercel serverless)"""
    if not os.path.exists(DATABASE):
        # Copy or create database schema
        conn = sqlite3.connect(DATABASE)
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS crops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER NOT NULL,
            crop_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            location TEXT,
            harvest_date TEXT,
            status TEXT DEFAULT 'available',
            FOREIGN KEY (farmer_id) REFERENCES users (id)
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            total_price REAL NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (crop_id) REFERENCES crops (id),
            FOREIGN KEY (buyer_id) REFERENCES users (id)
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_name TEXT NOT NULL,
            price REAL NOT NULL,
            recorded_date TEXT NOT NULL,
            market_location TEXT,
            demand_level TEXT,
            season TEXT,
            weather_condition TEXT
        )''')
        # Insert default admin user
        conn.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
        conn.commit()
        conn.close()

# Initialize database on startup
init_db()

# ==================== CROP CONFIGURATION ====================
CROPS_CONFIG = {
    "Tomato": {"shelf_life": 7, "base_price": 20, "volatility": 0.15, "category": "Vegetable", "icon": "🍅"},
    "Potato": {"shelf_life": 30, "base_price": 15, "volatility": 0.05, "category": "Tuber", "icon": "🥔"},
    "Wheat": {"shelf_life": 180, "base_price": 25, "volatility": 0.08, "category": "Grain", "icon": "🌾"},
    "Onion": {"shelf_life": 45, "base_price": 18, "volatility": 0.12, "category": "Vegetable", "icon": "🧅"},
    "Rice": {"shelf_life": 365, "base_price": 30, "volatility": 0.04, "category": "Grain", "icon": "🌾"},
    "Apple": {"shelf_life": 14, "base_price": 45, "volatility": 0.10, "category": "Fruit", "icon": "🍎"},
    "Carrot": {"shelf_life": 21, "base_price": 12, "volatility": 0.07, "category": "Vegetable", "icon": "🥕"},
    "Mango": {"shelf_life": 5, "base_price": 60, "volatility": 0.25, "category": "Fruit", "icon": "🥭"}
}

# ==================== LOCATION SERVICES ====================

LOCATION_COORDINATES = {
    "Delhi": (28.7041, 77.1025),
    "Mumbai": (19.0760, 72.8777),
    "Chennai": (13.0827, 80.2707),
    "Kolkata": (22.5726, 88.3639),
    "Bangalore": (12.9716, 77.5946),
    "Hyderabad": (17.3850, 78.4867),
    "Chandigarh": (30.7333, 76.7794),
    "Jaipur": (26.9124, 75.7873),
    "Lucknow": (26.8467, 80.9462),
    "Patna": (25.5941, 85.1376),
    "Bhopal": (23.2599, 77.4126),
    "Nagpur": (21.1458, 79.0882),
    "Indore": (22.7196, 75.8577),
    "Thane": (19.2183, 72.9781),
    "Agra": (27.1767, 78.0081),
    "Ghaziabad": (28.6692, 77.4538),
    "Ludhiana": (30.9010, 75.8573),
    "Meerut": (28.9845, 77.7064),
    "Varanasi": (25.3176, 82.9739),
    "Amritsar": (31.6340, 74.8723),
    "Noida": (28.5355, 77.3910),
    "Main Farm": (28.7041, 77.1025)
}

_GEOCODE_CACHE = {}
_HTTP_CACHE = {}

INDIA_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa",
    "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
    "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
    "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands",
    "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi",
    "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"
]

def _cache_get(key):
    item = _HTTP_CACHE.get(key)
    if not item:
        return None
    expires_at, data = item
    if time.time() > expires_at:
        _HTTP_CACHE.pop(key, None)
        return None
    return data

def _cache_set(key, data, ttl_seconds=900):
    _HTTP_CACHE[key] = (time.time() + ttl_seconds, data)

def _fetch_json(url, headers=None, timeout=6):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        content = response.read()
        # Get encoding from headers, default to utf-8
        encoding = response.info().get_content_charset('utf-8')
        try:
            return json.loads(content.decode(encoding))
        except (UnicodeDecodeError, TypeError):
            # Fallback to latin-1 if specified encoding fails or is None
            return json.loads(content.decode("latin-1"))

def _get_state_from_location(resolved_name):
    if not resolved_name:
        return None
    lowered = resolved_name.lower()
    for state in INDIA_STATES:
        if state.lower() in lowered:
            return state
    return None

def _parse_float(value):
    try:
        return float(str(value).strip())
    except Exception:
        return None

def _parse_date(value):
    if not value:
        return None
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(str(value).strip(), fmt)
        except Exception:
            continue
    return None

def _get_field(record, names):
    for name in names:
        if name in record:
            return record.get(name)
    lowered = {k.lower(): k for k in record.keys()}
    for name in names:
        key = lowered.get(name.lower())
        if key:
            return record.get(key)
    return None

def get_route_info_osrm(origin_lat, origin_lon, dest_lat, dest_lon):
    """
    Get real route distance/time using OSRM. Returns dict or None.
    """
    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{origin_lon},{origin_lat};{dest_lon},{dest_lat}"
        "?overview=false"
    )
    cache_key = f"osrm:{origin_lat},{origin_lon}:{dest_lat},{dest_lon}"
    cached = _cache_get(cache_key)
    if cached:
        return cached
    try:
        data = _fetch_json(url, timeout=6)
        routes = data.get("routes") or []
        if not routes:
            return None
        route = routes[0]
        distance_km = round(route.get("distance", 0) / 1000, 2)
        duration_hours = round(route.get("duration", 0) / 3600, 2)
        result = {"distance_km": distance_km, "duration_hours": duration_hours}
        _cache_set(cache_key, result, ttl_seconds=1800)
        return result
    except Exception:
        return None

def get_live_mandi_records(commodity, state=None, district=None, market=None, limit=20):
    """
    Fetch live mandi prices from data.gov.in (Agmarknet). Returns list of records or None.
    """
    api_key = os.environ.get("DATAGOVIN_API_KEY")
    resource_id = os.environ.get("AGMARKNET_RESOURCE_ID")
    if not api_key or not resource_id:
        return None

    filters = {"commodity": commodity}
    if state:
        filters["state"] = state
    if district:
        filters["district"] = district
    if market:
        filters["market"] = market

    query = {
        "api-key": api_key,
        "format": "json",
        "limit": str(limit)
    }
    for k, v in filters.items():
        query[f"filters[{k}]"] = v

    url = f"https://api.data.gov.in/resource/{resource_id}?" + urllib.parse.urlencode(query)
    cache_key = f"agmarknet:{commodity}:{state}:{district}:{market}"
    cached = _cache_get(cache_key)
    if cached:
        return cached

    try:
        data = _fetch_json(url, timeout=6)
        records = data.get("records") or []
        _cache_set(cache_key, records, ttl_seconds=900)
        return records
    except Exception:
        return None

def normalize_mandi_record(record):
    """
    Normalize a raw record from Agmarknet.
    """
    date_raw = _get_field(record, ["arrival_date", "date", "reported_date"])
    return {
        "state": _get_field(record, ["state"]),
        "district": _get_field(record, ["district"]),
        "market": _get_field(record, ["market", "market_name"]),
        "commodity": _get_field(record, ["commodity"]),
        "variety": _get_field(record, ["variety"]),
        "arrival_date": _parse_date(date_raw),
        "arrival_date_raw": date_raw,
        "min_price": _parse_float(_get_field(record, ["min_price", "min_price_rs"])),
        "max_price": _parse_float(_get_field(record, ["max_price", "max_price_rs"])),
        "modal_price": _parse_float(_get_field(record, ["modal_price", "modal_price_rs"])),
        "arrivals_tonnes": _parse_float(_get_field(record, ["arrivals", "arrivals_tonnes", "arrivals_mt"]))
    }

def get_live_market_snapshot(commodity, resolved_location, market_hint=None):
    """
    Return best live mandi record + derived demand.
    """
    state = _get_state_from_location(resolved_location)
    records = get_live_mandi_records(
        commodity=commodity,
        state=state,
        market=market_hint
    )
    if not records:
        return None
    normalized = [normalize_mandi_record(r) for r in records]
    normalized = [r for r in normalized if r["modal_price"] is not None]
    if not normalized:
        return None
    normalized.sort(key=lambda r: r["arrival_date"] or datetime.min, reverse=True)
    best = normalized[0]

    arrivals = best.get("arrivals_tonnes")
    demand_level = None
    if arrivals is not None:
        if arrivals < 5:
            demand_level = "Very High"
        elif arrivals < 20:
            demand_level = "High"
        elif arrivals < 50:
            demand_level = "Moderate"
        elif arrivals < 100:
            demand_level = "Low"
        else:
            demand_level = "Very Low"

    best["demand_level"] = demand_level
    best["source"] = "agmarknet"
    return best

def geocode_location_osm(location_name):
    """
    Geocode a location name using OpenStreetMap Nominatim.
    Returns dict {lat, lon, display_name} or None.
    """
    if not location_name or not isinstance(location_name, str):
        return None
    query = location_name.strip()
    if not query:
        return None

    cache_key = query.lower()
    if cache_key in _GEOCODE_CACHE:
        return _GEOCODE_CACHE[cache_key]

    params = {
        "q": query,
        "format": "json",
        "limit": 1
    }
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "AgriSupplyChain/1.0 (contact: admin@example.com)"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data:
                lat = float(data[0]["lat"])
                lon = float(data[0]["lon"])
                display_name = data[0].get("display_name", query)
                result = {"lat": lat, "lon": lon, "display_name": display_name}
                _GEOCODE_CACHE[cache_key] = result
                return result
    except Exception:
        return None

    return None

def get_location_details(location_name):
    """
    Resolve a location name to coordinates and a display label.
    Returns dict: {name, resolved_name, latitude, longitude, source}
    """
    if not location_name:
        lat, lon = LOCATION_COORDINATES["Main Farm"]
        return {
            "name": "Main Farm",
            "resolved_name": "Main Farm",
            "latitude": lat,
            "longitude": lon,
            "source": "default"
        }

    # Allow direct "lat, lon" or "lat lon" input
    if isinstance(location_name, str):
        cleaned = location_name.replace(",", " ")
        parts = [p.strip() for p in cleaned.split() if p.strip()]
        if len(parts) == 2:
            try:
                lat = float(parts[0])
                lon = float(parts[1])
                return {
                    "name": location_name,
                    "resolved_name": f"{lat}, {lon}",
                    "latitude": lat,
                    "longitude": lon,
                    "source": "coordinates"
                }
            except ValueError:
                pass

    # Try exact match or case-insensitive match
    for key, coords in LOCATION_COORDINATES.items():
        if key.lower() == str(location_name).lower():
            return {
                "name": location_name,
                "resolved_name": key,
                "latitude": coords[0],
                "longitude": coords[1],
                "source": "known"
            }

    # Try partial match (e.g., "Delhi NCR" -> "Delhi")
    if isinstance(location_name, str):
        lowered = location_name.lower()
        for key, coords in LOCATION_COORDINATES.items():
            if key.lower() in lowered:
                return {
                    "name": location_name,
                    "resolved_name": key,
                    "latitude": coords[0],
                    "longitude": coords[1],
                    "source": "partial"
                }

    # Try real geocoding for unknown locations
    geocoded = geocode_location_osm(location_name)
    if geocoded:
        return {
            "name": location_name,
            "resolved_name": geocoded["display_name"],
            "latitude": geocoded["lat"],
            "longitude": geocoded["lon"],
            "source": "geocoded"
        }

    # If geocoding fails, use the original name with Main Farm coordinates as fallback
    lat, lon = LOCATION_COORDINATES["Main Farm"]
    return {
        "name": location_name,
        "resolved_name": location_name,  # Show what user entered, not "Main Farm"
        "latitude": lat,
        "longitude": lon,
        "source": "unresolved"  # Indicate this location couldn't be geocoded
    }

def get_coordinates_from_location(location_name):
    """Get coordinates from location name or default"""
    details = get_location_details(location_name)
    return (details["latitude"], details["longitude"])

# ==================== ADVANCED FORECASTING ENGINE ====================

def get_historical_prices(crop_name, days=90):
    """Fetch historical price data for ML-ready forecasting"""
    db = get_db()
    history = db.execute("""
        SELECT price, recorded_date, market_location, demand_level, season, weather_condition
        FROM price_history 
        WHERE crop_name = ? 
        ORDER BY recorded_date DESC 
        LIMIT ?
    """, (crop_name, days)).fetchall()
    return [dict(row) for row in history]

def calculate_moving_average(prices, window=7):
    """Calculate moving average for trend analysis"""
    if len(prices) < window:
        return sum(prices) / len(prices) if prices else 0
    return sum(prices[-window:]) / window

def calculate_trend_direction(prices):
    """Determine if prices are trending up, down, or stable"""
    if len(prices) < 3:
        return "stable"
    
    recent = prices[-3:]
    if recent[-1] > recent[0] * 1.05:
        return "upward"
    elif recent[-1] < recent[0] * 0.95:
        return "downward"
    return "stable"

def advanced_price_forecast(crop_name, days=15, current_price_override=None):
    """
    Advanced price forecasting using:
    - Historical data analysis
    - Moving averages
    - Seasonal patterns
    - Volatility modeling
    - Demand-supply signals
    """
    config = CROPS_CONFIG.get(crop_name, CROPS_CONFIG["Tomato"])
    base_price = config["base_price"]
    volatility = config["volatility"]
    
    # Get historical data
    history = get_historical_prices(crop_name, days=90)
    
    if current_price_override is not None:
        current_price = current_price_override
        trend = "stable"
    elif history:
        # Calculate historical average and trend
        historical_prices = [h['price'] for h in history]
        historical_avg = sum(historical_prices) / len(historical_prices)
        moving_avg = calculate_moving_average(historical_prices, window=7)
        trend = calculate_trend_direction(historical_prices)
        
        # Adjust base price based on historical data
        current_price = moving_avg
    else:
        current_price = base_price
        trend = "stable"
    
    # Generate forecast
    dates = [(datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days)]
    prices = []
    confidence_scores = []
    
    for i in range(days):
        # Apply trend influence
        if trend == "upward":
            trend_factor = 1 + (0.02 * (i / days))
        elif trend == "downward":
            trend_factor = 1 - (0.02 * (i / days))
        else:
            trend_factor = 1
        
        # Apply seasonal variation (simplified)
        seasonal_factor = 1 + (0.1 * math.sin(i / 7))
        
        # Apply random volatility
        random_factor = 1 + random.uniform(-volatility, volatility)
        
        # Calculate predicted price
        predicted_price = current_price * trend_factor * seasonal_factor * random_factor
        prices.append(round(predicted_price, 2))
        
        # Calculate confidence score (decreases with forecast distance)
        confidence = max(50, 95 - (i * 3))
        confidence_scores.append(confidence)
        
        # Update current price for next iteration
        current_price = predicted_price
    
    return [{"date": d, "price": p, "confidence": c} 
            for d, p, c in zip(dates, prices, confidence_scores)]

def calculate_optimal_selling_window(crop, forecast):
    """
    Determine the best time to sell considering:
    - Price forecast
    - Spoilage risk
    - Market conditions
    """
    crop_name = crop['crop_name']
    base_name = next((name for name in CROPS_CONFIG.keys() if name in crop_name), "Tomato")
    config = CROPS_CONFIG.get(base_name)
    
    harvest_date = datetime.strptime(crop['harvest_date'], '%Y-%m-%d')
    days_since_harvest = (datetime.now() - harvest_date).days
    shelf_life = config['shelf_life']
    remaining_shelf_life = max(0, shelf_life - days_since_harvest)
    
    # Calculate spoilage risk
    if remaining_shelf_life == 0:
        spoilage_risk = "CRITICAL"
        recommendation = "SELL IMMEDIATELY"
    elif remaining_shelf_life <= shelf_life * 0.3:
        spoilage_risk = "HIGH"
        recommendation = "SELL WITHIN 24 HOURS"
    elif remaining_shelf_life <= shelf_life * 0.6:
        spoilage_risk = "MODERATE"
        recommendation = "SELL WITHIN 3 DAYS"
    else:
        spoilage_risk = "LOW"
        # Find best price within safe window
        safe_window = min(remaining_shelf_life, len(forecast))
        best_day = max(forecast[:safe_window], key=lambda x: x['price'])
        recommendation = f"WAIT UNTIL {best_day['date']}"
    
    # Find peak price day
    best_price_day = max(forecast, key=lambda x: x['price'])
    
    return {
        "spoilage_risk": spoilage_risk,
        "remaining_shelf_life": remaining_shelf_life,
        "recommendation": recommendation,
        "best_price_date": best_price_day['date'],
        "best_price": best_price_day['price'],
        "days_since_harvest": days_since_harvest
    }

# ==================== GPS & NEAREST MARKET INTELLIGENCE ====================

def calculate_gps_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two GPS coordinates using Haversine formula
    Returns distance in kilometers
    """
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return round(distance, 2)

def calculate_spoilage_cost(crop, days_to_market):
    """
    Calculate potential spoilage cost based on transport time
    """
    crop_name = crop['crop_name']
    base_name = next((name for name in CROPS_CONFIG.keys() if name in crop_name), "Tomato")
    config = CROPS_CONFIG.get(base_name)
    
    harvest_date = datetime.strptime(crop['harvest_date'], '%Y-%m-%d')
    days_since_harvest = (datetime.now() - harvest_date).days
    shelf_life = config['shelf_life']
    
    # Calculate spoilage risk percentage
    total_days = days_since_harvest + days_to_market
    spoilage_percentage = min(100, (total_days / shelf_life) * 100)
    
    # Spoilage cost = percentage of crop that might spoil
    quantity = crop['quantity']
    price = crop['base_price']
    potential_spoilage_cost = (spoilage_percentage / 100) * quantity * price * 0.15  # 15% loss factor
    
    return round(potential_spoilage_cost, 2), round(spoilage_percentage, 1)

def calculate_real_profit_score(crop, market, predicted_price):
    """
    ADVANCED PROFIT CALCULATION (Hackathon Feature)
    
    Implements the Market Ranking Formula:
    Profit Score = Predicted Price (Revenue)
                   - Transport Cost
                   - Commission
                   - Spoilage Risk Cost
                   - Loading/Unloading
    """
    quantity = crop['quantity']
    distance = market.get('route_distance_km', market['distance_km'])
    transport_cost_per_kg = market['transport_cost_per_kg']
    commission_rate = market.get('commission_rate', 0.06)  # Default 6%
    
    # Calculate revenue
    predicted_revenue = quantity * predicted_price
    
    # Calculate transport cost
    transport_cost = quantity * distance * transport_cost_per_kg
    
    # Calculate commission (APMC charges, mandi fees)
    commission_cost = predicted_revenue * commission_rate
    
    # Calculate loading/unloading costs (₹2 per kg for long distance)
    loading_cost = quantity * 2 if distance > 500 else quantity * 1
    
    # Calculate spoilage cost based on transport time
    route_hours = market.get('route_time_hours')
    if route_hours:
        days_to_market = max(1, math.ceil(route_hours / 24))
    else:
        # Assume 1 day per 300 km
        days_to_market = max(1, int(distance / 300))
    spoilage_cost, spoilage_percentage = calculate_spoilage_cost(crop, days_to_market)
    
    # Total costs
    total_costs = transport_cost + commission_cost + loading_cost + spoilage_cost
    
    # Real profit
    real_profit = predicted_revenue - total_costs
    
    # Profit margin
    profit_margin = (real_profit / predicted_revenue * 100) if predicted_revenue > 0 else 0
    
    return {
        'predicted_revenue': round(predicted_revenue, 2),
        'transport_cost': round(transport_cost, 2),
        'commission_cost': round(commission_cost, 2),
        'loading_cost': round(loading_cost, 2),
        'spoilage_cost': round(spoilage_cost, 2),
        'spoilage_percentage': spoilage_percentage,
        'total_costs': round(total_costs, 2),
        'real_profit': round(real_profit, 2),
        'profit_margin': round(profit_margin, 1),
        'days_to_market': days_to_market
    }

def get_nearest_markets_by_gps(farmer_lat, farmer_lon, max_distance_km=500):
    """
    Find nearest markets using GPS coordinates
    
    Args:
        farmer_lat: Farmer's latitude
        farmer_lon: Farmer's longitude
        max_distance_km: Maximum distance to search (default 500km)
    
    Returns:
        List of markets sorted by distance
    """
    db = get_db()
    all_markets = db.execute("SELECT * FROM market_intelligence WHERE active = 1").fetchall()
    
    markets_with_distance = []
    
    for market in all_markets:
        market_dict = dict(market)
        
        # Calculate actual GPS distance
        actual_distance = calculate_gps_distance(
            farmer_lat, farmer_lon,
            market_dict['latitude'], market_dict['longitude']
        )
        route_info = get_route_info_osrm(
            farmer_lat, farmer_lon,
            market_dict['latitude'], market_dict['longitude']
        )
        if route_info:
            actual_distance = route_info["distance_km"]
            market_dict["route_distance_km"] = route_info["distance_km"]
            market_dict["route_time_hours"] = route_info["duration_hours"]
        
        # Only include markets within max distance
        if actual_distance <= max_distance_km:
            market_dict['actual_distance_km'] = actual_distance
            market_dict['distance_km'] = actual_distance  # Update with actual distance
            markets_with_distance.append(market_dict)
    
    # Sort by distance (nearest first)
    markets_with_distance.sort(key=lambda x: x['actual_distance_km'])
    
    return markets_with_distance


def calculate_dynamic_demand_boost():
    """
    Calculate demand boost based on time and seasonal factors
    """
    now = datetime.now()
    boost = 1.0
    factors = []
    
    # Time of day boost (morning markets are busier)
    if 6 <= now.hour <= 10:
        boost *= 1.15
        factors.append("Morning market rush (+15%)")
    elif 16 <= now.hour <= 19:
        boost *= 1.10
        factors.append("Evening demand (+10%)")
    
    # Weekend boost
    if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
        boost *= 1.12
        factors.append("Weekend demand (+12%)")
    
    # Festival season simulation (simplified)
    month = now.month
    if month in [10, 11]:  # Diwali season
        boost *= 1.25
        factors.append("Festival season (+25%)")
    elif month in [3, 4]:  # Holi/Spring
        boost *= 1.15
        factors.append("Spring festival (+15%)")
    
    return boost, factors

def simulate_weather_impact(distance_km):
    """
    Simulate weather impact on transport and spoilage
    Returns: (transport_multiplier, spoilage_multiplier, weather_condition, warning)
    """
    # Simulate weather conditions (in production, use real weather API)
    weather_conditions = ["Sunny", "Cloudy", "Light Rain", "Heavy Rain", "Storm"]
    weights = [0.5, 0.3, 0.12, 0.06, 0.02]  # Probability distribution
    
    weather = random.choices(weather_conditions, weights=weights)[0]
    
    if weather == "Sunny":
        return 1.0, 1.0, weather, None
    elif weather == "Cloudy":
        return 1.05, 1.02, weather, None
    elif weather == "Light Rain":
        transport_delay = 1.15 if distance_km > 500 else 1.10
        return transport_delay, 1.08, weather, "Light rain may cause minor delays"
    elif weather == "Heavy Rain":
        transport_delay = 1.30 if distance_km > 500 else 1.20
        return transport_delay, 1.15, weather, "Heavy rain - consider nearby markets"
    else:  # Storm
        transport_delay = 1.50 if distance_km > 500 else 1.35
        return transport_delay, 1.25, weather, "STORM WARNING - Avoid long-distance transport"

def get_market_recommendations(crop):
    """
    ENHANCED: Recommend best markets based on:
    - Dynamic demand levels (time-based, seasonal)
    - Transportation cost (weather-adjusted)
    - Distance
    - Market infrastructure
    - Crowd factor
    - Weather conditions
    - Real-time market intelligence
    """
    db = get_db()
    markets = db.execute("SELECT * FROM market_intelligence WHERE active = 1").fetchall()
    
    crop_name = crop['crop_name']
    base_name = next((name for name in CROPS_CONFIG.keys() if name in crop_name), "Tomato")
    config = CROPS_CONFIG.get(base_name)
    base_price = config["base_price"]
    current_price = crop['base_price']
    quantity = crop['quantity']
    
    # Calculate price ratio for demand estimation
    price_ratio = current_price / base_price
    
    # Get dynamic demand boost
    demand_boost, demand_factors = calculate_dynamic_demand_boost()
    
    # Get farmer coordinates based on crop location
    farmer_location = get_location_details(crop.get('location', 'Main Farm'))
    farmer_lat, farmer_lon = farmer_location["latitude"], farmer_location["longitude"]
    
    recommendations = []
    
    for market in markets:
        market_dict = dict(market)
        
        # Calculate dynamic distance based on farmer's location
        distance = calculate_gps_distance(
            farmer_lat, farmer_lon,
            market_dict['latitude'], market_dict['longitude']
        )
        route_info = get_route_info_osrm(
            farmer_lat, farmer_lon,
            market_dict['latitude'], market_dict['longitude']
        )
        if route_info:
            distance = route_info["distance_km"]
            market_dict['route_distance_km'] = route_info["distance_km"]
            market_dict['route_time_hours'] = route_info["duration_hours"]
        market_dict['distance_km'] = distance
        
        transport_cost_per_kg = market_dict['transport_cost_per_kg']
        crowd_factor = market_dict['crowd_factor']
        infrastructure = market_dict['infrastructure_rating']
        
        # Real weather impact (simulated)
        weather_transport_mult, weather_spoilage_mult, weather_condition, weather_warning = simulate_weather_impact(distance)
        
        # Calculate weather-adjusted transport cost
        base_transport_cost = quantity * distance * transport_cost_per_kg
        total_transport_cost = base_transport_cost * weather_transport_mult
        
        # Calculate base demand score based on price ratio
        if price_ratio <= 0.7:
            base_demand_level = "Very High"
            base_demand_score = 90
        elif price_ratio <= 0.9:
            base_demand_level = "High"
            base_demand_score = 75
        elif price_ratio <= 1.1:
            base_demand_level = "Moderate"
            base_demand_score = 60
        elif price_ratio <= 1.3:
            base_demand_level = "Low"
            base_demand_score = 40
        else:
            base_demand_level = "Very Low"
            base_demand_score = 20
        
        # Apply dynamic demand boost
        adjusted_demand_score = min(100, base_demand_score * demand_boost)
        
        # Update demand level based on adjusted score
        if adjusted_demand_score >= 85:
            demand_level = "Very High"
        elif adjusted_demand_score >= 70:
            demand_level = "High"
        elif adjusted_demand_score >= 50:
            demand_level = "Moderate"
        elif adjusted_demand_score >= 30:
            demand_level = "Low"
        else:
            demand_level = "Very Low"
        
        # Adjust for distance (closer is better)
        distance_score = max(0, 100 - (distance / 30))
        
        # Adjust for infrastructure
        infrastructure_score = (infrastructure / 10) * 100
        
        # Adjust for crowd (less crowd is better)
        crowd_score = max(0, 100 - (crowd_factor * 30))
        
        # Weather penalty for long distances in bad weather
        weather_penalty = 0
        if weather_condition in ["Heavy Rain", "Storm"] and distance > 500:
            weather_penalty = 15
        elif weather_condition == "Light Rain" and distance > 1000:
            weather_penalty = 5
        
        # ADVANCED: Calculate real profit with all costs first (Profit Score)
        real_profit_data = calculate_real_profit_score(crop, market_dict, current_price)
        
        # Hackathon Feature: Market Ranking Formula
        # We prioritize "Real Profit" (Profit Score) as requested
        # Profit Score (0-100) derived from Profit Margin
        profit_score = max(0, min(100, real_profit_data['profit_margin']))
        # Demand weight scales profit score by demand conditions (0.7x to 1.3x)
        demand_weight = 0.7 + (adjusted_demand_score / 100) * 0.6
        weighted_profit_score = min(100, profit_score * demand_weight)
        
        # Weighted Ranking:
        # 1. Profit Score (50%) - Economic viability (Revenue - All Costs)
        # 2. Demand Score (30%) - Market liquidity
        # 3. Infrastructure & Distance (20%) - Operational ease
        overall_score = (
            weighted_profit_score * 0.50 +
            adjusted_demand_score * 0.30 +
            (distance_score * 0.10 + infrastructure_score * 0.10)
        ) - weather_penalty
        
        overall_score = max(0, overall_score)  # Ensure non-negative
        
        # Generate smart insights
        insights = []
        if adjusted_demand_score > base_demand_score * 1.1:
            insights.append(f"High demand period - {', '.join(demand_factors)}")
        if weather_warning:
            insights.append(weather_warning)
        
        # Profit-based insights
        if real_profit_data['profit_margin'] > 70:
            insights.append("Excellent profit margin!")
        elif real_profit_data['profit_margin'] < 30:
            insights.append("Low margin - consider alternatives")
        elif real_profit_data['real_profit'] < 0:
            insights.append("WARNING: Negative profit - costs exceed revenue!")
        
        # Market type insights
        market_type = market_dict.get('market_type', 'APMC')
        if market_type == 'FPO':
            insights.append(f"FPO Center - Low commission ({market_dict.get('commission_rate', 0.02)*100}%)")
        elif market_type == 'Private Mandi':
            insights.append(f"Private Mandi - Better rates ({market_dict.get('commission_rate', 0.04)*100}% commission)")
        
        # Distance and demand insights
        if distance < 100 and demand_level in ["High", "Very High"]:
            insights.append("⭐ HIGHLY RECOMMENDED: Nearby + High demand")
        elif distance < 300 and demand_level in ["High", "Very High"]:
            insights.append("RECOMMENDED: Close distance + high demand")
        
        # Spoilage warning
        if real_profit_data['spoilage_percentage'] > 50:
            insights.append(f"⚠️ High spoilage risk ({real_profit_data['spoilage_percentage']}%)")
        
        # Storage facility insights
        if market_dict.get('cold_storage', 0) == 1:
            insights.append("❄️ Cold storage available")
        
        # Generate Google Maps Navigation Link
        google_maps_link = f"https://www.google.com/maps/dir/?api=1&origin={farmer_lat},{farmer_lon}&destination={market_dict['latitude']},{market_dict['longitude']}&travelmode=driving"
        
        recommendations.append({
            "market_name": market_dict['market_name'],
            "market_type": market_type,
            "location": market_dict['location'],
            "latitude": market_dict['latitude'],
            "longitude": market_dict['longitude'],
            "distance_km": distance,
            
            # Cost breakdown
            "transport_cost": real_profit_data['transport_cost'],
            "commission_cost": real_profit_data['commission_cost'],
            "commission_rate": market_dict.get('commission_rate', 0.06) * 100,
            "loading_cost": real_profit_data['loading_cost'],
            "spoilage_cost": real_profit_data['spoilage_cost'],
            "total_costs": real_profit_data['total_costs'],
            
            # Revenue and profit
            "predicted_revenue": real_profit_data['predicted_revenue'],
            "real_profit": real_profit_data['real_profit'],
            "profit_margin": real_profit_data['profit_margin'],
            "expected_profit": real_profit_data['real_profit'],
            
            # Demand and scoring
            "demand_level": demand_level,
            "demand_score": round(adjusted_demand_score, 1),
            "base_demand_score": round(base_demand_score, 1),
            "profit_score": round(profit_score, 1),
            "demand_weight": round(demand_weight, 2),
            "overall_score": round(overall_score, 1),
            
            # Infrastructure and facilities
            "infrastructure_rating": infrastructure,
            "crowd_factor": crowd_factor,
            "storage_available": market_dict.get('storage_available', 0),
            "cold_storage": market_dict.get('cold_storage', 0),
            
            # Weather and timing
            "weather_condition": weather_condition,
            "weather_impact": round((weather_transport_mult - 1) * 100, 1),
            "days_to_market": real_profit_data['days_to_market'],
            "spoilage_percentage": real_profit_data['spoilage_percentage'],
            "route_distance_km": market_dict.get("route_distance_km"),
            "route_time_hours": market_dict.get("route_time_hours"),
            "weather_source": "simulated",
            
            # Insights
            "insights": insights,
            "demand_boost_factors": demand_factors,
            "google_maps_link": google_maps_link
        })
    
    # Sort by overall score
    recommendations.sort(key=lambda x: x['overall_score'], reverse=True)
    
    return recommendations

def calculate_comprehensive_insights(crop):
    """
    Generate comprehensive intelligence insights for a crop
    """
    crop_name = crop['crop_name']
    base_name = next((name for name in CROPS_CONFIG.keys() if name in crop_name), "Tomato")
    
    # Get farmer's location from the crop data and add it to the insights
    farmer_location_name = crop.get('location', 'Main Farm')
    farmer_location = get_location_details(farmer_location_name)
    farmer_lat, farmer_lon = farmer_location["latitude"], farmer_location["longitude"]
    
    # Get market recommendations
    market_recommendations = get_market_recommendations(crop)
    nearest_market = None
    nearest_profitable_market = None
    if market_recommendations:
        nearest_market = min(market_recommendations, key=lambda m: m['distance_km'])
        profitable = [m for m in market_recommendations if m['real_profit'] > 0]
        if profitable:
            nearest_profitable_market = min(profitable, key=lambda m: m['distance_km'])

    # Live market snapshot from Agmarknet (if configured)
    market_hint = nearest_market["location"] if nearest_market else None
    live_market = get_live_market_snapshot(base_name, farmer_location["resolved_name"], market_hint=market_hint)
    live_price = live_market["modal_price"] if live_market else None

    # Generate price forecast (anchored to live price if available)
    forecast = advanced_price_forecast(base_name, days=15, current_price_override=live_price)
    
    # Calculate optimal selling window
    selling_window = calculate_optimal_selling_window(crop, forecast)
    
    # Calculate price statistics
    forecast_prices = [f['price'] for f in forecast]
    avg_forecast_price = sum(forecast_prices) / len(forecast_prices)
    max_forecast_price = max(forecast_prices)
    min_forecast_price = min(forecast_prices)
    
    # Route summary to nearest market
    route_summary = None
    if nearest_market:
        route_summary = {
            "to_market": nearest_market["market_name"],
            "distance_km": nearest_market.get("route_distance_km") or nearest_market["distance_km"],
            "time_hours": nearest_market.get("route_time_hours")
        }

    # Live alerts
    live_alerts = []
    if live_price is not None and live_price < crop['base_price'] * 0.8:
        live_alerts.append("Live mandi price is significantly below your listing price")

    return {
        "farmer_location": {
            "name": farmer_location_name,
            "resolved_name": farmer_location["resolved_name"],
            "source": farmer_location["source"],
            "latitude": farmer_lat,
            "longitude": farmer_lon
        },
        "forecast": forecast,
        "selling_window": selling_window,
        "market_recommendations": market_recommendations,
        "nearest_market": nearest_market,
        "nearest_profitable_market": nearest_profitable_market,
        "live_market": live_market,
        "route_summary": route_summary,
        "live_alerts": live_alerts,
        "price_stats": {
            "current": live_price if live_price is not None else crop['base_price'],
            "avg_forecast": round(avg_forecast_price, 2),
            "max_forecast": round(max_forecast_price, 2),
            "min_forecast": round(min_forecast_price, 2),
            "volatility": round((max_forecast_price - min_forecast_price) / avg_forecast_price * 100, 1) if avg_forecast_price > 0 else 0
        },
        "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

# ==================== AUTHENTICATION ====================

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ? AND password = ? AND role = ?", 
                         (email, password, role)).fetchone()
        
        if user:
            session.clear()
            session['email'] = email
            session['role'] = role
            session['user_id'] = user['id']
            return redirect(url_for(role))
        else:
            flash("Invalid credentials or role")
            
    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        
        db = get_db()
        try:
            db.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                       (email, password, role))
            db.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for('login'))
        except Exception as e:
            flash("Error during registration: " + str(e))
            
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

# ==================== FARMER DASHBOARD ====================

@app.route("/farmer", methods=["GET", "POST"])
def farmer():
    if 'email' not in session or session['role'] != 'farmer':
        return redirect(url_for('login'))
        
    db = get_db()
    if request.method == "POST":
        crop_name = request.form["crop_name"]
        category = CROPS_CONFIG.get(crop_name, {}).get("category", "Vegetable")
        quantity = request.form["quantity"]
        price = request.form["price"]
        location = request.form.get("location", "Main Farm")
        harvest_date = request.form.get("harvest_date", datetime.now().strftime('%Y-%m-%d'))
        
        # Get spoilage threshold from config
        spoilage_threshold = CROPS_CONFIG.get(crop_name, {}).get("shelf_life", 7)
        
        db.execute("""INSERT INTO crops 
                   (crop_name, category, quantity, base_price, farmer_email, location, harvest_date, spoilage_threshold, status) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'available')""",
                   (crop_name, category, float(quantity), float(price), session['email'], location, harvest_date, spoilage_threshold))
        db.commit()
        flash("Crop added successfully! Intelligence analysis activated.")

    raw_crops = db.execute("SELECT * FROM crops WHERE farmer_email = ? ORDER BY created_at DESC", 
                          (session['email'],)).fetchall()
    
    # Enrich crops with comprehensive intelligence
    enriched_crops = []
    for crop in raw_crops:
        crop_dict = dict(crop)
        crop_dict['insights'] = calculate_comprehensive_insights(crop_dict)
        crop_dict['config'] = CROPS_CONFIG.get(crop_dict['crop_name'], CROPS_CONFIG["Tomato"])
        # Add resolved location details
        location_details = get_location_details(crop_dict.get('location', 'Main Farm'))
        crop_dict['resolved_location'] = location_details['resolved_name']
        crop_dict['location_source'] = location_details['source']
        enriched_crops.append(crop_dict)

    return render_template("farmer.html", crops=enriched_crops, crops_config=CROPS_CONFIG)

# ==================== BUYER DASHBOARD ====================

@app.route("/buyer")
def buyer():
    if 'email' not in session or session['role'] != 'buyer':
        return redirect(url_for('login'))
        
    db = get_db()
    raw_crops = db.execute("SELECT * FROM crops WHERE status = 'available' ORDER BY created_at DESC").fetchall()
    
    # Enrich crops with intelligence
    enriched_crops = []
    for crop in raw_crops:
        crop_dict = dict(crop)
        crop_dict['insights'] = calculate_comprehensive_insights(crop_dict)
        crop_dict['config'] = CROPS_CONFIG.get(crop_dict['crop_name'], CROPS_CONFIG["Tomato"])
        # Add resolved location details
        location_details = get_location_details(crop_dict.get('location', 'Main Farm'))
        crop_dict['resolved_location'] = location_details['resolved_name']
        crop_dict['location_source'] = location_details['source']
        enriched_crops.append(crop_dict)
        
    return render_template("buyer.html", crops=enriched_crops)

@app.route("/buy_crop/<int:id>")
def buy_crop(id):
    if 'email' not in session or session['role'] != 'buyer':
        return redirect(url_for('login'))
        
    db = get_db()
    
    # Get crop details for transaction record
    crop = db.execute("SELECT * FROM crops WHERE id = ?", (id,)).fetchone()
    
    if crop:
        # Record transaction
        db.execute("""INSERT INTO transactions 
                   (crop_id, farmer_email, buyer_email, quantity, final_price, market_location) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                   (id, crop['farmer_email'], session['email'], crop['quantity'], 
                    crop['base_price'] * crop['quantity'], crop['location']))
        
        # Update crop status
        db.execute("UPDATE crops SET status = 'sold', updated_at = CURRENT_TIMESTAMP WHERE id = ?", (id,))
        db.commit()
        flash("Purchase successful! Transaction recorded.")
    
    return redirect(url_for('buyer'))

# ==================== ADMIN DASHBOARD ====================

@app.route("/admin")
def admin():
    if 'email' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
        
    db = get_db()
    
    # Get all data
    crops = db.execute("SELECT * FROM crops ORDER BY created_at DESC").fetchall()
    users = db.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    transactions = db.execute("SELECT * FROM transactions ORDER BY transaction_date DESC LIMIT 50").fetchall()
    markets = db.execute("SELECT * FROM market_intelligence").fetchall()
    
    # Calculate analytics
    total_crops = len(crops)
    available_crops = len([c for c in crops if c['status'] == 'available'])
    sold_crops = len([c for c in crops if c['status'] == 'sold'])
    total_transactions = len(transactions)
    
    # Calculate revenue
    total_revenue = sum([t['final_price'] for t in transactions])
    
    # Crop category distribution
    category_dist = defaultdict(int)
    for crop in crops:
        category_dist[crop['category']] += 1
    
    analytics = {
        "total_crops": total_crops,
        "available_crops": available_crops,
        "sold_crops": sold_crops,
        "total_transactions": total_transactions,
        "total_revenue": round(total_revenue, 2),
        "category_distribution": dict(category_dist)
    }
    
    return render_template("admin.html", 
                         crops=crops, 
                         users=users, 
                         transactions=transactions,
                         markets=markets,
                         analytics=analytics)

# ==================== API ENDPOINTS ====================

@app.route("/api/forecast/<crop_name>")
def api_forecast(crop_name):
    """API endpoint for price forecast"""
    forecast = advanced_price_forecast(crop_name, days=30)
    return jsonify({
        "crop": crop_name,
        "forecast": forecast,
        "generated_at": datetime.now().isoformat()
    })

@app.route("/api/markets")
def api_markets():
    """API endpoint for market intelligence"""
    db = get_db()
    markets = db.execute("SELECT * FROM market_intelligence WHERE active = 1").fetchall()
    return jsonify({
        "markets": [dict(m) for m in markets],
        "count": len(markets)
    })

@app.route("/api/crop/<int:crop_id>/insights")
def api_crop_insights(crop_id):
    """API endpoint for comprehensive crop insights"""
    db = get_db()
    crop = db.execute("SELECT * FROM crops WHERE id = ?", (crop_id,)).fetchone()
    
    if not crop:
        return jsonify({"error": "Crop not found"}), 404
    
    crop_dict = dict(crop)
    insights = calculate_comprehensive_insights(crop_dict)
    
    return jsonify({
        "crop_id": crop_id,
        "crop_name": crop_dict['crop_name'],
        "insights": insights
    })

@app.route("/api/weather")
@app.route("/api/weather/<location>")
def weather(location=None):
    """API endpoint for live weather data"""
    if not location:
        location = request.args.get('location', 'Main Farm')
        
    # Resolve location
    loc_details = get_location_details(location)
    lat = loc_details['latitude']
    lon = loc_details['longitude']
    
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    weather_data = None
    
    if api_key:
        try:
            url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
            data = _fetch_json(url)
            if data and str(data.get('cod')) == '200':
                weather_data = {
                    "temp": data['main']['temp'],
                    "condition": data['weather'][0]['main'],
                    "description": data['weather'][0]['description'],
                    "humidity": data['main']['humidity'],
                    "wind_speed": data['wind']['speed'],
                    "icon": data['weather'][0]['icon']
                }
        except Exception:
            pass
            
    if not weather_data:
        # Fallback simulation if API fails or key missing
        weather_data = {
            "temp": round(random.uniform(20, 35), 1),
            "condition": "Sunny",
            "description": "Simulated (Check API Key)",
            "humidity": 45,
            "wind_speed": 10.5,
            "is_simulated": True
        }
        
    return jsonify({
        "location": loc_details['resolved_name'],
        "weather": weather_data,
        "timestamp": datetime.now().isoformat()
    })

@app.route("/api/analytics")
def api_analytics():
    """API endpoint for platform analytics"""
    db = get_db()
    
    # Get statistics
    total_crops = db.execute("SELECT COUNT(*) as count FROM crops").fetchone()['count']
    total_users = db.execute("SELECT COUNT(*) as count FROM users").fetchone()['count']
    total_transactions = db.execute("SELECT COUNT(*) as count FROM transactions").fetchone()['count']
    total_revenue = db.execute("SELECT SUM(final_price) as revenue FROM transactions").fetchone()['revenue'] or 0
    
    return jsonify({
        "total_crops": total_crops,
        "total_users": total_users,
        "total_transactions": total_transactions,
        "total_revenue": round(total_revenue, 2),
        "timestamp": datetime.now().isoformat()
    })

@app.route("/api/nearest_markets", methods=['POST'])
def api_nearest_markets():
    """
    NEW API: Find nearest profitable markets using GPS
    
    POST Body:
    {
        "latitude": 28.7041,
        "longitude": 77.1025,
        "crop_id": 1,
        "max_distance_km": 500
    }
    """
    data = request.get_json()
    
    farmer_lat = data.get('latitude')
    farmer_lon = data.get('longitude')
    crop_id = data.get('crop_id')
    max_distance = data.get('max_distance_km', 500)
    
    if not all([farmer_lat, farmer_lon, crop_id]):
        return jsonify({"error": "Missing required parameters"}), 400
    
    # Get crop details
    db = get_db()
    crop = db.execute("SELECT * FROM crops WHERE id = ?", (crop_id,)).fetchone()
    
    if not crop:
        return jsonify({"error": "Crop not found"}), 404
    
    crop_dict = dict(crop)
    
    # Find nearest markets
    nearest_markets = get_nearest_markets_by_gps(farmer_lat, farmer_lon, max_distance)
    
    # Calculate real profit for each market
    enriched_markets = []
    for market in nearest_markets:
        profit_data = calculate_real_profit_score(crop_dict, market, crop_dict['base_price'])
        
        # Generate Google Maps Link
        google_maps_link = f"https://www.google.com/maps/dir/?api=1&origin={farmer_lat},{farmer_lon}&destination={market['latitude']},{market['longitude']}&travelmode=driving"
        
        enriched_markets.append({
            "market_name": market['market_name'],
            "market_type": market.get('market_type', 'APMC'),
            "location": market['location'],
            "distance_km": market['actual_distance_km'],
            "route_time_hours": market.get("route_time_hours"),
            "real_profit": profit_data['real_profit'],
            "profit_margin": profit_data['profit_margin'],
            "total_costs": profit_data['total_costs'],
            "commission_rate": market.get('commission_rate', 0.06) * 100,
            "days_to_market": profit_data['days_to_market'],
            "spoilage_risk": profit_data['spoilage_percentage'],
            "cold_storage": market.get('cold_storage', 0),
            "recommendation": "HIGHLY RECOMMENDED" if profit_data['profit_margin'] > 70 and market['actual_distance_km'] < 100 else "RECOMMENDED" if profit_data['profit_margin'] > 50 else "CONSIDER ALTERNATIVES",
            "google_maps_link": google_maps_link
        })
    
    # Sort by real profit (highest first)
    enriched_markets.sort(key=lambda x: x['real_profit'], reverse=True)
    
    return jsonify({
        "farmer_location": {"latitude": farmer_lat, "longitude": farmer_lon},
        "crop_id": crop_id,
        "crop_name": crop_dict['crop_name'],
        "markets_found": len(enriched_markets),
        "markets": enriched_markets,
        "timestamp": datetime.now().isoformat()
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
