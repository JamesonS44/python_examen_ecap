import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

df = pd.read_csv("supermarket_sales.csv")
df["Date"] = pd.to_datetime(df["Date"])
df["Semaine"] = df["Date"].dt.to_period("W").apply(lambda r: r.start_time)

villes = sorted(df["City"].unique())
sexes  = sorted(df["Gender"].unique())

app = Dash(__name__)

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            *, *::before, *::after { box-sizing: border-box; }
            html, body { margin: 0; padding: 0; overflow: hidden; background-color: #0f172a; }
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

H_TOP    = 300
H_BOTTOM = 260

app.layout = html.Div(
    style={
        "fontFamily": "'Segoe UI', sans-serif",
        "backgroundColor": "#0f172a",
        "height": "100vh",
        "boxSizing": "border-box",
        "display": "flex",
        "flexDirection": "column",
        "padding": "10px 16px",
        "gap": "8px",
        "overflow": "hidden",
    },
    children=[
        html.Div(
            style={"display": "flex", "justifyContent": "space-between", "alignItems": "center", "flexShrink": 0},
            children=[
                html.H1("Tableau de bord - Ventes Supermarche", style={"color": "#f1f5f9", "margin": 0, "fontSize": "17px", "fontWeight": "700"}),
                html.Span("Jameson Saussereau  |  Nassim Ikhelef", style={"color": "#64748b", "fontSize": "12px"}),
            ]
        ),
        html.Div(
            style={"display": "flex", "alignItems": "center", "gap": "12px", "flexShrink": 0},
            children=[
                html.Div(
                    style={"display": "flex", "gap": "12px", "alignItems": "center", "backgroundColor": "#1e293b", "borderRadius": "10px", "padding": "8px 16px"},
                    children=[
                        html.Label("Ville", style={"color": "#94a3b8", "fontSize": "12px", "fontWeight": "600"}),
                        dcc.Dropdown(
                            id="filtre-ville",
                            options=[{"label": "Toutes les villes", "value": "Toutes"}] + [{"label": v, "value": v} for v in villes],
                            value="Toutes", clearable=False, style={"width": "185px", "fontSize": "12px"},
                        ),
                        html.Label("Sexe", style={"color": "#94a3b8", "fontSize": "12px", "fontWeight": "600", "marginLeft": "6px"}),
                        dcc.Dropdown(
                            id="filtre-sexe",
                            options=[{"label": "Tous", "value": "Tous"}] + [{"label": s, "value": s} for s in sexes],
                            value="Tous", clearable=False, style={"width": "140px", "fontSize": "12px"},
                        ),
                    ]
                ),
                html.Div(id="card-total", style={"flex": 1, "backgroundColor": "#1e293b", "borderRadius": "10px", "padding": "10px 20px", "borderLeft": "4px solid #3b82f6", "display": "flex", "flexDirection": "column", "justifyContent": "center"}),
                html.Div(id="card-rating", style={"flex": 1, "backgroundColor": "#1e293b", "borderRadius": "10px", "padding": "10px 20px", "borderLeft": "4px solid #f59e0b", "display": "flex", "flexDirection": "column", "justifyContent": "center"}),
            ]
        ),
        html.Div(
            style={"display": "flex", "gap": "10px", "flexShrink": 0},
            children=[
                html.Div(dcc.Graph(id="histo", style={"height": str(H_TOP) + "px"}, config={"displayModeBar": False}), style={"flex": 1, "backgroundColor": "#1e293b", "borderRadius": "10px", "overflow": "hidden"}),
                html.Div(dcc.Graph(id="camembert", style={"height": str(H_TOP) + "px"}, config={"displayModeBar": False}), style={"flex": 1, "backgroundColor": "#1e293b", "borderRadius": "10px", "overflow": "hidden"}),
            ]
        ),
        html.Div(
            dcc.Graph(id="evolution", style={"height": str(H_BOTTOM) + "px"}, config={"displayModeBar": False}),
            style={"flexShrink": 0, "backgroundColor": "#1e293b", "borderRadius": "10px", "overflow": "hidden"}
        ),
    ]
)

DARK = dict(
    paper_bgcolor="#1e293b",
    plot_bgcolor="#1e293b",
    font=dict(family="'Segoe UI', sans-serif", color="#cbd5e1", size=11),
    title_font=dict(size=13, color="#f1f5f9"),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8", size=10)),
    margin=dict(t=38, b=28, l=48, r=20),
    xaxis=dict(gridcolor="#334155", zerolinecolor="#334155", tickfont=dict(size=10)),
    yaxis=dict(gridcolor="#334155", zerolinecolor="#334155", tickfont=dict(size=10)),
)

COLORS = ["#3b82f6", "#f472b6", "#f59e0b", "#10b981", "#8b5cf6", "#06b6d4"]


@app.callback(
    Output("card-total",  "children"),
    Output("card-rating", "children"),
    Output("histo",       "figure"),
    Output("camembert",   "figure"),
    Output("evolution",   "figure"),
    Input("filtre-ville", "value"),
    Input("filtre-sexe",  "value"),
)
def update_dashboard(ville, sexe):
    dff = df.copy()
    if ville != "Toutes":
        dff = dff[dff["City"] == ville]
    if sexe != "Tous":
        dff = dff[dff["Gender"] == sexe]

    total  = dff["Total"].sum()
    rating = dff["Rating"].mean() if len(dff) > 0 else 0

    card_total = [
        html.P("Montant total des achats", style={"color": "#64748b", "margin": 0, "fontSize": "11px"}),
        html.H2(f"{total:,.2f} $", style={"color": "#3b82f6", "margin": "2px 0 0 0", "fontSize": "20px", "fontWeight": "700"}),
    ]
    card_rating = [
        html.P("Evaluation moyenne", style={"color": "#64748b", "margin": 0, "fontSize": "11px"}),
        html.H2(f"{rating:.2f} / 10", style={"color": "#f59e0b", "margin": "2px 0 0 0", "fontSize": "20px", "fontWeight": "700"}),
    ]

    fig_histo = px.histogram(
        dff, x="Total", color="Gender", barmode="overlay", nbins=30,
        title="Repartition des montants totaux des achats",
        labels={"Total": "Montant ($)", "Gender": "Sexe"},
        color_discrete_map={"Male": "#3b82f6", "Female": "#f472b6"},
    )
    fig_histo.update_layout(**DARK, legend_title_text="Sexe")
    fig_histo.update_traces(opacity=0.8)
    fig_histo.update_xaxes(title_text="Montant ($)")
    fig_histo.update_yaxes(title_text="Nombre d'achats")

    prod_count = dff.groupby("Product line").size().reset_index(name="Nombre")
    fig_camembert = px.pie(
        prod_count, names="Product line", values="Nombre",
        title="Repartition par categorie de produit",
        color_discrete_sequence=COLORS,
        hole=0.42,
    )
    fig_camembert.update_layout(
        paper_bgcolor="#1e293b",
        font=dict(family="'Segoe UI', sans-serif", color="#cbd5e1", size=11),
        title_font=dict(size=13, color="#f1f5f9"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8", size=10)),
        margin=dict(t=38, b=10, l=10, r=10),
    )
    fig_camembert.update_traces(
        textposition="inside", textinfo="percent+label",
        textfont=dict(size=10, color="#f1f5f9"),
        marker=dict(line=dict(color="#0f172a", width=2))
    )

    evol = dff.groupby(["Semaine", "City"])["Total"].sum().reset_index()
    fig_evol = px.line(
        evol, x="Semaine", y="Total", color="City", markers=True,
        title="Evolution hebdomadaire du montant total des achats par ville",
        labels={"Semaine": "Semaine", "Total": "Montant total ($)", "City": "Ville"},
        color_discrete_sequence=["#3b82f6", "#f59e0b", "#10b981"],
    )
    fig_evol.update_layout(**DARK, legend_title_text="Ville")
    fig_evol.update_traces(line=dict(width=2.5), marker=dict(size=5))
    fig_evol.update_xaxes(title_text="Semaine")
    fig_evol.update_yaxes(title_text="Montant total ($)")

    return card_total, card_rating, fig_histo, fig_camembert, fig_evol


if __name__ == "__main__":
    app.run(debug=True)
