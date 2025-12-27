"""
Fitness calculations including fitness score, HR zones, and activity classification
"""
import pandas as pd
from utils import seconds_to_pace


def calculate_fitness_score(row):
    """
    Calculate aerobic efficiency score based on HR efficiency at a given pace.
    Lower heart rate at the same pace = better aerobic fitness.
    Score: 0-100 (higher is better)
    """
    score = 0
    
    # HR Efficiency: Lower HR for given pace = better aerobic fitness
    if 'Average Heart Rate' in row and 'Pace_min_per_km' in row:
        hr = row['Average Heart Rate']
        pace = row['Pace_min_per_km']
        # Expand range to 3-8 min/km to capture more activities
        if not pd.isna(hr) and hr > 0 and 3 <= pace <= 8:
            # Expected HR for pace (rough baseline): 165 at 3:00/km, decreasing to 115 at 8:00/km
            # Linear relationship: HR decreases by 10 bpm per 1 min/km slower
            expected_hr = 165 - ((pace - 3) * 10)
            
            # Calculate efficiency: negative means HR is lower than expected (good!)
            hr_difference = hr - expected_hr
            
            # Convert to 0-100 scale:
            # -20 bpm or better (much more efficient) = 100 points
            # 0 bpm (at expected) = 50 points
            # +20 bpm or worse (less efficient) = 0 points
            score = 50 - (hr_difference * 2.5)
            score = max(0, min(100, score))
    
    return round(score, 1)


def calculate_max_hr(age, gender):
    """Calculate maximum heart rate based on age and gender"""
    if gender == "Male":
        return 220 - age
    else:  # Female
        return 226 - age


def calculate_hr_zones(max_hr, resting_hr):
    """
    Calculate heart rate zones using Karvonen formula
    Returns dict with zone boundaries
    """
    hr_reserve = max_hr - resting_hr
    
    zones = {
        'Zone 1': (resting_hr + hr_reserve * 0.50, resting_hr + hr_reserve * 0.60),
        'Zone 2': (resting_hr + hr_reserve * 0.60, resting_hr + hr_reserve * 0.70),
        'Zone 3': (resting_hr + hr_reserve * 0.70, resting_hr + hr_reserve * 0.80),
        'Zone 4': (resting_hr + hr_reserve * 0.80, resting_hr + hr_reserve * 0.90),
        'Zone 5': (resting_hr + hr_reserve * 0.90, max_hr)
    }
    
    return zones


def classify_activity(row, zones, time_threshold_minutes=80):
    """
    Classify activity as Zone 2, Tempo, or Long based on HR and duration
    - Long: Duration > time_threshold_minutes (regardless of HR)
    - Zone 2: Average HR in Zone 2 range
    - Tempo: Average HR in Zone 3 or higher
    """
    # Check if it's a long run first (priority)
    if 'Time_seconds' in row and row['Time_seconds'] > time_threshold_minutes * 60:
        return 'Long'
    
    # Check heart rate zones
    if 'Average Heart Rate' in row and not pd.isna(row['Average Heart Rate']):
        avg_hr = row['Average Heart Rate']
        
        if avg_hr >= zones['Zone 2'][0] and avg_hr <= zones['Zone 2'][1]:
            return 'Zone 2'
        elif avg_hr > zones['Zone 2'][1]:
            return 'Tempo'
        else:
            return 'Easy'
    
    return 'Unknown'
