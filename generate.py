import json
import os
import sys
import math

def find_lowest_scores(filename="Data/data.json"):
    """
    Reads all locations from Data/data.json, finds the 50 with the lowest scores,
    and outputs them to Generated/data-out.json in the Russia Roads.json format.
    """
    data_file = "Data/" +filename
    output_dir = "Generated"
    output_file = os.path.join(output_dir, "out-" +filename.split('/')[-1])

    if not os.path.exists(data_file):
        print(f"Error: {data_file} not found")
        return

    # Read the data
    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for item in data:
        item['decayed_score'] = item.get('score', 0) - math.log2(1 + item.get('delta', 0))

    # Sort by score - log2(1 + delta) to prioritize low scores with low deltas
    sorted_data = sorted(data, key=lambda x: x.get('decayed_score', float('inf'))) 

    # Take the 50 locations with lowest scores
    lowest_50 = sorted_data[:50]

    # Transform to Russia Roads.json format
    output_data = {
        "name": "Lowest Scores",
        "customCoordinates": []
    }

    for item in lowest_50:
        coord = {
            "lat": item.get('lat'),
            "lng": item.get('lng'),
            "heading": item.get('heading', 0),
            "pitch": 0,
            "zoom": 0,
            "panoId": None,
            "countryCode": None,
            "stateCode": None
        }
        output_data["customCoordinates"].append(coord)
        print(f"Added location: lat={coord['lat']:.3f}, lng={coord['lng']:.3f}, score={item.get('score', 0):.3f}, delta={item.get('delta', 0):.3f}, decayed_score={item.get('decayed_score', 0):.3f}")

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Write to output file
    with open(output_file, 'w+', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2)

    print(f"Successfully created {output_file} with {len(output_data['customCoordinates'])} locations")

if __name__ == "__main__":
    if sys.argv[1:]:
        output_filename = sys.argv[1]
    else:
        exit("Usage: python generate.py [output_filename] (not including .json extension)")
    find_lowest_scores(output_filename + ".json")
