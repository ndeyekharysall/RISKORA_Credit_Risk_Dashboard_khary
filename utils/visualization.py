"""
Module de création de visualisations interactives avec Plotly
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from config import (
    COLOR_DEFAUT, COLOR_NON_DEFAUT, PLOTLY_TEMPLATE,
    COL_TARGET, LABELS_FR
)


def create_histogram_dsti(df, target_col=COL_TARGET):
    """
    Crée un histogramme du DSTI par statut de défaut

    Args:
        df (pd.DataFrame): DataFrame
        target_col (str): Colonne cible

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    # Créer des labels lisibles
    df_plot = df.copy()
    df_plot['Statut'] = df_plot[target_col].map({0: 'Non défaut', 1: 'Défaut'})

    fig = px.histogram(
        df_plot,
        x='dsti_pct',
        color='Statut',
        nbins=30,
        title="Distribution du ratio DSTI par statut de défaut",
        labels={'dsti_pct': 'Ratio DSTI (%)', 'count': 'Nombre de clients'},
        color_discrete_map={'Non défaut': COLOR_NON_DEFAUT, 'Défaut': COLOR_DEFAUT},
        barmode='overlay',
        opacity=0.7
    )

    fig.update_layout(
        xaxis_title="Ratio DSTI (%)",
        yaxis_title="Nombre de clients",
        legend_title="Statut",
        hovermode='x unified',
        template='plotly_white'
    )

    return fig


def create_boxplot_dsti(df, target_col=COL_TARGET):
    """
    Crée un boxplot du DSTI par statut de défaut

    Args:
        df (pd.DataFrame): DataFrame
        target_col (str): Colonne cible

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    df_plot = df.copy()
    df_plot['Statut'] = df_plot[target_col].map({0: 'Non défaut', 1: 'Défaut'})

    fig = px.box(
        df_plot,
        x='Statut',
        y='dsti_pct',
        color='Statut',
        title="Comparaison du DSTI : Défaut vs Non défaut",
        labels={'dsti_pct': 'Ratio DSTI (%)'},
        color_discrete_map={'Non défaut': COLOR_NON_DEFAUT, 'Défaut': COLOR_DEFAUT}
    )

    fig.update_layout(
        xaxis_title="Statut de défaut",
        yaxis_title="Ratio DSTI (%)",
        showlegend=False,
        template='plotly_white'
    )

    return fig


def create_scatter_plot(df, x_col, y_col, target_col=COL_TARGET):
    """
    Crée un scatter plot coloré par statut de défaut

    Args:
        df (pd.DataFrame): DataFrame
        x_col (str): Colonne pour l'axe X
        y_col (str): Colonne pour l'axe Y
        target_col (str): Colonne cible

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    df_plot = df.copy()
    df_plot['Statut'] = df_plot[target_col].map({0: 'Non défaut', 1: 'Défaut'})

    # Labels
    x_label = LABELS_FR.get(x_col, x_col)
    y_label = LABELS_FR.get(y_col, y_col)

    fig = px.scatter(
        df_plot,
        x=x_col,
        y=y_col,
        color='Statut',
        title=f"Relation {x_label} vs {y_label}",
        labels={x_col: x_label, y_col: y_label},
        color_discrete_map={'Non défaut': COLOR_NON_DEFAUT, 'Défaut': COLOR_DEFAUT},
        opacity=0.6
    )

    fig.update_layout(
        xaxis_title=x_label,
        yaxis_title=y_label,
        legend_title="Statut",
        template='plotly_white'
    )

    return fig


def create_correlation_matrix(df):
    """
    Crée une matrice de corrélation des variables numériques

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    # Sélectionner les colonnes numériques
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    # Calculer la corrélation
    corr_matrix = df[numeric_cols].corr()

    # Créer le heatmap
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=[LABELS_FR.get(col, col) for col in corr_matrix.columns],
        y=[LABELS_FR.get(col, col) for col in corr_matrix.index],
        colorscale='RdBu',
        zmid=0,
        text=np.round(corr_matrix.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Corrélation")
    ))

    fig.update_layout(
        title="Matrice de corrélation des variables numériques",
        xaxis_title="",
        yaxis_title="",
        height=600,
        template='plotly_white'
    )

    return fig


def create_bar_chart_by_category(df, category_col, target_col=COL_TARGET):
    """
    Crée un bar chart du taux de défaut par catégorie

    Args:
        df (pd.DataFrame): DataFrame
        category_col (str): Colonne catégorielle
        target_col (str): Colonne cible

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    # Calculer le taux de défaut par catégorie
    grouped = df.groupby(category_col).agg({
        target_col: ['sum', 'count']
    }).reset_index()

    grouped.columns = [category_col, 'defauts', 'total']
    grouped['taux_defaut'] = (grouped['defauts'] / grouped['total']) * 100
    grouped = grouped.sort_values('taux_defaut', ascending=False)

    # Label
    cat_label = LABELS_FR.get(category_col, category_col)

    fig = px.bar(
        grouped,
        x=category_col,
        y='taux_defaut',
        title=f"Taux de défaut par {cat_label}",
        labels={category_col: cat_label, 'taux_defaut': 'Taux de défaut (%)'},
        color='taux_defaut',
        color_continuous_scale=['green', 'yellow', 'red']
    )

    fig.update_layout(
        xaxis_title=cat_label,
        yaxis_title="Taux de défaut (%)",
        showlegend=False,
        template='plotly_white'
    )

    return fig


def create_sunburst_chart(df, path_cols, target_col=COL_TARGET):
    """
    Crée un sunburst chart pour visualiser la hiérarchie

    Args:
        df (pd.DataFrame): DataFrame
        path_cols (list): Liste des colonnes pour la hiérarchie
        target_col (str): Colonne cible

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    fig = px.sunburst(
        df,
        path=path_cols,
        values=target_col,
        title="Répartition hiérarchique des défauts"
    )

    fig.update_layout(template='plotly_white')

    return fig


def create_pie_chart(df, category_col, title="Distribution"):
    """
    Crée un pie chart de distribution

    Args:
        df (pd.DataFrame): DataFrame
        category_col (str): Colonne catégorielle
        title (str): Titre du graphique

    Returns:
        plotly.graph_objects.Figure: Figure Plotly
    """
    if len(df) == 0:
        return go.Figure().update_layout(
            title="Aucune donnée disponible",
            template='plotly_white'
        )

    counts = df[category_col].value_counts()

    fig = px.pie(
        values=counts.values,
        names=counts.index,
        title=title
    )

    fig.update_layout(template='plotly_white')

    return fig