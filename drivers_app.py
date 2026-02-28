import streamlit as st
import pandas as pd
from datetime import datetime
import folium
from streamlit_folium import st_folium

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Bus Driver Location Sharing", layout="wide")
st.markdown("<h1 style='text-align:center; color: #1E90FF;'>🚌 Bus Driver Live Tracker</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align:center; color:gray;'>Click your current location on the map. Fill Bus ID & Number.</p>", 
    unsafe_allow_html=True
)

# -----------------------------
# BUS DETAILS INPUT
# -----------------------------
st.markdown("### 📝 Bus Details")
col1, col2 = st.columns(2)
with col1:
    bus_id = st.text_input("Bus ID (unique number)")
with col2:
    bus_number = st.text_input("Bus Number (e.g., KA-01-101)")

# Update interval
update_interval = st.slider("Update interval (seconds, optional)", min_value=5, max_value=60, value=10)

# -----------------------------
# MAP FOR LOCATION SELECTION
# -----------------------------
st.markdown("### 📍 Select Your Current Location on the Map")
default_lat, default_lon = 12.9716, 77.5946
m = folium.Map(location=[default_lat, default_lon], zoom_start=12)
st.write("Click on your current location below:")
clicked = st_folium(m, width=700, height=500)

# -----------------------------
# HANDLE CLICKED LOCATION
# -----------------------------
if clicked and clicked["last_clicked"]:
    latitude = clicked["last_clicked"]["lat"]
    longitude = clicked["last_clicked"]["lng"]
    st.success(f"📌 Selected location: {latitude:.6f}, {longitude:.6f}")

    st.markdown("---")
    st.markdown("### 🚀 Update Location")
    if st.button("Update Location Now", key="update_btn"):
        if bus_id.strip() == "" or bus_number.strip() == "":
            st.error("⚠️ Please fill Bus ID and Bus Number before updating.")
        else:
            new_data = {
                "id": bus_id.strip(),
                "bus_number": bus_number.strip(),
                "latitude": latitude,
                "longitude": longitude,
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            try:
                bus_df = pd.read_csv("buses_locations.csv")
                bus_df.columns = [c.strip().lower() for c in bus_df.columns]

                if bus_id.strip() in bus_df["id"].astype(str).values:
                    bus_df.loc[bus_df["id"].astype(str) == bus_id.strip(),
                               ["bus_number", "latitude", "longitude", "last_updated"]] = \
                        [bus_number.strip(), latitude, longitude, new_data["last_updated"]]
                else:
                    bus_df = pd.concat([bus_df, pd.DataFrame([new_data])], ignore_index=True)
            except FileNotFoundError:
                bus_df = pd.DataFrame([new_data])

            bus_df.to_csv("buses_locations.csv", index=False)
            st.success("✅ Location updated successfully!")
            st.balloons()  # fun animation 🎉