import streamlit as st
import pandas as pd
import joblib
import plotly.graph_objects as go
import plotly.express as px
from config import MODEL_CLASS_PATH, MODEL_REG_PATH, FEATURES_PATH, THEME

def show_dashboard(df):
    st.title("🌦️ Weather & Predictive Planning")
    st.markdown("### Proactive Risk Simulation")

    # 1. Historical Diagnostic Analysis
    st.subheader("Environmental Sensitivity (Historical)")
    col1, col2 = st.columns(2)
    
    with col1:
        # Production-Safe Sampling for Visualization
        sample_size = min(1000, len(df))
        fig_vis = px.scatter(df.sample(sample_size), x='visibility', y='delay_minutes', 
                             color='is_delayed', title="Visibility vs. Delay Impact",
                             color_discrete_map={True: THEME['steel_blue'], False: THEME['sky_blue']})
        fig_vis.update_layout(plot_bgcolor='white')
        st.plotly_chart(fig_vis, use_container_width=True)
        
    with col2:
        # Weather Condition Distribution
        fig_wind = px.box(df, x='weather_condition', y='delay_minutes', 
                          title="Delay Variance by Weather Type",
                          color_discrete_sequence=[THEME['deep_navy']])
        fig_wind.update_layout(plot_bgcolor='white')
        st.plotly_chart(fig_wind, use_container_width=True)

    st.markdown("---")

    # 2. ML Prediction Simulator
    st.subheader("🤖 Dual-Model Flight Risk Predictor")
    st.info("This engine utilizes a Classification Pipeline for probability and a Regression Pipeline for duration.")

    try:
        # Load ML Pipeline Artifacts
        # Note: Scalers are embedded inside these pipelines
        clf_pipeline = joblib.load(MODEL_CLASS_PATH)
        reg_pipeline = joblib.load(MODEL_REG_PATH)
        feature_names = joblib.load(FEATURES_PATH)

        with st.expander("Configure Simulator Parameters", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                hour = st.slider("Departure Hour", 0, 23, 12)
                month = st.select_slider("Month", options=list(range(1, 13)), value=6)
                dow = st.select_slider("Day of Week (1-7)", options=list(range(1, 8)), value=1)
            with c2:
                vis = st.slider("Visibility (miles)", 0.0, 10.0, 10.0)
                precip = st.slider("Precipitation (in)", 0.0, 2.0, 0.0)
                temp = st.number_input("Temperature (F)", value=65)
            with c3:
                wind = st.slider("Wind Speed (mph)", 0, 60, 10)
                dist = st.number_input("Distance (miles)", value=500)
                volume = st.number_input("Airport Traffic Volume", value=1500)

        if st.button("Generate Proactive Assessment", type="primary"):
            # Construct Input DataFrame following the EXACT order from feature_names.pkl
            # This handles the Feature Order Risk automatically
            input_df = pd.DataFrame([[
                hour, dow, month, volume, dist, temp, wind, vis, precip
            ]], columns=feature_names)

            # 1. Classification: Probability of Delay
            # Pipeline automatically handles scaling
            prob = clf_pipeline.predict_proba(input_df)[0][1]
            
            # 2. Regression: Estimated Delay Minutes
            est_minutes = reg_pipeline.predict(input_df)[0]
            est_minutes = max(0, est_minutes) # Logical floor at 0

            # --- Results Display ---
            res_col1, res_col2 = st.columns(2)

            with res_col1:
                # Gauge Chart for Risk Probability
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=prob * 100,
                    title={'text': "Delay Probability %", 'font': {'size': 20}},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': THEME['deep_navy']},
                        'steps': [
                            {'range': [0, 40], 'color': "honeydew"},
                            {'range': [40, 70], 'color': "ivory"},
                            {'range': [70, 100], 'color': "mistyrose"}
                        ],
                    }
                ))
                fig_gauge.update_layout(height=300, margin=dict(t=50, b=20))
                st.plotly_chart(fig_gauge, use_container_width=True)

            with res_col2:
                # Metric display for Estimated Duration
                st.markdown("<br>", unsafe_allow_html=True)
                st.metric("Estimated Delay Duration", f"{est_minutes:.1f} Minutes")
                
                if prob > 0.75:
                    st.error("⚠️ HIGH RISK: Significant weather/traffic impact predicted.")
                elif prob > 0.40:
                    st.warning("⚠️ MODERATE RISK: Expect tactical congestion.")
                else:
                    st.success("✅ LOW RISK: Conditions favorable for on-time departure.")
                
                st.caption("Risk scores are generated by a Random Forest Ensemble trained on historical weather and volume data.")

    except FileNotFoundError:
        st.error("ML Artifact Error: Ensure 'delay_classifier.pkl', 'delay_regressor.pkl', and 'feature_names.pkl' are in the /models directory.")
    except Exception as e:
        st.error(f"Prediction System Offline: {e}")

    # 3. Technical Explanation for Stakeholders
    with st.expander("Technical Brief: Predictive Methodology"):
        st.write("""
        - **Pipeline Integration:** Unlike standard models, our inference engine uses an encapsulated Pipeline. This means the scaling parameters (Mean/StdDev) used during training are perfectly preserved and applied to your input.
        - **Feature Alignment:** The input vector is dynamically mapped against `feature_names.pkl` to prevent column-order mismatch.
        - **Dual-Head Inference:** We run two separate models—a Classifier to determine the 'Likelihood' and a Regressor to determine the 'Impact' (Duration).
        """)