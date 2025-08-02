import streamlit as st
import requests
from traceroute_utils import generate_folium_map, generate_network_graph
import streamlit.components.v1 as components

st.set_page_config(layout="wide")
st.title("Traceroute Visualizer 🌍")

host = st.text_input("Enter a destination (domain or IP)", "google.com")

if st.button("Run Traceroute"):
    with st.spinner("Tracing..."):
        try:
            res = requests.get(f"http://backend:8000/traceroute/{host}", timeout=30)
            res.raise_for_status()
            hops = res.json()
        except Exception as e:
            st.error(f"Failed to perform traceroute: {e}")
            hops = []

    if hops:
        st.success(f"Found {len(hops)} hops.")

        # Hops Table
        st.subheader("📋 Traceroute Hops Table")
        hop_data = []
        for i, hop in enumerate(hops):
            hop_data.append({
                "Hop": i + 1,
                "IP": hop["ip"],
                "Hostname": hop["hostname"],
                "Latitude": hop.get("lat"),
                "Longitude": hop.get("lon")
            })
        st.dataframe(hop_data, use_container_width=True)

        # Geographic Map
        st.subheader("🌍 Geographic View")
        fmap = generate_folium_map(hops)
        fmap.save("map.html")
        with open("map.html", "r", encoding="utf-8") as f:
            components.html(f.read(), height=600)

        # Topological Graph
        st.subheader("📡 Topological View")
        generate_network_graph(hops)
        with open("templates/network.html", "r", encoding="utf-8") as f:
            components.html(f.read(), height=600)

    else:
        st.warning("No hops found or traceroute failed.")
