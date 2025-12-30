"""
Composants réutilisables pour le dashboard
"""

from dash import html
import dash_bootstrap_components as dbc
from config import COMPANY_NAME


def create_footer(current_page='home'):
    """
    Crée un footer unifié pour toutes les pages

    Args:
        current_page (str): 'home', 'analyse', 'modelisation'

    Returns:
        dash component: Footer
    """
    # Définir les boutons de navigation selon la page
    if current_page == 'home':
        nav_buttons = [
            dbc.Button([
                html.I(className="fas fa-chart-pie me-2"),
                " Commencer l'analyse"
            ], href="/analyse", color="primary", size="lg", className="me-3 px-5 shadow"),

            dbc.Button([
                html.I(className="fas fa-brain me-2"),
                " Voir la modélisation"
            ], href="/modelisation", color="success", size="lg", className="px-5 shadow"),
        ]
    elif current_page == 'analyse':
        nav_buttons = [
            dbc.Button([
                html.I(className="fas fa-home me-2"),
                " Retour Accueil"
            ], href="/", color="secondary", size="lg", outline=True, className="me-3 px-4 shadow"),

            dbc.Button([
                html.I(className="fas fa-arrow-right me-2"),
                " Passer à la Modélisation"
            ], href="/modelisation", color="success", size="lg", className="px-4 shadow"),
        ]
    else:  # modelisation
        nav_buttons = [
            dbc.Button([
                html.I(className="fas fa-home me-2"),
                " Retour Accueil"
            ], href="/", color="secondary", size="lg", outline=True, className="me-3 px-4 shadow"),

            dbc.Button([
                html.I(className="fas fa-arrow-left me-2"),
                " Retour à l'Analyse"
            ], href="/analyse", color="primary", size="lg", outline=True, className="px-4 shadow"),
        ]

    footer = html.Div([
        # Section navigation
        dbc.Card([
            dbc.CardBody([
                html.H4(" Navigation", className="text-center mb-4"),
                html.Div(nav_buttons, className="text-center")
            ])
        ], className="shadow-sm mb-4"),

        # Séparateur
        html.Hr(className="my-4"),

        # Footer informations
        html.Footer([
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.Img(src="/assets/logo.png", style={'height': '50px'}, className="mb-2"),
                        html.P([
                            html.Strong(COMPANY_NAME),
                            html.Br(),
                            "Solutions analytiques pour la microfinance",
                            html.Br(),
                            html.Small("© 2026 - Tous droits réservés", className="text-muted")
                        ], className="small")
                    ])
                ], md=4, className="text-center text-md-start mb-3"),

                dbc.Col([
                    html.H6("Liens Rapides", className="fw-bold mb-3"),
                    html.Ul([
                        html.Li(html.A(" Accueil", href="/", className="text-decoration-none")),
                        html.Li(html.A(" Analyse", href="/analyse", className="text-decoration-none")),
                        html.Li(html.A(" Modélisation", href="/modelisation", className="text-decoration-none")),
                    ], className="list-unstyled")
                ], md=4, className="text-center mb-3"),

                dbc.Col([
                    html.H6("Contact", className="fw-bold mb-3"),
                    html.P([
                        html.I(className="fas fa-envelope me-2"),
                        html.A("contact@riskora.com", href="mailto:contact@riskora.com",
                               className="text-decoration-none"),
                        html.Br(),
                        html.I(className="fas fa-globe me-2"),
                        html.A("www.riskora-analytics.com", href="#",
                               className="text-decoration-none"),
                    ], className="small")
                ], md=4, className="text-center text-md-end mb-3"),
            ])
        ], className="py-4 bg-light rounded")
    ])

    return footer