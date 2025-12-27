"""
Data processing functions for loading and preprocessing Strava data
"""
import pandas as pd
from utils import time_to_seconds, seconds_to_hms, seconds_to_pace, format_pace
from calculations import calculate_fitness_score, classify_activity


def process_strava_data(df, hr_zones):
    """
    Process raw Strava data and add computed columns
    
    Args:
        df: Raw DataFrame from CSV
        hr_zones: Dictionary of heart rate zones
    
    Returns:
        Processed DataFrame
    """
    # Convert Activity Date to datetime and convert to Sydney timezone
    if 'Activity Date' in df.columns:
        df['Activity Date'] = pd.to_datetime(df['Activity Date'], format='mixed', dayfirst=True)
        # If the dates are timezone-aware, convert to Sydney timezone
        # If they're naive (no timezone), assume UTC and convert to Sydney
        if df['Activity Date'].dt.tz is None:
            # Assume UTC if no timezone info
            df['Activity Date'] = df['Activity Date'].dt.tz_localize('UTC')
        # Convert to Sydney timezone
        df['Activity Date'] = df['Activity Date'].dt.tz_convert('Australia/Sydney')
        # Remove timezone info for cleaner display (dates are now in Sydney time)
        df['Activity Date'] = df['Activity Date'].dt.tz_localize(None)
    
    # Determine column names (handle variations in Strava exports)
    distance_col = 'Distance' if 'Distance' in df.columns else 'Distance (km)'
    time_col = 'Moving Time' if 'Moving Time' in df.columns else 'Elapsed Time'
    
    # Process distance data
    if distance_col in df.columns:
        distances = df[distance_col].copy()
        if distances.dtype == 'object':
            df['Distance_num'] = pd.to_numeric(distances.str.replace(' km', '').str.replace(' mi', ''), errors='coerce')
        else:
            df['Distance_num'] = distances
    
    # Process time data and convert to HH:MM:SS format
    if time_col in df.columns:
        times = df[time_col].copy()
        if times.dtype == 'object':
            df['Time_seconds'] = times.apply(time_to_seconds)
        else:
            df['Time_seconds'] = times
        df['Time_formatted'] = df['Time_seconds'].apply(seconds_to_hms)
    
    # Calculate pace (min/km) for activities with distance and time
    if 'Distance_num' in df.columns and 'Time_seconds' in df.columns:
        df['Pace_min_per_km'] = df.apply(
            lambda row: seconds_to_pace(row['Time_seconds'], row['Distance_num']) 
            if row['Distance_num'] > 0 else 0, 
            axis=1
        )
        df['Pace_formatted'] = df['Pace_min_per_km'].apply(format_pace)
    
    # Process elevation data
    if 'Elevation Gain' in df.columns:
        elevation = df['Elevation Gain'].copy()
        if elevation.dtype == 'object':
            df['Elevation_num'] = pd.to_numeric(elevation.str.replace(' m', '').str.replace(' ft', ''), errors='coerce')
        else:
            df['Elevation_num'] = elevation
    
    # Calculate fitness score for each activity
    df['Fitness Score'] = df.apply(calculate_fitness_score, axis=1)
    
    # Classify activities based on HR zones and duration
    df['Activity Classification'] = df.apply(lambda row: classify_activity(row, hr_zones), axis=1)
    
    return df


def get_column_names(df):
    """
    Get standard column names, handling variations in Strava exports
    
    Returns:
        Tuple of (distance_col, time_col, activity_type_col)
    """
    distance_col = 'Distance' if 'Distance' in df.columns else 'Distance (km)'
    time_col = 'Moving Time' if 'Moving Time' in df.columns else 'Elapsed Time'
    activity_type_col = 'Activity Type' if 'Activity Type' in df.columns else 'Type'
    
    return distance_col, time_col, activity_type_col
