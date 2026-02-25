import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import data_utils
from config import THEME, ON_TIME_THRESHOLD_MINS

def show_dashboard(df):
    st.title("🏢 Airport Operations Control")
    st.markdown("### Tactical Stability & Congestion Analysis")

    # 1. Airport Selector
    airport_list = sorted(df['origin_airport_name'].unique())
    selected_airport = st.selectbox("Select Airport for Deep-Dive", airport_list)
    
    # Filter data for selected airport
    apt_df = df[df['origin_airport_name'] == selected_airport]
    active_apt = apt_df[~apt_df['is_cancelled']] # Clean dataset for active ops
    
    # 2. Hardened Airport KPIs
    # Calculation Fix: Use airport-specific days to avoid denominator bias
    daily_avg_flights = (
        apt_df.groupby('scheduled_date')['flight_id']
        .count()
        .mean()
    )
    
    metrics = data_utils.get_global_metrics(apt_df)
    
    # Calculation Fix: Peak ratio based on active flights only
    peak_ratio = active_apt['is_peak_hour'].mean() * 100 if not active_apt.empty else 0
    
    # Performance Fix: Cached ACI lookup with safe filtering
    aci_all = data_utils.calculate_airport_congestion_index(df)
    try:
        # Safer Version: Index-independent lookup
        current_aci = aci_all.loc[
            aci_all.index == selected_airport, 
            'aci'
        ].values[0]
    except (KeyError, IndexError):
        current_aci = 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Daily Avg Flights", f"{daily_avg_flights:.1f}")
    col2.metric("Airport OTP", f"{metrics['otp']:.1f}%")
    col3.metric("Peak Hour Ratio", f"{peak_ratio:.1f}%")
    col4.metric("Congestion Index (ACI)", f"{current_aci:.1f}")

    st.markdown("---")

    # 3. Visualizations Row 1: The Hourly Pressure Profile
    left, right = st.columns(2)
    
    with left:
        st.subheader("Hourly Departure Profile")
        hourly_stats = active_apt.groupby('departure_hour').agg(
            flights=('flight_id', 'count'),
            avg_delay=('delay_minutes', 'mean')
        ).reset_index()
        
        fig_hourly = go.Figure()
        fig_hourly.add_trace(go.Bar(
            x=hourly_stats['departure_hour'], y=hourly_stats['flights'],
            name='Flight Volume', marker_color=THEME['sky_blue'], opacity=0.7
        ))
        fig_hourly.add_trace(go.Scatter(
            x=hourly_stats['departure_hour'], y=hourly_stats['avg_delay'],
            name='Avg Delay (min)', yaxis='y2', line=dict(color=THEME['deep_navy'], width=3)
        ))
        
        fig_hourly.update_layout(
            title=f"Saturation Point Analysis: {selected_airport}",
            yaxis=dict(title="Number of Flights"),
            yaxis2=dict(title="Avg Delay Minutes", overlaying='y', side='right'),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            plot_bgcolor='white'
        )
        st.plotly_chart(fig_hourly, use_container_width=True)

    with right:
        st.subheader("Delay Variability (Tactical Stability)")
        # Stability Fix: Handle case with no delayed flights to prevent crash
        delayed_df = active_apt[active_apt['is_delayed']]
        
        if not delayed_df.empty:
            fig_stab = px.box(delayed_df, x='departure_hour', y='delay_minutes',
                              title="Delay Variance (Predictability)",
                              color_discrete_sequence=[THEME['steel_blue']])
            fig_stab.update_layout(plot_bgcolor='white')
            st.plotly_chart(fig_stab, use_container_width=True)
        else:
            st.info("High Tactical Stability: No delayed flights recorded for this airport.")

    st.markdown("---")

    # 4. Row 2: High Percentile Risk Table
    st.subheader("Top 10 High-Risk Flight Patterns")
    # Using 90th percentile to focus on systemic issues, not outliers
    high_risk_threshold = active_apt['delay_minutes'].quantile(0.9) if not active_apt.empty else 0
    
    # Ensure column naming consistency
    risk_table = active_apt[active_apt['delay_minutes'] >= high_risk_threshold][
        ['flight_id', 'destination_airport_name', 'departure_hour', 'delay_minutes', 'weather_condition']
    ].sort_values('delay_minutes', ascending=False).head(10)
    
    st.dataframe(risk_table, use_container_width=True)