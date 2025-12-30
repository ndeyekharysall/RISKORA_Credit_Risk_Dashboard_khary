"""
Module d'analyse de risque avancée
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import plotly.graph_objects as go
import plotly.express as px
from config import COL_TARGET, COLOR_DEFAUT, COLOR_NON_DEFAUT


def calculate_risk_score(proba_defaut):
    """
    Convertit une probabilité en score de risque 0-100

    Args:
        proba_defaut (float): Probabilité de défaut (0-1)

    Returns:
        int: Score de risque (0-100)
    """
    return int(proba_defaut * 100)


def get_risk_class(proba_defaut):
    """
    Convertit une probabilité de défaut en classe de risque

    Args:
        proba_defaut: Probabilité de défaut (0 à 1)

    Returns:
        string: Classe de risque
    """
    if proba_defaut < 0.1:
        return "Risque Faible"
    elif proba_defaut < 0.25:
        return "Risque Modéré"
    else:
        return "Risque Élevé"

def calculate_credit_cost(proba_defaut, montant, taux, duree):
    """
    Calcule le coût/bénéfice d'un crédit

    Args:
        proba_defaut: Probabilité de défaut (0 à 1)
        montant: Montant du prêt en XOF
        taux: Taux d'intérêt annuel (en %)
        duree: Durée du prêt en mois

    Returns:
        dict avec revenu_attendu, perte_attendue, gain_net
    """
    # Revenu total si pas de défaut
    revenu_total = montant * (taux / 100) * (duree / 12)

    # Revenu attendu (tenant compte du risque)
    revenu_attendu = revenu_total * (1 - proba_defaut)

    # Perte attendue (montant perdu en cas de défaut)
    perte_attendue = montant * proba_defaut

    # Gain net
    gain_net = revenu_attendu - perte_attendue

    return {
        'revenu_attendu': revenu_attendu,
        'perte_attendue': perte_attendue,
        'gain_net': gain_net,
        'revenu_total_max': revenu_total,
        'rentabilite_pct': (gain_net / montant * 100) if montant > 0 else 0
    }


def get_feature_importance_lda(model_lda, feature_names):
    """
    Extrait l'importance des variables du modèle LDA

    Args:
        model_lda: Modèle LDA entraîné
        feature_names (list): Noms des features

    Returns:
        pd.DataFrame: Importance triée
    """
    # Coefficients LDA
    coef = model_lda.model.coef_[0]

    # Créer DataFrame
    importance = pd.DataFrame({
        'feature': feature_names,
        'coefficient': np.abs(coef)
    })

    importance = importance.sort_values('coefficient', ascending=False)
    importance['importance_pct'] = (importance['coefficient'] / importance['coefficient'].sum()) * 100

    return importance


def create_feature_importance_chart(importance_df, labels_fr):
    """
    Crée le graphique d'importance des variables
    """
    import plotly.graph_objects as go

    # Vérifier que le DataFrame n'est pas vide
    if importance_df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="Aucune donnée d'importance disponible",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color="red")
        )
        fig.update_layout(
            title="Importance des Variables (LDA)",
            template='plotly_white',
            height=400
        )
        return fig

    # Prendre les 10 variables les plus importantes
    top_features = importance_df.head(10).copy()

    # Traduire les noms si possible
    top_features['label'] = top_features['feature'].apply(
        lambda x: labels_fr.get(x, x)
    )

    # Créer le graphique horizontal
    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=top_features['label'][::-1],  # Inverser pour avoir le plus important en haut
        x=top_features['importance'][::-1],
        orientation='h',
        marker=dict(
            color=top_features['importance'][::-1],
            colorscale='Blues',
            showscale=False,
            line=dict(color='#1976d2', width=1)
        ),
        text=[f"{val:.1%}" for val in top_features['importance'][::-1]],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Importance: %{x:.2%}<extra></extra>'
    ))

    fig.update_layout(
        title={
            'text': 'Top 10 des Variables les Plus Importantes (LDA)',
            'font': {'size': 16, 'color': '#2c3e50'}
        },
        xaxis_title='Importance Relative',
        yaxis_title='',
        height=450,
        template='plotly_white',
        xaxis=dict(
            tickformat='.0%',
            gridcolor='#ecf0f1',
            range=[0, max(top_features['importance']) * 1.15]
        ),
        yaxis=dict(
            tickfont=dict(size=11)
        ),
        margin=dict(l=200, r=50, t=80, b=50),
        plot_bgcolor='white'
    )

    return fig


def compare_risk_profiles(df, target_col=COL_TARGET):
    """
    Compare les profils clients sains vs défaillants

    Args:
        df (pd.DataFrame): DataFrame
        target_col (str): Colonne cible

    Returns:
        dict: Statistiques comparatives
    """
    df_sains = df[df[target_col] == 0]
    df_defaillants = df[df[target_col] == 1]

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    numeric_cols = [col for col in numeric_cols if col != target_col]

    comparison = {}

    for col in numeric_cols:
        comparison[col] = {
            'sains_mean': df_sains[col].mean(),
            'defaillants_mean': df_defaillants[col].mean(),
            'difference_pct': ((df_defaillants[col].mean() - df_sains[col].mean()) / df_sains[col].mean()) * 100
        }

    return comparison


def create_radar_chart_comparison(comparison, labels_fr, cols_to_plot):
    """
    Crée un radar chart comparant profils sains vs défaillants

    Args:
        comparison (dict): Données de comparaison
        labels_fr (dict): Labels français
        cols_to_plot (list): Colonnes à afficher

    Returns:
        plotly Figure
    """
    # Normaliser les valeurs (0-1)
    categories = [labels_fr.get(col, col) for col in cols_to_plot]

    sains_values = []
    defaillants_values = []

    for col in cols_to_plot:
        max_val = max(comparison[col]['sains_mean'], comparison[col]['defaillants_mean'])
        if max_val > 0:
            sains_values.append(comparison[col]['sains_mean'] / max_val)
            defaillants_values.append(comparison[col]['defaillants_mean'] / max_val)
        else:
            sains_values.append(0)
            defaillants_values.append(0)

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=sains_values,
        theta=categories,
        fill='toself',
        name='Clients sains',
        line_color=COLOR_NON_DEFAUT
    ))

    fig.add_trace(go.Scatterpolar(
        r=defaillants_values,
        theta=categories,
        fill='toself',
        name='Clients défaillants',
        line_color=COLOR_DEFAUT
    ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        showlegend=True,
        title="Profil type : Sains vs Défaillants",
        template='plotly_white'
    )

    return fig


def perform_clustering(df, n_clusters=4, features=None):
    """
    Effectue un clustering K-Means

    Args:
        df (pd.DataFrame): DataFrame
        n_clusters (int): Nombre de clusters
        features (list): Features pour le clustering

    Returns:
        tuple: (df avec clusters, modèle KMeans)
    """
    if features is None:
        features = ['revenu_mensuel_xof', 'montant_pret_xof', 'dsti_pct',
                   'jours_retard_12m', 'anciennete_relation_mois']

    # Préparer les données
    X = df[features].fillna(df[features].mean())

    # Normaliser
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(X_scaled)

    return df, kmeans


def analyze_clusters(df, target_col=COL_TARGET):
    """
    Analyse les caractéristiques de chaque cluster

    Args:
        df (pd.DataFrame): DataFrame avec colonne 'cluster'
        target_col (str): Colonne cible

    Returns:
        pd.DataFrame: Statistiques par cluster
    """
    cluster_stats = []

    for cluster_id in sorted(df['cluster'].unique()):
        df_cluster = df[df['cluster'] == cluster_id]

        stats = {
            'cluster': cluster_id,
            'n_clients': len(df_cluster),
            'taux_defaut': (df_cluster[target_col].sum() / len(df_cluster)) * 100,
            'revenu_moyen': df_cluster['revenu_mensuel_xof'].mean(),
            'montant_moyen': df_cluster['montant_pret_xof'].mean(),
            'dsti_moyen': df_cluster['dsti_pct'].mean(),
            'retard_moyen': df_cluster['jours_retard_12m'].mean()
        }

        cluster_stats.append(stats)

    return pd.DataFrame(cluster_stats)


def create_gauge_chart(risk_score):
    """
    Crée une jauge de score de risque

    Args:
        risk_score: Score entre 0 et 100

    Returns:
        Figure plotly
    """
    import plotly.graph_objects as go

    # Couleur selon le score
    if risk_score < 10:
        color = "#2ecc71"  # Vert
        zone = "Faible"
    elif risk_score < 25:
        color = "#f39c12"  # Orange
        zone = "Modéré"
    else:
        color = "#e74c3c"  # Rouge
        zone = "Élevé"

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=risk_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"Risque {zone}", 'font': {'size': 20}},
        number={'suffix': "/100", 'font': {'size': 40}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkgray"},
            'bar': {'color': color, 'thickness': 0.8},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 10], 'color': '#d5f4e6'},
                {'range': [10, 25], 'color': '#fef5e7'},
                {'range': [25, 100], 'color': '#fadbd8'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))

    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="white",
        font={'color': "#2c3e50", 'family': "Arial"}
    )

    return fig