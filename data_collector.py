import requests
import pandas as pd
import time

def download_bangalore_restaurants():
    """Download restaurant data from Overpass API"""
    
    # Overpass API query for Bangalore restaurants
    overpass_query = """
    [out:json][timeout:60];
    (
      node["amenity"="restaurant"](12.8,77.4,13.2,77.8);
      node["amenity"="fast_food"](12.8,77.4,13.2,77.8);
      node["amenity"="cafe"](12.8,77.4,13.2,77.8);
    );
    out;
    """
    
    print("Downloading restaurant data from OpenStreetMap...")
    url = "http://overpass-api.de/api/interpreter"
    
    try:
        response = requests.post(url, data=overpass_query, timeout=120)
        data = response.json()
        
        restaurants = []
        for element in data.get('elements', []):
            if 'tags' in element:
                tags = element['tags']
                restaurants.append({
                    'name': tags.get('name', 'Unnamed'),
                    'lat': element['lat'],
                    'lng': element['lon'],
                    'cuisine': tags.get('cuisine', 'unknown'),
                    'amenity': tags.get('amenity', 'restaurant')
                })
        
        # Save to CSV
        df = pd.DataFrame(restaurants)
        df.to_csv('data/bangalore_restaurants.csv', index=False)
        
        print(f"Downloaded {len(restaurants)} restaurants")
        print("Saved to data/bangalore_restaurants.csv")
        
        return len(restaurants)
        
    except Exception as e:
        print(f"Error downloading data: {e}")
        return 0

if __name__ == "__main__":
    count = download_bangalore_restaurants()
    if count > 0:
        print("Data download complete!")
    else:
        print("Data download failed. Check your internet connection.")