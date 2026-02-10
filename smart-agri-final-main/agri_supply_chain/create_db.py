import sqlite3
from datetime import datetime, timedelta
import random

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Enhanced crops table with forecasting metadata
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS crops (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity REAL NOT NULL,
        base_price REAL NOT NULL,
        farmer_email TEXT NOT NULL,
        location TEXT NOT NULL,
        harvest_date DATE NOT NULL,
        spoilage_threshold INTEGER DEFAULT 7,
        status TEXT DEFAULT 'available',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Price history table for forecasting
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS price_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_name TEXT NOT NULL,
        price REAL NOT NULL,
        market_location TEXT NOT NULL,
        demand_level TEXT,
        recorded_date DATE NOT NULL,
        season TEXT,
        weather_condition TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Enhanced market intelligence table with GPS and commission
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS market_intelligence (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        market_name TEXT NOT NULL,
        market_type TEXT DEFAULT 'APMC',
        location TEXT NOT NULL,
        latitude REAL,
        longitude REAL,
        distance_km REAL,
        transport_cost_per_kg REAL DEFAULT 0.025,
        commission_rate REAL DEFAULT 0.06,
        crowd_factor REAL DEFAULT 1.0,
        infrastructure_rating INTEGER DEFAULT 5,
        storage_available BOOLEAN DEFAULT 1,
        cold_storage BOOLEAN DEFAULT 0,
        active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Forecasting predictions table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS price_forecasts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_id INTEGER,
        crop_name TEXT NOT NULL,
        forecast_date DATE NOT NULL,
        predicted_price REAL NOT NULL,
        confidence_score REAL,
        market_location TEXT,
        recommendation TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (crop_id) REFERENCES crops(id)
    )
    ''')

    # Transactions table for analytics
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_id INTEGER,
        farmer_email TEXT NOT NULL,
        buyer_email TEXT NOT NULL,
        quantity REAL NOT NULL,
        final_price REAL NOT NULL,
        market_location TEXT,
        transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (crop_id) REFERENCES crops(id)
    )
    ''')

    # Seed admin user
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('admin@agrichain.com', 'admin123', 'admin')")
    
    # Seed sample farmer and buyer
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('farmer@test.com', 'farmer123', 'farmer')")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('buyer@test.com', 'buyer123', 'buyer')")

    # Seed enhanced market intelligence data with different market types
    markets = [
        # (name, type, location, lat, lon, distance, transport_cost, commission, crowd, infrastructure, storage, cold_storage)
        ("Central Mandi (APMC)", "APMC", "Delhi", 28.6139, 77.2090, 250, 0.025, 0.06, 1.2, 8, 1, 1),
        ("North Hub (Private)", "Private Mandi", "Chandigarh", 30.7333, 76.7794, 150, 0.020, 0.04, 0.9, 7, 1, 0),
        ("Export Junction", "APMC", "Mumbai", 19.0760, 72.8777, 1400, 0.030, 0.07, 1.5, 9, 1, 1),
        ("FPO Collection Center", "FPO", "Meerut", 28.9845, 77.7064, 80, 0.015, 0.02, 0.7, 6, 1, 0),
        ("Eastern Market (APMC)", "APMC", "Kolkata", 22.5726, 88.3639, 1800, 0.027, 0.06, 1.3, 7, 1, 0),
        ("Southern Hub", "APMC", "Chennai", 13.0827, 80.2707, 2200, 0.029, 0.065, 1.0, 8, 1, 1),
        ("Local Cooperative", "FPO", "Ghaziabad", 28.6692, 77.4538, 50, 0.012, 0.015, 0.6, 5, 0, 0),
        ("Wholesale Market", "Private Mandi", "Noida", 28.5355, 77.3910, 30, 0.010, 0.03, 0.8, 7, 1, 0)
    ]
    
    for market in markets:
        cursor.execute("""INSERT OR IGNORE INTO market_intelligence 
                       (market_name, market_type, location, latitude, longitude, distance_km, 
                        transport_cost_per_kg, commission_rate, crowd_factor, infrastructure_rating,
                        storage_available, cold_storage) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", market)

    # Seed historical price data for forecasting (last 90 days)
    crops = ["Tomato", "Potato", "Wheat", "Onion", "Rice", "Apple", "Carrot", "Mango"]
    base_prices = {"Tomato": 20, "Potato": 15, "Wheat": 25, "Onion": 18, "Rice": 30, "Apple": 45, "Carrot": 12, "Mango": 60}
    seasons = ["Winter", "Spring", "Summer", "Monsoon"]
    weather = ["Sunny", "Rainy", "Cloudy", "Stormy"]
    
    for i in range(90):
        date = (datetime.now() - timedelta(days=90-i)).strftime('%Y-%m-%d')
        for crop in crops:
            base = base_prices[crop]
            # Add seasonal and random variation
            price = base * random.uniform(0.7, 1.3)
            market = random.choice([m[0] for m in markets])
            demand = random.choice(["Very High", "High", "Moderate", "Low", "Very Low"])
            season = seasons[i // 23 % 4]
            weather_cond = random.choice(weather)
            
            cursor.execute("""INSERT INTO price_history 
                           (crop_name, price, market_location, demand_level, recorded_date, season, weather_condition) 
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                           (crop, round(price, 2), market, demand, date, season, weather_cond))

    conn.commit()
    conn.close()
    print("[SUCCESS] Database initialized successfully with advanced forecasting schema.")
    print("[DATA] Seeded 90 days of historical price data for ML-ready forecasting.")
    print("[MARKETS] Added 6 market locations with intelligence data.")

if __name__ == "__main__":
    init_db()
