"""
Visualization components for creating charts and plots
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils import seconds_to_pace, format_pace, seconds_to_hms


def create_distance_over_time_chart(df_filtered):
    """Create line chart showing distance over time"""
    df_time = df_filtered.copy()
    df_time['Date'] = df_time['Activity Date'].dt.date
    
    daily_distance = df_time.groupby('Date')['Distance_num'].sum().reset_index()
    
    fig = px.line(daily_distance, x='Date', y='Distance_num',
                 title='Distance Over Time',
                 labels={'Distance_num': 'Distance (km)', 'Date': 'Date'})
    fig.update_traces(line_color='#FC4C02')
    return fig


def create_pace_over_time_chart(df_filtered):
    """Create line chart showing average pace over time"""
    # Filter out activities with pace (excludes cycling, etc.)
    df_pace = df_filtered[df_filtered['Pace_min_per_km'] > 0].copy()
    df_pace['Date'] = df_pace['Activity Date'].dt.date
    
    # Calculate average pace per day (weighted by distance)
    daily_pace = df_pace.groupby('Date').apply(
        lambda x: seconds_to_pace(x['Time_seconds'].sum(), x['Distance_num'].sum())
    ).reset_index(name='Pace')
    
    # Filter reasonable paces (between 3:00 and 10:00 min/km)
    daily_pace = daily_pace[(daily_pace['Pace'] >= 3) & (daily_pace['Pace'] <= 10)]
    
    if daily_pace.empty:
        return None
    
    # Format pace as MM:SS for display
    daily_pace['Pace_formatted'] = daily_pace['Pace'].apply(format_pace)
    
    fig = px.line(daily_pace, x='Date', y='Pace',
                 title='Average Pace Over Time',
                 labels={'Pace': 'Pace (min/km)', 'Date': 'Date'},
                 hover_data={'Pace': False, 'Pace_formatted': True})
    fig.update_traces(line_color='#FC4C02')
    fig.update_yaxes(
        autorange='reversed',  # Lower pace is better
        tickmode='linear',
        tick0=3,
        dtick=0.5,
        tickformat='.2f',
        ticktext=[format_pace(i) for i in [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]],
        tickvals=[3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]
    )
    return fig


def create_fitness_score_chart(df_filtered):
    """Create line chart showing aerobic efficiency score over time by training zone"""
    df_fitness = df_filtered[df_filtered['Fitness Score'] > 0].copy()
    
    # Exclude Unknown zone for cleaner visualization
    if 'Activity Classification' in df_fitness.columns:
        df_fitness = df_fitness[df_fitness['Activity Classification'] != 'Unknown']
    
    df_fitness['Date'] = df_fitness['Activity Date'].dt.date
    
    if df_fitness.empty:
        return None
    
    # Sort by date
    df_fitness = df_fitness.sort_values('Date')
    
    # Create figure with separate lines for each zone
    fig = go.Figure()
    
    colors = {
        'Zone 2': '#2E86AB',
        'Tempo': '#FC4C02',
        'Long': '#A23B72',
        'Easy': '#90BE6D'
    }
    
    for zone in ['Zone 2', 'Tempo', 'Long', 'Easy']:
        zone_data = df_fitness[df_fitness['Activity Classification'] == zone].copy()
        if not zone_data.empty:
            # Calculate 4-activity rolling average for smoother trend line
            zone_data['Rolling_Score'] = zone_data['Fitness Score'].rolling(window=4, min_periods=1).mean()
            
            # Add individual activities (small markers)
            fig.add_trace(go.Scatter(
                x=zone_data['Date'],
                y=zone_data['Fitness Score'],
                name=f'{zone} (activities)',
                mode='markers',
                marker=dict(size=6, color=colors.get(zone, '#CCCCCC'), opacity=0.3),
                hovertemplate='%{x}<br>Score: %{y:.1f}<extra></extra>',
                showlegend=True,
                legendgroup=zone
            ))
            
            # Add rolling average line
            fig.add_trace(go.Scatter(
                x=zone_data['Date'],
                y=zone_data['Rolling_Score'],
                name=f'{zone} (4-run avg)',
                mode='lines',
                line=dict(width=3, color=colors.get(zone, '#CCCCCC')),
                hovertemplate='%{x}<br>Avg Score: %{y:.1f}<extra></extra>',
                showlegend=True,
                legendgroup=zone
            ))
    
    fig.update_layout(
        title='Aerobic Efficiency by Training Zone (with 4-run rolling average)',
        xaxis_title='Date',
        yaxis_title='Aerobic Efficiency Score (0-100)',
        hovermode='x unified',
        legend=dict(x=0.01, y=0.99)
    )
    
    return fig


def create_heart_rate_chart(df_filtered):
    """Create line chart showing average heart rate over time by training zone"""
    df_hr = df_filtered[df_filtered['Average Heart Rate'].notna()].copy()
    df_hr = df_hr[df_hr['Average Heart Rate'] > 0]
    
    # Exclude Unknown zone for cleaner visualization
    if 'Activity Classification' in df_hr.columns:
        df_hr = df_hr[df_hr['Activity Classification'] != 'Unknown']
    
    df_hr['Date'] = df_hr['Activity Date'].dt.date
    
    if df_hr.empty:
        return None
    
    # Sort by date
    df_hr = df_hr.sort_values('Date')
    
    # Create figure with separate lines for each zone
    fig = go.Figure()
    
    colors = {
        'Zone 2': '#2E86AB',
        'Tempo': '#FC4C02',
        'Long': '#A23B72',
        'Easy': '#90BE6D'
    }
    
    for zone in ['Zone 2', 'Tempo', 'Long', 'Easy']:
        zone_data = df_hr[df_hr['Activity Classification'] == zone].copy()
        if not zone_data.empty:
            # Calculate 4-activity rolling average for smoother trend line
            zone_data['Rolling_HR'] = zone_data['Average Heart Rate'].rolling(window=4, min_periods=1).mean()
            
            # Add individual activities (small markers)
            fig.add_trace(go.Scatter(
                x=zone_data['Date'],
                y=zone_data['Average Heart Rate'],
                name=f'{zone} (activities)',
                mode='markers',
                marker=dict(size=6, color=colors.get(zone, '#CCCCCC'), opacity=0.3),
                hovertemplate='%{x}<br>HR: %{y:.0f} bpm<extra></extra>',
                showlegend=True,
                legendgroup=zone
            ))
            
            # Add rolling average line
            fig.add_trace(go.Scatter(
                x=zone_data['Date'],
                y=zone_data['Rolling_HR'],
                name=f'{zone} (4-run avg)',
                mode='lines',
                line=dict(width=3, color=colors.get(zone, '#CCCCCC')),
                hovertemplate='%{x}<br>Avg HR: %{y:.0f} bpm<extra></extra>',
                showlegend=True,
                legendgroup=zone
            ))
    
    fig.update_layout(
        title='Average Heart Rate by Training Zone (with 4-run rolling average)',
        xaxis_title='Date',
        yaxis_title='Heart Rate (bpm)',
        hovermode='x unified',
        legend=dict(x=0.01, y=0.99)
    )
    
    return fig


def create_training_type_time_pie_chart(df_filtered):
    """Create pie chart showing time spent by training type"""
    # Calculate total time spent in each training type
    classification_time = df_filtered.groupby('Activity Classification')['Time_seconds'].sum().reset_index()
    # Convert seconds to hours for better readability
    classification_time['Time_hours'] = classification_time['Time_seconds'] / 3600
    
    fig = px.pie(classification_time, values='Time_hours', names='Activity Classification',
                title='Time Spent by Training Type',
                color_discrete_sequence=px.colors.sequential.Reds)
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig


def create_training_type_count_bar_chart(df_filtered):
    """Create bar chart showing count by training type"""
    classification_count = df_filtered['Activity Classification'].value_counts().reset_index()
    classification_count.columns = ['Classification', 'Count']
    
    fig = px.bar(classification_count, x='Classification', y='Count',
                title='Count by Training Type',
                labels={'Count': 'Number of Activities', 'Classification': 'Training Type'},
                color='Count',
                color_continuous_scale='Reds')
    return fig


def create_weekly_distance_time_chart(weekly_stats):
    """Create dual-axis chart showing weekly distance and time"""
    # Create dual-axis line chart
    fig = go.Figure()
    
    # Add distance line
    fig.add_trace(go.Scatter(
        x=weekly_stats['Week'],
        y=weekly_stats['Distance_num'],
        name='Distance (km)',
        line=dict(color='#FC4C02', width=2),
        yaxis='y',
        hovertemplate='Week: %{x}<br>Distance: %{y:.2f} km<extra></extra>'
    ))
    
    # Add time line with custom hover text showing HH:MM:SS
    fig.add_trace(go.Scatter(
        x=weekly_stats['Week'],
        y=weekly_stats['Time_hours'],
        name='Time',
        line=dict(color='#FF8C42', width=2, dash='dash'),
        yaxis='y2',
        customdata=weekly_stats['Time_formatted'],
        hovertemplate='Week: %{x}<br>Time: %{customdata}<extra></extra>'
    ))
    
    # Update layout for dual axis
    fig.update_layout(
        title='Weekly Distance and Time',
        xaxis=dict(title='Week'),
        yaxis=dict(title='Distance (km)', side='left', showgrid=True),
        yaxis2=dict(title='Time (HH:MM:SS)', side='right', overlaying='y', showgrid=False),
        hovermode='x unified',
        legend=dict(x=0.01, y=0.99)
    )
    
    return fig


def create_weekly_pace_by_type_chart(df_pace_weekly):
    """Create line chart showing average weekly pace by training type"""
    # Calculate average pace per week per training type (weighted by distance)
    # Aggregate first to ensure one data point per week per training type
    weekly_pace_by_type = df_pace_weekly.groupby(['Week', 'Activity Classification']).agg({
        'Time_seconds': 'sum',
        'Distance_num': 'sum'
    }).reset_index()
    
    # Calculate pace from aggregated data
    weekly_pace_by_type['Pace'] = weekly_pace_by_type.apply(
        lambda row: seconds_to_pace(row['Time_seconds'], row['Distance_num']), 
        axis=1
    )
    
    # Get all unique weeks and training types
    all_weeks = sorted(weekly_pace_by_type['Week'].unique())
    all_types = sorted(weekly_pace_by_type['Activity Classification'].unique())
    
    # Create a complete grid with all combinations
    complete_data = []
    for week in all_weeks:
        for training_type in all_types:
            # Check if this combination exists
            existing = weekly_pace_by_type[
                (weekly_pace_by_type['Week'] == week) & 
                (weekly_pace_by_type['Activity Classification'] == training_type)
            ]
            
            if not existing.empty:
                complete_data.append({
                    'Week': week,
                    'Activity Classification': training_type,
                    'Pace': existing.iloc[0]['Pace']
                })
            else:
                # Add None for missing combinations - this creates gaps in the line
                complete_data.append({
                    'Week': week,
                    'Activity Classification': training_type,
                    'Pace': None
                })
    
    weekly_pace_complete = pd.DataFrame(complete_data)
    
    # Format pace as MM:SS for display
    weekly_pace_complete['Pace_formatted'] = weekly_pace_complete['Pace'].apply(format_pace)
    
    # Create line chart with different colors for each training type
    fig = px.line(weekly_pace_complete, x='Week', y='Pace', color='Activity Classification',
                 title='Average Weekly Pace by Training Type',
                 labels={'Pace': 'Pace (min/km)', 'Week': 'Week', 'Activity Classification': 'Training Type'},
                 color_discrete_map={
                     'Zone 2': '#2E86AB',
                     'Tempo': '#FC4C02',
                     'Long': '#A23B72'
                 },
                 height=600,
                 markers=True,
                 hover_data={'Pace': False, 'Pace_formatted': True})
    fig.update_traces(line=dict(width=3), marker=dict(size=8), connectgaps=True)
    fig.update_yaxes(
        autorange='reversed',  # Lower pace is better
        tickmode='linear',
        tick0=3,
        dtick=0.5,
        tickformat='.2f',
        ticktext=[format_pace(i) for i in [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]],
        tickvals=[3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]
    )
    fig.update_layout(hovermode='x unified', legend=dict(x=0.01, y=0.99))
    return fig


def create_weekday_activity_bar_chart(weekday_count):
    """Create bar chart showing activities by day of week"""
    fig = px.bar(weekday_count, x='Weekday', y='Count',
                title='Activities by Day of Week',
                labels={'Count': 'Number of Activities'},
                color='Count',
                color_continuous_scale='Reds')
    return fig


def create_pace_improvement_by_zone_chart(df_filtered):
    """Create line chart showing pace trends by training zone with rolling averages"""
    # Filter for valid pace data and exclude Easy/Unknown
    df_pace = df_filtered[
        (df_filtered['Pace_min_per_km'] > 0) & 
        (df_filtered['Pace_min_per_km'] >= 3) & 
        (df_filtered['Pace_min_per_km'] <= 10) &
        (~df_filtered['Activity Classification'].isin(['Easy', 'Unknown']))
    ].copy()
    
    if df_pace.empty:
        return None
    
    df_pace['Date'] = df_pace['Activity Date'].dt.date
    df_pace = df_pace.sort_values('Date')
    
    # Create figure
    fig = go.Figure()
    
    # Add traces for each zone with rolling average
    colors = {
        'Zone 2': '#2E86AB',
        'Tempo': '#FC4C02',
        'Long': '#A23B72'
    }
    
    for zone in ['Zone 2', 'Tempo', 'Long']:
        zone_data = df_pace[df_pace['Activity Classification'] == zone].copy()
        if not zone_data.empty:
            # Calculate rolling average (4-week window)
            zone_data['Rolling_Pace'] = zone_data['Pace_min_per_km'].rolling(window=4, min_periods=1).mean()
            zone_data['Pace_formatted'] = zone_data['Pace_min_per_km'].apply(format_pace)
            zone_data['Rolling_formatted'] = zone_data['Rolling_Pace'].apply(format_pace)
            
            # Add individual activities (small markers)
            fig.add_trace(go.Scatter(
                x=zone_data['Date'],
                y=zone_data['Pace_min_per_km'],
                name=f'{zone} (activities)',
                mode='markers',
                marker=dict(size=6, color=colors[zone], opacity=0.3),
                customdata=zone_data['Pace_formatted'],
                hovertemplate='%{x}<br>Pace: %{customdata}<extra></extra>',
                showlegend=True,
                legendgroup=zone
            ))
            
            # Add rolling average line
            fig.add_trace(go.Scatter(
                x=zone_data['Date'],
                y=zone_data['Rolling_Pace'],
                name=f'{zone} (4-run avg)',
                mode='lines',
                line=dict(width=3, color=colors[zone]),
                customdata=zone_data['Rolling_formatted'],
                hovertemplate='%{x}<br>Avg Pace: %{customdata}<extra></extra>',
                showlegend=True,
                legendgroup=zone
            ))
    
    fig.update_layout(
        title='Pace Performance by Training Zone (with 4-run rolling average)',
        xaxis_title='Date',
        yaxis_title='Pace (min/km)',
        hovermode='x unified',
        legend=dict(x=0.01, y=0.99)
    )
    
    fig.update_yaxes(
        autorange='reversed',  # Lower pace is better
        tickmode='linear',
        tick0=3,
        dtick=0.5,
        tickformat='.2f',
        ticktext=[format_pace(i) for i in [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]],
        tickvals=[3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0]
    )
    
    return fig


def create_weekly_fitness_score_chart(df_weekly):
    """Create line chart showing weekly average aerobic efficiency score by training zone"""
    # Filter for activities with fitness score
    # Only include Zone 2, Tempo, and Long (exclude Easy and Unknown)
    df_fitness = df_weekly[
        (df_weekly['Fitness Score'] > 0) &
        (df_weekly['Activity Classification'].isin(['Zone 2', 'Tempo', 'Long']))
    ].copy()
    
    if df_fitness.empty:
        return None
    
    # Calculate average fitness score per week per zone
    weekly_fitness = df_fitness.groupby(['Week', 'Activity Classification'])['Fitness Score'].mean().reset_index()
    
    # Round fitness score for cleaner display
    weekly_fitness['Fitness Score'] = weekly_fitness['Fitness Score'].round(1)
    
    # Sort by week
    weekly_fitness = weekly_fitness.sort_values('Week')
    
    # Get sorted unique weeks for proper ordering
    sorted_weeks = sorted(weekly_fitness['Week'].unique())
    
    # Create line chart with different colors for each training type
    fig = px.line(weekly_fitness, 
                 x='Week', 
                 y='Fitness Score', 
                 color='Activity Classification',
                 title='Weekly Aerobic Efficiency by Training Zone',
                 labels={'Fitness Score': 'Aerobic Efficiency (0-100)', 'Week': 'Week', 'Activity Classification': 'Training Zone'},
                 color_discrete_map={
                     'Zone 2': '#2E86AB',
                     'Tempo': '#FC4C02',
                     'Long': '#A23B72'
                 },
                 markers=True,
                 category_orders={'Week': sorted_weeks})
    
    fig.update_traces(line=dict(width=3), marker=dict(size=10))
    fig.update_layout(
        hovermode='x unified',
        legend=dict(x=0.01, y=0.99, title='Training Zone'),
        yaxis=dict(range=[0, 100])
    )
    
    return fig


def create_weekly_zone_time_chart(df_weekly):
    """Create stacked bar chart showing time spent in each training zone per week"""
    # Group by week and activity classification, sum the time
    weekly_zone_time = df_weekly.groupby(['Week', 'Activity Classification'])['Time_seconds'].sum().reset_index()
    
    # Convert seconds to hours for better readability
    weekly_zone_time['Time_hours'] = weekly_zone_time['Time_seconds'] / 3600
    
    # Format time for hover display
    weekly_zone_time['Time_formatted'] = weekly_zone_time['Time_seconds'].apply(seconds_to_hms)
    
    # Sort by Week to ensure chronological order
    weekly_zone_time = weekly_zone_time.sort_values('Week')
    
    # Get sorted unique weeks for category ordering
    sorted_weeks = sorted(weekly_zone_time['Week'].unique())
    
    # Create stacked bar chart
    fig = px.bar(weekly_zone_time, 
                 x='Week', 
                 y='Time_hours', 
                 color='Activity Classification',
                 title='Weekly Time by Training Zone',
                 labels={'Time_hours': 'Time (hours)', 'Week': 'Week', 'Activity Classification': 'Training Zone'},
                 color_discrete_map={
                     'Zone 2': '#2E86AB',
                     'Tempo': '#FC4C02',
                     'Long': '#A23B72',
                     'Easy': '#90BE6D',
                     'Unknown': '#CCCCCC'
                 },
                 category_orders={'Week': sorted_weeks},
                 hover_data={'Time_hours': ':.2f', 'Time_formatted': True})
    
    fig.update_layout(
        barmode='stack',
        hovermode='x unified',
        legend=dict(x=0.01, y=0.99, title='Training Zone')
    )
    
    return fig
