import json
from pathlib import Path
from datetime import datetime
import sys


def read_geoguessr_results():
    """
    Read all JSON files in Result_Geoguessr folder and extract round data.
    Files are processed in order of game ID (lowest to highest).
    
    Returns:
        list: List of dicts with keys 'lat', 'lng', 'score', and 'startTime'.
              Each dict represents one round from each game.
    """
    results = []
    geoguessr_dir = Path(__file__).parent / "Result_Geoguessr"
    
    if not geoguessr_dir.exists():
        print(f"Directory not found: {geoguessr_dir}")
        return results
    
    # Get all JSON files and sort by game ID (geoguessr-result-<id>.json)
    json_files = list(geoguessr_dir.glob("geoguessr-result-*.json"))
    json_files.sort(key=lambda f: int(f.stem.split('-')[-1]))
    
    # Iterate through all JSON files in order
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extract rounds and guesses
            rounds = data.get("rounds", [])
            guesses = data.get("player", {}).get("guesses", [])
            
            # Pair each round with its corresponding guess
            for i, (round_data, guess) in enumerate(zip(rounds, guesses)):
                actual_lat = round_data.get("lat")
                actual_lng = round_data.get("lng")
                score = guess.get("roundScoreInPoints", 0)
                start_time = round_data.get("startTime")
                
                # Convert startTime to milliseconds if present
                start_time_ms = None
                if start_time is not None:
                    # Parse ISO 8601 format: "2026-06-10T04:05:20.3310000Z"
                    iso_str = start_time.split('.')[0] 
                    dt = datetime.fromisoformat(iso_str)
                    start_time_ms = int(dt.timestamp() * 1000)
                
                if actual_lat is not None and actual_lng is not None:
                    results.append({
                        "lat": actual_lat,
                        "lng": actual_lng,
                        "score": score,
                        "startTime": start_time_ms
                    })
        
        except Exception as e:
            print(f"Error processing {json_file.name}: {e}")
    
    return results


def main(filename="Data/data.json"):
    """
    Main function: For each object in read_geoguessr_results(), find the matching point
    in Data/data.json (lat and lng within 0.001), increase its score by 1, and save back.
    """
    data_file = Path(__file__).parent / "Data" / filename
    
    # Load existing data from data.json
    if data_file.exists():
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    else:
        data = []
    
    # Get geoguessr results
    geoguessr_results = read_geoguessr_results()
    
    if not geoguessr_results:
        print("No geoguessr results found")
        return
    
    # For each geoguessr result, find matching point in data and update score
    for result in geoguessr_results:
        result_lat = result["lat"]
        result_lng = result["lng"]
        start_time = result.get("startTime")
        round_score = result.get("score", 0)
        delta_score = (round_score - 4000) / 1000.0 if round_score > 4000 else 0.0

        # Find matching point in data (within 0.001 tolerance)
        found = False
        for point in data:
            point_lat = point.get("lat")
            point_lng = point.get("lng")
            
            if point_lat is not None and point_lng is not None:
                if abs(point_lat - result_lat) <= 0.001 and abs(point_lng - result_lng) <= 0.001:
                    if delta_score > 0:
                        point["score"] = min(point.get("score", 0) + delta_score, 5.0)
                        if "startTime" not in point and start_time:
                            point["startTime"] = start_time
                        else:
                            current_delta = point.get("delta", 0.0)
                            point["delta"] = current_delta + (start_time - point["startTime"]) / 86400000.0  # Convert ms to days
                    else:
                        current_delta = point.get("delta", 0.0)
                        point["delta"] = current_delta / 2.0
                    found = True
                    break
        
        if not found:
            print(f"No matching point found for lat={result_lat}, lng={result_lng}")
    
    # Save updated data back to data.json
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Updated {len(data)} points in data.json")


if __name__ == "__main__":
    if sys.argv[1:]:
        output_filename = sys.argv[1]
    else:
        exit("Usage: python process_geoguessr.py [output_filename] (not including .json extension)")
    main(output_filename + ".json")
