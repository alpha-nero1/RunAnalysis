# RunAnalysis Project Structure

This document explains the refactored structure of the Strava Activity Dashboard application.

## File Organization

### 📄 `app.py` (Main Application)
- **Purpose**: Main Streamlit application and UI layout
- **Contains**: 
  - Page configuration and session state management
  - File upload handling
  - Sidebar filters and user profile settings
  - Key metrics display
  - Chart rendering and layout
  - Personal records section
  - Recent activities table
  - Data export functionality

### 🔧 `utils.py` (Utility Functions)
- **Purpose**: General utility functions for data conversions
- **Functions**:
  - `time_to_seconds()` - Convert time strings to seconds
  - `seconds_to_hours()` - Convert seconds to hours
  - `seconds_to_hms()` - Format seconds as HH:MM:SS
  - `seconds_to_pace()` - Calculate pace from time and distance
  - `format_pace()` - Format pace as MM:SS per km

### 🧮 `calculations.py` (Fitness Calculations)
- **Purpose**: Fitness-related calculations and metrics
- **Functions**:
  - `calculate_fitness_score()` - Calculate activity fitness score (0-100)
  - `calculate_max_hr()` - Calculate maximum heart rate
  - `calculate_hr_zones()` - Calculate heart rate zones using Karvonen formula
  - `classify_activity()` - Classify activities (Zone 2, Tempo, Long, etc.)

### 📊 `data_processing.py` (Data Processing)
- **Purpose**: Load and preprocess Strava CSV data
- **Functions**:
  - `process_strava_data()` - Main processing function (dates, distance, pace, elevation, etc.)
  - `get_column_names()` - Handle variations in Strava export formats

### 📈 `visualizations.py` (Chart Creation)
- **Purpose**: Create all Plotly charts and visualizations
- **Functions**:
  - `create_distance_over_time_chart()` - Line chart for distance trends
  - `create_pace_over_time_chart()` - Line chart for pace trends
  - `create_fitness_score_chart()` - Line chart for fitness score trends
  - `create_heart_rate_chart()` - Line chart for heart rate trends
  - `create_training_type_time_pie_chart()` - Pie chart for time by training type
  - `create_training_type_count_bar_chart()` - Bar chart for activity counts
  - `create_weekly_distance_time_chart()` - Dual-axis chart for weekly stats
  - `create_weekly_pace_by_type_chart()` - Multi-line chart for pace by training type
  - `create_weekday_activity_bar_chart()` - Bar chart for activities by weekday

## Benefits of This Structure

✅ **Modularity**: Each file has a single, clear responsibility
✅ **Maintainability**: Easier to find and modify specific functionality
✅ **Readability**: Smaller files are easier to understand
✅ **Reusability**: Functions can be imported and reused in other projects
✅ **Testing**: Easier to write unit tests for individual modules
✅ **Collaboration**: Multiple developers can work on different modules

## How to Run

```bash
streamlit run app.py
```

The application will automatically import functions from the other modules.

## Module Dependencies

```
app.py
├── imports utils.py
├── imports calculations.py
├── imports data_processing.py
└── imports visualizations.py

data_processing.py
├── imports utils.py
└── imports calculations.py

visualizations.py
└── imports utils.py

calculations.py
└── imports utils.py
```
