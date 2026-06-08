import pandas as pd
import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px

# Load cleaned data
file_path = 'cleaned_oecd_patent_data.csv'
df = pd.read_csv(file_path)

# Initialize the Dash app
app = dash.Dash(__name__, external_stylesheets=['/assets/style.css'])

# Layout of the Dash app
app.layout = html.Div([
    # Title
    html.H1("OECD Patent Statistics Dashboard", style={'textAlign': 'center'}),

    # Dropdown for selecting a measure
    html.Div([
        html.Label("Select a Measure:"),
        dcc.Dropdown(
            id='measure-dropdown',  
            options=[
                {'label': measure, 'value': measure} for measure in sorted(df['Measure'].unique())
            ],
            value='Patent applications',  # Default value
            placeholder="Select a measure",
        )
    ], style={'width': '50%', 'margin': 'auto', 'padding': '20px'}),

    # Year slider for filtering data
    html.Div([
        html.Label("Select Year Range:"),
        dcc.RangeSlider(
            id='year-slider',
            min=df['Year'].min(),
            max=df['Year'].max(),
            marks={year: str(year) for year in range(df['Year'].min(), df['Year'].max() + 1)},
            step=1,
            value=[df['Year'].min(), df['Year'].max()]  # Default range
        )
    ], style={'width': '80%', 'margin': 'auto', 'padding': '20px'}),

    # Heatmap for visualizing data
    html.Div([
        dcc.Graph(id='heatmap', style={'height': '1000px'})
    ]),

    # Multi-Select Dropdown for selecting countries
    html.Div([
        html.Label("Select Countries:"),
        dcc.Dropdown(
            id='country-dropdown',
            options=[
                {'label': country, 'value': country} for country in sorted(df['Country'].unique())
            ],
            multi=True,  # Allow multiple selection
            value=['Hungary'],  # Default selection
            placeholder="Select countries",
        )
    ], style={'width': '50%', 'margin': 'auto', 'padding': '20px'}),

    # Bar chart for comparing 2020 vs. 2021
    html.Div([
        dcc.Graph(id='bar-chart')
    ]),

    # Line chart for trends over time
    html.Div([
        dcc.Graph(id='line-chart')
    ])
])

# Callback for updating the heatmap with a world map
@app.callback(
    Output('heatmap', 'figure'),
    [Input('measure-dropdown', 'value'),
     Input('year-slider', 'value')]
)
def update_heatmap(selected_measure, year_range):
    # Filter data based on selections
    filtered_data = df[
        (df['Measure'] == selected_measure) &
        (df['Year'] >= year_range[0]) &
        (df['Year'] <= year_range[1])
    ]

    # Aggregate data by country
    aggregated_data = filtered_data.groupby('Country', as_index=False)['Score'].sum()

    # Create a choropleth map
    fig = px.choropleth(
        aggregated_data,
        locations='Country',
        locationmode='country names',
        color='Score',
        title=f"{selected_measure} by Country (Years {year_range[0]} - {year_range[1]})",
        labels={'Score': 'Patent Count'},
        color_continuous_scale='Viridis'  
    )

    # Update layout for better appearance
    fig.update_layout(
        title_x=0.5,
        geo=dict(showframe=False, showcoastlines=False, projection_type='equirectangular'),
        coloraxis_colorbar=dict(title="Patent Count")
    )
    return fig

# Callback for updating the bar chart to compare 2020 vs. 2021 based on parameters
@app.callback(
    Output('bar-chart', 'figure'),
    [Input('measure-dropdown', 'value'),
     Input('country-dropdown', 'value')]
)
def update_bar_chart(selected_measure, selected_countries):
    if not selected_countries:
        return dash.no_update

    # Filter data for the selected countries and measure for 2020 and 2021
    filtered_data = df[
        (df['Measure'] == selected_measure) &
        (df['Country'].isin(selected_countries)) &
        (df['Year'].isin([2020, 2021]))
    ]

    # Aggregate data by Country and Year
    aggregated_data = filtered_data.groupby(['Country', 'Year'], as_index=False)['Score'].sum()

    # Create a bar chart with grouped data
    fig = px.bar(
        aggregated_data,
        x='Year',
        y='Score',
        color='Country',
        barmode='group',
        title=f"{selected_measure} for Selected Countries (2020 vs. 2021)",
        labels={'Score': 'Total Patents', 'Year': 'Year', 'Country': 'Country'},
        text='Score'  # Display the score on top of the bars
    )

    # Update layout for better appearance
    fig.update_layout(
        title_x=0.5,
        template='plotly_white',
        xaxis_title='Year',
        yaxis_title='Total Patents',
        xaxis=dict(tickmode='linear'),  
    )
    return fig

# Callback for updating the line chart for trends over time
@app.callback(
    Output('line-chart', 'figure'),
    [Input('measure-dropdown', 'value'),
     Input('country-dropdown', 'value'),
     Input('year-slider', 'value')]
)
def update_line_chart(selected_measure, selected_countries, year_range):
    if not selected_countries:
        return dash.no_update

    # Filter data for selected countries, measure, and year range
    filtered_data = df[
        (df['Measure'] == selected_measure) &
        (df['Country'].isin(selected_countries)) &
        (df['Year'] >= year_range[0]) &
        (df['Year'] <= year_range[1])
    ]

    # Aggregate data by Country and Year
    aggregated_data = filtered_data.groupby(['Country', 'Year'], as_index=False)['Score'].sum()

    # Create a line chart for trends over time
    fig = px.line(
        aggregated_data,
        x='Year',
        y='Score',
        color='Country',
        title=f"{selected_measure} Trends Over Time for Selected Countries",
        labels={'Score': 'Patent Count', 'Year': 'Year', 'Country': 'Country'},
        markers=True  # Add markers on the line
    )

    # Update layout for better appearance
    fig.update_layout(
        title_x=0.5,
        template='plotly_white',
        xaxis_title='Year',
        yaxis_title='Patent Count',
        xaxis=dict(tickmode='linear'),
    )
    return fig

# Run the app
if __name__ == '__main__':
    app.run(debug=True)