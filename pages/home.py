"""
Page 0 - Présentation institutionnelle RISKORA Analytics
"""

import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
from config import (
    COMPANY_NAME, COMPANY_TAGLINE, VISION, MISSION,
    VALEURS, TEAM_MEMBERS, WELCOME_MESSAGE
)

dash.register_page(__name__, path='/', name='Accueil')

# ==================== SECTIONS ====================

# Section Hero (Bannière d'accueil)
hero_section = dbc.Container([
    dbc.Row([
        dbc.Col([
            # Logo RISKORA
            html.Img(
                src="/assets/logo.png",
                style={'height': '150px', 'marginBottom': '20px'},
                className="img-fluid"
            ),
            html.H1(COMPANY_NAME, className="display-3 fw-bold text-primary mb-3"),
            html.P(COMPANY_TAGLINE, className="lead text-muted fs-4 mb-4"),
            html.Hr(className="my-4"),
            dcc.Markdown(WELCOME_MESSAGE, className="fs-5"),
        ], width=12, className="text-center py-5")
    ])
], fluid=True, className="bg-light rounded-3 mb-5 shadow")

# Section Vision/Mission/Valeurs
vmv_section = dbc.Row([
    # Vision
    dbc.Col([
        dbc.Card([
            dbc.CardHeader([
                html.I(className="fas fa-bullseye me-2"),
                html.H4(" Vision", className="d-inline mb-0 text-white")
            ], className="bg-primary"),
            dbc.CardBody([
                html.P(VISION, className="card-text", style={'textAlign': 'justify'})
            ])
        ], className="h-100 shadow-sm hover-shadow")
    ], md=4, className="mb-4"),

    # Mission
    dbc.Col([
        dbc.Card([
            dbc.CardHeader([
                html.I(className="fas fa-rocket me-2"),
                html.H4(" Mission", className="d-inline mb-0 text-white")
            ], className="bg-success"),
            dbc.CardBody([
                html.Ul([html.Li(item, className="mb-2") for item in MISSION], className="mb-0")
            ])
        ], className="h-100 shadow-sm hover-shadow")
    ], md=4, className="mb-4"),

    # Valeurs
    dbc.Col([
        dbc.Card([
            dbc.CardHeader([
                html.I(className="fas fa-gem me-2"),
                html.H4(" Valeurs", className="d-inline mb-0 text-white")
            ], className="bg-info"),
            dbc.CardBody([
                html.Ul([html.Li(item, className="mb-2") for item in VALEURS], className="mb-0")
            ])
        ], className="h-100 shadow-sm hover-shadow")
    ], md=4, className="mb-4"),
], className="mb-5")

# Section Équipe avec photos
team_cards = []
photos = ['photo1.png', 'photo2.png', 'photo3.png', 'photo4.png']

for i, member in enumerate(TEAM_MEMBERS):
    card = dbc.Col([
        dbc.Card([
            dbc.CardBody([
                # Photo du membre
                html.Div([
                    html.Img(
                        src=f"/assets/{photos[i]}",
                        style={
                            'width': '120px',
                            'height': '120px',
                            'borderRadius': '50%',
                            'objectFit': 'cover',
                            'border': '4px solid #3498db',
                            'marginBottom': '15px'
                        },
                        className="img-fluid"
                    )
                ], className="text-center"),

                # Emoji et rôle
                html.Div([
                    html.H2(member['icon'], className="mb-2"),
                    html.H5(member['role'], className="card-title text-primary fw-bold mb-2",
                           style={'minHeight': '60px', 'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center'}),
                ], className="text-center"),

                # Nom
                html.H6(member['name'], className="card-subtitle mb-3 text-muted text-center fw-bold"),

                # Description
                html.P(member['description'], className="card-text small text-center",
                      style={'textAlign': 'justify'})
            ])
        ], className="h-100 shadow hover-shadow", style={'transition': 'all 0.3s ease'})
    ], md=6, lg=3, className="mb-4")
    team_cards.append(card)

team_section = html.Div([
    html.Div([
        html.I(className="fas fa-users me-2 text-primary", style={'fontSize': '2rem'}),
        html.H2(" Notre Équipe", className="d-inline text-center fw-bold")
    ], className="text-center mb-4"),
    dbc.Row(team_cards)
], className="mb-5")

# Section Dashboard
dashboard_section = dbc.Card([
    dbc.CardHeader([
        html.I(className="fas fa-chart-line me-2"),
        html.H3(" Architecture du Dashboard", className="d-inline mb-0 text-white")
    ], className="bg-dark"),
    dbc.CardBody([
        html.P(
            "Le tableau de bord de risque de crédit développé par RISKORA Analytics "
            "est structuré autour de trois pages principales :",
            className="mb-4 fs-5"
        ),
        dbc.ListGroup([
            dbc.ListGroupItem([
                html.Div([
                    html.I(className="fas fa-home me-3 text-primary", style={'fontSize': '1.5rem'}),
                    html.Div([
                        html.Strong("Page 0 : ", className="text-primary fs-5"),
                        html.Span("Présentation institutionnelle", className="fs-5"),
                        html.Br(),
                        html.Small("(vous y êtes actuellement)", className="text-muted fst-italic")
                    ], style={'display': 'inline-block'})
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], className="border-start border-primary border-4 mb-2 py-3"),

            dbc.ListGroupItem([
                html.Div([
                    html.I(className="fas fa-chart-bar me-3 text-success", style={'fontSize': '1.5rem'}),
                    html.Div([
                        html.Strong("Page 1 : ", className="text-success fs-5"),
                        html.Span("Analyse exploratoire et suivi du risque", className="fs-5"),
                        html.Br(),
                        html.Small("KPIs, segmentation clients, visualisations interactives", className="text-muted")
                    ], style={'display': 'inline-block'})
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], className="border-start border-success border-4 mb-2 py-3"),

            dbc.ListGroupItem([
                html.Div([
                    html.I(className="fas fa-robot me-3 text-info", style={'fontSize': '1.5rem'}),
                    html.Div([
                        html.Strong("Page 2 : ", className="text-info fs-5"),
                        html.Span("Modélisation et prédiction du défaut", className="fs-5"),
                        html.Br(),
                        html.Small("Modèles LDA/QDA, prédiction en temps réel, export PDF", className="text-muted")
                    ], style={'display': 'inline-block'})
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], className="border-start border-info border-4 py-3"),
        ], className="mb-4"),

        html.P(
            "Cette structuration permet une lecture progressive, allant du contexte "
            "institutionnel à l'aide à la décision opérationnelle.",
            className="text-muted fst-italic mb-4"
        ),

        html.Div([
            dbc.Button([
                html.I(className="fas fa-chart-pie me-2"),
                " Commencer l'analyse"
            ], href="/analyse", color="primary", size="lg", className="me-3 px-5 shadow"),

            dbc.Button([
                html.I(className="fas fa-brain me-2"),
                " Voir la modélisation"
            ], href="/modelisation", color="success", size="lg", className="px-5 shadow"),
        ], className="text-center mt-4")
    ])
], className="shadow mb-5")

# Section Témoignage / Citation
quote_section = dbc.Card([
    dbc.CardBody([
        html.Blockquote([
            html.P([
                html.I(className="fas fa-quote-left me-2 text-primary"),
                '"La gestion du risque de crédit est au cœur de la finance inclusive. '
                'Des outils analytiques performants permettent de prendre des décisions '
                'éclairées tout en protégeant les institutions de microfinance."',
                html.I(className="fas fa-quote-right ms-2 text-primary"),
            ], className="fs-5 mb-3 fst-italic"),
            html.Footer([
                "— ",
                html.Cite("Équipe RISKORA Analytics", className="fw-bold")
            ], className="blockquote-footer text-end")
        ], className="mb-0")
    ])
], className="bg-light border-start border-primary border-5 shadow-sm mb-5")

# ==================== LAYOUT ====================
layout = dbc.Container([
    hero_section,
    vmv_section,
    team_section,
    quote_section,
    dashboard_section,

    # Footer
    html.Hr(className="my-5"),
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
                    html.Li(html.A("Accueil", href="/", className="text-decoration-none")),
                    html.Li(html.A("Analyse", href="/analyse", className="text-decoration-none")),
                    html.Li(html.A("Modélisation", href="/modelisation", className="text-decoration-none")),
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
], fluid=True)