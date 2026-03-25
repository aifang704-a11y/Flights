import dash
from dash import html, dcc, Input, Output
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import requests
from datetime import datetime
from collections import defaultdict

# OpenSky Network API endpoint (free, no API key needed for basic data)
OPENSKY_API_URL = "https://opensky-network.org/api/states/all"

# Store flight history for trajectory tracking
flight_history = defaultdict(list)
MAX_HISTORY = 50  # Keep last 50 positions per aircraft

app = dash.Dash(__name__)
app.title = "US Flights Visualization"

def fetch_flight_data():
    """Fetch real-time flight data from OpenSky Network API"""
    try:
        response = requests.get(OPENSKY_API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if not data.get('states'):
            return pd.DataFrame()
        
        # Parse the response
        flights = []
        for state in data['states']:
            if state[5] is not None and state[6] is not None:  # lat, lon check
                # Filter for US flights (approximate bounds)
                if 25 <= state[6] <= 49 and -125 <= state[5] <= -66:
                    callsign = state[1].strip() if state[1] else 'N/A'
                    
                    # Track flight history for trajectory
                    key = callsign
                    flight_history[key].append({
                        'lat': state[6],
                        'lon': state[5],
                        'timestamp': datetime.now().timestamp()
                    })
                    
                    # Keep only recent history
                    if len(flight_history[key]) > MAX_HISTORY:
                        flight_history[key] = flight_history[key][-MAX_HISTORY:]
                    
                    flights.append({
                        'callsign': callsign,
                        'country': state[2] if state[2] else 'N/A',
                        'latitude': state[6],
                        'longitude': state[5],
                        'altitude': state[7],
                        'velocity': state[9],
                        'heading': state[10],
                        'vertical_rate': state[11],
                        'timestamp': datetime.now().strftime('%H:%M:%S')
                    })
        
        return pd.DataFrame(flights)
    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()

app.layout = html.Div([
    html.H1('US Flights Real-Time Visualization', style={'textAlign': 'center', 'marginBottom': 30}),
    html.Div([
        html.Div([
            html.Label('Data Source: OpenSky Network (Real-time)', style={'fontSize': '14px', 'color': '#666'}),
            html.Button('Refresh Data', id='refresh-button', n_clicks=0, 
                       style={'marginLeft': '20px', 'padding': '8px 16px', 'cursor': 'pointer'})
        ], style={'marginBottom': '20px'}),
        
        dcc.Interval(id='interval-component', interval=15000, n_intervals=0),  # Auto-refresh every 15s
        
        html.Div([
            dcc.Graph(id='map-graph', style={'display': 'inline-block', 'width': '100%'})
        ]),
        
        html.Div([
            html.Div([
                dcc.Graph(id='altitude-graph', style={'display': 'inline-block', 'width': '48%'})
            ]),
            html.Div([
                dcc.Graph(id='velocity-graph', style={'display': 'inline-block', 'width': '48%', 'marginLeft': '4%'})
            ])
        ], style={'display': 'flex'}),
        
        html.Div(id='flight-count', style={'marginTop': '20px', 'textAlign': 'center', 'fontSize': '16px'})
    ], style={'padding': '20px'})
], style={'fontFamily': 'Arial, sans-serif'})

@app.callback(
    [Output('map-graph', 'figure'),
     Output('altitude-graph', 'figure'),
     Output('velocity-graph', 'figure'),
     Output('flight-count', 'children')],
    [Input('refresh-button', 'n_clicks'),
     Input('interval-component', 'n_intervals')]
)
def update_graphs(n_clicks, n_intervals):
    try:
        df = fetch_flight_data()
        
        if df.empty:
            empty_fig = go.Figure().add_annotation(text="No flight data available")
            return empty_fig, empty_fig, empty_fig, "Unable to fetch flight data"
        
        # Create figure
        map_fig = go.Figure()
        
        # Add current aircraft positions (small points)
        # Add origin/end info from history for hover display
        start_coords = []
        end_coords = []
        for _, row in df.iterrows():
            cs = row['callsign']
            history = flight_history.get(cs, [])
            if len(history) > 1:
                start_coords.append((history[0]['lat'], history[0]['lon']))
                end_coords.append((history[-1]['lat'], history[-1]['lon']))
            else:
                start_coords.append((row['latitude'], row['longitude']))
                end_coords.append((row['latitude'], row['longitude']))

        map_fig.add_trace(go.Scattermapbox(
            lat=df['latitude'],
            lon=df['longitude'],
            mode='markers',
            marker=dict(
                size=4,
                color=df['altitude'].fillna(0),
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(
                    title="Altitude (ft)",
                    thickness=12,
                    len=0.3,
                    x=0.01,
                    y=0.95
                ),
                opacity=0.8
            ),
            text=df['callsign'],
            customdata=pd.DataFrame({
                'heading': df['heading'].fillna(0),
                'velocity': df['velocity'].fillna(0),
                'altitude': df['altitude'].fillna(0),
                'start_lat': [s[0] for s in start_coords],
                'start_lon': [s[1] for s in start_coords],
                'end_lat': [e[0] for e in end_coords],
                'end_lon': [e[1] for e in end_coords]
            }).values,
            hovertemplate='<b>%{text}</b><br>' +
                          'Heading: %{customdata[0]}°<br>' +
                          'Velocity: %{customdata[1]:.1f} m/s<br>' +
                          'Altitude: %{customdata[2]:.0f} ft<br>' +
                          'Start: %{customdata[3]:.4f}, %{customdata[4]:.4f}<br>' +
                          'End: %{customdata[5]:.4f}, %{customdata[6]:.4f}<extra></extra>',
            showlegend=False
        ))
        
        map_fig.update_layout(
            mapbox=dict(
                style='open-street-map',
                zoom=3.5,
                center=dict(lat=39, lon=-98)
            ),
            height=600,
            title='Real-Time Flight Positions over US',
            margin=dict(l=0, r=0, t=40, b=0),
            hovermode='closest',
            paper_bgcolor='white',
            plot_bgcolor='white'
        )
        
        # Altitude distribution
        altitude_fig = px.histogram(df, x='altitude', nbins=30, title='Altitude Distribution')
        altitude_fig.update_xaxes(title='Altitude (feet)')
        altitude_fig.update_yaxes(title='Number of Aircraft')
        
        # Velocity distribution
        velocity_fig = px.histogram(df, x='velocity', nbins=30, title='Velocity Distribution')
        velocity_fig.update_xaxes(title='Velocity (m/s)')
        velocity_fig.update_yaxes(title='Number of Aircraft')
        
        flight_count = f"Currently tracking {len(df)} aircraft over the US | Flight trails: {len(flight_history)}"
        
        return map_fig, altitude_fig, velocity_fig, flight_count
    except Exception as e:
        import traceback
        traceback.print_exc()
        err_fig = go.Figure().add_annotation(text=f"Error: {e}")
        return err_fig, err_fig, err_fig, f"Callback error: {e}"


if __name__ == '__main__':
    app.run(debug=True, port=8050)