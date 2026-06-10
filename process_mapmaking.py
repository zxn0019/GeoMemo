import json
import os
from pathlib import Path
import sys

def is_duplicate_location(new_coord, existing_data, threshold=0.001):
    """
    Check if a coordinate is a duplicate based on latitude and longitude proximity.
    Returns True if a location within threshold (0.001) exists in existing_data.
    """
    new_lat = new_coord.get("lat")
    new_lng = new_coord.get("lng")
    
    if new_lat is None or new_lng is None:
        return False
    
    for entry in existing_data:
        existing_lat = entry.get("lat")
        existing_lng = entry.get("lng")
        
        if existing_lat is None or existing_lng is None:
            continue
        
        # Check if both lat and lng are within threshold
        if abs(new_lat - existing_lat) <= threshold and abs(new_lng - existing_lng) <= threshold:
            return True
    
    return False

def process_mapmaking_results(output_file="data.json"):
    """
    Read JSON files from Result_MapMaking folder and append to specified output file.
    Defaults delta and score to 0.0 for each coordinate.
    
    Args:
        output_file: Output filename (default: "data.json")
    """
    
    # Define paths
    result_folder = Path("Result_MapMaking")
    data_file = Path("Data") / output_file
    
    # Load existing data or start with empty list
    if data_file.exists():
        with open(data_file, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
    else:
        all_data = []
    
    # Process each JSON file in Result_MapMaking folder
    if result_folder.exists():
        for json_file in result_folder.glob("*.json"):
            with open(json_file, 'r', encoding='utf-8') as f:
                file_data = json.load(f)
            
            # Handle both single object with customCoordinates and plain array formats
            coordinates = []
            
            if isinstance(file_data, dict):
                # If it's a dict with customCoordinates field
                if "customCoordinates" in file_data:
                    coordinates = file_data["customCoordinates"]
            elif isinstance(file_data, list):
                # If it's already a list of coordinates
                coordinates = file_data
            
            # Extract required fields and add score/delta defaults
            for coord in coordinates:
                # Check for duplicates before appending
                if is_duplicate_location(coord, all_data):
                    print(f"Skipping duplicate location: lat={coord.get('lat')}, lng={coord.get('lng')}")
                    continue
                
                entry = {
                    "lat": coord.get("lat"),
                    "lng": coord.get("lng"),
                    "heading": coord.get("heading"),
                    "score": 0.0,
                    "delta": 0.0
                }
                all_data.append(entry)
    
    # Write updated data back to file
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, indent=4)
    
    print(f"Processed {len(all_data)} total entries to {data_file}")

if __name__ == "__main__":
    if sys.argv[1:]:
        output_filename = sys.argv[1]
    else:
        exit("Usage: python process_mapmaking.py [output_filename] (not including .json extension)")
    # Call with custom filename or use default
    process_mapmaking_results(output_filename + ".json")
