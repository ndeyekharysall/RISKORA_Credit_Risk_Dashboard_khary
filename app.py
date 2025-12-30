"""
Application principale du Dashboard RISKORA Analytics
Dashboard de gestion du risque de crédit en microfinance
"""

import dash
from dash import Dash, html
import dash_bootstrap_components as dbc
from config import COMPANY_NAME

# ==================== INITIALISATION ====================
app = Dash(
    __name__,
    use_pages=True,  # Active le mode multi-pages
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        dbc.icons.FONT_AWESOME  # Pour les icônes
    ],
    suppress_callback_exceptions=True,
    title=f"{COMPANY_NAME} - Credit Risk Dashboard"
)

server = app.server  # Pour déploiement éventuel

# ==================== NAVBAR ====================
navbar = dbc.Navbar(
    dbc.Container([
        dbc.Row([
            dbc.Col([
                html.Img(src="/assets/logo.png", height="45px", className="me-2"),
            ], width="auto"),
            dbc.Col([
                dbc.NavbarBrand(COMPANY_NAME, className="ms-2 fw-bold fs-4")
            ], width="auto")
        ], align="center", className="g-0"),

        dbc.Nav([
            dbc.NavItem(dbc.NavLink([
                html.I(className="fas fa-home me-1"),
                "Accueil"
            ], href="/", active="exact")),
            dbc.NavItem(dbc.NavLink([
                html.I(className="fas fa-chart-bar me-1"),
                "Analyse"
            ], href="/analyse", active="exact")),
            dbc.NavItem(dbc.NavLink([
                html.I(className="fas fa-robot me-1"),
                "Modélisation"
            ], href="/modelisation", active="exact")),
        ], navbar=True)
    ], fluid=True),
    color="dark",
    dark=True,
    className="mb-4",
    sticky="top"
)

# ==================== LAYOUT PRINCIPAL ====================
app.layout = dbc.Container([
    navbar,
    dash.page_container  # Contenu dynamique des pages
], fluid=True, className="px-4")

# ==================== LANCEMENT ====================
if __name__ == '__main__':
    print("=" * 60)
    print(f" Lancement du dashboard {COMPANY_NAME}")
    print("=" * 60)
    print(" URL : http://127.0.0.1:8050")
    print(" Arrêter avec Ctrl+C")
    print("=" * 60)

    app.run_server(debug=False, port=8050, host='127.0.0.1')