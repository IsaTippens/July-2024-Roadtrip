import json

def create_roadtrip_map(json_file, output_html):
    print(f"Loading data from {json_file}...")
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    points = []
    visits = []

    # Parse the Semantic Location History format
    for obj in data.get('timelineObjects', []):
        
        # 1. Extract Places Visited (Stops)
        if 'placeVisit' in obj:
            loc = obj['placeVisit'].get('location', {})
            lat = loc.get('latitudeE7')
            lon = loc.get('longitudeE7')
            name = loc.get('name', loc.get('address', 'Unknown Place'))
            
            duration = obj['placeVisit'].get('duration', {})
            start_time = duration.get('startTimestamp', 'Unknown Time')

            if lat and lon:
                lat = lat / 1e7
                lon = lon / 1e7
                visits.append({
                    'lat': lat,
                    'lon': lon,
                    'name': name,
                    'time': start_time
                })
                points.append([lat, lon])

        # 2. Extract Journey Segments (The Drive)
        elif 'activitySegment' in obj:
            seg = obj['activitySegment']
            
            # Use specific waypoints if Google saved the exact driving path
            if 'waypointPath' in seg and 'waypoints' in seg['waypointPath']:
                for wp in seg['waypointPath']['waypoints']:
                    w_lat = wp.get('latE7')
                    w_lon = wp.get('lngE7')
                    if w_lat and w_lon:
                        points.append([w_lat / 1e7, w_lon / 1e7])
            else:
                # Fallback to straight lines between start and end locations
                start = seg.get('startLocation', {})
                end = seg.get('endLocation', {})
                
                if start.get('latitudeE7') and start.get('longitudeE7'):
                    points.append([start.get('latitudeE7') / 1e7, start.get('longitudeE7') / 1e7])
                if end.get('latitudeE7') and end.get('longitudeE7'):
                    points.append([end.get('latitudeE7') / 1e7, end.get('longitudeE7') / 1e7])

    if not points:
        print("No location data found in the file!")
        return

    # Generate the Interactive HTML File
    print(f"Found {len(points)} route coordinates and {len(visits)} stops. Generating map...")
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>July Road Trip Map</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        html, body, #map {{ height: 100%; margin: 0; padding: 0; font-family: sans-serif; }}
    </style>
</head>
<body>
    <div id="map"></div>
    <script>
        var map = L.map('map').setView([{points[0][0]}, {points[0][1]}], 10);

        // Add a clean, light map theme
        L.tileLayer('https://{{s}}.basemaps.cartocdn.com/light_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
            maxZoom: 19,
            attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
        }}).addTo(map);

        // Draw the driving route
        var routePoints = {json.dumps(points)};
        var polyline = L.polyline(routePoints, {{color: '#0066ff', weight: 4, opacity: 0.8}}).addTo(map);
        
        // Auto-zoom the map to fit the whole road trip
        map.fitBounds(polyline.getBounds());

        // Drop markers for places visited
        var visits = {json.dumps(visits)};
        visits.forEach(function(visit) {{
            var popupContent = "<b>" + visit.name + "</b><br>Arrived: " + new Date(visit.time).toLocaleString();
            L.marker([visit.lat, visit.lon]).addTo(map).bindPopup(popupContent);
        }});
    </script>
</body>
</html>"""

    with open(output_html, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Success! Open '{output_html}' in your browser to view your trip.")

# Run the generator
create_roadtrip_map('2024_JULY.json', 'roadtrip_map.html')