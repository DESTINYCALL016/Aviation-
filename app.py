import streamlit as st
from auth import require_auth, logout
from styles import apply_aviation_theme
import data_utils

# 1. Page Config (Must be the very first Streamlit command)
st.set_page_config(
    page_title="Aviation Intelligence Platform",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Apply Custom UI
apply_aviation_theme()

# 3. Enforce Authentication
require_auth()

# 4. Sidebar Navigation
# st.sidebar.image("assets/airline_logo.png", use_column_width=True) # Ensure you place a logo here
st.sidebar.title(f"Welcome, {st.session_state.get('username', 'User')}")

menu = [
    "🏠 Executive Summary",
    "✈️ Airline Operations",
    "📍 Route & Network Planning",
    "🏢 Airport Operations",
    "🌦️ Weather & ML Prediction"
]

choice = st.sidebar.radio("Navigation Menu", menu)

st.sidebar.markdown("---")
if st.sidebar.button("Log Out", use_container_width=True):
    logout()

# 5. Data Orchestration
try:
    # Use the new merging loader
    data = data_utils.load_and_merge_raw_data()
except Exception as e:
    st.error(f"Data Pipeline Error: {e}")
    st.stop()

# 6. Page Routing Logic
if choice == "🏠 Executive Summary":
    # This calls the code in pages/01_Executive.py
    import pages.pg01_Executive as executive
    executive.show_dashboard(data)

elif choice == "✈️ Airline Operations":
    import pages.pg02_Airline as airline
    airline.show_dashboard(data)

elif choice == "📍 Route & Network Planning":
    import pages.pg03_Route as route
    route.show_dashboard(data)

elif choice == "🏢 Airport Operations":
    import pages.pg04_Airport as airport
    airport.show_dashboard(data)

elif choice == "🌦️ Weather & ML Prediction":
    import pages.pg05_Weather as weather
    weather.show_dashboard(data)
    