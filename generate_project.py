import os
from zipfile import ZipFile

project_root = "traceroute_visualizer"
os.makedirs(os.path.join(project_root, "templates"), exist_ok=True)

files = {
    "Dockerfile": '''FROM python:3.10-slim
RUN apt-get update && apt-get install -y traceroute net-tools iputils-ping \\
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
''',

    "docker-compose.yml": '''version: "3"
services:
  backend:
    build: .
    command: uvicorn backend:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
  frontend:
    build: .
    command: streamlit run app.py --server.port 8501 --server.address 0.0.0.0
    ports:
      - "8501:8501"
    depends_on:
      - backend
''',

    "requirements.txt": '''streamlit
folium
scapy
networkx
pyvis
geopy
fastapi
uvicorn
requests
''',

    "app.py": '''import streamlit as st
import requests
from traceroute_utils import generate_folium_map, generate_network_graph
import streamlit.components.v1 as components

st.title("Traceroute Visualizer 🌍")

host = st.text_input("Enter a destination (domain or IP)", "google.com")

if st.button("Run Traceroute"):
    with st.spinner("Tracing..."):
        res = requests.get(f"http://backend:8000/traceroute/{host}")
        hops = res.json()
        st.success(f"Found {len(hops)} hops.")
        st.subheader("🌍 Geographic View")
        fmap = generate_folium_map(hops)
        fmap.save("map.html")
        with open("map.html", "r", encoding="utf-8") as f:
            components.html(f.read(), height=600)
        st.subheader("📡 Topological View")
        generate_network_graph(hops)
        with open("templates/network.html", "r", encoding="utf-8") as f:
            components.html(f.read(), height=600)
''',

    "backend.py": '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from traceroute_utils import perform_traceroute, geo_resolve

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/traceroute/{host}")
def traceroute(host: str):
    hops = perform_traceroute(host)
    hops = geo_resolve(hops)
    return hops
''',

    "traceroute_utils.py": '''import subprocess
from geopy.geocoders import Nominatim
import folium
import networkx as nx
from pyvis.network import Network
import socket

def perform_traceroute(host: str):
    output = subprocess.check_output(["traceroute", host], stderr=subprocess.STDOUT).decode()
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
    geo = Nominatim(user_agent="traceroute-map")
    for hop in hops:
        try:
            location = geo.geocode(hop['ip'], timeout=10)
            if location:
                hop['lat'], hop['lon'] = location.latitude, location.longitude
        except:
            pass
    return hops

def generate_folium_map(hops):
    fmap = folium.Map(location=[0, 0], zoom_start=2)
    prev = None
    for hop in hops:
        if hop["lat"] and hop["lon"]:
            folium.Marker(location=(hop["lat"], hop["lon"]),
                          tooltip=hop["hostname"]).add_to(fmap)
            if prev:
                folium.PolyLine(locations=[(prev["lat"], prev["lon"]),
                                           (hop["lat"], hop["lon"])], color="blue").add_to(fmap)
            prev = hop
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
''',

    "templates/network.html": "<!-- Placeholder for pyvis output -->"
}

# 🛠️ Write all files with UTF-8 encoding
for filename, content in files.items():
    path = os.path.join(project_root, filename)
    if "templates" in filename:
        path = os.path.join(project_root, "templates", os.path.basename(filename))
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

# 📦 Create the zip archive
zip_path = f"{project_root}.zip"
with ZipFile(zip_path, "w") as zipf:
    for foldername, subfolders, filenames in os.walk(project_root):
        for filename in filenames:
            file_path = os.path.join(foldername, filename)
            arcname = os.path.relpath(file_path, project_root)
            zipf.write(file_path, arcname=arcname)

print(f"✅ Project zipped as {zip_path}")
