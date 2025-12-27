"""
Utility functions for time, pace, and data conversions
"""
import pandas as pd


def time_to_seconds(time_str):
    """Convert time string (HH:MM:SS or MM:SS) to seconds"""
    try:
        if pd.isna(time_str):
            return 0
        parts = str(time_str).split(':')
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        return 0
    except:
        return 0


def seconds_to_hours(seconds):
    """Convert seconds to hours"""
    return seconds / 3600


def seconds_to_hms(seconds):
    """Convert seconds to HH:MM:SS format"""
    if pd.isna(seconds) or seconds == 0:
        return "00:00:00"
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def seconds_to_pace(seconds, distance_km):
    """Convert seconds and distance to pace (min/km)"""
    if distance_km > 0:
        return seconds / 60 / distance_km
    return 0


def format_pace(pace_min_per_km):
    """Format pace as MM:SS per km"""
    if pace_min_per_km == 0 or pd.isna(pace_min_per_km):
        return "N/A"
    minutes = int(pace_min_per_km)
    seconds = int((pace_min_per_km - minutes) * 60)
    return f"{minutes}:{seconds:02d}"
