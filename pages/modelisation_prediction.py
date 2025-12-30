"""
Page 2 - Modélisation et prédiction du risque avec onglets
"""

import dash
from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go

from utils.data_loader import load_data
from utils.preprocessing import prepare_data_for_modeling
from utils.modeling import (
    train_and_evaluate_models, create_confusion_matrix_plot,
    create_roc_curve_plot, create_metrics_comparison_plot,
    predict_new_client, get_best_model, get_feature_importance_lda
)
from utils.risk_analysis import (
    calculate_risk_score, get_risk_class, calculate_credit_cost,
    create_gauge_chart, create_feature_importance_chart
)
from utils.pdf_generator import create_client_report_pdf
from utils.components import create_footer
from config import LABELS_FR, COLOR_DEFAUT, COLOR_NON_DEFAUT, SEUIL_DSTI_ALERTE
import base64
import os
from datetime import datetime

dash.register_page(__name__, path='/modelisation', name='Modélisation')

# Charger et préparer les données
try:
    df_global = load_data()
    data_prepared = prepare_data_for_modeling(df_global, scale=True)
    models_results = train_and_evaluate_models(
        data_prepared['X_train'],
        data_prepared['X_test'],
        data_prepared['y_train'],
        data_prepared['y_test']
    )
    DATA_LOADED = True
    FEATURE_NAMES = data_prepared['feature_names']
    SCALER = data_prepared['scaler']

    # Calculer l'importance des variables
    X_train = data_prepared['X_train']
    y_train = data_prepared['y_train']

    # Importance des variables (LDA)
    lda_model_obj = models_results['lda']['model']
    feature_importance = get_feature_importance_lda(lda_model_obj, FEATURE_NAMES)

    # Corrélation avec le défaut
    df_importance = X_train.copy()
    df_importance['defaut'] = y_train.values
    correlations = df_importance.corr()['defaut'].drop('defaut').abs().sort_values(ascending=False)
    TOP_RISK_FEATURES = correlations.head(5).to_dict()

except Exception as e:
    print(f" Erreur : {e}")
    DATA_LOADED = False
    models_results = {}
    FEATURE_NAMES = []
    SCALER = None
    TOP_RISK_FEATURES = {}
    feature_importance = pd.DataFrame()

# ==================== LAYOUT ====================
layout = dbc.Container([
    # Store pour l'historique des prédictions
    dcc.Store(id='predictions-history', data=[]),

    # Titre principal
    dbc.Row([
        dbc.Col([
            html.H1(" Modélisation & Prédiction du Risque",
                   className="text-primary fw-bold mb-3"),
            html.P("Anticiper le défaut avec les modèles LDA et QDA",
                   className="lead text-muted"),
            html.Hr()
        ])
    ], className="mb-4"),

    # Alert si problème
    dbc.Alert(
        "⚠ Erreur lors du chargement des modèles",
        color="danger",
        is_open=not DATA_LOADED
    ) if not DATA_LOADED else html.Div(),

    # ========== ONGLETS ==========
    dbc.Tabs([
        # ========== ONGLET 1 : BLOC A ==========
        dbc.Tab(
            label=" Entraînement & Comparaison des Modèles",
            tab_id="tab-bloc-a",
            children=[
                dbc.Container([
                    # Métriques de performance
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H4(" LDA - Linear Discriminant Analysis", className="mb-0")),
                                dbc.CardBody([
                                    html.Div(id='lda-metrics')
                                ])
                            ], className="shadow-sm")
                        ], md=6),

                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H4(" QDA - Quadratic Discriminant Analysis", className="mb-0")),
                                dbc.CardBody([
                                    html.Div(id='qda-metrics')
                                ])
                            ], className="shadow-sm")
                        ], md=6),
                    ], className="mb-4 mt-4"),

                    # Comparaison visuelle des métriques
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5("⚖ Comparaison des performances", className="mb-0")),
                                dbc.CardBody([
                                    dcc.Graph(id='graph-metrics-comparison')
                                ])
                            ], className="shadow-sm")
                        ])
                    ], className="mb-4"),

                    # Matrices de confusion
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5("Matrice de confusion - LDA", className="mb-0")),
                                dbc.CardBody([
                                    dcc.Graph(id='graph-confusion-lda')
                                ])
                            ], className="shadow-sm")
                        ], md=6),

                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5("Matrice de confusion - QDA", className="mb-0")),
                                dbc.CardBody([
                                    dcc.Graph(id='graph-confusion-qda')
                                ])
                            ], className="shadow-sm")
                        ], md=6),
                    ], className="mb-4"),

                    # Courbe ROC + Importance des variables
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5(" Courbe ROC - Comparaison", className="mb-0")),
                                dbc.CardBody([
                                    dcc.Graph(id='graph-roc-curve'),
                                    dbc.Alert([
                                        html.Strong(" Interprétation : "),
                                        "Plus l'aire sous la courbe (AUC) est proche de 1, meilleure est la performance du modèle."
                                    ], color="info", className="mt-3")
                                ])
                            ], className="shadow-sm")
                        ], md=6),

                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5("⚖ Importance des Variables (LDA)", className="mb-0")),
                                dbc.CardBody([
                                    dcc.Graph(id='graph-feature-importance'),
                                    html.Small(
                                        "Ces variables ont le plus d'influence sur la décision du modèle LDA.",
                                        className="text-muted"
                                    )
                                ])
                            ], className="shadow-sm")
                        ], md=6),
                    ], className="mb-4"),

                    # Variables à risque
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5("⚠ Variables à Risque (Corrélations)", className="mb-0 text-danger")),
                                dbc.CardBody([
                                    html.P("Top 5 des variables les plus corrélées au défaut :",
                                          className="text-muted small mb-3"),
                                    html.Div(id='risk-factors-display'),
                                    html.Hr(),
                                    html.Small(
                                        "Ces variables sont les plus corrélées au défaut de paiement. "
                                        "Surveillez-les particulièrement lors de l'analyse d'un dossier.",
                                        className="text-muted"
                                    )
                                ])
                            ], className="shadow-sm")
                        ])
                    ], className="mb-4"),
                ], fluid=True)
            ]
        ),

        # ========== ONGLET 2 : BLOC B ==========
        dbc.Tab(
            label=" Prédiction Dynamique en Temps Réel",
            tab_id="tab-bloc-b",
            children=[
                dbc.Container([
                    dbc.Row([
                        dbc.Col([
                            html.P([
                                "Modifiez les caractéristiques pour voir la prédiction se mettre à jour automatiquement. ",
                                html.Strong("Le meilleur modèle est sélectionné automatiquement.")
                            ], className="text-muted mt-3")
                        ])
                    ], className="mb-3"),

                    # AJOUT: Champs Nom/Prénom pour le PDF
                    dbc.Row([
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader(html.H5(" Identification du Client", className="mb-0")),
                                dbc.CardBody([
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label("Nom *", className="fw-bold"),
                                            dbc.Input(id='input-nom', type='text', placeholder="Ex: DIOP",
                                                     value="", className="mb-2")
                                        ], md=6),
                                        dbc.Col([
                                            html.Label("Prénom *", className="fw-bold"),
                                            dbc.Input(id='input-prenom', type='text', placeholder="Ex: Amadou",
                                                     value="", className="mb-2")
                                        ], md=6),
                                    ]),
                                    html.Small("* Requis pour générer le rapport PDF", className="text-muted")
                                ])
                            ], className="shadow-sm mb-3")
                        ])
                    ]),

                    dbc.Row([
                        # Formulaire de saisie
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader([
                                    html.H5(" Profil du Client", className="mb-0"),
                                    html.Small(" - Ajustez les curseurs", className="text-muted")
                                ]),
                                dbc.CardBody([
                                    # Age et Revenu
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label(" Âge", className="fw-bold"),
                                            dcc.Slider(id='input-age', min=18, max=80, step=1, value=35,
                                                      marks={18: '18', 35: '35', 50: '50', 80: '80'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                        dbc.Col([
                                            html.Label(" Revenu mensuel (XOF)", className="fw-bold"),
                                            dcc.Slider(id='input-revenu', min=50000, max=1000000, step=10000, value=150000,
                                                      marks={50000: '50K', 500000: '500K', 1000000: '1M'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                    ], className="mb-4"),

                                    # Dépendants et Mobile Money
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label(" Nombre de dépendants", className="fw-bold"),
                                            dcc.Slider(id='input-dependants', min=0, max=10, step=1, value=2,
                                                      marks={0: '0', 5: '5', 10: '10'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                        dbc.Col([
                                            html.Label(" Usage Mobile Money (score)", className="fw-bold"),
                                            dcc.Slider(id='input-mobile-money', min=0, max=10, step=1, value=5,
                                                      marks={0: '0', 5: '5', 10: '10'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                    ], className="mb-4"),

                                    # Ancienneté et Historique
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label(" Ancienneté relation (mois)", className="fw-bold"),
                                            dcc.Slider(id='input-anciennete', min=0, max=60, step=1, value=12,
                                                      marks={0: '0', 30: '30', 60: '60'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                        dbc.Col([
                                            html.Label(" Historique crédit (mois)", className="fw-bold"),
                                            dcc.Slider(id='input-historique', min=0, max=48, step=1, value=6,
                                                      marks={0: '0', 24: '24', 48: '48'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                    ], className="mb-4"),

                                    # Retard et Montant
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label(" Jours de retard (12m)", className="fw-bold"),
                                            dcc.Slider(id='input-retard', min=0, max=90, step=1, value=0,
                                                      marks={0: '0', 30: '30', 60: '60', 90: '90+'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                        dbc.Col([
                                            html.Label(" Montant du prêt (XOF)", className="fw-bold"),
                                            dcc.Slider(id='input-montant', min=50000, max=2000000, step=50000, value=500000,
                                                      marks={50000: '50K', 1000000: '1M', 2000000: '2M'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=6),
                                    ], className="mb-4"),

                                    # Durée, Taux, Groupe
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label(" Durée (mois)", className="fw-bold"),
                                            dcc.Slider(id='input-duree', min=6, max=60, step=3, value=12,
                                                      marks={6: '6', 24: '24', 60: '60'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=4),
                                        dbc.Col([
                                            html.Label(" Taux d'intérêt (%)", className="fw-bold"),
                                            dcc.Slider(id='input-taux', min=5, max=30, step=0.5, value=15,
                                                      marks={5: '5%', 15: '15%', 30: '30%'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=4),
                                        dbc.Col([
                                            html.Label(" Prêt de groupe", className="fw-bold"),
                                            dcc.RadioItems(
                                                id='input-pret-groupe',
                                                options=[
                                                    {'label': ' Oui', 'value': 1},
                                                    {'label': ' Non', 'value': 0}
                                                ],
                                                value=0,
                                                inline=True,
                                                className="mt-2"
                                            )
                                        ], md=4),
                                    ], className="mb-4"),

                                    # DSTI
                                    dbc.Row([
                                        dbc.Col([
                                            html.Label("⚠ Ratio DSTI (%)", className="fw-bold"),
                                            dcc.Slider(id='input-dsti', min=0, max=100, step=1, value=30,
                                                      marks={0: '0%', 40: '40% (Seuil)', 100: '100%'},
                                                      tooltip={"placement": "bottom", "always_visible": True})
                                        ], md=12),
                                    ], className="mb-3"),

                                    dbc.Alert([
                                        " La prédiction se met à jour automatiquement quand vous modifiez les valeurs. ",
                                        html.Strong("Tous les champs ont des valeurs par défaut.")
                                    ], color="info", className="mt-3")
                                ])
                            ], className="shadow-sm")
                        ], md=5),

                        # Résultats de la prédiction (DYNAMIQUES)
                        dbc.Col([
                            # Alertes sur facteurs de risque détectés
                            html.Div(id='risk-alerts', className="mb-3"),

                            # JAUGE DE RISQUE
                            dbc.Card([
                                dbc.CardHeader(html.H5(" Score de Risque", className="mb-0")),
                                dbc.CardBody([
                                    dcc.Graph(id='gauge-risk-score', config={'displayModeBar': False})
                                ])
                            ], className="shadow-sm mb-3"),

                            # Résultats détaillés
                            dbc.Card([
                                dbc.CardHeader(html.H5(" Analyse Détaillée", className="mb-0")),
                                dbc.CardBody([
                                    html.Div(id='prediction-results')
                                ])
                            ], className="shadow-sm mb-3"),

                            # ANALYSE COÛT/BÉNÉFICE
                            dbc.Card([
                                dbc.CardHeader(html.H5(" Analyse Coût/Bénéfice", className="mb-0")),
                                dbc.CardBody([
                                    html.Div(id='cost-benefit-analysis')
                                ])
                            ], className="shadow-sm mb-3"),

                            # EXPORT PDF
                            dbc.Card([
                                dbc.CardHeader(html.H5(" Export Rapport", className="mb-0")),
                                dbc.CardBody([
                                    dbc.Button(
                                        " Télécharger le Rapport PDF",
                                        id="btn-download-pdf",
                                        color="success",
                                        size="lg",
                                        className="w-100 mb-2"
                                    ),
                                    html.Div(id='pdf-download-link'),
                                    html.Small(
                                        "Le rapport inclut : profil client, analyse de risque, recommandation et coût/bénéfice",
                                        className="text-muted"
                                    )
                                ])
                            ], className="shadow-sm mb-3"),

                            # Historique des prédictions
                            dbc.Card([
                                dbc.CardHeader([
                                    html.H6(" Historique des Simulations", className="mb-0"),
                                    dbc.Button("🗑 Effacer", id="clear-history-btn", size="sm",
                                              color="danger", outline=True, className="float-end")
                                ]),
                                dbc.CardBody([
                                    html.Div(id='predictions-history-display')
                                ])
                            ], className="shadow-sm")
                        ], md=7),
                    ], className="mb-4"),
                ], fluid=True)
            ]
        ),
    ], id="main-tabs", active_tab="tab-bloc-a", className="mb-4"),

    # FOOTER COMMUN
    html.Hr(className="my-5"),
    create_footer('modelisation')

], fluid=True)

# ==================== CALLBACKS (identiques) ====================

# Callback 1: Afficher les métriques des modèles
@callback(
    [Output('lda-metrics', 'children'),
     Output('qda-metrics', 'children')],
    Input('lda-metrics', 'id')
)
def display_metrics(_):
    """Affiche les métriques des deux modèles"""
    if not DATA_LOADED:
        return "Données non chargées", "Données non chargées"

    def format_metrics(model_name):
        metrics = models_results[model_name]['metrics']
        return dbc.ListGroup([
            dbc.ListGroupItem([
                html.Strong("Accuracy: "),
                f"{metrics['accuracy']:.2%}"
            ]),
            dbc.ListGroupItem([
                html.Strong("Precision: "),
                f"{metrics['precision']:.2%}"
            ]),
            dbc.ListGroupItem([
                html.Strong("Recall: "),
                f"{metrics['recall']:.2%}"
            ]),
            dbc.ListGroupItem([
                html.Strong("F1-Score: "),
                f"{metrics['f1_score']:.2%}"
            ]),
        ])

    return format_metrics('lda'), format_metrics('qda')


# Callback 2: Graphique de comparaison des métriques
@callback(
    Output('graph-metrics-comparison', 'figure'),
    Input('graph-metrics-comparison', 'id')
)
def display_metrics_comparison(_):
    if not DATA_LOADED:
        return {}
    return create_metrics_comparison_plot(models_results)


# Callback 3: Matrices de confusion
@callback(
    [Output('graph-confusion-lda', 'figure'),
     Output('graph-confusion-qda', 'figure')],
    Input('graph-confusion-lda', 'id')
)
def display_confusion_matrices(_):
    if not DATA_LOADED:
        return {}, {}

    cm_lda = models_results['lda']['metrics']['confusion_matrix']
    cm_qda = models_results['qda']['metrics']['confusion_matrix']

    return create_confusion_matrix_plot(cm_lda, "LDA"), create_confusion_matrix_plot(cm_qda, "QDA")


# Callback 4: Courbe ROC
@callback(
    Output('graph-roc-curve', 'figure'),
    Input('graph-roc-curve', 'id')
)
def display_roc_curve(_):
    if not DATA_LOADED:
        return {}
    return create_roc_curve_plot(models_results)


# Callback 5: Afficher l'importance des variables (LDA)
@callback(
    Output('graph-feature-importance', 'figure'),
    Input('graph-feature-importance', 'id')
)
def display_feature_importance(_):
    """Affiche l'importance des variables du modèle LDA"""
    if not DATA_LOADED:
        return go.Figure().update_layout(
            title="Données non chargées",
            template='plotly_white'
        )

    try:
        if feature_importance.empty:
            return go.Figure().update_layout(
                title="Aucune donnée d'importance disponible",
                template='plotly_white'
            )

        return create_feature_importance_chart(feature_importance, LABELS_FR)
    except Exception as e:
        print(f"Erreur affichage importance : {e}")
        return go.Figure().update_layout(
            title="Erreur lors du calcul de l'importance",
            template='plotly_white'
        )

@callback(
    Output('risk-factors-display', 'children'),
    Input('risk-factors-display', 'id')
)
def display_risk_factors(_):
    if not DATA_LOADED or not TOP_RISK_FEATURES:
        return html.P("Données non disponibles", className="text-muted")

    items = []
    colors = ['danger', 'warning', 'warning', 'info', 'info']

    for i, (feature, corr) in enumerate(TOP_RISK_FEATURES.items()):
        label = LABELS_FR.get(feature, feature)
        items.append(
            dbc.ListGroupItem([
                html.Strong(f"{i+1}. {label}"),
                dbc.Badge(f"{corr:.2%}", color=colors[i], className="float-end")
            ])
        )

    return dbc.ListGroup(items, flush=True)


# Callback 6: PRÉDICTION DYNAMIQUE (mise à jour automatique)
@callback(
    [Output('prediction-results', 'children'),
     Output('risk-alerts', 'children'),
     Output('predictions-history', 'data')],
    [Input('input-age', 'value'),
     Input('input-revenu', 'value'),
     Input('input-dependants', 'value'),
     Input('input-mobile-money', 'value'),
     Input('input-anciennete', 'value'),
     Input('input-historique', 'value'),
     Input('input-retard', 'value'),
     Input('input-montant', 'value'),
     Input('input-duree', 'value'),
     Input('input-taux', 'value'),
     Input('input-pret-groupe', 'value'),
     Input('input-dsti', 'value')],
    State('predictions-history', 'data')
)
def predict_dynamically(age, revenu, dependants, mobile_money, anciennete, historique,
                       retard, montant, duree, taux, pret_groupe, dsti, history):
    """Prédiction automatique dès qu'une valeur change"""
    if not DATA_LOADED:
        return dbc.Alert("Erreur : modèles non chargés", color="danger"), html.Div(), history

    # Validation
    if None in [age, revenu, dependants, mobile_money, anciennete, historique,
                retard, montant, duree, taux, pret_groupe, dsti]:
        return html.P("En attente des données...", className="text-muted"), html.Div(), history

    # Créer features
    client_features = {}
    for feature in FEATURE_NAMES:
        if feature == 'age': client_features[feature] = age
        elif feature == 'revenu_mensuel_xof': client_features[feature] = revenu
        elif feature == 'nb_dependants': client_features[feature] = dependants
        elif feature == 'usage_mobile_money_score': client_features[feature] = mobile_money
        elif feature == 'anciennete_relation_mois': client_features[feature] = anciennete
        elif feature == 'historique_credit_mois': client_features[feature] = historique
        elif feature == 'jours_retard_12m': client_features[feature] = retard
        elif feature == 'montant_pret_xof': client_features[feature] = montant
        elif feature == 'duree_mois': client_features[feature] = duree
        elif feature == 'taux_interet_annuel_pct': client_features[feature] = taux
        elif feature == 'pret_groupe': client_features[feature] = pret_groupe
        elif feature == 'dsti_pct': client_features[feature] = dsti
        else: client_features[feature] = 0

    # PRÉDIRE
    predictions = predict_new_client(models_results, client_features, FEATURE_NAMES, SCALER)
    best_model = get_best_model(models_results, metric='f1_score')
    best_pred = predictions[best_model]

    # Couleurs
    risk_colors = {"Faible": "success", "Modéré": "warning", "Élevé": "danger"}

    # ALERTES SUR LES FACTEURS DE RISQUE
    alerts = []
    if dsti > SEUIL_DSTI_ALERTE:
        alerts.append(dbc.Alert([
            html.Strong("⚠ DSTI élevé : "), f"{dsti}% (seuil : {SEUIL_DSTI_ALERTE}%)"
        ], color="warning"))

    if retard > 30:
        alerts.append(dbc.Alert([
            html.Strong(" Retards importants : "), f"{retard} jours"
        ], color="danger"))

    if anciennete < 6:
        alerts.append(dbc.Alert([
            html.Strong("⚠ Client récent : "), f"{anciennete} mois d'ancienneté"
        ], color="info"))

    if revenu < 100000:
        alerts.append(dbc.Alert([
            html.Strong("⚠ Revenu faible : "), f"{revenu:,.0f} XOF/mois"
        ], color="warning"))

    alerts_div = html.Div(alerts) if alerts else html.Div()

    # RÉSULTAT
    result = html.Div([
        # Profil résumé
        dbc.Card([
            dbc.CardBody([
                html.H6(" Profil analysé", className="mb-2"),
                html.Small(f"Âge: {age} | Revenu: {revenu:,.0f} XOF | DSTI: {dsti}% | Retard: {retard}j | Montant: {montant:,.0f} XOF",
                          className="text-muted")
            ])
        ], className="mb-3 bg-light"),

        # Meilleur modèle
        dbc.Alert([
            html.H6(f" Modèle utilisé : {best_model.upper()}", className="mb-0"),
            html.Small("(Meilleur F1-Score sur les données de test)", className="text-muted")
        ], color="info", className="mb-3"),

        # Prédiction principale
        dbc.Card([
            dbc.CardBody([
                html.H4("Probabilité de défaut", className="text-center text-muted mb-2"),
                html.H1(f"{best_pred['proba_defaut']:.1%}",
                        className=f"text-center text-{risk_colors[best_pred['niveau_risque']]} mb-3"),
                html.Div([
                    dbc.Badge(f"Risque {best_pred['niveau_risque']}",
                              color=risk_colors[best_pred['niveau_risque']],
                              className="fs-5 px-4 py-2")
                ], className="text-center mb-3"),
                html.Hr(),
                html.P([
                    html.Strong(" Recommandation : "),
                    " Dossier acceptable" if best_pred['niveau_risque'] == "Faible"
                    else "⚠ Analyse approfondie requise" if best_pred['niveau_risque'] == "Modéré"
                    else " Rejet recommandé"
                ], className="text-center mb-0")
            ])
        ], className=f"border-{risk_colors[best_pred['niveau_risque']]} border-3 mb-3"),

        # Comparaison des deux modèles
        dbc.Accordion([
            dbc.AccordionItem([
                dbc.Row([
                    dbc.Col([
                        html.P([html.Strong("LDA: "), f"{predictions['lda']['proba_defaut']:.1%}"]),
                        dbc.Badge(predictions['lda']['niveau_risque'],
                                  color=risk_colors[predictions['lda']['niveau_risque']])
                    ], md=6),
                    dbc.Col([
                        html.P([html.Strong("QDA: "), f"{predictions['qda']['proba_defaut']:.1%}"]),
                        dbc.Badge(predictions['qda']['niveau_risque'],
                                  color=risk_colors[predictions['qda']['niveau_risque']])
                    ], md=6),
                ])
            ], title="Voir les détails des deux modèles")
        ], start_collapsed=True)
    ])

    # HISTORIQUE
    if history is None:
        history = []

    history.append({
        'age': age, 'revenu': revenu, 'dsti': dsti,
        'proba': best_pred['proba_defaut'], 'risque': best_pred['niveau_risque']
    })

    # Limiter à 10 dernières prédictions
    history = history[-10:]

    return result, alerts_div, history

    # Callback 7: Afficher l'historique


@callback(
    Output('predictions-history-display', 'children'),
    Input('predictions-history', 'data')
)
def display_history(history):
    if not history or len(history) == 0:
        return html.P("Aucune prédiction effectuée", className="text-muted small")

    items = []
    risk_colors = {"Faible": "success", "Modéré": "warning", "Élevé": "danger"}

    for i, pred in enumerate(reversed(history)):
        items.append(
            dbc.ListGroupItem([
                html.Small(f"#{len(history) - i} - ", className="text-muted"),
                f"Âge: {pred['age']}, DSTI: {pred['dsti']}%",
                html.Br(),
                dbc.Badge(f"{pred['proba']:.1%}", color=risk_colors[pred['risque']], className="mt-1")
            ], className="py-2")
        )

    return dbc.ListGroup(items, flush=True, style={'maxHeight': '300px', 'overflowY': 'auto'})


# Callback 8: Effacer l'historique
@callback(
    Output('predictions-history', 'data', allow_duplicate=True),
    Input('clear-history-btn', 'n_clicks'),
    prevent_initial_call=True
)
def clear_history(n_clicks):
    return []
#
@callback(
    Output('gauge-risk-score', 'figure'),
    [Input('input-montant', 'value'),
     Input('input-taux', 'value'),
     Input('input-duree', 'value'),
     Input('input-age', 'value'),
     Input('input-revenu', 'value'),
     Input('input-dependants', 'value'),
     Input('input-mobile-money', 'value'),
     Input('input-anciennete', 'value'),
     Input('input-historique', 'value'),
     Input('input-retard', 'value'),
     Input('input-pret-groupe', 'value'),
     Input('input-dsti', 'value')]
)
def update_gauge_risk(montant, taux, duree, age, revenu, dependants,
                      mobile_money, anciennete, historique, retard,
                      pret_groupe, dsti):
    """
    Affiche la jauge de risque en temps réel
    """
    if not DATA_LOADED:
        return go.Figure()

    # Vérifier que toutes les valeurs sont présentes
    if None in [montant, taux, duree, age, revenu, dependants, mobile_money,
                anciennete, historique, retard, pret_groupe, dsti]:
        return go.Figure()

    # Créer les features du client
    client_features = {}
    for feature in FEATURE_NAMES:
        if feature == 'age':
            client_features[feature] = age
        elif feature == 'revenu_mensuel_xof':
            client_features[feature] = revenu
        elif feature == 'nb_dependants':
            client_features[feature] = dependants
        elif feature == 'usage_mobile_money_score':
            client_features[feature] = mobile_money
        elif feature == 'anciennete_relation_mois':
            client_features[feature] = anciennete
        elif feature == 'historique_credit_mois':
            client_features[feature] = historique
        elif feature == 'jours_retard_12m':
            client_features[feature] = retard
        elif feature == 'montant_pret_xof':
            client_features[feature] = montant
        elif feature == 'duree_mois':
            client_features[feature] = duree
        elif feature == 'taux_interet_annuel_pct':
            client_features[feature] = taux
        elif feature == 'pret_groupe':
            client_features[feature] = pret_groupe
        elif feature == 'dsti_pct':
            client_features[feature] = dsti
        else:
            client_features[feature] = 0

    # Prédire
    predictions = predict_new_client(models_results, client_features, FEATURE_NAMES, SCALER)
    best_model = get_best_model(models_results, metric='f1_score')
    best_pred = predictions[best_model]

    # Calculer le score de risque (0-100)
    risk_score = calculate_risk_score(best_pred['proba_defaut'])

    # Créer la jauge
    return create_gauge_chart(risk_score)

#
@callback(
    Output('cost-benefit-analysis', 'children'),
    [Input('input-montant', 'value'),
     Input('input-taux', 'value'),
     Input('input-duree', 'value'),
     Input('input-age', 'value'),
     Input('input-revenu', 'value'),
     Input('input-dependants', 'value'),
     Input('input-mobile-money', 'value'),
     Input('input-anciennete', 'value'),
     Input('input-historique', 'value'),
     Input('input-retard', 'value'),
     Input('input-pret-groupe', 'value'),
     Input('input-dsti', 'value')]
)
def update_cost_benefit_analysis(montant, taux, duree, age, revenu, dependants,
                                 mobile_money, anciennete, historique, retard,
                                 pret_groupe, dsti):
    """
    Affiche l'analyse coût/bénéfice en temps réel
    """
    if not DATA_LOADED:
        return dbc.Alert("Modèles non chargés", color="danger")

    # Vérifier que toutes les valeurs sont présentes
    if None in [montant, taux, duree, age, revenu, dependants, mobile_money,
                anciennete, historique, retard, pret_groupe, dsti]:
        return html.P("En attente des données...", className="text-muted")

    # Créer les features du client
    client_features = {}
    for feature in FEATURE_NAMES:
        if feature == 'age':
            client_features[feature] = age
        elif feature == 'revenu_mensuel_xof':
            client_features[feature] = revenu
        elif feature == 'nb_dependants':
            client_features[feature] = dependants
        elif feature == 'usage_mobile_money_score':
            client_features[feature] = mobile_money
        elif feature == 'anciennete_relation_mois':
            client_features[feature] = anciennete
        elif feature == 'historique_credit_mois':
            client_features[feature] = historique
        elif feature == 'jours_retard_12m':
            client_features[feature] = retard
        elif feature == 'montant_pret_xof':
            client_features[feature] = montant
        elif feature == 'duree_mois':
            client_features[feature] = duree
        elif feature == 'taux_interet_annuel_pct':
            client_features[feature] = taux
        elif feature == 'pret_groupe':
            client_features[feature] = pret_groupe
        elif feature == 'dsti_pct':
            client_features[feature] = dsti
        else:
            client_features[feature] = 0

    # Prédire
    predictions = predict_new_client(models_results, client_features, FEATURE_NAMES, SCALER)
    best_model = get_best_model(models_results, metric='f1_score')
    best_pred = predictions[best_model]

    # Calculer l'analyse coût/bénéfice
    cost_analysis = calculate_credit_cost(best_pred['proba_defaut'], montant, taux, duree)

    # Créer l'affichage
    return html.Div([
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H6(" Revenu attendu", className="text-muted small mb-1"),
                    html.H4(f"{cost_analysis['revenu_attendu']:,.0f} XOF",
                            className="text-success mb-0 fw-bold")
                ], className="text-center p-3 bg-light rounded")
            ], md=6),
            dbc.Col([
                html.Div([
                    html.H6("⚠ Perte attendue", className="text-muted small mb-1"),
                    html.H4(f"{cost_analysis['perte_attendue']:,.0f} XOF",
                            className="text-danger mb-0 fw-bold")
                ], className="text-center p-3 bg-light rounded")
            ], md=6),
        ], className="mb-3"),

        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H6(" Gain net attendu", className="text-muted small mb-1"),
                    html.H3(f"{cost_analysis['gain_net']:,.0f} XOF",
                            className=f"text-{'success' if cost_analysis['gain_net'] > 0 else 'danger'} mb-0 fw-bold")
                ], className="text-center p-4 border rounded shadow-sm")
            ])
        ], className="mb-3"),

        html.Hr(),

        # Détails supplémentaires
        dbc.Row([
            dbc.Col([
                html.Small([
                    html.Strong(" Calcul : "),
                    f"Revenu total attendu = Montant × Taux × Durée × (1 - Probabilité de défaut)"
                ], className="text-muted d-block mb-2"),
                html.Small([
                    html.Strong(" Perte attendue : "),
                    f"Montant × Probabilité de défaut ({best_pred['proba_defaut']:.1%})"
                ], className="text-muted d-block mb-2"),
            ])
        ], className="mb-3"),

        dbc.Alert([
            html.Strong(" Interprétation : "),
            "Le gain net positif indique que ce prêt est rentable malgré le risque. " if cost_analysis[
                                                                                             'gain_net'] > 0 else "Le gain net négatif suggère que ce prêt pourrait être non rentable. ",
            html.Br(),
            html.Small(
                f"Marge bénéficiaire : {(cost_analysis['gain_net'] / montant * 100):.1f}% du montant prêté" if
                cost_analysis['gain_net'] > 0
                else f"Perte potentielle : {(abs(cost_analysis['gain_net']) / montant * 100):.1f}% du montant prêté"
            )
        ], color="success" if cost_analysis['gain_net'] > 0 else "warning")
    ])


# Callback 9: EXPORT PDF
@callback(
    Output('pdf-download-link', 'children'),
    Input('btn-download-pdf', 'n_clicks'),
    [State('input-nom', 'value'),
     State('input-prenom', 'value'),
     State('input-age', 'value'),
     State('input-revenu', 'value'),
     State('input-dependants', 'value'),
     State('input-mobile-money', 'value'),
     State('input-anciennete', 'value'),
     State('input-historique', 'value'),
     State('input-retard', 'value'),
     State('input-montant', 'value'),
     State('input-duree', 'value'),
     State('input-taux', 'value'),
     State('input-pret-groupe', 'value'),
     State('input-dsti', 'value')],
    prevent_initial_call=True
)
def generate_pdf(n_clicks, nom, prenom, age, revenu, dependants, mobile_money,
                 anciennete, historique, retard, montant, duree, taux, pret_groupe, dsti):
    """Génère et propose le téléchargement du PDF avec gestion d'erreurs améliorée"""

    print("\n" + "=" * 60)
    print(" Début génération PDF")
    print("=" * 60)

    # Validation des champs obligatoires
    if not nom or not prenom:
        print(" Nom ou prénom manquant")
        return dbc.Alert("⚠ Veuillez renseigner le nom et le prénom", color="warning")

    if not DATA_LOADED:
        print(" Modèles non chargés")
        return dbc.Alert(" Erreur : modèles non chargés", color="danger")

    # Vérifier que toutes les valeurs sont présentes
    if None in [age, revenu, dependants, mobile_money, anciennete, historique,
                retard, montant, duree, taux, pret_groupe, dsti]:
        print(" Valeurs manquantes dans les inputs")
        return dbc.Alert("⚠ Veuillez remplir tous les champs du formulaire", color="warning")

    try:
        print(f" Client : {nom} {prenom}")

        # Préparer les données du client
        client_features = {}
        for feature in FEATURE_NAMES:
            if feature == 'age':
                client_features[feature] = age
            elif feature == 'revenu_mensuel_xof':
                client_features[feature] = revenu
            elif feature == 'nb_dependants':
                client_features[feature] = dependants
            elif feature == 'usage_mobile_money_score':
                client_features[feature] = mobile_money
            elif feature == 'anciennete_relation_mois':
                client_features[feature] = anciennete
            elif feature == 'historique_credit_mois':
                client_features[feature] = historique
            elif feature == 'jours_retard_12m':
                client_features[feature] = retard
            elif feature == 'montant_pret_xof':
                client_features[feature] = montant
            elif feature == 'duree_mois':
                client_features[feature] = duree
            elif feature == 'taux_interet_annuel_pct':
                client_features[feature] = taux
            elif feature == 'pret_groupe':
                client_features[feature] = pret_groupe
            elif feature == 'dsti_pct':
                client_features[feature] = dsti
            else:
                client_features[feature] = 0

        print(" Features client créées")

        # Faire la prédiction
        predictions = predict_new_client(models_results, client_features, FEATURE_NAMES, SCALER)
        best_model = get_best_model(models_results, metric='f1_score')
        best_pred = predictions[best_model]
        print(f" Prédiction effectuée : {best_pred['proba_defaut']:.1%}")

        # Calculer les analyses
        risk_score = calculate_risk_score(best_pred['proba_defaut'])
        risk_class = get_risk_class(best_pred['proba_defaut'])
        cost_analysis = calculate_credit_cost(best_pred['proba_defaut'], montant, taux, duree)
        print(" Analyses calculées")

        # Préparer les alertes
        alerts = []
        if dsti > SEUIL_DSTI_ALERTE:
            alerts.append(f"DSTI élevé : {dsti}%")
        if retard > 30:
            alerts.append(f"Retards importants : {retard} jours")
        if anciennete < 6:
            alerts.append(f"Client récent : {anciennete} mois")
        if revenu < 100000:
            alerts.append(f"Revenu faible : {revenu:,.0f} XOF")
        print(f" {len(alerts)} alertes détectées")

        # Préparer les données pour le PDF
        client_data = {
            'nom': nom.upper(),
            'prenom': prenom.capitalize(),
            'age': age,
            'revenu_mensuel_xof': revenu,
            'nb_dependants': dependants,
            'anciennete_relation_mois': anciennete,
            'montant_pret_xof': montant,
            'duree_mois': duree,
            'taux_interet_annuel_pct': taux,
            'dsti_pct': dsti,
            'jours_retard_12m': retard
        }

        prediction_results = {
            'proba_defaut': best_pred['proba_defaut'],
            'model_name': best_model
        }

        risk_analysis = {
            'risk_score': risk_score,
            'risk_class': risk_class,
            'cost_analysis': cost_analysis,
            'alerts': alerts
        }

        # Créer le dossier rapports s'il n'existe pas
        os.makedirs('rapports', exist_ok=True)
        print(" Dossier 'rapports' vérifié")

        # Générer le nom du fichier
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"rapports/rapport_{nom}_{prenom}_{timestamp}.pdf"
        print(f"📄 Génération du fichier : {filename}")

        # Générer le PDF
        create_client_report_pdf(client_data, prediction_results, risk_analysis, filename)

        print(" PDF généré avec succès !")
        print("=" * 60 + "\n")

        # Retourner le lien de téléchargement
        return dbc.Alert([
            html.I(className="fas fa-check-circle me-2"),
            html.Strong(" Rapport généré avec succès !"),
            html.Br(),
            html.Small(f"Fichier : {os.path.basename(filename)}"),
            html.Br(),
            html.Small(f"Chemin complet : {os.path.abspath(filename)}", className="text-muted"),
            html.Hr(className="my-2"),
            dbc.Row([
                dbc.Col([
                    dbc.Button(
                        [html.I(className="fas fa-folder-open me-2"), "Ouvrir le dossier"],
                        href=f"file:///{os.path.abspath('rapports')}",
                        target="_blank",
                        color="primary",
                        size="sm",
                        className="mt-2"
                    )
                ], width="auto"),
            ])
        ], color="success")

    except Exception as e:
        error_type = type(e).__name__
        error_msg = str(e)

        print(f"\n ERREUR lors de la génération du PDF")
        print(f"   Type: {error_type}")
        print(f"   Message: {error_msg}")

        import traceback
        print("\n Traceback complet:")
        traceback.print_exc()
        print("=" * 60 + "\n")

        # Retourner un message d'erreur détaillé
        return dbc.Alert([
            html.Strong(" Erreur lors de la génération du PDF"),
            html.Br(),
            html.Small(f"Type d'erreur : {error_type}"),
            html.Br(),
            html.Small(f"Message : {error_msg}"),
            html.Hr(className="my-2"),
            html.P([
                " ",
                html.Strong("Solutions possibles :"),
            ], className="mb-2"),
            html.Ul([
                html.Li("Vérifiez que la bibliothèque reportlab est installée : pip install reportlab"),
                html.Li("Vérifiez que vous avez les droits d'écriture dans le dossier 'rapports'"),
                html.Li("Consultez la console pour plus de détails"),
            ], className="small"),
            html.Hr(className="my-2"),
            html.Small([
                "Si le problème persiste, copiez l'erreur complète de la console et contactez le support.",
            ], className="text-muted")
        ], color="danger")
