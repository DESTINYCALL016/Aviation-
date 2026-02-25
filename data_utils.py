import pandas as pd
import streamlit as st
import config

@st.cache_data
def load_and_merge_raw_data():
    try:
        # 1. Load tables strictly based on ER Diagram entities
        df_f = pd.read_csv(config.FLIGHTS_PATH)   # merge_flights
        df_r = pd.read_csv(config.ROUTES_PATH)    # routes
        df_ap = pd.read_csv(config.AIRPORTS_PATH) # airports
        df_al = pd.read_csv(config.AIRLINES_PATH) # airlines
        df_wt = pd.read_csv(config.WEATHER_PATH)  # weather
        df_d  = pd.read_csv(config.DELAYS_PATH)   # delays

        # 2. Process Delays Table (Pivot rows to columns)
        delay_pivot = df_d.pivot_table(
            index='flight_id', 
            columns='delay_type', 
            values='delay_minutes', 
            aggfunc='sum'
        ).reset_index().fillna(0)
        
        mapping = {
            'Carrier': 'carrier_delay',
            'Late Aircraft': 'late_aircraft_delay',
            'Weather': 'weather_delay',
            'NAS': 'nas_delay',
            'Security': 'security_delay'
        }
        delay_pivot = delay_pivot.rename(columns=mapping)

        # 3. Rename Distance and Weather Conditions for Dashboard compatibility
        df_r = df_r.rename(columns={'distance_miles': 'distance'})
        # ER says 'conditions', Dashboard wants 'weather_condition'
        df_wt = df_wt.rename(columns={'conditions': 'weather_condition'})

        # 4. STEP 1: Link merge_flights -> routes (route_id)
        df = df_f.merge(df_r, on='route_id', how='left')

        # 5. STEP 2: The Double-Join for Airport Names
        # Join for Origin
        df = df.merge(df_ap[['airport_id', 'airport_name']], 
                      left_on='origin_airport_id', right_on='airport_id', how='left')
        df = df.rename(columns={'airport_name': 'origin_airport'})
        
        # Join for Destination
        df = df.merge(df_ap[['airport_id', 'airport_name']], 
                      left_on='destination_airport_id', right_on='airport_id', how='left', suffixes=('', '_dest'))
        # Create both aliases to satisfy pg03 and pg04
        df = df.rename(columns={'airport_name': 'destination_airport_name'})
        df['destination_airport'] = df['destination_airport_name']
        
        # Create 'origin_airport_name' as an alias for congestion logic
        df['origin_airport_name'] = df['origin_airport']

        # 6. STEP 3: Link merge_flights -> airlines (airline_id)
        df = df.merge(df_al, on='airline_id', how='left')
        
        # 7. STEP 4: Link pivoted delays (flight_id)
        df = df.merge(delay_pivot, on='flight_id', how='left')
        
        # Ensure all delay columns exist and are numeric
        for col in list(mapping.values()):
            if col not in df.columns:
                df[col] = 0
            df[col] = df[col].fillna(0)

        # 8. STEP 5: Standardize Dates for Weather Join
        df['scheduled_date'] = pd.to_datetime(df['scheduled_departure_date'], errors='coerce').dt.date
        df_wt['weather_date'] = pd.to_datetime(df_wt['date_time'], errors='coerce').dt.date
        
        # Weather Join (Matches airport and date)
        df = df.merge(
            df_wt, 
            left_on=['scheduled_date', 'origin_airport_id'], 
            right_on=['weather_date', 'airport_id'], 
            how='left',
            suffixes=('', '_weather')
        )

        # 9. Feature Engineering for Dashboard
        df['departure_hour'] = pd.to_datetime(df['scheduled_departure_time'], errors='coerce').dt.hour
        df['is_cancelled'] = df['flight_status'].str.strip().str.lower() == 'cancelled'
        df['delay_minutes'] = pd.to_numeric(df['delay_minutes'], errors='coerce').fillna(0)
        df['is_delayed'] = df['delay_minutes'] > config.ON_TIME_THRESHOLD_MINS
        df['is_peak_hour'] = df['departure_hour'].isin([6,7,8,9,16,17,18,19]).astype(int)

        return df

    except Exception as e:
        st.error(f"Data Pipeline Error: {e}")
        return pd.DataFrame()

def get_global_metrics(df):
    if df.empty: return {"total_flights": 0, "otp": 0, "avg_delay": 0, "cancellation_rate": 0}
    active = df[~df['is_cancelled']]
    return {
        "total_flights": len(df),
        "otp": (active['delay_minutes'] <= config.ON_TIME_THRESHOLD_MINS).mean() * 100 if not active.empty else 0,
        "avg_delay": active['delay_minutes'].mean() if not active.empty else 0,
        "cancellation_rate": df['is_cancelled'].mean() * 100
    }

def calculate_airport_congestion_index(df):
    if df.empty: return pd.DataFrame()
    daily_counts = df.groupby(['origin_airport_name', 'scheduled_date']).size().reset_index(name='daily_vol')
    avg_daily_vol = daily_counts.groupby('origin_airport_name')['daily_vol'].mean()
    
    airport_stats = df.groupby('origin_airport_name').agg(
        avg_delay=('delay_minutes', 'mean'),
        peak_flights=('is_peak_hour', 'sum'),
        total_flights=('flight_id', 'count')
    )
    
    stats = airport_stats.join(avg_daily_vol)
    stats['peak_ratio'] = stats['peak_flights'] / stats['total_flights']
    stats['aci'] = (stats['daily_vol'] * stats['avg_delay']) * (1 + stats['peak_ratio'])
    
    return stats.sort_values('aci', ascending=False)

def calculate_route_risk_index(df):
    if df.empty: return pd.DataFrame()
    route_stats = df.groupby(['origin_airport', 'destination_airport']).agg(
        delay_freq=('is_delayed', 'mean'),
        avg_delay=('delay_minutes', 'mean'),
        flight_volume=('flight_id', 'count')
    ).reset_index()
    
    route_stats['route_risk_index'] = (
        route_stats['delay_freq'] * route_stats['avg_delay'] * route_stats['flight_volume']
    )
    return route_stats.sort_values('route_risk_index', ascending=False)