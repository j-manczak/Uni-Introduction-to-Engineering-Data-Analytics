import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px
import pandas as pd
import traceback

df = pd.read_csv('data/df_final.csv', dtype={'Einzelteilnummer': str})
df['Produktionsdatum'] = pd.to_datetime(df['Produktionsdatum'], format='%Y-%m-%d')

# Color map for the plots
color_company_map = {'201': 'rgb(102,197,204)', '202': 'rgb(246,207,113)', '203': 'rgb(248,156,116)', '204': 'rgb(220,176,242)'}

app = dash.Dash(__name__)

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <link href="https://fonts.googleapis.com/css2?family=Source+Sans+Pro:wght@400;600&display=swap" rel="stylesheet">
        <style>
            body {
                font-family: 'Source Sans Pro', sans-serif;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''
app.layout = html.Div([

    # Header
    html.Div([
        # Logo
        html.H1('Group 22',style={'fontFamily': 'Source Sans Pro,sans-serif', 'display': 'inline-block'}),
        html.Img(src='/assets/Logo Fachgebiet.png', style={'float': 'right', 'height': '60px'})
        ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'padding': '10px', 'backgroundColor': '#f0f0f0'}),

    #Checkbox pane
    html.Div([
        dcc.Checklist(
            id='dataframe-checklist',
            options=[{'label': f'T{str(num)}', 'value': str(num)} for num in sorted(df['Einzelteilnummer'].unique())],
            value=[str(num) for num in sorted(df['Einzelteilnummer'].unique())],  # all chosen by default
            labelStyle={'display':'block','fontFamily':'Source Sans Pro,sans-serif'},
            )
        ], style={
        'position':'fixed',
        'top':'12%',
        'left':'0%',
        'width':'75px',
        'height':'215px',
        'padding':'10px',
        'background-color':'#f8f9fa',
        'border':'1px solid #dee2e6',
        'box-shadow':'2px 2px 5px rgba(0,0,0,0,1)',
        'overflow-y':'auto'
            }),

    # First stacked Bar Chart: Market Share
    html.Div([
        html.H1('Market Share',style={'fontFamily':'Source Sans Pro,sans-serif'}),
        html.H4('Select the engine parts on the left pane.', style={'fontFamily': 'Source Sans Pro,sans-serif', 'font-size': '20px'}),
        
        # RadioItems to select percentage or total count
        html.Div([
            dcc.RadioItems(
                id='data-type-radio',
                options=[
                    {'label':'Percentage','value':'percentage'},
                    {'label':'Total Count','value':'count'}
                ],
                value='percentage',
                inline=True,
                labelStyle={'fontFamily':'Source Sans Pro,sans-serif'},
            ),
        ], style={'marginLeft': '200px 0', 'textAlign': 'center'}),

        # RadioItems to select Level of Detail of producation date
        html.Div([
            dcc.RadioItems(
                id='month-year-radio',
                options=[
                    {'label':'Month','value':'Month'},
                    {'label':'Year','value':'Year'}
                ],
                value='Year',
                inline=True,
                labelStyle={'fontFamily':'Source Sans Pro,sans-serif'},
            ),
        ], style={'margin': '20px 0', 'textAlign': 'center','fontFamily': 'Source Sans Pro'}),

        # Graphic for the market share
        dcc.Graph(id='market_share-graph'),

        # Data table for market share
        dash_table.DataTable(id='market_share-table', style_table={'overflowX': 'auto', 'marginLeft':'30px'}, style_cell={'textAlign': 'left'}, page_size = 10, fixed_rows={'headers': True}),

    # Text under the first graph
    html.H3(id='percentage_text'),

    ], style={'marginLeft':'90px','padding':'20px','fontFamily': 'Source Sans Pro,sans-serif'}),


    html.Div([
        # Title of the second graph
        html.H1('Failure rate of individual parts by manufacturer'),
        html.H2(children='Select the individual parts you are interested in on the left pane.',style={'fontFamily': 'Source Sans Pro', 'font-size':'120%'}),

        # Plot to show the error frequency
        dcc.Graph(id='error-frequency-graph'),

        # Data table for error frequency
        dash_table.DataTable(id='error-frequency-table', style_table={'overflowX': 'auto','width':'600px','marginLeft':'30px'}, style_cell={'textAlign': 'left'}),

    ],style={'marginLeft':'100px','padding':'20px','fontFamily': 'Source Sans Pro,sans-serif'}),
    
    html.Div([
        # Title of the third graph
        html.H1('Failure rate of the products over a selected time period'),

        # Plot to show the failure rate
        dcc.Graph(id='failure-rate-chart'),

        # Data table for failure rate
        dash_table.DataTable(id='failure-rate-table', style_table={'overflowX': 'auto', 'width':'1000px','marginLeft':'30px','marginBottom':'30px'}, style_cell={'textAlign': 'left'}),

        # Range Slider to select period
        html.Div(
            dcc.RangeSlider(
                id='date-slider',
                min=df['Produktionsdatum'].min().year,
                max=df['Produktionsdatum'].max().year,
                value=[df['Produktionsdatum'].min().year, df['Produktionsdatum'].max().year],
                marks={str(year): str(year) for year in range(df['Produktionsdatum'].min().year, df['Produktionsdatum'].max().year + 1)},
                step=None
            ),style={'width' : '70%','marginLeft':'85px'}
        )
    ],style={'fontFamily': 'Source Sans Pro,sans-serif', 'marginLeft':'100px','padding':'20px','width':'700px'})
 

    ])
    
def fig_update_layout(fig):
    fig.update_layout(
        font_family="Source Sans Pro,sans-serif",
        title_font_family="Source Sans Pro,sans-serif",
        title_font_size=20,
        legend_title_font_family="Source Sans Pro,sans-serif"
    )

def data_table(df):
    data = df.to_dict('records')
    columns = [{"name": i, "id": i} for i in df.columns]
    return data,columns


@app.callback(
    [Output('market_share-graph', 'figure'),
     Output('percentage_text', 'children'),
     Output('error-frequency-graph','figure'),
     Output('failure-rate-chart', 'figure'),
     Output('market_share-table', 'data'),
     Output('market_share-table', 'columns'),
     Output('error-frequency-table', 'data'),
     Output('error-frequency-table', 'columns'),
     Output('failure-rate-table', 'data'),
     Output('failure-rate-table', 'columns')],
    [Input('dataframe-checklist', 'value'),
    Input('data-type-radio','value'),
    Input('month-year-radio', 'value'),
    Input('date-slider', 'value')]
)
def update_graph(selected_einzelteile,data_type,month_year,selected_years):
    df_copy = df.copy()
    
    # Filtering the data based on selected part numbers
    filtered_by_einzelteil = df_copy[df_copy['Einzelteilnummer'].isin(selected_einzelteile)]

    # Everything for market share:
    filtered_by_einzelteil['Produktionsdatum'] = pd.to_datetime(filtered_by_einzelteil['Produktionsdatum'],format='%Y-%m-%d')

    #filtered_by_einzelteil['percentage'] = filtered_by_einzelteil['percentage'].round(2)

    if month_year == 'Year':   
        # Production date only year
        filtered_by_einzelteil['time_unit'] = filtered_by_einzelteil['Produktionsdatum'].dt.year 
    else:
        # Production date only month-year format
        filtered_by_einzelteil['time_unit'] = filtered_by_einzelteil['Produktionsdatum'].dt.strftime('%Y-%m')

    # Grouping the selected parts
    grouped_df = filtered_by_einzelteil.groupby(['time_unit', 'Herstellernummer']).size().reset_index(name='count')
    
    # Calculating the percentages
    total_per_date = grouped_df.groupby('time_unit')['count'].transform('sum')
    grouped_df['percentage'] = grouped_df['count'] / total_per_date * 100

    #Rename 'time_unit' to year
    grouped_df.rename(columns={'time_unit': 'Time'}, inplace=True)

    # Herstellernummer to str, in order to have discrete colormap
    grouped_df['Herstellernummer'] = grouped_df['Herstellernummer'].astype(str)

    # Creating a plot for market share
    fig_market_share = px.bar(grouped_df, x='Time', y=data_type, color='Herstellernummer', color_discrete_map=color_company_map, text=data_type,
                    title=f'Combined data by manufacturer number and production date ({data_type.capitalize()})', labels={'Time': 'Time'})

    fig_market_share.update_layout(
        legend_title_text='Manufacturer'
    )
        
    if data_type == 'percentage':
        fig_market_share.update_layout(yaxis_title='Percentage (%)')
        fig_market_share.update_traces(texttemplate='%{text:.2f}%', textposition='inside')
    else:
        fig_market_share.update_layout(yaxis_title='Total Count')
        fig_market_share.update_traces(textposition='inside')
        
    fig_update_layout(fig_market_share)

    #Text under market share plot
    count = grouped_df.groupby('Herstellernummer')['count'].sum().reset_index()
    total_count = count['count'].sum()
    count['percentage'] = count['count']/total_count*100
    percentage_201 = float(count[count['Herstellernummer']=='201']['percentage'].iloc[0])

    # Prepare data for market share table
    market_share_table_data = grouped_df.to_dict('records')
    market_share_table_columns = [{"name": i, "id": i} for i in grouped_df.columns]

    #For error frequency
    #Adding up faults
    df_grouped_fehlerhaft = filtered_by_einzelteil.groupby('Herstellernummer').agg({
        'Fehlerhaft_0':'sum',
        'Fehlerhaft_1':'sum'
    }).reset_index()

    df_grouped_fehlerhaft['Total'] = df_grouped_fehlerhaft['Fehlerhaft_0'] + df_grouped_fehlerhaft['Fehlerhaft_1']
    df_grouped_fehlerhaft['percentage_Fehlerhaft_0'] = df_grouped_fehlerhaft['Fehlerhaft_0']/df_grouped_fehlerhaft['Total']*100
    df_grouped_fehlerhaft['percentage_Fehlerhaft_1'] = df_grouped_fehlerhaft['Fehlerhaft_1']/df_grouped_fehlerhaft['Total']*100
    df_melted = df_grouped_fehlerhaft.melt(id_vars='Herstellernummer',
                    value_vars=['percentage_Fehlerhaft_0', 'percentage_Fehlerhaft_1'],
                    var_name='Fault Status',
                    value_name='Percentage')
    df_melted['Fault Status'] = df_melted['Fault Status'].replace({
        'percentage_Fehlerhaft_0': 'Not_faulty',
        'percentage_Fehlerhaft_1': 'faulty'
    })

    # Creating plot for error frequency
    fig_error_frequency = px.bar(df_melted,
            x='Herstellernummer',y='Percentage',color='Fault Status',
            text='Percentage',
            color_discrete_map={'Not_faulty': 'rgb(135,197,95)', 'faulty': 'rgb(251,180,174)'},
            labels={'Herstellernummer': 'Manufacturer', 'Percentage': 'Percentage (%)'},
            height=400, width=600)
    fig_error_frequency.update_traces(texttemplate='%{text:.1f}%', textposition='inside'),
    fig_update_layout(fig_error_frequency)

    # Prepare data for error frequency table
    error_frequency_table_data, error_frequency_table_columns = data_table(df_melted)

    # Failure rate chart
    # Filter data based on selected timeframe 
    start_date = pd.to_datetime(f'{selected_years[0]}-01-01')
    end_date = pd.to_datetime(f'{selected_years[1]}-12-31')
    filtered_by_timeperiod = df_copy[(df_copy['Produktionsdatum'] >= start_date) & (df_copy['Produktionsdatum'] <= end_date)]

    # Calculate the total failure rate of the companies (independent of the selected individual parts)
    total_failure_rate = filtered_by_timeperiod.groupby('Herstellernummer').agg({
        'Fehlerhaft_0':'sum',
        'Fehlerhaft_1':'sum'
    }).reset_index()
    total_failure_rate['Total'] = total_failure_rate['Fehlerhaft_0'] + total_failure_rate['Fehlerhaft_1']
    total_failure_rate['Failure Rate'] = total_failure_rate['Fehlerhaft_1'] / total_failure_rate['Total']*100

    #Rename columns
    total_failure_rate.rename(columns={'Fehlerhaft_0': 'Not faulty'}, inplace=True)
    total_failure_rate.rename(columns={'Fehlerhaft_1': 'Faulty'}, inplace=True)

    # Herstellernummer to str, in order to have discrete colormap
    total_failure_rate['Herstellernummer'] = total_failure_rate['Herstellernummer'].astype(str)

    # Creating plot for failure rate:
    fig_failure_rate = px.bar(total_failure_rate,x='Herstellernummer',y='Failure Rate',color='Herstellernummer',color_discrete_map=color_company_map,labels={'Herstellernummer': 'Manufacturer', 'Failure Rate': 'Percentage in %'})

    #Rename 'Herstellernummer' column
    total_failure_rate.rename(columns={'Herstellernummer': 'Manufacturer'}, inplace=True)
    
    fig_update_layout(fig_failure_rate)

    # Prepare data for failure rate table
    failure_rate_table_data = total_failure_rate.to_dict('records')
    failure_rate_table_columns = [{"name": i, "id": i} for i in total_failure_rate.columns]

    return fig_market_share, f'The total share of company 201 in the individual parts is {percentage_201:.2f}%',fig_error_frequency,fig_failure_rate,market_share_table_data, market_share_table_columns, error_frequency_table_data, error_frequency_table_columns, failure_rate_table_data, failure_rate_table_columns
   
if __name__ == '__main__':
    app.run_server(debug=True)