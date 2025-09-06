import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import numpy as np

# Global variables for data
restaurants_df = None
bangalore_bounds = None

def initialize_data():
    """Load all data on startup"""
    global restaurants_df, bangalore_bounds
    
    # Load restaurant data
    try:
        restaurants_df = pd.read_csv('data/bangalore_restaurants.csv')
        print(f"Loaded {len(restaurants_df)} restaurants")
    except FileNotFoundError:
        print("Restaurant data not found. Run data_collector.py first")
        restaurants_df = pd.DataFrame()
    
    # Set Bangalore bounds
    bangalore_bounds = {
        'north': 13.2, 'south': 12.8, 
        'east': 77.8, 'west': 77.4
    }

def data_ready():
    return len(restaurants_df) > 0 if restaurants_df is not None else False

def calculate_distance(lat1, lng1, lat2, lng2):
    """Simple distance calculation in meters"""
    from math import radians, cos, sin, asin, sqrt
    
    # Convert to radians
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    
    # Haversine formula
    dlng = lng2 - lng1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlng/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371000  # Earth radius in meters
    return c * r

def find_nearby_restaurants(lat, lng, radius_m=1000):
    """Find restaurants within radius"""
    if restaurants_df is None or len(restaurants_df) == 0:
        return []
    
    nearby = []
    for _, restaurant in restaurants_df.iterrows():
        distance = calculate_distance(lat, lng, restaurant['lat'], restaurant['lng'])
        if distance <= radius_m:
            nearby.append({
                'name': restaurant['name'],
                'cuisine': restaurant.get('cuisine', 'unknown'),
                'distance': round(distance, 0)
            })
    
    return sorted(nearby, key=lambda x: x['distance'])

def estimate_population(lat, lng, radius_m=1000):
    """Rough population estimate for the area"""
    # Simple population density estimates for Bangalore areas
    density_zones = {
        'city_center': 15000,    # per km²
        'it_corridor': 12000,
        'residential': 8000,
        'suburban': 5000
    }
    
    # Determine zone based on location (simplified)
    if 12.95 <= lat <= 13.05 and 77.55 <= lng <= 77.65:
        density = density_zones['city_center']
    elif 12.85 <= lat <= 12.95 and 77.6 <= lng <= 77.75:
        density = density_zones['it_corridor']
    elif 12.9 <= lat <= 13.1 and 77.5 <= lng <= 77.7:
        density = density_zones['residential']
    else:
        density = density_zones['suburban']
    
    # Calculate area in km²
    area_km2 = (radius_m / 1000) ** 2 * 3.14159
    
    return int(density * area_km2)

def analyze_location(lat, lng, restaurant_type='casual'):
    """Main analysis function"""
    
    # Validate coordinates
    if not (12.8 <= lat <= 13.2 and 77.4 <= lng <= 77.8):
        raise ValueError("Location outside Bangalore bounds")
    
    # Find nearby restaurants
    nearby_restaurants = find_nearby_restaurants(lat, lng, 1000)
    
    # Population estimate
    population = estimate_population(lat, lng, 1000)
    
    # Basic scoring
    competition_score = len(nearby_restaurants)
    population_score = population / 1000
    
    # Restaurant type adjustments
    type_multipliers = {
        'fast_food': {'pop_weight': 1.2, 'comp_tolerance': 0.8},
        'casual': {'pop_weight': 1.0, 'comp_tolerance': 1.0},
        'fine_dining': {'pop_weight': 0.8, 'comp_tolerance': 1.2}
    }
    
    multiplier = type_multipliers.get(restaurant_type, type_multipliers['casual'])
    
    # Calculate opportunity score (1-10)
    raw_score = (population_score * multiplier['pop_weight']) - (competition_score * multiplier['comp_tolerance'])
    opportunity_score = max(1, min(10, raw_score))
    
    # Generate recommendation
    if opportunity_score >= 7:
        recommendation = "Excellent opportunity"
    elif opportunity_score >= 5:
        recommendation = "Good potential"
    elif opportunity_score >= 3:
        recommendation = "Moderate risk"
    else:
        recommendation = "High risk"
    
    return {
        'lat': lat,
        'lng': lng,
        'restaurant_type': restaurant_type,
        'competitors_nearby': len(nearby_restaurants),
        'population_estimate': population,
        'opportunity_score': round(opportunity_score, 1),
        'recommendation': recommendation,
        'nearby_restaurants': nearby_restaurants[:10],  # Top 10 closest
        'analysis_radius': '1km'
    }