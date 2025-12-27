# 🏃 Strava Activity Dashboard

A comprehensive Python dashboard for analyzing your Strava activities exported from your account.

## Features

- **Key Statistics**: Total activities, distance, time, and elevation gain
- **Activity Trends**: Visualize your activity patterns over time
- **Weekly Analysis**: See your weekly distance and preferred training days
- **Personal Records**: Track your longest distance, most elevation, and fastest speeds
- **Activity Breakdown**: Analyze by activity type (running, cycling, etc.)
- **Interactive Filters**: Filter by date range and activity type
- **Data Export**: Download filtered data for further analysis

## Installation

1. Install Python (3.8 or higher)

2. Install required packages:
```bash
pip install -r requirements.txt
```

## How to Get Your Strava Data

1. Go to [Strava.com](https://www.strava.com)
2. Click on your profile picture → Settings
3. Click on "My Account" in the left sidebar
4. Scroll down to "Download or Delete Your Account"
5. Click "Get Started" under "Download Request"
6. Request your archive (this can take a few hours)
7. Once ready, download and extract the ZIP file
8. You'll find an `activities.csv` file in the extracted folder

## Usage

1. Run the Streamlit app:
```bash
streamlit run app.py
```

2. Open your browser (it should open automatically)

3. Upload your `activities.csv` file

4. Explore your stats!

## Dashboard Sections

### 📊 Key Statistics
- Total number of activities
- Total distance covered
- Total time spent
- Total elevation gained

### 📈 Activity Trends
- Distance over time line chart
- Activities per day bar chart
- Distance by activity type pie chart
- Activity count by type

### 📅 Weekly Analysis
- Weekly distance bar chart
- Activities by day of week

### 🏆 Personal Records
- Longest activity
- Most elevation gain
- Fastest speed

### 📋 Recent Activities
- Sortable table of your latest activities

## Customization

You can modify `app.py` to:
- Add new metrics and visualizations
- Customize the color scheme (currently using Strava's orange: #FC4C02)
- Add goal tracking features
- Compare time periods
- Add pace analysis

## Troubleshooting

If columns are not recognized:
1. Check the "Available Columns" expander in the app
2. Modify the column name mappings in `app.py` to match your CSV structure

## Technologies Used

- **Streamlit**: Web dashboard framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualizations
- **NumPy**: Numerical computations

## License

MIT License - feel free to modify and use as you wish!
