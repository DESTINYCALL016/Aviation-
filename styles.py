import streamlit as st
from config import THEME

def apply_aviation_theme():
    st.markdown(f"""
    <style>
    /* Global Background */
    .stApp {{
        background-color: {THEME['ice_blue']};
    }}
    
    /* Sidebar Overrides */
    [data-testid="stSidebar"] {{
        background-color: {THEME['deep_navy']};
    }}
    [data-testid="stSidebar"] * {{
        color: {THEME['white']} !important;
    }}
    
    /* Typography */
    h1, h2, h3, h4 {{
        color: {THEME['deep_navy']};
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-weight: 600;
    }}
    
    /* Custom KPI Metric Styling */
    [data-testid="stMetricValue"] {{
        color: {THEME['deep_navy']};
        font-size: 1.8rem !important;
        font-weight: 700;
    }}
    [data-testid="stMetricLabel"] {{
        color: {THEME['steel_blue']};
        font-size: 1rem !important;
        font-weight: 600;
    }}
    
    /* Card Container Hack for DataFrames and Metrics */
    div[data-testid="metric-container"] {{
        background-color: {THEME['white']};
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid {THEME['steel_blue']};
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }}
    </style>
    """, unsafe_allow_html=True)