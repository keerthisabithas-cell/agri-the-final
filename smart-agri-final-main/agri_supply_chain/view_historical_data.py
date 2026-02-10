import sqlite3
import pandas as pd
from datetime import datetime

# Connect to database
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("=" * 80)
print("[HISTORICAL PRICE DATA ANALYSIS]")
print("=" * 80)
print()

# 1. Crop Statistics
print("[1] CROP PRICE STATISTICS (90 Days of Historical Data)")
print("-" * 80)

cursor.execute('''
    SELECT 
        crop_name, 
        COUNT(*) as records, 
        MIN(price) as min_price, 
        MAX(price) as max_price, 
        AVG(price) as avg_price,
        ROUND((MAX(price) - MIN(price)) / AVG(price) * 100, 1) as volatility
    FROM price_history 
    GROUP BY crop_name
    ORDER BY crop_name
''')

print(f"{'Crop':<12} {'Records':<10} {'Min Price':<12} {'Max Price':<12} {'Avg Price':<12} {'Volatility':<12}")
print("-" * 80)

for row in cursor.fetchall():
    crop, records, min_p, max_p, avg_p, vol = row
    print(f"{crop:<12} {records:<10} Rs.{min_p:<9.2f} Rs.{max_p:<9.2f} Rs.{avg_p:<9.2f} {vol}%")

print()
print()

# 2. Market Distribution
print("[2] MARKET DISTRIBUTION")
print("-" * 80)

cursor.execute('''
    SELECT market_location, COUNT(*) as count 
    FROM price_history 
    GROUP BY market_location 
    ORDER BY count DESC
''')

for row in cursor.fetchall():
    market, count = row
    print(f"{market:<30} {count:>5} records")

print()
print()

# 3. Demand Level Distribution
print("[3] DEMAND LEVEL DISTRIBUTION")
print("-" * 80)

cursor.execute('''
    SELECT demand_level, COUNT(*) as count 
    FROM price_history 
    GROUP BY demand_level 
    ORDER BY count DESC
''')

for row in cursor.fetchall():
    demand, count = row
    percentage = (count / 720) * 100  # 720 = 90 days * 8 crops
    print(f"{demand:<15} {count:>5} records ({percentage:>5.1f}%)")

print()
print()

# 4. Recent Price Trends (Last 10 Days)
print("[4] RECENT PRICE TRENDS (Last 10 Days)")
print("-" * 80)

cursor.execute('''
    SELECT 
        crop_name,
        recorded_date,
        AVG(price) as avg_price
    FROM price_history
    WHERE recorded_date >= date('now', '-10 days')
    GROUP BY crop_name, recorded_date
    ORDER BY crop_name, recorded_date DESC
    LIMIT 40
''')

current_crop = None
for row in cursor.fetchall():
    crop, date, price = row
    if crop != current_crop:
        if current_crop is not None:
            print()
        print(f"\n{crop}:")
        current_crop = crop
    print(f"  {date}: Rs.{price:.2f}")

print()
print()

# 5. Weather Impact Analysis
print("[5] WEATHER CONDITION IMPACT ON PRICES")
print("-" * 80)

cursor.execute('''
    SELECT 
        weather_condition,
        COUNT(*) as count,
        AVG(price) as avg_price
    FROM price_history
    GROUP BY weather_condition
    ORDER BY avg_price DESC
''')

print(f"{'Weather':<15} {'Records':<10} {'Avg Price':<12}")
print("-" * 40)

for row in cursor.fetchall():
    weather, count, avg_price = row
    print(f"{weather:<15} {count:<10} Rs.{avg_price:.2f}")

print()
print()

# 6. Seasonal Price Variations
print("[6] SEASONAL PRICE VARIATIONS")
print("-" * 80)

cursor.execute('''
    SELECT 
        season,
        crop_name,
        AVG(price) as avg_price
    FROM price_history
    GROUP BY season, crop_name
    ORDER BY season, crop_name
''')

current_season = None
for row in cursor.fetchall():
    season, crop, price = row
    if season != current_season:
        if current_season is not None:
            print()
        print(f"\n{season}:")
        current_season = season
    print(f"  {crop:<12} Rs.{price:.2f}")

print()
print()

# 7. Sample Recent Data
print("[7] SAMPLE RECENT HISTORICAL DATA (Last 20 Records)")
print("-" * 80)

df = pd.read_sql_query('''
    SELECT 
        crop_name, 
        price, 
        market_location, 
        demand_level, 
        recorded_date,
        season,
        weather_condition
    FROM price_history 
    ORDER BY recorded_date DESC 
    LIMIT 20
''', conn)

print(df.to_string(index=False))

print()
print()

# 8. Total Statistics
print("[8] OVERALL STATISTICS")
print("-" * 80)

cursor.execute('SELECT COUNT(*) FROM price_history')
total_records = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(DISTINCT crop_name) FROM price_history')
total_crops = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(DISTINCT market_location) FROM price_history')
total_markets = cursor.fetchone()[0]

cursor.execute('SELECT MIN(recorded_date), MAX(recorded_date) FROM price_history')
date_range = cursor.fetchone()

print(f"Total Records:        {total_records}")
print(f"Unique Crops:         {total_crops}")
print(f"Unique Markets:       {total_markets}")
print(f"Date Range:           {date_range[0]} to {date_range[1]}")
print(f"Days of Data:         90 days")
print(f"Records per Crop:     {total_records // total_crops}")

print()
print("=" * 80)
print("[SUCCESS] Historical data analysis complete!")
print("=" * 80)

conn.close()
