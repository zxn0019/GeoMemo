# GeoMemo - Geolocation Data Management

This project provides tools to manage and process geolocation data from Geoguessr games and mapmaking results.

## Project Structure

- **Data/** - Contains input data files (`data.json`)
- **Generated/** - Output directory for generated files
- **Result_Geoguessr/** - Place Geoguessr result JSON files here
- **Result_MapMaking/** - Place MapMaking result JSON files here

## Scripts

### 1. generate.py

Generates a curated list of locations from your data based on score decay algorithm.

**Purpose:**
- Reads all locations from `Data/data.json`
- Finds the 50 locations with the lowest "decayed scores"
- Outputs them in Russia Roads.json format for use in custom Geoguessr routes

**Decayed Score Algorithm:**
The script calculates: `decayed_score = score - log₂(1 + delta)`
- This prioritizes locations with low scores
- Accounts for time decay (delta) to avoid revisiting old locations too frequently

**Usage:**
```bash
python generate.py <output_name>
```

**Example:**
```bash
python generate.py route_2026
```

This creates `Generated/out-route_2026.json` containing 50 locations in the following format:
```json
{
  "name": "Lowest Scores",
  "customCoordinates": [
    {
      "lat": 55.123,
      "lng": 37.456,
      "heading": 180,
      "pitch": 0,
      "zoom": 0,
      "panoId": null,
      "countryCode": null,
      "stateCode": null
    }
  ]
}
```

---

### 2. process_geoguessr.py

Processes Geoguessr game results and updates your location database.

**Purpose:**
- Reads Geoguessr result files from `Result_Geoguessr/` folder
- Extracts round data (coordinates and scores)
- Updates matching locations in `Data/data.json`
- Tracks score improvements and time deltas

**What it Does:**
1. For each Geoguessr result, finds the matching location in your database (within 0.001 lat/lng tolerance)
2. If the round score > 4000:
   - Increases the location's score by `(roundScore - 4000) / 1000`
   - Caps the score at 5.0
   - Records the startTime if it's the first encounter
3. If score ≤ 4000:
   - Halves the existing delta value (reduces time decay)
4. Tracks time between revisits in the `delta` field (in days)

**Input Format:**
Geoguessr result files should be named: `geoguessr-result-<id>.json`
- Files are processed in order of game ID (lowest to highest)
- Expected JSON structure:
```json
{
  "rounds": [
    { "lat": 55.123, "lng": 37.456, "startTime": "2026-06-10T04:05:20.3310000Z" }
  ],
  "player": {
    "guesses": [
      { "roundScoreInPoints": 4500 }
    ]
  }
}
```

**Usage:**
```bash
python process_geoguessr.py <data_filename>
```

**Example:**
```bash
python process_geoguessr.py data
```

This processes all files in `Result_Geoguessr/` and updates `Data/data.json`

**Important:** Place your Geoguessr result JSON files in the `Result_Geoguessr/` folder with naming pattern `geoguessr-result-<id>.json`

---

### 3. process_mapmaking.py

Processes mapmaking JSON files and adds new locations to your database.

**Purpose:**
- Reads JSON files from `Result_MapMaking/` folder
- Extracts coordinates and heading information
- Appends them to `Data/data.json` with default score/delta values
- Prevents duplicate locations (checks within 0.001 lat/lng tolerance)

**What it Does:**
1. Reads all JSON files from `Result_MapMaking/` folder
2. Handles two JSON formats:
   - Objects with a `customCoordinates` field
   - Plain arrays of coordinates
3. For each coordinate:
   - Checks if it's a duplicate (within 0.001 threshold)
   - Adds it to the database with `score: 0.0` and `delta: 0.0`
4. Saves the updated data back to the specified file

**Input Format:**
Supports both formats:

**Format 1 - Object with customCoordinates:**
```json
{
  "name": "My Route",
  "customCoordinates": [
    { "lat": 55.123, "lng": 37.456, "heading": 180 }
  ]
}
```

**Format 2 - Direct array:**
```json
[
  { "lat": 55.123, "lng": 37.456, "heading": 180 }
]
```

**Usage:**
```bash
python process_mapmaking.py <data_filename>
```

**Example:**
```bash
python process_mapmaking.py data
```

This processes all files in `Result_MapMaking/` and appends to `Data/data.json`

**Important:** Place your MapMaking JSON files in the `Result_MapMaking/` folder

---

## Typical Workflow

1. **Create initial data** (MapMaking):
   ```bash
   python process_mapmaking.py initial_locations
   ```
   Place your initial location JSON files in `Result_MapMaking/`

2. **Play Geoguessr games** and export the results

3. **Update scores** from your Geoguessr games:
   ```bash
   python process_geoguessr.py initial_locations
   ```
   Place your Geoguessr result files in `Result_Geoguessr/`

4. **Generate next route** with the best learning locations:
   ```bash
   python generate.py route_2026_06_10
   ```
   Output goes to `Generated/out-route_2026_06_10.json`

5. **Repeat** - Play the new route and process results again

---

## Data Format

**Data files** (Data/data.json) use the following structure:
```json
[
  {
    "lat": 55.123,
    "lng": 37.456,
    "heading": 180,
    "score": 3.5,
    "delta": 15.2,
    "startTime": 1717963520000
  }
]
```

- **lat/lng**: Geographic coordinates
- **heading**: Direction in degrees (0-360)
- **score**: Location proficiency (0.0-5.0)
- **delta**: Days since last visit
- **startTime**: Unix timestamp in milliseconds (milliseconds since epoch)

---

## Folder Organization

```
.
├── Data/
│   └── data.json              # Your location database
├── Generated/
│   └── out-*.json             # Generated routes (output)
├── Result_Geoguessr/
│   ├── geoguessr-result-1.json
│   ├── geoguessr-result-2.json
│   └── ...
├── Result_MapMaking/
│   ├── locations-1.json
│   ├── locations-2.json
│   └── ...
├── generate.py
├── process_geoguessr.py
├── process_mapmaking.py
└── README.md
```

---

## Notes

- All scripts require Python 3.6+
- No external dependencies required (uses only standard library)
- Always back up your `Data/data.json` before running scripts
- Geoguessr results are processed in order of game ID
- MapMaking results are processed in any order from all JSON files in the folder
