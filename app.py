from flask import Flask, request, jsonify, render_template
import osmnx as ox
from osmnx import distance
from algo import a_star, uniform_cost_search
import requests
import math

app = Flask(__name__)

G = ox.graph_from_place("Ho Chi Minh City, Vietnam", network_type='drive')
distance.add_edge_lengths(G)

def load_charging_stations(filename="charging.txt"):
    stations = []
    with open(filename, 'r') as f:
        for line in f:
            lat_str, lon_str = line.strip().split()
            lat = float(lat_str)
            lon = float(lon_str)
            stations.append({
                "lat": lat,
                "lon": lon
            })

    return stations

charging = load_charging_stations()
charging_nodes = {
    ox.distance.nearest_nodes(G, station["lon"], station["lat"])
    for station in charging
}

def geocode_address(address):
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": address,
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "TTNT/1.0"
    }

    response = requests.get(url, params=params, headers=headers)
    data = response.json()
    if data:
        lat = float(data[0]["lat"])
        lon = float(data[0]["lon"])
        return lat, lon
    return None

def haversine_distance(lat1, lon1, lat2, lon2):
    """Tính khoảng cách giữa 2 điểm dùng Haversine formula (km)"""
    R = 6371  # Bán kính trái đất (km)
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def calculate_route_distance(route, G):
    """Tính tổng khoảng cách của route (meters)"""
    if len(route) < 2:
        return 0
    
    total = 0
    for i in range(len(route) - 1):
        node1 = route[i][0]
        node2 = route[i+1][0]
        
        try:
            # Tính từ coordinates
            lat1, lon1 = G.nodes[node1]['y'], G.nodes[node1]['x']
            lat2, lon2 = G.nodes[node2]['y'], G.nodes[node2]['x']
            dist_km = haversine_distance(lat1, lon1, lat2, lon2)
            total += dist_km * 1000  # Convert to meters
        except:
            total += 1000  # Default 1km nếu lỗi
    
    return total

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/a_star', methods=['POST'])
def aStar():
    data = request.get_json()
    lat1, lon1 = data['start']
    lat2, lon2 = data['end']
    
    # Lấy thông số xe và ưu tiên từ request
    energy_consumption = float(data.get('energy_consumption', 16.3))
    current_battery = float(data.get('current_battery', 100))
    battery_usage_ratio = float(data.get('battery_usage_ratio', 100))
    safe_battery = float(data.get('safe_battery', 20))
    preference = data.get('preference', 'distance')
    fast_track = data.get('fast_track', False)
    toll_station = data.get('toll_station', False)

    orig = ox.nearest_nodes(G, lon1, lat1)
    dest = ox.nearest_nodes(G, lon2, lat2)

    # Tính toán mức tiêu thụ theo thông số
    consumption_rate = energy_consumption / 100000

    route = a_star(
        G, orig, dest, 
        charging_stations=charging_nodes,
        max_battery=battery_usage_ratio,
        consumption_rate=consumption_rate,
        current_battery=current_battery,
        safe_battery=safe_battery,
        preference=preference
    )

    if route is None:
        return jsonify({'error': 'Không tìm được đường đi phù hợp'}), 404

    route_coords = [[G.nodes[n]['y'], G.nodes[n]['x']] for n, _, _ in route]
    
    # Tính toán thống kê
    charging_count = sum(1 for n, _, _ in route if n in charging_nodes)
    total_distance_m = calculate_route_distance(route, G)
    total_distance_km = total_distance_m / 1000
    
    return jsonify({
        'route': route_coords,
        'charging_count': charging_count,
        'total_distance': round(total_distance_km, 2),
        'energy_needed': round(total_distance_km * energy_consumption / 100, 2)
    })


@app.route('/ucs', methods=['POST'])
def ucs():
    data = request.get_json()
    lat1, lon1 = data['start']
    lat2, lon2 = data['end']
    
    # Lấy thông số xe và ưu tiên từ request
    energy_consumption = float(data.get('energy_consumption', 16.3))
    current_battery = float(data.get('current_battery', 100))
    battery_usage_ratio = float(data.get('battery_usage_ratio', 100))
    safe_battery = float(data.get('safe_battery', 20))
    preference = data.get('preference', 'distance')
    fast_track = data.get('fast_track', False)
    toll_station = data.get('toll_station', False)

    orig = ox.nearest_nodes(G, lon1, lat1)
    dest = ox.nearest_nodes(G, lon2, lat2)

    # Tính toán mức tiêu thụ theo thông số
    consumption_rate = energy_consumption / 100000

    route = uniform_cost_search(
        G, orig, dest, 
        charging_stations=charging_nodes,
        max_battery=battery_usage_ratio,
        consumption_rate=consumption_rate,
        current_battery=current_battery,
        safe_battery=safe_battery,
        preference=preference
    )

    if route is None:
        return jsonify({'error': 'Không tìm được đường đi phù hợp'}), 404

    route_coords = [[G.nodes[n]['y'], G.nodes[n]['x']] for n, _, _ in route]
    
    # Tính toán thống kê
    charging_count = sum(1 for n, _, _ in route if n in charging_nodes)
    total_distance_m = calculate_route_distance(route, G)
    total_distance_km = total_distance_m / 1000
    
    return jsonify({
        'route': route_coords,
        'charging_count': charging_count,
        'total_distance': round(total_distance_km, 2),
        'energy_needed': round(total_distance_km * energy_consumption / 100, 2)
    })

@app.route('/geocode', methods=['POST'])
def geocode():
    data = request.get_json()
    address = data['address']
    coords = geocode_address(address)
    if coords:
        return jsonify({"lat": coords[0], "lon": coords[1]})
    else:
        return jsonify({"error": "Không tìm thấy địa chỉ"}), 404

@app.route('/charging', methods=['GET'])
def load_charging():
    return jsonify(charging)

if __name__ == '__main__':
    app.run(debug=True)
