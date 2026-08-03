import pandas as pd
import numpy as np

def parse_load_data(raw_text):
    """
    Parses exactly 8760 rows of numeric hourly load data.
    Automatically generates timestamps for a non-leap year (e.g., 2023).
    """
    # Split text by newlines and convert to float, ignoring empty lines
    lines = raw_text.strip().split('\n')
    values = [float(x.strip()) for x in lines if x.strip()]

    if len(values) != 8760:
        raise ValueError(f"Expected 8760 rows, got {len(values)} rows.")

    dates = pd.date_range(start='2023-01-01 00:00:00', periods=8760, freq='h')
    df = pd.DataFrame({'Load': values}, index=dates)

    # Filter anomalies: values near zero (<0.01) during daylight hours (07:00 to 17:00)
    # We'll just set them to NaN and interpolate
    mask = (df.index.hour >= 7) & (df.index.hour <= 17) & (df['Load'] < 0.01)
    df.loc[mask, 'Load'] = np.nan
    df['Load'] = df['Load'].interpolate(method='linear').fillna(0) # fallback

    return df['Load']

def generate_solar_profile():
    """
    Generates a standard normalized clear-sky solar profile for daylight hours (07:00 to 17:00)
    using a parabolic curve peaking at solar noon (12:00).
    Returns an 8760 length series of normalized values [0, 1].
    """
    dates = pd.date_range(start='2023-01-01 00:00:00', periods=8760, freq='h')
    profile = pd.Series(0.0, index=dates)

    # Sunrise 7:00, Sunset 17:00, noon is 12:00.
    # Parabola: y = a(x - h)^2 + k. Vertex at (12, 1). Points at (7, 0) and (17, 0).
    # 0 = a(7 - 12)^2 + 1 => 0 = 25a + 1 => a = -1/25 = -0.04

    hours = profile.index.hour
    daylight_mask = (hours >= 7) & (hours <= 17)

    # y = -0.04 * (x - 12)^2 + 1
    parabola_vals = -0.04 * (hours[daylight_mask] - 12)**2 + 1

    # Set negative values to 0 just in case
    parabola_vals = np.maximum(0, parabola_vals)
    profile.loc[daylight_mask] = parabola_vals

    return profile

def calculate_power_flow(load_series, primary_pv_mw, competing_pv_mw, competing_gas_mw, mec_mw, max_export_mw):
    """
    Calculates power flow and grid impact metrics.
    """
    df = pd.DataFrame({'Load': load_series})
    normalized_solar = generate_solar_profile()

    df['Primary_PV_Gen'] = normalized_solar * primary_pv_mw
    df['Competing_PV_Gen'] = normalized_solar * competing_pv_mw
    df['Competing_Gas_Gen'] = competing_gas_mw # Flat deduction

    # Net Local Load: Total Substation Load - Competing PV Generation - Competing Dispatchable Generation
    df['Net_Local_Load'] = df['Load'] - df['Competing_PV_Gen'] - df['Competing_Gas_Gen']

    # Allowable Dispatch: Min(Maximum Export Capacity, Max(0, Net Local Load) + Minimum Export Capacity)
    df['Allowable_Dispatch'] = np.minimum(
        max_export_mw,
        np.maximum(0, df['Net_Local_Load']) + mec_mw
    )

    # Required Storage / Curtailment: Max(0, Primary PV Generation - Allowable Dispatch)
    df['Curtailment'] = np.maximum(0, df['Primary_PV_Gen'] - df['Allowable_Dispatch'])

    metrics = {
        'Total_Potential_Gen_MWh': df['Primary_PV_Gen'].sum(),
        'Total_Curtailed_Energy_MWh': df['Curtailment'].sum(),
        'Curtailment_Percentage': 0.0,
        'Max_BESS_Inverter_Rating_MW': df['Curtailment'].max()
    }

    if metrics['Total_Potential_Gen_MWh'] > 0:
        metrics['Curtailment_Percentage'] = (metrics['Total_Curtailed_Energy_MWh'] / metrics['Total_Potential_Gen_MWh']) * 100

    return df, metrics
