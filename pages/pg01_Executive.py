import streamlit as st
import plotly.express as px
import data_utils
from config import THEME, ON_TIME_THRESHOLD_MINS

def show_dashboard(df):
    st.title("📊 Executive Operations Summary")
    
    # 1. Fetch Logic-Backed Metrics
    metrics = data_utils.get_global_metrics(df)
    
    # 2. KPI Row (Production Styled)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Volume", f"{metrics['total_flights']:,}")
    col2.metric("OTP (Industry Std)", f"{metrics['otp']:.1f}%")
    col3.metric("Avg Delay Duration", f"{metrics['avg_delay']:.1f} min")
    col4.metric("Cancellation Rate", f"{metrics['cancellation_rate']:.2f}%")

    st.markdown("---")

    # 3. Trend Analysis
    st.subheader(f"System-Wide OTP Trend ({ON_TIME_THRESHOLD_MINS}m Threshold)")
    
    # Logic Fix: Dynamic Threshold from Config
    trend_data = df[~df['is_cancelled']].groupby('scheduled_date').apply(
        lambda x: (x['delay_minutes'] <= ON_TIME_THRESHOLD_MINS).mean() * 100
    ).reset_index(name='OTP')
    
    fig_trend = px.line(trend_data, x='scheduled_date', y='OTP', 
                        color_discrete_sequence=[THEME['deep_navy']],
                        labels={'OTP': 'On-Time Performance %', 'scheduled_date': 'Date'})
    fig_trend.update_layout(plot_bgcolor='white')
    st.plotly_chart(fig_trend, use_container_width=True)

    # 4. Congestion Analysis (Fixing index bug)
    st.markdown("---")
    left, right = st.columns([2, 1])
    
    with left:
        st.subheader("Airport Congestion Index (ACI) Ranking")
        aci_df = data_utils.calculate_airport_congestion_index(df).head(10)
        # Note: aci_df index is origin_airport_name from data_utils
        fig_aci = px.bar(aci_df, x=aci_df.index, y='aci',
                         color='aci', color_continuous_scale=[THEME['sky_blue'], THEME['deep_navy']],
                         labels={'index': 'Airport', 'aci': 'ACI Score'})
        st.plotly_chart(fig_aci, use_container_width=True)
        
    with right:
        st.info("**Why ACI?**\nRaw delay counts ignore airport size. ACI weights delay duration by daily volume and peak-hour pressure to identify structural bottlenecks.")