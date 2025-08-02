import subprocess
from geopy.geocoders import Nominatim
import folium
import networkx as nx
from pyvis.network import Network
import socket
from folium import plugins
import requests


def perform_traceroute(host: str):
    output = subprocess.check_output(["traceroute", "-m", "20", "-w", "2", host], stderr=subprocess.STDOUT).decode()
    hops = []
    for line in output.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2:
            ip = parts[1].strip("()")
            hostname = socket.getfqdn(ip)
            hops.append({
                "ip": ip,
                "hostname": hostname,
                "lat": None,
                "lon": None
            })
    return hops


def geo_resolve(hops):
    for hop in hops:
        try:
            res = requests.get(f"http://ip-api.com/json/{hop['ip']}?fields=status,lat,lon,message", timeout=5)
            data = res.json()
            if data["status"] == "success":
                hop["lat"], hop["lon"] = data["lat"], data["lon"]
            else:
                hop["lat"], hop["lon"] = None, None
        except:
            hop["lat"], hop["lon"] = None, None
    return hops


def generate_folium_map(hops):
    fmap = folium.Map(zoom_start=2)
    prev = None
    bounds = []

    for i, hop in enumerate(hops):
        lat = hop.get("lat")
        lon = hop.get("lon")
        if lat is not None and lon is not None:
            label = f"{i+1}. {hop['hostname']} ({hop['ip']})"
            # Choose icon color
            if i == 0:
                color = "green"
            elif i == len(hops) - 1:
                color = "red"
            else:
                color = "blue"

            # Add marker with number
            folium.Marker(
                location=(lat, lon),
                tooltip=label,
                popup=label,
                icon=folium.Icon(color=color, icon="info-sign")
            ).add_to(fmap)

            # Save for fitting bounds later
            bounds.append((lat, lon))

            # Draw line from previous hop
            if prev:
                folium.PolyLine(
                    locations=[(prev["lat"], prev["lon"]), (lat, lon)],
                    color="blue",
                    weight=2,
                    opacity=0.6
                ).add_to(fmap)

            prev = hop

    # Fit map to all hop points
    if bounds:
        fmap.fit_bounds(bounds)

    return fmap


def generate_network_graph(hops):
    G = nx.DiGraph()
    for i, hop in enumerate(hops):
        label = f"{i+1}. {hop['hostname']} ({hop['ip']})"
        G.add_node(label)
        if i > 0:
            prev = f"{i}. {hops[i-1]['hostname']} ({hops[i-1]['ip']})"
            G.add_edge(prev, label)
    net = Network(height="500px", width="100%", notebook=False)
    net.from_nx(G)
    net.save_graph("templates/network.html")
