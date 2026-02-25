import streamlit as st
import plotly.express as px
import pandas as pd
import data_utils
from config import THEME

def show_dashboard(df):
    st.title("✈️ Airline Operations Manager")
    st.markdown("### Carrier Performance & Operational Reliability")

    # 1. Airline Selector (Local Sidebar Context)
    airline_list = sorted(df['airline_name'].unique())
    selected_airline = st.sidebar.selectbox("Filter by Airline", ["All Airlines"] + airline_list)
    
    # Logic Fix: Prevent mutation and handle "All" vs specific
    air_df = df.copy()
    if selected_airline != "All Airlines":
        air_df = air_df[air_df['airline_name'] == selected_airline]

    # 2. Strategic KPI Row
    metrics = data_utils.get_global_metrics(air_df)
    
    col1, col2, col3, col4 = st.columns(4)
    
    # KPI 1: Fleet/Volume Diversity
    # Fix: Accuracy over cosmetic metric. Using aircraft_id if exists, else flight numbers.
    fleet_metric = air_df['aircraft_id'].nunique() if 'aircraft_id' in air_df.columns else air_df['flight_id'].nunique()
    col1.metric("Active Assets", f"{fleet_metric:,}")
    
    # KPI 2: On-Time Performance
    col2.metric("Airline OTP", f"{metrics['otp']:.1f}%")
    
    # KPI 3: Operational Variability (Reliability Engineering)
    # Fix: Handle empty subset to prevent NaN
    delayed_subset = air_df[air_df['is_delayed']]['delay_minutes']
    std_dev = delayed_subset.std() if not delayed_subset.empty else 0
    col3.metric("Delay Variability", f"{std_dev:.1f}m")
    
    # KPI 4: Controllable Delay
    # Fix: Professional labeling
    col4.metric("Avg Carrier-Controlled", f"{air_df['carrier_delay'].mean():.1f}m")

    st.markdown("---")

    # 3. Visualizations Row 1: Responsibility & Benchmarking
    left, right = st.columns([3, 2])

    with left:
        st.subheader("Delay Attribution: Controllable vs. External")
        delay_types = {
            'Carrier (Airline)': air_df['carrier_delay'].sum(),
            'Late Aircraft': air_df['late_aircraft_delay'].sum(),
            'NAS (Air Traffic)': air_df['nas_delay'].sum(),
            'Weather': air_df['weather_delay'].sum(),
            'Security': air_df['security_delay'].sum()
        }
        attr_df = pd.DataFrame(list(delay_types.items()), columns=['Type', 'Minutes'])
        
        fig_attr = px.bar(attr_df, x='Minutes', y='Type', orientation='h',
                          color='Type', color_discrete_sequence=[THEME['deep_navy'], THEME['steel_blue'], THEME['sky_blue'], '#A9CCE3', '#D4E6F1'])
        fig_attr.update_layout(showlegend=False, plot_bgcolor='white', yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_attr, use_container_width=True)

    with right:
        st.subheader("Performance vs. Industry Median")
        # Fix: Mathematically correct Industry Median calculation
        # Industry median of individual airline OTPs
        industry_otp_median = (
            df[~df['is_cancelled']]
            .groupby('airline_name')
            .apply(lambda x: (x['delay_minutes'] <= 15).mean() * 100)
            .median()
        )
        current_otp = metrics['otp']
        
        fig_comp = px.bar(x=['Industry Median', 'Selected Airline'], y=[industry_otp_median, current_otp],
                          color=[industry_otp_median, current_otp],
                          color_continuous_scale=[THEME['sky_blue'], THEME['deep_navy']],
                          labels={'x': '', 'y': 'OTP %'})
        fig_comp.add_hline(y=industry_otp_median, line_dash="dash", line_color="red", annotation_text="Industry Benchmark")
        fig_comp.update_layout(showlegend=False, plot_bgcolor='white', yaxis_range=[0,100])
        st.plotly_chart(fig_comp, use_container_width=True)

    st.markdown("---")

    # 4. Visualizations Row 2: Tactical Staffing Heatmap
    st.subheader("Operational Intensity Heatmap")
    # Fix: Side-effect safe mutation
    heat_df = air_df.copy()
    heat_df['day_of_week'] = pd.to_datetime(heat_df['scheduled_date']).dt.day_name()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    heatmap_data = heat_df.groupby(['day_of_week', 'departure_hour'])['delay_minutes'].mean().reset_index()
    
    fig_heat = px.density_heatmap(heatmap_data, x='departure_hour', y='day_of_week', z='delay_minutes',
                                  category_orders={'day_of_week': day_order},
                                  color_continuous_scale=[THEME['ice_blue'], THEME['steel_blue'], THEME['deep_navy']],
                                  labels={'delay_minutes': 'Avg Delay', 'departure_hour': 'Hour'})
    st.plotly_chart(fig_heat, use_container_width=True)

    # 5. Technical Briefing
    with st.expander("Manager's Deep-Dive: Accountability Framework"):
        st.write("""
        - **Controllable Delay:** Carrier delays are the primary focus for internal process improvements (maintenance, staffing).
        - **Variability (Std Dev):** High variability indicates a 'fragile' schedule where even minor issues cause massive disruption.
        - **Industry Median:** This benchmark ensures that performance isn't judged in a vacuum; it accounts for external system-wide pressures.
        """)