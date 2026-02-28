import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from math import radians, cos, sin, sqrt, atan2

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Rural Bus Tracking System", layout="wide")
st.markdown("<h1 style='text-align:center; color:#1E90FF;'>🚌 Rural Bus Tracker</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:gray;'>See live bus locations and estimated arrival times.</p>", unsafe_allow_html=True)

# -----------------------------
# CONSTANTS
# -----------------------------
AVERAGE_SPEED = 40  # km/h

# -----------------------------
# LOAD BUS DATA
# -----------------------------
try:
    bus_df = pd.read_csv("buses_locations.csv")
    bus_df.columns = [c.strip().lower() for c in bus_df.columns]
    buses = bus_df.values.tolist()
except FileNotFoundError:
    st.warning("No live bus data found. Showing sample data.")
    buses = [
        [1, "KA-01-101", 13.070, 77.790, "2026-02-28 12:00"],
        [2, "KA-02-202", 12.980, 77.750, "2026-02-28 12:05"]
    ]

# -----------------------------
# HAVERSINE FUNCTION
# -----------------------------
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2*atan2(sqrt(a), sqrt(1-a))
    return R*c

# -----------------------------
# LOCATION SELECTION
# -----------------------------
st.markdown("### 📍 Select Your Location")
location_data = {
    "Karnataka": {"Bangalore": (12.9716, 77.5946), "Hoskote": (13.0707, 77.7981), "Angondhalli": (13.0100, 77.7600)}
}
state = st.selectbox("State", list(location_data.keys()))
city = st.selectbox("City / Village", list(location_data[state].keys()))
user_lat, user_lon = location_data[state][city]
st.success(f"Your selected location: {city}, {state}")

# -----------------------------
# CREATE MAP
# -----------------------------
m = folium.Map(location=[user_lat, user_lon], zoom_start=12)
all_coords = [[user_lat, user_lon]]
folium.Marker([user_lat, user_lon], tooltip="You are here", icon=folium.Icon(color="red")).add_to(m)

# -----------------------------
# CALCULATE ETA AND STATUS
# -----------------------------
bus_info_cards = []
for bus in buses:
    bus_lat, bus_lon = float(bus[2]), float(bus[3])
    all_coords.append([bus_lat, bus_lon])
    
    distance = calculate_distance(bus_lat, bus_lon, user_lat, user_lon)
    eta_minutes = (distance / AVERAGE_SPEED) * 60

    if distance > 10:
        status = "🚌 On the way"
        color = "#3498db"  # blue
    elif 3 < distance <= 10:
        status = "🚍 Coming"
        color = "#f39c12"  # orange
    elif 0.1 < distance <= 3:
        status = "⏰ Arriving soon"
        color = "#27ae60"  # green
    else:
        status = "✅ Arrived / Leaving"
        color = "#e74c3c"  # red

    eta_display = f"{int(eta_minutes//60)} hr {int(eta_minutes%60)} min" if eta_minutes>=60 else f"{round(eta_minutes,1)} min"

    # Bus marker
    folium.Marker([bus_lat, bus_lon],
                  tooltip=f"{bus[1]} - {status}",
                  icon=folium.Icon(color="blue", icon="info-sign")).add_to(m)

    # Prepare card info
    bus_info_cards.append((bus[1], distance, eta_display, status, color))

# Fit map to all markers
m.fit_bounds(all_coords)
st_folium(m, width=900, height=500)

# -----------------------------
# DISPLAY BUS INFO CARDS
# -----------------------------
st.markdown("### 🕒 Bus Status & ETA")
cols = st.columns(len(bus_info_cards))
for idx, (bus_no, distance, eta, status, color) in enumerate(bus_info_cards):
    with cols[idx]:
        st.markdown(f"""
        <div style='border-radius:10px; background-color:{color}; color:white; padding:10px; text-align:center;'>
            <h3>{bus_no}</h3>
            <p><b>Status:</b> {status}</p>
            <p><b>Distance:</b> {round(distance,2)} km</p>
            <p><b>ETA:</b> {eta}</p>
        </div>
        """, unsafe_allow_html=True)