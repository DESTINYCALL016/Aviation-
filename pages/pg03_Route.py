import streamlit as st
import pandas as pd
import plotly.express as px
import data_utils
from config import THEME

def show_dashboard(df):
    st.title("📍 Route & Network Planning")
    st.markdown("### Structural Risk & Network Fragility Analysis")

    # 1. Local Copy & Data Standardization
    # Fix: Prevent global mutation and standardize column naming
    route_base = df.copy()
    
    # 2. Calculate Weighted Route Risk
    # Fix: Ensure logic is calculated and explicitly sorted
    route_df = data_utils.calculate_route_risk_index(route_base)
    route_df = route_df.sort_values('route_risk_index', ascending=False)
    
    # 3. Network KPIs (Top Row)
    col1, col2, col3, col4 = st.columns(4)
    
    # KPI 1: Total Route Footprint
    col1.metric("Unique Routes", f"{len(route_df):,}")
    
    # KPI 2: High-Risk Count (Top 25th Percentile)
    risk_threshold = route_df['route_risk_index'].quantile(0.75)
    high_risk_count = (route_df['route_risk_index'] > risk_threshold).sum()
    col2.metric("High-Risk Routes", f"{high_risk_count}")
    
    # KPI 3: Distance/Delay Correlation (Robust Calculation)
    active_df = route_base[~route_base['is_cancelled']]
    correlation = (
        active_df[['distance', 'delay_minutes']]
        .dropna()
        .corr()
        .iloc[0,1]
    )
    col3.metric("Dist/Delay Corr", f"{correlation:.2f}")
    
    # KPI 4: Hub Dependency (Origin Airport Concentration)
    # Using standardized column name
    top_3_hubs = route_base['origin_airport_name'].value_counts(normalize=True).head(3).sum() * 100
    col4.metric("Hub Dependency", f"{top_3_hubs:.1f}%")

    st.markdown("---")

    # 4. Visualizations Row 1: Ranked Risk
    st.subheader("Top 15 Systemic Risk Routes")
    st.info("Prioritization: High-volume routes with high delay frequency and duration.")
    
    # Feature Engineering for Labels
    route_df['route_name'] = route_df['origin_airport'] + " ➔ " + route_df['destination_airport']
    top_routes = route_df.head(15)

    fig_risk = px.bar(
        top_routes, 
        x='route_risk_index', 
        y='route_name',
        orientation='h',
        color='route_risk_index',
        color_continuous_scale=[THEME['sky_blue'], THEME['deep_navy']],
        labels={'route_name': 'Route', 'route_risk_index': 'Weighted Risk Score'}
    )
    fig_risk.update_layout(yaxis={'categoryorder':'total ascending'}, plot_bgcolor='white')
    st.plotly_chart(fig_risk, use_container_width=True)

    st.markdown("---")

    # 5. Visualizations Row 2: Stability & Distance
    left, right = st.columns(2)

    with left:
        st.subheader("Delay Profiles by Distance Band")
        # Fix: Using local copy to avoid side effects
        route_base['distance_band'] = pd.cut(
            route_base['distance'], 
            bins=[0, 500, 1000, 2000, 10000], 
            labels=['Short (<500m)', 'Medium (500-1k)', 'Long (1k-2k)', 'Ultra (2k+)']
        )
        
        dist_stats = route_base.groupby('distance_band', observed=True)['delay_minutes'].mean().reset_index()
        fig_dist = px.bar(dist_stats, x='distance_band', y='delay_minutes',
                          color_discrete_sequence=[THEME['steel_blue']],
                          labels={'distance_band': 'Distance Band', 'delay_minutes': 'Avg Delay'})
        fig_dist.update_layout(plot_bgcolor='white')
        st.plotly_chart(fig_dist, use_container_width=True)

    with right:
        st.subheader("Network Stability Quadrant")
        # Fix: Quadrant Analysis with Median Reference Line
        median_delay_freq = route_df['delay_freq'].median()
        
        fig_scatter = px.scatter(
            route_df, x='flight_volume', y='delay_freq',
            size='avg_delay', color='route_risk_index',
            hover_name='route_name',
            title="Volume vs. Frequency (Bubble = Severity)",
            color_continuous_scale=[THEME['sky_blue'], THEME['deep_navy']]
        )
        fig_scatter.add_hline(y=median_delay_freq, line_dash="dash", line_color="gray", annotation_text="Network Median Freq")
        fig_scatter.update_layout(plot_bgcolor='white')
        st.plotly_chart(fig_scatter, use_container_width=True)

    # 6. Strategic Footer
    with st.expander("Analytical Deep-Dive: Network Fragility"):
        st.write("""
        - **Hub Dependency:** If >40%, the network is vulnerable to localized weather events at major hubs.
        - **Quadrant Analysis:** Routes above the dash line represent 'Unstable' operations where delay frequency exceeds the network norm.
        - **Correlation:** A high correlation suggests that network delay is driven by en-route congestion or distance-related factors, rather than turnaround issues.
        """)