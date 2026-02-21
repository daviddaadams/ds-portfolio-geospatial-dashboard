"""
Geospatial Analysis Dashboard
A Plotly Dash application for interactive geospatial data visualization.

Run with: python src/app.py
Access at: http://127.0.0.1:8050
"""
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go
import geopandas as gpd
import pandas as pd
import folium
from folium.plugins import MarkerCluster, HeatMap
from branca.colormap import LinearColormap
import json
from pathlib import Path


# Load data
DATA_DIR = Path(__file__).parent.parent / "data"

# Sample US cities data
CITIES_DATA = {
    'city': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 
             'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose',
             'Austin', 'Jacksonville', 'Fort Worth', 'Columbus', 'Charlotte',
             'Seattle', 'Denver', 'Boston', 'Portland', 'Miami'],
    'state': ['NY', 'CA', 'IL', 'TX', 'TX', 'PA', 'TX', 'CA', 'TX', 'CA',
              'TX', 'FL', 'TX', 'OH', 'NC', 'WA', 'CO', 'MA', 'OR', 'FL'],
    'latitude': [40.7128, 34.0522, 41.8781, 29.7604, 33.4484,
                 39.9526, 29.4241, 32.7157, 32.7767, 37.3382,
                 30.2672, 30.3322, 32.7555, 39.9612, 35.2271,
                 47.6062, 39.7392, 42.3601, 45.5152, 25.7617],
    'longitude': [-74.0060, -118.2437, -87.6298, -95.3698, -112.0740,
                  -75.1652, -98.4936, -117.1611, -96.7970, -121.8863,
                  -97.7431, -81.6557, -97.3308, -82.9988, -80.8431,
                  -122.3321, -104.9903, -71.0589, -122.6784, -80.1918],
    'population': [8336817, 3979576, 2693976, 2320268, 1680992,
                   1584064, 1547253, 1423851, 1343573, 1021795,
                   978908, 911507, 909585, 898553, 885708,
                   753675, 727211, 694673, 654741, 467963],
    'median_income': [75000, 65000, 58000, 52000, 52000,
                      45000, 48000, 65000, 52000, 85000,
                      65000, 45000, 55000, 48000, 55000,
                      95000, 75000, 85000, 65000, 52000],
    'cost_of_living_index': [187, 166, 107, 93, 99,
                             105, 91, 160, 104, 168,
                             113, 101, 95, 96, 105,
                             160, 117, 147, 118, 118]
}

cities_df = pd.DataFrame(CITIES_DATA)

# Initialize Dash app
app = dash.Dash(__name__)
app.title = "Geospatial Analysis Dashboard"

# Color scales
color_scales = {
    'population': 'Blues',
    'median_income': 'Greens',
    'cost_of_living_index': 'Reds'
}

# App layout
app.layout = html.Div([
    html.H1("🗺️ Geospatial Analysis Dashboard", 
            style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '10px'}),
    
    html.P("Interactive geospatial analysis for real estate and demographic data",
           style={'textAlign': 'center', 'color': '#7f8c8d', 'fontSize': '16px'}),
    
    # Controls row
    html.Div([
        html.Div([
            html.Label("Select Metric:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='metric-selector',
                options=[
                    {'label': 'Population', 'value': 'population'},
                    {'label': 'Median Income', 'value': 'median_income'},
                    {'label': 'Cost of Living Index', 'value': 'cost_of_living_index'}
                ],
                value='population',
                clearable=False
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            html.Label("Select States:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='state-selector',
                options=[
                    {'label': 'All States', 'value': 'all'},
                    {'label': 'California', 'value': 'CA'},
                    {'label': 'Texas', 'value': 'TX'},
                    {'label': 'Florida', 'value': 'FL'},
                    {'label': 'New York', 'value': 'NY'},
                ],
                value='all',
                clearable=False
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            html.Label("Map Type:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='map-type-selector',
                options=[
                    {'label': 'Scatter Map', 'value': 'scatter'},
                    {'label': 'Choropleth', 'value': 'choropleth'}
                ],
                value='scatter',
                clearable=False
            )
        ], style={'width': '30%', 'display': 'inline-block', 'padding': '10px'}),
    ], style={'backgroundColor': '#ecf0f1', 'padding': '20px', 'borderRadius': '10px'}),
    
    # Maps row
    html.Div([
        # Interactive scatter map
        html.Div([
            dcc.Graph(id='scatter-map')
        ], style={'width': '50%', 'display': 'inline-block'}),
        
        # Choropleth map
        html.Div([
            dcc.Graph(id='choropleth-map')
        ], style={'width': '50%', 'display': 'inline-block'}),
    ]),
    
    # Analysis row
    html.Div([
        # Statistics table
        html.Div([
            html.H3("📊 City Statistics", style={'color': '#2c3e50'}),
            html.Div(id='stats-table')
        ], style={'width': '45%', 'display': 'inline-block', 'verticalAlign': 'top',
                  'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px'}),
        
        # Insights
        html.Div([
            html.H3("💡 Key Insights", style={'color': '#2c3e50'}),
            html.Div(id='insights-panel')
        ], style={'width': '45%', 'display': 'inline-block', 'verticalAlign': 'top',
                  'backgroundColor': '#f8f9fa', 'padding': '15px', 'borderRadius': '10px',
                  'marginLeft': '5%'}),
    ]),
    
    # Hidden div for storing filtered data
    html.Div(id='filtered-data', style={'display': 'none'})
])


@app.callback(
    Output('scatter-map', 'figure'),
    Output('choropleth-map', 'figure'),
    Output('stats-table', 'children'),
    Output('insights-panel', 'children'),
    Input('metric-selector', 'value'),
    Input('state-selector', 'value'),
    Input('map-type-selector', 'value')
)
def update_dashboard(metric, selected_states, map_type):
    # Filter data
    if selected_states == 'all':
        filtered_df = cities_df
    else:
        filtered_df = cities_df[cities_df['state'] == selected_states]
    
    # Create scatter map
    fig_scatter = px.scatter_mapbox(
        filtered_df,
        lat='latitude',
        lon='longitude',
        size=metric,
        color=metric,
        hover_name='city',
        hover_data={
            'state': True,
            'population': True,
            'median_income': True,
            'cost_of_living_index': True,
            'latitude': ':.4f',
            'longitude': ':.4f'
        },
        zoom=3,
        center={'lat': 39.8283, 'lon': -98.5795},
        mapbox_style='open-street-map',
        color_continuous_scale=color_scales[metric],
        size_max=30,
        title=f'City {metric.replace("_", " ").title()}'
    )
    
    fig_scatter.update_layout(
        margin={'r': 0, 't': 30, 'l': 0, 'b': 0},
        height=450
    )
    
    # Create choropleth map (using state-level aggregation)
    state_agg = filtered_df.groupby('state').agg({
        'population': 'sum',
        'median_income': 'mean',
        'cost_of_living_index': 'mean'
    }).reset_index()
    
    fig_choropleth = px.choropleth(
        state_agg,
        locations='state',
        locationmode='USA-states',
        color=metric,
        scope='usa',
        color_continuous_scale=color_scales[metric],
        title=f'State-Level {metric.replace("_", " ").title()}'
    )
    
    fig_choropleth.update_layout(
        geo=dict(
            showlakes=True,
            lakecolor='rgb(255, 255, 255)'
        ),
        margin={'r': 0, 't': 30, 'l': 0, 'b': 0},
        height=450
    )
    
    # Create statistics table
    stats_html = html.Table([
        html.Thead(html.Tr([
            html.Th("City"),
            html.Th("Population"),
            html.Th("Median Income"),
            html.Th("Cost of Living")
        ])),
        html.Tbody([
            html.Tr([
                html.Td(row['city']),
                html.Td(f"{row['population']:,}"),
                html.Td(f"${row['median_income']:,}"),
                html.Td(f"{row['cost_of_living_index']}")
            ]) for _, row in filtered_df.sort_values(metric, ascending=False).head(5).iterrows()
        ])
    ], style={'width': '100%', 'borderCollapse': 'collapse'})
    
    # Generate insights
    if len(filtered_df) > 0:
        top_city = filtered_df.loc[filtered_df[metric].idxmax()]
        avg_metric = filtered_df[metric].mean()
        
        insights = [
            html.P(f"🏆 Highest {metric.replace('_', ' ')}: {top_city['city']}, {top_city['state']} ({top_city[metric]:,.0f})"),
            html.P(f"📈 Average {metric.replace('_', ' ')}: {avg_metric:,.0f}"),
            html.P(f"📍 Total cities analyzed: {len(filtered_df)}"),
            html.P(f"🗺️ States covered: {filtered_df['state'].nunique()}")
        ]
        
        if metric == 'median_income':
            insights.append(html.P(f"💰 Income range: ${filtered_df['median_income'].min():,} - ${filtered_df['median_income'].max():,}"))
        elif metric == 'population':
            insights.append(html.P(f"👥 Population range: {filtered_df['population'].min():,} - {filtered_df['population'].max():,}"))
    else:
        insights = [html.P("No data available for selected filters.")]
    
    return fig_scatter, fig_choropleth, stats_html, insights


# Run the app
if __name__ == '__main__':
    print("Starting Geospatial Analysis Dashboard...")
    print("Open http://127.0.0.1:8050 in your browser")
    app.run(debug=True, port=8050)
