"""
Page 1 - Analyse exploratoire et suivi du risque
"""

import dash
from dash import html, dcc, callback, Input, Output, dash_table
import dash_bootstrap_components as dbc
import pandas as pd

# Import des fonctions utilitaires
from utils.data_loader import load_data, get_unique_values, filter_data
from utils.kpi_calculator import create_kpi_cards_data, format_kpi_value
from utils.visualization import (
    create_histogram_dsti, create_boxplot_dsti, create_scatter_plot,
    create_correlation_matrix, create_bar_chart_by_category
)
from utils.risk_analysis import (
    perform_clustering, analyze_clusters, compare_risk_profiles,
    create_radar_chart_comparison
)
from utils.components import create_footer
from config import LABELS_FR

dash.register_page(__name__, path='/analyse', name='Analyse')

# Charger les données au démarrage
try:
    df_global = load_data()
    DATA_LOADED = True

    # Effectuer le clustering
    df_global, kmeans_model = perform_clustering(df_global, n_clusters=4)
    cluster_stats = analyze_clusters(df_global)

    # Comparer profils
    risk_comparison = compare_risk_profiles(df_global)

except Exception as e:
    print(f" Erreur de chargement des données : {e}")
    DATA_LOADED = False
    df_global = pd.DataFrame()
    cluster_stats = pd.DataFrame()
    risk_comparison = {}

# ==================== CONTENU ONGLET 0 : VUE D'ENSEMBLE ====================

tab_vue_ensemble = html.Div([
    html.H3(" ", className="mb-3 mt-4"),
    html.P("Statistiques descriptives complètes de votre portefeuille de clients", className="text-muted mb-4"),

    # ========== BLOC 1 : Statistiques Globales ==========
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.I(className="fas fa-users fa-2x text-primary mb-2"),
                        html.H6("Nombre total de clients", className="text-muted mb-1"),
                        html.H2(id="stat-total-clients", className="text-primary fw-bold mb-0")
                    ], className="text-center")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.I(className="fas fa-exclamation-triangle fa-2x text-danger mb-2"),
                        html.H6("Clients en défaut", className="text-muted mb-1"),
                        html.H2(id="stat-total-defauts", className="text-danger fw-bold mb-0"),
                        html.Small(id="stat-pct-defauts", className="text-muted")
                    ], className="text-center")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.I(className="fas fa-check-circle fa-2x text-success mb-2"),
                        html.H6("Clients sains", className="text-muted mb-1"),
                        html.H2(id="stat-total-sains", className="text-success fw-bold mb-0"),
                        html.Small(id="stat-pct-sains", className="text-muted")
                    ], className="text-center")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.Div([
                        html.I(className="fas fa-money-bill-wave fa-2x text-info mb-2"),
                        html.H6("Encours total", className="text-muted mb-1"),
                        html.H2(id="stat-encours-total", className="text-info fw-bold mb-0"),
                        html.Small("Montant total des prêts", className="text-muted")
                    ], className="text-center")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),
    ], className="mb-4"),

    html.Hr(),

    # ========== BLOC 2 : Statistiques Démographiques ==========
    html.H4(" Caractéristiques Démographiques", className="mb-3"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Âge des Clients", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="demo-age-mean", className="text-primary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="demo-age-median", className="text-primary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="demo-age-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="demo-age-max", className="text-secondary fw-bold")
                        ], width=3),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=6),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Revenu Mensuel (XOF)", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="demo-revenu-mean", className="text-success fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="demo-revenu-median", className="text-success fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="demo-revenu-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="demo-revenu-max", className="text-secondary fw-bold")
                        ], width=3),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=6),
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Nombre de Dépendants", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="demo-dependants-mean", className="text-warning fw-bold")
                        ], width=4),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="demo-dependants-median", className="text-warning fw-bold")
                        ], width=4),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="demo-dependants-max", className="text-secondary fw-bold")
                        ], width=4),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=12),
    ]),

    html.Hr(),

    # ========== BLOC 3 : Caractéristiques des Prêts ==========
    html.H4(" Caractéristiques des Prêts", className="mb-3"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Montant du Prêt (XOF)", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="pret-montant-mean", className="text-info fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="pret-montant-median", className="text-info fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="pret-montant-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="pret-montant-max", className="text-secondary fw-bold")
                        ], width=3),
                    ]),
                    html.Hr(className="my-2"),
                    dbc.Row([
                        dbc.Col([
                            html.Small("Écart-type", className="text-muted d-block"),
                            html.H6(id="pret-montant-std", className="text-muted")
                        ], width=6),
                        dbc.Col([
                            html.Small("Coefficient de variation", className="text-muted d-block"),
                            html.H6(id="pret-montant-cv", className="text-muted")
                        ], width=6),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=6),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Durée du Prêt (mois)", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="pret-duree-mean", className="text-purple fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="pret-duree-median", className="text-purple fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="pret-duree-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="pret-duree-max", className="text-secondary fw-bold")
                        ], width=3),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=6),
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Taux d'Intérêt (%)", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="pret-taux-mean", className="text-danger fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="pret-taux-median", className="text-danger fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="pret-taux-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="pret-taux-max", className="text-secondary fw-bold")
                        ], width=3),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=6),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("⚠ Ratio DSTI (%)", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="pret-dsti-mean", className="text-warning fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="pret-dsti-median", className="text-warning fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="pret-dsti-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="pret-dsti-max", className="text-secondary fw-bold")
                        ], width=3),
                    ])
                ])
            ], className="shadow-sm mb-3")
        ], md=6),
    ]),

    html.Hr(),

    # ========== BLOC 4 : Indicateurs de Risque ==========
    html.H4("⚠ Indicateurs de Risque", className="mb-3"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Jours de Retard (12 mois)", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Small("Moyenne", className="text-muted d-block"),
                            html.H5(id="risque-retard-mean", className="text-danger fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Médiane", className="text-muted d-block"),
                            html.H5(id="risque-retard-median", className="text-danger fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Min", className="text-muted d-block"),
                            html.H5(id="risque-retard-min", className="text-secondary fw-bold")
                        ], width=3),
                        dbc.Col([
                            html.Small("Max", className="text-muted d-block"),
                            html.H5(id="risque-retard-max", className="text-secondary fw-bold")
                        ], width=3),
                    ]),
                    html.Hr(className="my-2"),
                    html.Div(id="risque-retard-distrib", className="small text-muted")
                ])
            ], className="shadow-sm mb-3")
        ], md=12),
    ]),

    html.Hr(),

    # ========== BLOC 5 : Répartition Géographique et Sectorielle ==========
    html.H4(" Répartition par Catégorie", className="mb-3"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Par Région", className="mb-0")),
                dbc.CardBody([
                    html.Div(id="distrib-region")
                ])
            ], className="shadow-sm")
        ], md=4),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Par Secteur d'Activité", className="mb-0")),
                dbc.CardBody([
                    html.Div(id="distrib-secteur")
                ])
            ], className="shadow-sm")
        ], md=4),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Par Canal d'Octroi", className="mb-0")),
                dbc.CardBody([
                    html.Div(id="distrib-canal")
                ])
            ], className="shadow-sm")
        ], md=4),
    ], className="mb-5"),
])

# ==================== CONTENU ONGLET 1 : ANALYSE GLOBALE ====================
tab_analyse_globale = html.Div([
    # KPIs
    html.H3(" ", className="mb-3 mt-4"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6("Taux de défaut global", className="card-title text-muted mb-2"),
                    html.H2("--.--%", id="kpi-taux-global", className="text-danger fw-bold mb-0")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6(id="kpi-region-label", className="card-title text-muted mb-2"),
                    html.H2("--.--%", id="kpi-taux-region", className="text-warning fw-bold mb-0")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6(id="kpi-secteur-label", className="card-title text-muted mb-2"),
                    html.H2("--.--%", id="kpi-taux-secteur", className="text-info fw-bold mb-0")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),

        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H6(id="kpi-canal-label", className="card-title text-muted mb-2"),
                    html.H2("--.--%", id="kpi-taux-canal", className="text-success fw-bold mb-0")
                ])
            ], className="shadow-sm h-100")
        ], md=3, className="mb-3"),
    ], className="mb-4"),

    html.Hr(),

    # Filtres
    html.H3(" Filtres Interactifs", className="mb-3"),

    dbc.Row([
        dbc.Col([
            html.Label("Région", className="fw-bold"),
            dcc.Dropdown(
                id='filter-region',
                options=[],
                placeholder="Toutes les régions",
                multi=True,
                className="mb-2"
            )
        ], md=3),

        dbc.Col([
            html.Label("Secteur d'activité", className="fw-bold"),
            dcc.Dropdown(
                id='filter-secteur',
                options=[],
                placeholder="Tous les secteurs",
                multi=True,
                className="mb-2"
            )
        ], md=3),

        dbc.Col([
            html.Label("Canal d'octroi", className="fw-bold"),
            dcc.Dropdown(
                id='filter-canal',
                options=[],
                placeholder="Tous les canaux",
                multi=True,
                className="mb-2"
            )
        ], md=3),

        dbc.Col([
            html.Label("Montant du prêt (XOF)", className="fw-bold"),
            dcc.RangeSlider(
                id='filter-montant',
                min=0,
                max=10000000,
                step=100000,
                value=[0, 10000000],
                marks={0: '0', 5000000: '5M', 10000000: '10M'},
                tooltip={"placement": "bottom", "always_visible": True}
            )
        ], md=3),
    ], className="mb-5"),

    html.Hr(),

    # Graphiques
    html.H3(" Visualisations Interactives", className="mb-3"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5(" Distribution du DSTI", className="mb-0"),
                    html.Small(" (Debt Service to Income)", className="text-muted")
                ]),
                dbc.CardBody([
                    dbc.Tabs([
                        dbc.Tab(dcc.Graph(id='graph-dsti-histogram'), label="Histogramme"),
                        dbc.Tab(dcc.Graph(id='graph-dsti-boxplot'), label="Boxplot"),
                    ])
                ])
            ], className="shadow-sm mb-4")
        ], md=12),
    ]),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Analyse bivariée", className="mb-0")),
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            html.Label("Axe X:", className="fw-bold"),
                            dcc.Dropdown(id='scatter-x-axis', options=[], value='revenu_mensuel_xof', clearable=False)
                        ], md=6),
                        dbc.Col([
                            html.Label("Axe Y:", className="fw-bold"),
                            dcc.Dropdown(id='scatter-y-axis', options=[], value='montant_pret_xof', clearable=False)
                        ], md=6),
                    ], className="mb-3"),
                    dcc.Graph(id='graph-scatter')
                ])
            ], className="shadow-sm")
        ], md=7),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Taux de défaut par catégorie", className="mb-0")),
                dbc.CardBody([
                    html.Label("Catégorie:", className="fw-bold"),
                    dcc.Dropdown(
                        id='category-selector',
                        options=[
                            {'label': 'Région', 'value': 'region'},
                            {'label': 'Secteur', 'value': 'secteur_activite'},
                            {'label': 'Canal', 'value': 'canal_octroi'}
                        ],
                        value='region',
                        clearable=False,
                        className="mb-3"
                    ),
                    dcc.Graph(id='graph-category-bar')
                ])
            ], className="shadow-sm")
        ], md=5),
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Matrice de corrélation", className="mb-0")),
                dbc.CardBody([dcc.Graph(id='graph-correlation')])
            ], className="shadow-sm")
        ], md=12),
    ], className="mb-4"),

    html.Hr(),

    # Table
    html.H3(" Table de données interactive", className="mb-3"),
    html.P("Explorez les données clients en détail.", className="text-muted"),
    html.Div(id='data-table-container', className="mb-4"),
])

# ====================  ONGLET 2 : SEGMENTATION ====================
tab_segmentation = html.Div([
    html.H3("", className="text-info mb-3 mt-4"),
    html.P("Analyse avancée : clustering automatique et comparaison des profils clients", className="text-muted mb-4"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Segments de Clientèle (K-Means)", className="mb-0")),
                dbc.CardBody([
                    html.P("Les clients ont été segmentés en 4 groupes selon leur profil de risque.", className="text-muted small mb-3"),
                    html.Div(id='cluster-stats-table')
                ])
            ], className="shadow-sm")
        ], md=12),
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5("️ Profil Type : Sains vs Défaillants", className="mb-0")),
                dbc.CardBody([dcc.Graph(id='graph-radar-profiles')])
            ], className="shadow-sm")
        ], md=6),

        dbc.Col([
            dbc.Card([
                dbc.CardHeader(html.H5(" Visualisation des Segments", className="mb-0")),
                dbc.CardBody([
                    html.Label("Axe X:", className="fw-bold"),
                    dcc.Dropdown(
                        id='cluster-x-axis',
                        options=[
                            {'label': 'Revenu', 'value': 'revenu_mensuel_xof'},
                            {'label': 'Montant', 'value': 'montant_pret_xof'},
                            {'label': 'DSTI', 'value': 'dsti_pct'},
                        ],
                        value='revenu_mensuel_xof',
                        clearable=False,
                        className="mb-2"
                    ),
                    html.Label("Axe Y:", className="fw-bold"),
                    dcc.Dropdown(
                        id='cluster-y-axis',
                        options=[
                            {'label': 'Revenu', 'value': 'revenu_mensuel_xof'},
                            {'label': 'Montant', 'value': 'montant_pret_xof'},
                            {'label': 'DSTI', 'value': 'dsti_pct'},
                        ],
                        value='montant_pret_xof',
                        clearable=False,
                        className="mb-3"
                    ),
                    dcc.Graph(id='graph-cluster-scatter')
                ])
            ], className="shadow-sm")
        ], md=6),
    ], className="mb-5")
])

# ==================== LAYOUT PRINCIPAL ====================
layout = dbc.Container([
    # Titre
    dbc.Row([
        dbc.Col([
            html.H1(" Analyse Exploratoire & Suivi du Risque", className="text-primary fw-bold mb-3"),
            html.P("Comprendre les facteurs de défaut et segmenter les profils clients", className="lead text-muted")
        ])
    ], className="mb-4"),

    html.Hr(),

    # ONGLETS (avec le nouvel onglet en 1ère position)
    dbc.Tabs([
        dbc.Tab(tab_vue_ensemble, label=" Vue d'ensemble", tab_id="tab-overview"),  # NOUVEAU
        dbc.Tab(tab_analyse_globale, label=" Analyse Globale", tab_id="tab-global"),
        dbc.Tab(tab_segmentation, label=" Segmentation & Profils", tab_id="tab-segmentation"),
    ], id="tabs-analyse", active_tab="tab-overview", className="mb-4"),

    # FOOTER
    html.Hr(className="my-5"),
    create_footer('analyse')

], fluid=True)

# ==================== CALLBACKS  ====================

@callback(
    [Output('filter-region', 'options'),
     Output('filter-secteur', 'options'),
     Output('filter-canal', 'options'),
     Output('scatter-x-axis', 'options'),
     Output('scatter-y-axis', 'options'),
     Output('filter-montant', 'max'),
     Output('filter-montant', 'value')],
    Input('filter-region', 'id')
)
def initialize_filters(_):
    if not DATA_LOADED:
        return [], [], [], [], [], 10000000, [0, 10000000]

    regions = [{'label': r, 'value': r} for r in get_unique_values(df_global, 'region')]
    secteurs = [{'label': s, 'value': s} for s in get_unique_values(df_global, 'secteur_activite')]
    canaux = [{'label': c, 'value': c} for c in get_unique_values(df_global, 'canal_octroi')]

    numeric_cols = df_global.select_dtypes(include=['int64', 'float64']).columns.tolist()
    numeric_cols = [col for col in numeric_cols if col != 'defaut_90j']
    axis_options = [{'label': LABELS_FR.get(col, col), 'value': col} for col in numeric_cols]

    max_montant = int(df_global['montant_pret_xof'].max())

    return regions, secteurs, canaux, axis_options, axis_options, max_montant, [0, max_montant]


@callback(
    [Output('kpi-taux-global', 'children'),
     Output('kpi-taux-region', 'children'),
     Output('kpi-taux-secteur', 'children'),
     Output('kpi-taux-canal', 'children'),
     Output('kpi-region-label', 'children'),
     Output('kpi-secteur-label', 'children'),
     Output('kpi-canal-label', 'children')],
    [Input('filter-region', 'value'),
     Input('filter-secteur', 'value'),
     Input('filter-canal', 'value'),
     Input('filter-montant', 'value')]
)
def update_kpis(regions, secteurs, canaux, montant_range):
    if not DATA_LOADED:
        return "--.--%", "--.--%", "--.--%", "--.--%", "Par région", "Par secteur", "Par canal"

    df_filtered = filter_data(df_global, regions, secteurs, canaux, montant_range)

    if len(df_filtered) == 0:
        return "0.0%", "0.0%", "0.0%", "0.0%", "Par région", "Par secteur", "Par canal"

    kpis = create_kpi_cards_data(df_filtered)

    return (
        format_kpi_value(kpis['global']['value']),
        format_kpi_value(kpis['region']['value']),
        format_kpi_value(kpis['secteur']['value']),
        format_kpi_value(kpis['canal']['value']),
        kpis['region']['label'],
        kpis['secteur']['label'],
        kpis['canal']['label']
    )


@callback(
    [Output('graph-dsti-histogram', 'figure'),
     Output('graph-dsti-boxplot', 'figure')],
    [Input('filter-region', 'value'),
     Input('filter-secteur', 'value'),
     Input('filter-canal', 'value'),
     Input('filter-montant', 'value')]
)
def update_dsti_graphs(regions, secteurs, canaux, montant_range):
    if not DATA_LOADED:
        return {}, {}

    df_filtered = filter_data(df_global, regions, secteurs, canaux, montant_range)

    return create_histogram_dsti(df_filtered), create_boxplot_dsti(df_filtered)


@callback(
    Output('graph-scatter', 'figure'),
    [Input('scatter-x-axis', 'value'),
     Input('scatter-y-axis', 'value'),
     Input('filter-region', 'value'),
     Input('filter-secteur', 'value'),
     Input('filter-canal', 'value'),
     Input('filter-montant', 'value')]
)
def update_scatter(x_col, y_col, regions, secteurs, canaux, montant_range):
    if not DATA_LOADED or not x_col or not y_col:
        return {}

    df_filtered = filter_data(df_global, regions, secteurs, canaux, montant_range)

    return create_scatter_plot(df_filtered, x_col, y_col)


@callback(
    Output('graph-category-bar', 'figure'),
    [Input('category-selector', 'value'),
     Input('filter-region', 'value'),
     Input('filter-secteur', 'value'),
     Input('filter-canal', 'value'),
     Input('filter-montant', 'value')]
)
def update_category_bar(category, regions, secteurs, canaux, montant_range):
    if not DATA_LOADED or not category:
        return {}

    df_filtered = filter_data(df_global, regions, secteurs, canaux, montant_range)

    return create_bar_chart_by_category(df_filtered, category)


@callback(
    Output('graph-correlation', 'figure'),
    [Input('filter-region', 'value'),
     Input('filter-secteur', 'value'),
     Input('filter-canal', 'value'),
     Input('filter-montant', 'value')]
)
def update_correlation(regions, secteurs, canaux, montant_range):
    if not DATA_LOADED:
        return {}

    df_filtered = filter_data(df_global, regions, secteurs, canaux, montant_range)

    return create_correlation_matrix(df_filtered)


@callback(
    Output('data-table-container', 'children'),
    [Input('filter-region', 'value'),
     Input('filter-secteur', 'value'),
     Input('filter-canal', 'value'),
     Input('filter-montant', 'value')]
)
def update_data_table(regions, secteurs, canaux, montant_range):
    if not DATA_LOADED:
        return html.P("Aucune donnée disponible", className="text-muted")

    df_filtered = filter_data(df_global, regions, secteurs, canaux, montant_range)

    if len(df_filtered) == 0:
        return dbc.Alert("Aucun client ne correspond aux filtres", color="info")

    df_display = df_filtered.head(500)

    columns_to_display = [
        'region', 'secteur_activite', 'canal_octroi', 'age',
        'revenu_mensuel_xof', 'montant_pret_xof', 'duree_mois',
        'dsti_pct', 'jours_retard_12m', 'defaut_90j'
    ]

    df_display = df_display[columns_to_display]

    table = dash_table.DataTable(
        data=df_display.to_dict('records'),
        columns=[
            {'name': LABELS_FR.get(col, col), 'id': col}
            for col in df_display.columns
        ],
        page_size=20,
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'left', 'padding': '10px', 'fontSize': '14px'},
        style_header={'backgroundColor': '#3498db', 'color': 'white', 'fontWeight': 'bold'},
        style_data_conditional=[
            {'if': {'filter_query': '{defaut_90j} = 1'}, 'backgroundColor': '#ffebee', 'color': '#c62828'}
        ],
        filter_action="native",
        sort_action="native",
        sort_mode="multi"
    )

    info_text = html.P(f"Affichage de {len(df_display)} clients sur {len(df_filtered)}.", className="text-muted mt-2")

    return html.Div([table, info_text])


@callback(
    Output('cluster-stats-table', 'children'),
    Input('cluster-stats-table', 'id')
)
def display_cluster_stats(_):
    if not DATA_LOADED or cluster_stats.empty:
        return html.P("Données non disponibles", className="text-muted")

    table_data = []

    for _, row in cluster_stats.iterrows():
        if row['taux_defaut'] < 10:
            badge_color = 'success'
        elif row['taux_defaut'] < 25:
            badge_color = 'warning'
        else:
            badge_color = 'danger'

        table_data.append(
            dbc.Card([
                dbc.CardBody([
                    html.H5(f"Segment {int(row['cluster']) + 1}", className="text-primary mb-3"),
                    dbc.Row([
                        dbc.Col([
                            html.Small("Clients", className="text-muted"),
                            html.H6(f"{int(row['n_clients'])}", className="mb-2")
                        ], width=4),
                        dbc.Col([
                            html.Small("Taux défaut", className="text-muted"),
                            html.H6([dbc.Badge(f"{row['taux_defaut']:.1f}%", color=badge_color)], className="mb-2")
                        ], width=4),
                        dbc.Col([
                            html.Small("DSTI moyen", className="text-muted"),
                            html.H6(f"{row['dsti_moyen']:.1f}%", className="mb-2")
                        ], width=4),
                    ]),
                    html.Hr(className="my-2"),
                    html.Small([
                        f"Revenu: {row['revenu_moyen']:,.0f} XOF | ",
                        f"Montant: {row['montant_moyen']:,.0f} XOF | ",
                        f"Retards: {row['retard_moyen']:.0f}j"
                    ], className="text-muted")
                ])
            ], className="mb-3 shadow-sm")
        )

    return html.Div(table_data)


@callback(
    Output('graph-radar-profiles', 'figure'),
    Input('graph-radar-profiles', 'id')
)
def display_radar_comparison(_):
    if not DATA_LOADED or not risk_comparison:
        return {}

    cols_to_plot = ['dsti_pct', 'jours_retard_12m', 'montant_pret_xof', 'revenu_mensuel_xof', 'anciennete_relation_mois']

    return create_radar_chart_comparison(risk_comparison, LABELS_FR, cols_to_plot)


@callback(
    Output('graph-cluster-scatter', 'figure'),
    [Input('cluster-x-axis', 'value'),
     Input('cluster-y-axis', 'value')]
)
def display_cluster_scatter(x_col, y_col):
    if not DATA_LOADED or not x_col or not y_col:
        return {}

    import plotly.express as px

    fig = px.scatter(
        df_global,
        x=x_col,
        y=y_col,
        color='cluster',
        title=f"{LABELS_FR.get(x_col, x_col)} vs {LABELS_FR.get(y_col, y_col)}",
        labels={
            x_col: LABELS_FR.get(x_col, x_col),
            y_col: LABELS_FR.get(y_col, y_col),
            'cluster': 'Segment'
        },
        color_continuous_scale='Viridis',
        opacity=0.6,
        template='plotly_white'
    )

    fig.update_layout(height=400)

    return fig


@callback(
    [Output('stat-total-clients', 'children'),
     Output('stat-total-defauts', 'children'),
     Output('stat-pct-defauts', 'children'),
     Output('stat-total-sains', 'children'),
     Output('stat-pct-sains', 'children'),
     Output('stat-encours-total', 'children')],
    Input('stat-total-clients', 'id')
)
def update_global_stats(_):
    """Statistiques globales de la base"""
    if not DATA_LOADED:
        return "0", "0", "(0%)", "0", "(0%)", "0 XOF"

    total_clients = len(df_global)
    total_defauts = df_global['defaut_90j'].sum()
    pct_defauts = (total_defauts / total_clients * 100) if total_clients > 0 else 0
    total_sains = total_clients - total_defauts
    pct_sains = 100 - pct_defauts
    encours_total = df_global['montant_pret_xof'].sum()

    return (
        f"{total_clients:,}",
        f"{int(total_defauts):,}",
        f"({pct_defauts:.1f}%)",
        f"{int(total_sains):,}",
        f"({pct_sains:.1f}%)",
        f"{encours_total:,.0f} XOF"
    )


@callback(
    [Output('demo-age-mean', 'children'),
     Output('demo-age-median', 'children'),
     Output('demo-age-min', 'children'),
     Output('demo-age-max', 'children'),
     Output('demo-revenu-mean', 'children'),
     Output('demo-revenu-median', 'children'),
     Output('demo-revenu-min', 'children'),
     Output('demo-revenu-max', 'children'),
     Output('demo-dependants-mean', 'children'),
     Output('demo-dependants-median', 'children'),
     Output('demo-dependants-max', 'children')],
    Input('demo-age-mean', 'id')
)
def update_demo_stats(_):
    """Statistiques démographiques"""
    if not DATA_LOADED:
        return ["--"] * 11

    return (
        f"{df_global['age'].mean():.1f} ans",
        f"{df_global['age'].median():.0f} ans",
        f"{df_global['age'].min():.0f} ans",
        f"{df_global['age'].max():.0f} ans",
        f"{df_global['revenu_mensuel_xof'].mean():,.0f}",
        f"{df_global['revenu_mensuel_xof'].median():,.0f}",
        f"{df_global['revenu_mensuel_xof'].min():,.0f}",
        f"{df_global['revenu_mensuel_xof'].max():,.0f}",
        f"{df_global['nb_dependants'].mean():.1f}",
        f"{df_global['nb_dependants'].median():.0f}",
        f"{df_global['nb_dependants'].max():.0f}"
    )


@callback(
    [Output('pret-montant-mean', 'children'),
     Output('pret-montant-median', 'children'),
     Output('pret-montant-min', 'children'),
     Output('pret-montant-max', 'children'),
     Output('pret-montant-std', 'children'),
     Output('pret-montant-cv', 'children'),
     Output('pret-duree-mean', 'children'),
     Output('pret-duree-median', 'children'),
     Output('pret-duree-min', 'children'),
     Output('pret-duree-max', 'children'),
     Output('pret-taux-mean', 'children'),
     Output('pret-taux-median', 'children'),
     Output('pret-taux-min', 'children'),
     Output('pret-taux-max', 'children'),
     Output('pret-dsti-mean', 'children'),
     Output('pret-dsti-median', 'children'),
     Output('pret-dsti-min', 'children'),
     Output('pret-dsti-max', 'children')],
    Input('pret-montant-mean', 'id')
)
def update_pret_stats(_):
    """Statistiques des prêts"""
    if not DATA_LOADED:
        return ["--"] * 18

    # Montant
    montant_mean = df_global['montant_pret_xof'].mean()
    montant_std = df_global['montant_pret_xof'].std()
    montant_cv = (montant_std / montant_mean * 100) if montant_mean > 0 else 0

    return (
        f"{montant_mean:,.0f}",
        f"{df_global['montant_pret_xof'].median():,.0f}",
        f"{df_global['montant_pret_xof'].min():,.0f}",
        f"{df_global['montant_pret_xof'].max():,.0f}",
        f"{montant_std:,.0f}",
        f"{montant_cv:.1f}%",
        f"{df_global['duree_mois'].mean():.1f} mois",
        f"{df_global['duree_mois'].median():.0f} mois",
        f"{df_global['duree_mois'].min():.0f} mois",
        f"{df_global['duree_mois'].max():.0f} mois",
        f"{df_global['taux_interet_annuel_pct'].mean():.1f}%",
        f"{df_global['taux_interet_annuel_pct'].median():.1f}%",
        f"{df_global['taux_interet_annuel_pct'].min():.1f}%",
        f"{df_global['taux_interet_annuel_pct'].max():.1f}%",
        f"{df_global['dsti_pct'].mean():.1f}%",
        f"{df_global['dsti_pct'].median():.1f}%",
        f"{df_global['dsti_pct'].min():.1f}%",
        f"{df_global['dsti_pct'].max():.1f}%"
    )


@callback(
    [Output('risque-retard-mean', 'children'),
     Output('risque-retard-median', 'children'),
     Output('risque-retard-min', 'children'),
     Output('risque-retard-max', 'children'),
     Output('risque-retard-distrib', 'children')],
    Input('risque-retard-mean', 'id')
)
def update_risque_stats(_):
    """Statistiques de risque"""
    if not DATA_LOADED:
        return ["--"] * 4 + [""]

    # Distribution des retards
    no_retard = (df_global['jours_retard_12m'] == 0).sum()
    retard_1_30 = ((df_global['jours_retard_12m'] > 0) & (df_global['jours_retard_12m'] <= 30)).sum()
    retard_31_60 = ((df_global['jours_retard_12m'] > 30) & (df_global['jours_retard_12m'] <= 60)).sum()
    retard_60_plus = (df_global['jours_retard_12m'] > 60).sum()
    total = len(df_global)

    distrib_text = html.Div([
        html.Strong("Distribution des retards : "),
        html.Br(),
        f"• Aucun retard : {no_retard} ({no_retard / total * 100:.1f}%)",
        html.Br(),
        f"• 1-30 jours : {retard_1_30} ({retard_1_30 / total * 100:.1f}%)",
        html.Br(),
        f"• 31-60 jours : {retard_31_60} ({retard_31_60 / total * 100:.1f}%)",
        html.Br(),
        f"• 60+ jours : {retard_60_plus} ({retard_60_plus / total * 100:.1f}%)"
    ])

    return (
        f"{df_global['jours_retard_12m'].mean():.1f} j",
        f"{df_global['jours_retard_12m'].median():.0f} j",
        f"{df_global['jours_retard_12m'].min():.0f} j",
        f"{df_global['jours_retard_12m'].max():.0f} j",
        distrib_text
    )


@callback(
    [Output('distrib-region', 'children'),
     Output('distrib-secteur', 'children'),
     Output('distrib-canal', 'children')],
    Input('distrib-region', 'id')
)
def update_distributions(_):
    """Distributions par catégories"""
    if not DATA_LOADED:
        return ["Aucune donnée"] * 3

    def create_distrib_list(column):
        counts = df_global[column].value_counts()
        total = len(df_global)
        items = []
        for val, count in counts.head(5).items():
            pct = count / total * 100
            items.append(
                html.Div([
                    html.Strong(f"{val}: "),
                    f"{count:,} clients ({pct:.1f}%)"
                ], className="mb-2")
            )
        if len(counts) > 5:
            items.append(html.Small(f"... et {len(counts) - 5} autres", className="text-muted"))
        return html.Div(items)

    return (
        create_distrib_list('region'),
        create_distrib_list('secteur_activite'),
        create_distrib_list('canal_octroi')
    )