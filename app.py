import streamlit as st
import pandas as pd
import io
from datetime import date

# Import from our modules
from utils import seconds_to_pace, format_pace, seconds_to_hms
from calculations import calculate_max_hr, calculate_hr_zones
from data_processing import process_strava_data, get_column_names
from visualizations import (
    create_distance_over_time_chart,
    create_pace_over_time_chart,
    create_heart_rate_chart,
    create_training_type_time_pie_chart,
    create_training_type_count_bar_chart,
    create_weekly_distance_time_chart,
    create_weekly_pace_by_type_chart,
    create_weekday_activity_bar_chart,
    create_weekly_zone_time_chart,
    create_pace_improvement_by_zone_chart,
    create_weekly_fitness_score_chart
)

# Page configuration
st.set_page_config(
    page_title="Strava Activity Dashboard",
    page_icon="🏃",
    layout="wide"
)

# Initialize session state for caching user inputs
if 'user_age' not in st.session_state:
    st.session_state.user_age = 28
if 'user_resting_hr' not in st.session_state:
    st.session_state.user_resting_hr = 70
if 'user_gender' not in st.session_state:
    st.session_state.user_gender = "Male"
if 'uploaded_data' not in st.session_state:
    st.session_state.uploaded_data = None
if 'file_name' not in st.session_state:
    st.session_state.file_name = None

# Title
st.title("🏃 Strava Activity Dashboard")
st.markdown("---")

# File upload
uploaded_file = st.file_uploader("Upload your Strava activities.csv file", type=['csv'])

# Handle file upload and caching
if uploaded_file is not None:
    # Cache the uploaded file data
    st.session_state.uploaded_data = uploaded_file.getvalue()
    st.session_state.file_name = uploaded_file.name

# Use cached data if available
if st.session_state.uploaded_data is not None:
    # Load data from session state
    df = pd.read_csv(io.BytesIO(st.session_state.uploaded_data))
    
    # Show which file is loaded
    st.success(f"✅ Loaded: {st.session_state.file_name}")
    
    # Data preprocessing
    st.sidebar.header("Filters")
    
    # User profile inputs for HR zones (with cached values)
    st.sidebar.header("⚙️ Profile Settings")
    user_age = st.sidebar.number_input(
        "Age", 
        min_value=15, 
        max_value=100, 
        value=st.session_state.user_age, 
        step=1,
        key='age_input'
    )
    user_resting_hr = st.sidebar.number_input(
        "Resting Heart Rate (bpm)", 
        min_value=30, 
        max_value=100, 
        value=st.session_state.user_resting_hr, 
        step=1,
        key='resting_hr_input'
    )
    user_gender = st.sidebar.selectbox(
        "Gender", 
        options=["Male", "Female"],
        index=0 if st.session_state.user_gender == "Male" else 1,
        key='gender_input'
    )
    
    # Update session state with current values
    st.session_state.user_age = user_age
    st.session_state.user_resting_hr = user_resting_hr
    st.session_state.user_gender = user_gender
    
    # Calculate HR zones
    max_hr = calculate_max_hr(user_age, user_gender)
    hr_zones = calculate_hr_zones(max_hr, user_resting_hr)
    
    # Display HR zones
    with st.sidebar.expander("📊 Your HR Zones"):
        st.write(f"**Max HR:** {max_hr:.0f} bpm")
        st.write(f"**Zone 1 (Recovery):** {hr_zones['Zone 1'][0]:.0f}-{hr_zones['Zone 1'][1]:.0f} bpm")
        st.write(f"**Zone 2 (Endurance):** {hr_zones['Zone 2'][0]:.0f}-{hr_zones['Zone 2'][1]:.0f} bpm")
        st.write(f"**Zone 3 (Tempo):** {hr_zones['Zone 3'][0]:.0f}-{hr_zones['Zone 3'][1]:.0f} bpm")
        st.write(f"**Zone 4 (Threshold):** {hr_zones['Zone 4'][0]:.0f}-{hr_zones['Zone 4'][1]:.0f} bpm")
        st.write(f"**Zone 5 (Max):** {hr_zones['Zone 5'][0]:.0f}-{hr_zones['Zone 5'][1]:.0f} bpm")
    
    # Clear cache button
    st.sidebar.markdown("---")
    if st.sidebar.button("🗑️ Clear Cached Data"):
        st.session_state.uploaded_data = None
        st.session_state.file_name = None
        st.session_state.user_age = 30
        st.session_state.user_resting_hr = 60
        st.session_state.user_gender = "Male"
        st.rerun()
    
    # Process the data
    df = process_strava_data(df, hr_zones)
    
    # Display available columns for debugging
    with st.expander("📋 Available Columns"):
        st.write(df.columns.tolist())
    
    # Get column names
    distance_col, time_col, activity_type_col = get_column_names(df)
    
    # Activity type filter
    if activity_type_col in df.columns:
        activity_types = df[activity_type_col].unique()
        selected_types = st.sidebar.multiselect(
            "Select Activity Types",
            options=activity_types,
            default=activity_types
        )
        df_filtered = df[df[activity_type_col].isin(selected_types)]
    else:
        df_filtered = df
    
    # Date range filter
    if 'Activity Date' in df.columns:
        # Default to current year (2025)
        max_date = df['Activity Date'].max().date()
        min_date = df['Activity Date'].min().date()
        
        # Get current year start date
        current_year = date.today().year
        year_start = date(current_year, 1, 1)
        
        # Use the later of (year start) or (earliest activity date)
        default_start = max(year_start, min_date)
        
        date_range = st.sidebar.date_input(
            "Select Date Range",
            value=(default_start, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            df_filtered = df_filtered[
                (df_filtered['Activity Date'].dt.date >= date_range[0]) &
                (df_filtered['Activity Date'].dt.date <= date_range[1])
            ]
    
    # Activity classification filter
    if 'Activity Classification' in df_filtered.columns:
        classifications = df_filtered['Activity Classification'].unique()
        selected_classifications = st.sidebar.multiselect(
            "Filter by Training Type",
            options=sorted(classifications),
            default=sorted(classifications)
        )
        df_filtered = df_filtered[df_filtered['Activity Classification'].isin(selected_classifications)]
    
    # Key Metrics
    st.header("📊 Key Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_activities = len(df_filtered)
        st.metric("Total Activities", f"{total_activities}")
    
    with col2:
        if 'Distance_num' in df_filtered.columns:
            total_distance = df_filtered['Distance_num'].sum()
            st.metric("Total Distance", f"{total_distance:.2f} km")
        else:
            st.metric("Total Distance", "N/A")
    
    with col3:
        if 'Time_seconds' in df_filtered.columns:
            total_seconds = df_filtered['Time_seconds'].sum()
            total_time_formatted = seconds_to_hms(total_seconds)
            st.metric("Total Time", total_time_formatted)
        else:
            st.metric("Total Time", "N/A")
    
    with col4:
        if 'Pace_min_per_km' in df_filtered.columns:
            # Calculate average pace (weighted by distance)
            total_time = df_filtered['Time_seconds'].sum()
            total_dist = df_filtered['Distance_num'].sum()
            if total_dist > 0:
                avg_pace = seconds_to_pace(total_time, total_dist)
                st.metric("Average Pace", f"{format_pace(avg_pace)} /km")
            else:
                st.metric("Average Pace", "N/A")
        else:
            st.metric("Average Pace", "N/A")
    
    # Second row of metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'Elevation Gain' in df_filtered.columns:
            elevation = df_filtered['Elevation Gain'].copy()
            if elevation.dtype == 'object':
                elevation = pd.to_numeric(elevation.str.replace(' m', '').str.replace(' ft', ''), errors='coerce')
            total_elevation = elevation.sum()
            st.metric("Total Elevation", f"{total_elevation:.0f} m")
        else:
            st.metric("Total Elevation", "N/A")
    
    with col2:
        if 'Distance_num' in df_filtered.columns and len(df_filtered) > 0:
            avg_distance = df_filtered['Distance_num'].mean()
            st.metric("Avg Distance/Activity", f"{avg_distance:.2f} km")
    
    with col3:
        if 'Time_seconds' in df_filtered.columns and len(df_filtered) > 0:
            avg_time_seconds = df_filtered['Time_seconds'].mean()
            avg_time_formatted = seconds_to_hms(avg_time_seconds)
            st.metric("Avg Time/Activity", avg_time_formatted)
    
    with col4:
        if 'Fitness Score' in df_filtered.columns and len(df_filtered) > 0:
            df_with_score = df_filtered[df_filtered['Fitness Score'] > 0]
            if not df_with_score.empty:
                avg_fitness = df_with_score['Fitness Score'].mean()
                st.metric("Avg Fitness Score", f"{avg_fitness:.1f}/100")
            else:
                st.metric("Avg Fitness Score", "N/A")
        else:
            st.metric("Avg Fitness Score", "N/A")
    
    # Fitness Score explanation
    with st.expander("ℹ️ What is Fitness Score?"):
        st.markdown("""
        **Fitness Score** measures your **aerobic efficiency** (0-100 scale):
        
        This score answers: "How low is my heart rate for a given pace?"
        
        - **Higher score** = Lower HR at same pace = Better aerobic fitness
        - **Lower score** = Higher HR at same pace = Room for improvement
        
        **Why this matters:**
        As you get fitter, your heart becomes more efficient. You'll be able to run at the same pace with a lower heart rate, 
        which means your cardiovascular system is working more efficiently.
        
        **How it's calculated:**
        - 100 points = Your HR is 20+ bpm lower than expected for your pace (excellent efficiency)
        - 50 points = Your HR is at the expected level for your pace (average efficiency)
        - 0 points = Your HR is 20+ bpm higher than expected for your pace (needs improvement)
        
        Track this over time to see your aerobic fitness improving!
        """)
    
    # Training type summary
    if 'Activity Classification' in df_filtered.columns:
        st.subheader("🎯 Training Type Summary")
        classification_summary = df_filtered['Activity Classification'].value_counts()
        
        cols = st.columns(len(classification_summary))
        for idx, (classification, count) in enumerate(classification_summary.items()):
            with cols[idx]:
                percentage = (count / len(df_filtered)) * 100
                st.metric(classification, f"{count} ({percentage:.1f}%)")
    
    # Activity over time
    st.header("📈 Activity Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if 'Activity Date' in df_filtered.columns and 'Distance_num' in df_filtered.columns:
            fig = create_distance_over_time_chart(df_filtered)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if 'Activity Date' in df_filtered.columns and 'Pace_min_per_km' in df_filtered.columns:
            fig = create_pace_over_time_chart(df_filtered)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
    
    # Pace improvement by training zone (full width)
    if 'Activity Date' in df_filtered.columns and 'Pace_min_per_km' in df_filtered.columns and 'Activity Classification' in df_filtered.columns:
        fig = create_pace_improvement_by_zone_chart(df_filtered)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # Heart rate trends by zone (full width)
    if 'Activity Date' in df_filtered.columns and 'Average Heart Rate' in df_filtered.columns:
        fig = create_heart_rate_chart(df_filtered)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    
    # More detailed stats
    col1, col2 = st.columns(2)
    
    with col1:
        if 'Activity Classification' in df_filtered.columns and 'Time_seconds' in df_filtered.columns:
            fig = create_training_type_time_pie_chart(df_filtered)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if 'Activity Classification' in df_filtered.columns:
            fig = create_training_type_count_bar_chart(df_filtered)
            st.plotly_chart(fig, use_container_width=True)
    
    # Weekly analysis
    st.header("📅 Weekly Analysis")
    
    if 'Activity Date' in df_filtered.columns:
        df_weekly = df_filtered.copy()
        df_weekly['Week'] = df_weekly['Activity Date'].dt.to_period('W').astype(str)
        df_weekly['Weekday'] = df_weekly['Activity Date'].dt.day_name()
        
        # Weekly distance and time - full width
        if 'Distance_num' in df_weekly.columns and 'Time_seconds' in df_weekly.columns:
            # Calculate weekly distance and time
            weekly_stats = df_weekly.groupby('Week').agg({
                'Distance_num': 'sum',
                'Time_seconds': 'sum'
            }).reset_index()
            
            # Convert time to hours for plotting
            weekly_stats['Time_hours'] = weekly_stats['Time_seconds'] / 3600
            # Format time as HH:MM:SS for hover text
            weekly_stats['Time_formatted'] = weekly_stats['Time_seconds'].apply(seconds_to_hms)
            
            fig = create_weekly_distance_time_chart(weekly_stats)
            st.plotly_chart(fig, use_container_width=True)
        
        # Average weekly pace by training type
        if 'Pace_min_per_km' in df_weekly.columns and 'Activity Classification' in df_weekly.columns:
            # Filter for valid pace data and exclude Easy/Unknown
            df_pace_weekly = df_weekly[
                (df_weekly['Pace_min_per_km'] > 0) & 
                (df_weekly['Pace_min_per_km'] >= 3) & 
                (df_weekly['Pace_min_per_km'] <= 10) &
                (~df_weekly['Activity Classification'].isin(['Easy', 'Unknown']))
            ].copy()
            
            if not df_pace_weekly.empty:
                fig = create_weekly_pace_by_type_chart(df_pace_weekly)
                st.plotly_chart(fig, use_container_width=True)
        
        # Weekly time by training zone
        if 'Activity Classification' in df_weekly.columns and 'Time_seconds' in df_weekly.columns:
            fig = create_weekly_zone_time_chart(df_weekly)
            st.plotly_chart(fig, use_container_width=True)
        
        # Weekly aerobic efficiency (fitness score) by zone
        if 'Fitness Score' in df_weekly.columns and 'Activity Classification' in df_weekly.columns:
            fig = create_weekly_fitness_score_chart(df_weekly)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        # Activities by day of week - below
        weekday_count = df_weekly['Weekday'].value_counts().reindex(
            ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        ).reset_index()
        weekday_count.columns = ['Weekday', 'Count']
        
        fig = create_weekday_activity_bar_chart(weekday_count)
        st.plotly_chart(fig, use_container_width=True)
    
    # Personal bests
    st.header("🏆 Personal Records")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if distance_col in df_filtered.columns:
            distances = df_filtered[distance_col].copy()
            if distances.dtype == 'object':
                df_filtered['Distance_num'] = pd.to_numeric(distances.str.replace(' km', '').str.replace(' mi', ''), errors='coerce')
            else:
                df_filtered['Distance_num'] = distances
            
            longest_activity = df_filtered.loc[df_filtered['Distance_num'].idxmax()]
            st.subheader("Longest Activity")
            st.write(f"**{longest_activity['Distance_num']:.2f} km**")
            if 'Activity Date' in df_filtered.columns:
                st.write(f"📅 {longest_activity['Activity Date'].strftime('%Y-%m-%d')}")
            if activity_type_col in df_filtered.columns:
                st.write(f"🏃 {longest_activity[activity_type_col]}")
    
    with col2:
        if 'Elevation Gain' in df_filtered.columns:
            elevation = df_filtered['Elevation Gain'].copy()
            if elevation.dtype == 'object':
                df_filtered['Elevation_num'] = pd.to_numeric(elevation.str.replace(' m', '').str.replace(' ft', ''), errors='coerce')
            else:
                df_filtered['Elevation_num'] = elevation
            
            if df_filtered['Elevation_num'].max() > 0:
                highest_elevation = df_filtered.loc[df_filtered['Elevation_num'].idxmax()]
                st.subheader("Most Elevation Gain")
                st.write(f"**{highest_elevation['Elevation_num']:.0f} m**")
                if 'Activity Date' in df_filtered.columns:
                    st.write(f"📅 {highest_elevation['Activity Date'].strftime('%Y-%m-%d')}")
                if activity_type_col in df_filtered.columns:
                    st.write(f"🏃 {highest_elevation[activity_type_col]}")
    
    with col3:
        if 'Pace_min_per_km' in df_filtered.columns:
            # Filter for activities with valid pace (running activities)
            df_pace = df_filtered[df_filtered['Pace_min_per_km'] > 0].copy()
            # Filter reasonable paces (between 3:00 and 10:00 min/km)
            df_pace = df_pace[(df_pace['Pace_min_per_km'] >= 3) & (df_pace['Pace_min_per_km'] <= 10)]
            
            if not df_pace.empty and df_pace['Pace_min_per_km'].min() > 0:
                best_pace_activity = df_pace.loc[df_pace['Pace_min_per_km'].idxmin()]
                st.subheader("Best Pace")
                st.write(f"**{format_pace(best_pace_activity['Pace_min_per_km'])} /km**")
                if 'Activity Date' in df_filtered.columns:
                    st.write(f"📅 {best_pace_activity['Activity Date'].strftime('%Y-%m-%d')}")
                if activity_type_col in df_filtered.columns:
                    st.write(f"🏃 {best_pace_activity[activity_type_col]}")
                if 'Distance_num' in df_filtered.columns:
                    st.write(f"📏 {best_pace_activity['Distance_num']:.2f} km")
    
    # Recent activities table
    st.header("📋 Recent Activities")
    
    display_cols = ['Activity Date']
    if activity_type_col in df_filtered.columns:
        display_cols.append(activity_type_col)
    if 'Activity Classification' in df_filtered.columns:
        display_cols.append('Activity Classification')
    if distance_col in df_filtered.columns:
        display_cols.append(distance_col)
    if 'Time_formatted' in df_filtered.columns:
        display_cols.append('Time_formatted')
    if 'Pace_formatted' in df_filtered.columns:
        display_cols.append('Pace_formatted')
    if 'Elevation Gain' in df_filtered.columns:
        display_cols.append('Elevation Gain')
    if 'Average Heart Rate' in df_filtered.columns:
        display_cols.append('Average Heart Rate')
    if 'Fitness Score' in df_filtered.columns:
        display_cols.append('Fitness Score')
    
    # Filter to only existing columns
    display_cols = [col for col in display_cols if col in df_filtered.columns]
    
    recent_activities = df_filtered.sort_values('Activity Date', ascending=False).head(10)[display_cols]
    
    # Rename columns for better display
    column_rename = {
        'Time_formatted': 'Time',
        'Pace_formatted': 'Pace (min/km)',
        'Average Heart Rate': 'Avg HR (bpm)',
        'Fitness Score': 'Fitness Score',
        'Activity Classification': 'Training Type'
    }
    recent_activities = recent_activities.rename(columns=column_rename)
    
    st.dataframe(recent_activities, use_container_width=True)
    
    # Download processed data
    st.header("💾 Export Data")
    csv = df_filtered.to_csv(index=False)
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name="strava_activities_filtered.csv",
        mime="text/csv"
    )

else:
    st.info("👆 Please upload your Strava activities.csv file to get started!")
    
    st.markdown("""
    ### How to export your Strava data:
    
    1. Go to [Strava.com](https://www.strava.com)
    2. Click on your profile picture → Settings
    3. Click on "My Account" in the left sidebar
    4. Scroll down to "Download or Delete Your Account"
    5. Click "Get Started" under "Download Request"
    6. Request your archive (this can take a few hours)
    7. Once ready, download and extract the ZIP file
    8. Upload the `activities.csv` file here
    
    ### Features:
    - 📊 Key statistics overview
    - 📈 Activity trends over time
    - 📅 Weekly and daily analysis
    - 🏆 Personal records tracking
    - 🎯 Activity type breakdown
    - 💾 Export filtered data
    """)
