"""
DEMO: Nearest Location to Sell - Based on Profit & Demand

This script demonstrates the advanced market recommendation system
showing nearest markets with highest profit and demand.
"""

import sqlite3
from datetime import datetime
import math

# Simulate farmer location (Delhi area)
FARMER_LOCATION = {
    'name': 'Farmer Location (Delhi NCR)',
    'latitude': 28.7041,
    'longitude': 77.1025
}

# Sample crop data
SAMPLE_CROP = {
    'crop_name': 'Tomato',
    'quantity': 500,  # kg
    'base_price': 22,  # Rs per kg
    'harvest_date': '2026-02-01',
    'location': 'Delhi NCR'
}

def calculate_gps_distance(lat1, lon1, lat2, lon2):
    """Calculate distance using Haversine formula"""
    R = 6371.0  # Earth radius in km
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return round(R * c, 2)

def calculate_real_profit(crop, market):
    """Calculate real profit with all costs"""
    quantity = crop['quantity']
    price = crop['base_price']
    distance = market['distance_km']
    
    # Revenue
    revenue = quantity * price
    
    # Costs
    transport_cost = quantity * distance * market['transport_cost_per_kg']
    commission_cost = revenue * market['commission_rate']
    loading_cost = quantity * (2 if distance > 500 else 1)
    
    # Spoilage cost (simplified)
    days_to_market = max(1, int(distance / 300))
    spoilage_percentage = min(50, days_to_market * 10)
    spoilage_cost = (spoilage_percentage / 100) * revenue * 0.15
    
    total_costs = transport_cost + commission_cost + loading_cost + spoilage_cost
    real_profit = revenue - total_costs
    profit_margin = (real_profit / revenue * 100) if revenue > 0 else 0
    
    return {
        'revenue': revenue,
        'transport_cost': transport_cost,
        'commission_cost': commission_cost,
        'loading_cost': loading_cost,
        'spoilage_cost': spoilage_cost,
        'total_costs': total_costs,
        'real_profit': real_profit,
        'profit_margin': profit_margin
    }

def get_demand_score(market_type, distance):
    """Calculate demand score based on market type and distance"""
    # Market type scoring
    if market_type == 'FPO':
        base_score = 85  # High demand, community support
    elif market_type == 'Private Mandi':
        base_score = 80  # Good demand, better rates
    else:  # APMC
        base_score = 75  # Standard demand
    
    # Distance penalty (closer = higher demand)
    distance_penalty = min(20, distance / 50)
    
    return max(0, base_score - distance_penalty)

# Connect to database
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

print("=" * 100)
print("NEAREST PROFITABLE MARKETS - SMART RECOMMENDATION SYSTEM")
print("=" * 100)
print()

print(f"Farmer Location: {FARMER_LOCATION['name']}")
print(f"GPS Coordinates: {FARMER_LOCATION['latitude']}, {FARMER_LOCATION['longitude']}")
print()

print(f"Crop Details:")
print(f"  - Crop: {SAMPLE_CROP['crop_name']}")
print(f"  - Quantity: {SAMPLE_CROP['quantity']} kg")
print(f"  - Price: Rs.{SAMPLE_CROP['base_price']}/kg")
print(f"  - Harvest Date: {SAMPLE_CROP['harvest_date']}")
print(f"  - Expected Revenue: Rs.{SAMPLE_CROP['quantity'] * SAMPLE_CROP['base_price']:,.2f}")
print()
print("=" * 100)
print()

# Get all markets
cursor.execute("SELECT * FROM market_intelligence WHERE active = 1")
markets = cursor.fetchall()

# Calculate for each market
results = []

for market in markets:
    market_dict = {
        'market_name': market[1],
        'market_type': market[2],
        'location': market[3],
        'latitude': market[4],
        'longitude': market[5],
        'transport_cost_per_kg': market[7],
        'commission_rate': market[8]
    }
    
    # Calculate GPS distance
    distance = calculate_gps_distance(
        FARMER_LOCATION['latitude'],
        FARMER_LOCATION['longitude'],
        market_dict['latitude'],
        market_dict['longitude']
    )
    
    market_dict['distance_km'] = distance
    
    # Calculate profit
    profit_data = calculate_real_profit(SAMPLE_CROP, market_dict)
    
    # Calculate demand score
    demand_score = get_demand_score(market_dict['market_type'], distance)
    
    # Combined score (50% profit, 30% demand, 20% distance)
    profit_score = min(100, (profit_data['profit_margin'] / 100) * 100)
    distance_score = max(0, 100 - (distance / 30))
    
    overall_score = (
        profit_score * 0.50 +
        demand_score * 0.30 +
        distance_score * 0.20
    )
    
    results.append({
        'market': market_dict,
        'profit': profit_data,
        'demand_score': demand_score,
        'overall_score': overall_score,
        'distance': distance
    })

# Sort by overall score (best first)
results.sort(key=lambda x: x['overall_score'], reverse=True)

print("[1] TOP 5 RECOMMENDED MARKETS (By Overall Score)")
print("-" * 100)
print(f"{'Rank':<6} {'Market Name':<30} {'Distance':<12} {'Profit':<15} {'Demand':<10} {'Score':<8}")
print("-" * 100)

for i, result in enumerate(results[:5], 1):
    market = result['market']
    profit = result['profit']
    
    # Recommendation badge
    if i == 1:
        badge = "[BEST CHOICE]"
    elif result['distance'] < 100:
        badge = "[NEARBY]"
    elif profit['profit_margin'] > 80:
        badge = "[HIGH PROFIT]"
    else:
        badge = ""
    
    print(f"#{i:<5} {market['market_name']:<30} {result['distance']:<10.1f}km Rs.{profit['real_profit']:<10,.0f} {result['demand_score']:<8.0f}/100 {result['overall_score']:<6.1f}/100 {badge}")

print()
print()

print("[2] NEAREST MARKETS (By Distance)")
print("-" * 100)

# Sort by distance
nearest = sorted(results, key=lambda x: x['distance'])[:5]

print(f"{'Rank':<6} {'Market Name':<30} {'Type':<15} {'Distance':<12} {'Real Profit':<15}")
print("-" * 100)

for i, result in enumerate(nearest, 1):
    market = result['market']
    profit = result['profit']
    
    print(f"#{i:<5} {market['market_name']:<30} {market['market_type']:<15} {result['distance']:<10.1f}km Rs.{profit['real_profit']:<12,.2f}")

print()
print()

print("[3] MOST PROFITABLE MARKETS (By Real Profit)")
print("-" * 100)

# Sort by profit
most_profitable = sorted(results, key=lambda x: x['profit']['real_profit'], reverse=True)[:5]

print(f"{'Rank':<6} {'Market Name':<30} {'Revenue':<15} {'Costs':<15} {'Profit':<15} {'Margin':<10}")
print("-" * 100)

for i, result in enumerate(most_profitable, 1):
    market = result['market']
    profit = result['profit']
    
    print(f"#{i:<5} {market['market_name']:<30} Rs.{profit['revenue']:<12,.0f} Rs.{profit['total_costs']:<12,.0f} Rs.{profit['real_profit']:<12,.0f} {profit['profit_margin']:<8.1f}%")

print()
print()

print("[4] HIGHEST DEMAND MARKETS (By Demand Score)")
print("-" * 100)

# Sort by demand
high_demand = sorted(results, key=lambda x: x['demand_score'], reverse=True)[:5]

print(f"{'Rank':<6} {'Market Name':<30} {'Type':<15} {'Demand Score':<15} {'Commission':<12}")
print("-" * 100)

for i, result in enumerate(high_demand, 1):
    market = result['market']
    
    print(f"#{i:<5} {market['market_name']:<30} {market['market_type']:<15} {result['demand_score']:<13.0f}/100 {market['commission_rate']*100:<10.1f}%")

print()
print()

print("[5] DETAILED BREAKDOWN - TOP RECOMMENDATION")
print("=" * 100)

top_choice = results[0]
market = top_choice['market']
profit = top_choice['profit']

print(f"\n*** RECOMMENDED MARKET: {market['market_name']} ***\n")

print(f"Market Details:")
print(f"  - Type: {market['market_type']}")
print(f"  - Location: {market['location']}")
print(f"  - Distance: {top_choice['distance']:.1f} km")
print(f"  - Commission Rate: {market['commission_rate']*100:.1f}%")
print()

print(f"Financial Breakdown:")
print(f"  Revenue:")
print(f"    {SAMPLE_CROP['quantity']} kg × Rs.{SAMPLE_CROP['base_price']}/kg = Rs.{profit['revenue']:,.2f}")
print()

print(f"  Costs:")
print(f"    - Transport Cost:    Rs.{profit['transport_cost']:>10,.2f}")
print(f"    - Commission:        Rs.{profit['commission_cost']:>10,.2f}")
print(f"    - Loading/Unloading: Rs.{profit['loading_cost']:>10,.2f}")
print(f"    - Spoilage Risk:     Rs.{profit['spoilage_cost']:>10,.2f}")
print(f"    " + "-" * 40)
print(f"    Total Costs:         Rs.{profit['total_costs']:>10,.2f}")
print()

print(f"  REAL PROFIT:           Rs.{profit['real_profit']:>10,.2f}")
print(f"  Profit Margin:         {profit['profit_margin']:>10.1f}%")
print()

print(f"Scores:")
print(f"  - Demand Score:  {top_choice['demand_score']:.0f}/100")
print(f"  - Overall Score: {top_choice['overall_score']:.1f}/100")
print()

print(f"Why This Market?")
reasons = []

if top_choice['distance'] < 100:
    reasons.append(f"  - NEARBY: Only {top_choice['distance']:.0f}km away (low transport cost)")

if market['market_type'] == 'FPO':
    reasons.append(f"  - LOW COMMISSION: Only {market['commission_rate']*100:.1f}% commission (vs 6% at APMC)")
elif market['market_type'] == 'Private Mandi':
    reasons.append(f"  - BETTER RATES: {market['commission_rate']*100:.1f}% commission (vs 6% at APMC)")

if profit['profit_margin'] > 80:
    reasons.append(f"  - HIGH PROFIT MARGIN: {profit['profit_margin']:.1f}% margin")

if top_choice['demand_score'] > 80:
    reasons.append(f"  - HIGH DEMAND: Strong demand score of {top_choice['demand_score']:.0f}/100")

for reason in reasons:
    print(reason)

print()
print("=" * 100)
print()

print("[6] COMPARISON: Best vs Worst Market")
print("-" * 100)

worst_choice = results[-1]

print(f"\nBEST MARKET: {results[0]['market']['market_name']}")
print(f"  - Distance: {results[0]['distance']:.1f} km")
print(f"  - Real Profit: Rs.{results[0]['profit']['real_profit']:,.2f}")
print(f"  - Profit Margin: {results[0]['profit']['profit_margin']:.1f}%")
print()

print(f"WORST MARKET: {worst_choice['market']['market_name']}")
print(f"  - Distance: {worst_choice['distance']:.1f} km")
print(f"  - Real Profit: Rs.{worst_choice['profit']['real_profit']:,.2f}")
print(f"  - Profit Margin: {worst_choice['profit']['profit_margin']:.1f}%")
print()

profit_difference = results[0]['profit']['real_profit'] - worst_choice['profit']['real_profit']
print(f"PROFIT DIFFERENCE: Rs.{profit_difference:,.2f}")
print(f"  --> Choosing the best market saves you Rs.{profit_difference:,.2f}!")
print()

print("=" * 100)
print("[SUCCESS] Market analysis complete!")
print("=" * 100)

conn.close()
