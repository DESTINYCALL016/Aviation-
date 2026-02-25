import os

# --- DIRECTORY PATHS ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# --- DATA SOURCE PATHS (Relational Structure) ---
AIRLINES_PATH = os.path.join(DATA_DIR, "airlines.csv")
AIRPORTS_PATH = os.path.join(DATA_DIR, "airports.csv")
DELAYS_PATH = os.path.join(DATA_DIR, "delays.csv")
FLIGHTS_PATH = os.path.join(DATA_DIR, "merge_flights.csv")
ROUTES_PATH = os.path.join(DATA_DIR, "routes.csv")
WEATHER_PATH = os.path.join(DATA_DIR, "weathers.csv")

# --- MODEL ARTIFACT PATHS ---
MODEL_CLASS_PATH = os.path.join(MODEL_DIR, "delay_classifier.pkl")
MODEL_REG_PATH = os.path.join(MODEL_DIR, "delay_regressor.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
FEATURES_PATH = os.path.join(MODEL_DIR, "feature_names.pkl")

# --- UI THEME: AVIATION BLUE ---
THEME = {
    "deep_navy": "#001F3F",   # Primary headers, sidebars
    "steel_blue": "#4682B4",  # KPI accents, primary charts
    "sky_blue": "#87CEEB",    # Secondary charts, highlights
    "ice_blue": "#F0F8FF",    # Background
    "white": "#FFFFFF",       # Cards
    "alert_red": "#E63946"    # Used strictly for severe risk/delay flags
}

# --- BUSINESS LOGIC CONSTANTS ---
SEVERE_DELAY_THRESHOLD_MINS = 45
ON_TIME_THRESHOLD_MINS = 15 # U.S. DOT Standard
