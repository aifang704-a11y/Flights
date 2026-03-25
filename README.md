# US Flights Real-Time Visualization

This project provides an interactive real-time visualization of US flight data using Dash and Plotly, powered by the OpenSky Network API.

## Features

- **Real-time Flight Tracking**: Live positions of aircraft over the US
- **Interactive Maps**: Hover over aircraft to see flight details
- **Altitude & Velocity Analysis**: Histograms showing altitude and velocity distributions
- **Auto-refresh**: Dashboard updates every 30 seconds automatically
- **No API Key Required**: Uses free, open-access OpenSky Network API

## Data Source

**OpenSky Network API** (https://opensky-network.org/api/)
- Free, real-time flight data from ADS-B receivers
- No authentication required for basic requests
- Provides aircraft position, altitude, velocity, and heading information

## Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run the app: `python app.py`
4. Open your browser to `http://localhost:8050`

## API Information

### OpenSky Network API
- **Endpoint**: `https://opensky-network.org/api/states/all`
- **Rate Limit**: 4 requests per second for anonymous users
- **Data Freshness**: Updated every 10-30 seconds
- **Coverage**: Global flight data from ADS-B receivers

The application automatically filters flights to show only those over the United States.

## Requirements

- Python 3.7+
- dash
- pandas
- plotly
- requests

## Usage

Run `python app.py` and open the provided URL in your browser. The dashboard will display:
- Interactive map with real-time aircraft positions
- Altitude distribution histogram
- Velocity distribution histogram
- Live aircraft count

Data automatically refreshes every 30 seconds.

## Dashboard Features

- **Map**: Shows aircraft positions with color-coded altitude
- **Altitude Chart**: Histogram of aircraft altitudes
- **Velocity Chart**: Histogram of aircraft velocities
- **Refresh Button**: Manual data refresh option

## Notes

- The data is filtered to show flights over the continental US (roughly 25-49°N, 66-125°W)
- Some general aviation aircraft may not be included (depends on ADS-B coverage)
- Data includes both commercial and military aircraft

## Contributing

Feel free to contribute by opening issues or pull requests.