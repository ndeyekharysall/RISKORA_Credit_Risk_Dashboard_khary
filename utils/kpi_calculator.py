"""
Module de calcul des indicateurs clés de performance (KPIs)
"""

import pandas as pd
from config import COL_TARGET


def calculate_default_rate(df, target_col=COL_TARGET):
    """
    Calcule le taux de défaut global

    Args:
        df (pd.DataFrame): DataFrame
        target_col (str): Nom de la colonne cible

    Returns:
        float: Taux de défaut en pourcentage
    """
    if len(df) == 0:
        return 0.0

    return (df[target_col].sum() / len(df)) * 100


def calculate_default_rate_by_group(df, group_col, target_col=COL_TARGET):
    """
    Calcule le taux de défaut par groupe

    Args:
        df (pd.DataFrame): DataFrame
        group_col (str): Colonne de regroupement
        target_col (str): Nom de la colonne cible

    Returns:
        pd.Series: Taux de défaut par groupe en pourcentage
    """
    if len(df) == 0 or group_col not in df.columns:
        return pd.Series()

    grouped = df.groupby(group_col)[target_col].agg(['sum', 'count'])
    grouped['rate'] = (grouped['sum'] / grouped['count']) * 100

    return grouped['rate'].sort_values(ascending=False)


def get_top_default_rate(df, group_col, target_col=COL_TARGET, top_n=1):
    """
    Retourne le groupe avec le taux de défaut le plus élevé

    Args:
        df (pd.DataFrame): DataFrame
        group_col (str): Colonne de regroupement
        target_col (str): Nom de la colonne cible
        top_n (int): Nombre de groupes à retourner

    Returns:
        dict: {groupe: taux}
    """
    rates = calculate_default_rate_by_group(df, group_col, target_col)

    if len(rates) == 0:
        return {}

    top_rates = rates.head(top_n)
    return top_rates.to_dict()


def calculate_portfolio_stats(df):
    """
    Calcule les statistiques globales du portefeuille

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        dict: Statistiques du portefeuille
    """
    stats = {
        'total_clients': len(df),
        'total_defauts': df[COL_TARGET].sum(),
        'taux_defaut': calculate_default_rate(df),
        'montant_total_prets': df['montant_pret_xof'].sum(),
        'montant_moyen_pret': df['montant_pret_xof'].mean(),
        'dsti_moyen': df['dsti_pct'].mean(),
        'age_moyen': df['age'].mean(),
    }

    return stats


def calculate_risk_indicators(df):
    """
    Calcule les indicateurs de risque avancés

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        dict: Indicateurs de risque
    """
    indicators = {}

    # Clients avec DSTI élevé (> 40%)
    high_dsti = df[df['dsti_pct'] > 40]
    indicators['pct_high_dsti'] = (len(high_dsti) / len(df)) * 100
    indicators['default_rate_high_dsti'] = calculate_default_rate(high_dsti)

    # Clients avec retards
    with_delays = df[df['jours_retard_12m'] > 0]
    indicators['pct_with_delays'] = (len(with_delays) / len(df)) * 100
    indicators['default_rate_with_delays'] = calculate_default_rate(with_delays)

    # Nouveaux clients (< 6 mois d'ancienneté)
    new_clients = df[df['anciennete_relation_mois'] < 6]
    indicators['pct_new_clients'] = (len(new_clients) / len(df)) * 100
    indicators['default_rate_new_clients'] = calculate_default_rate(new_clients)

    return indicators


def create_kpi_cards_data(df):
    """
    Prépare les données pour les cartes KPI du dashboard

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        dict: Données formatées pour les KPIs
    """
    kpis = {
        'global': {
            'value': calculate_default_rate(df),
            'label': 'Taux de défaut global'
        }
    }

    # Meilleur taux par région
    region_rates = calculate_default_rate_by_group(df, 'region')
    if len(region_rates) > 0:
        top_region = region_rates.index[0]
        kpis['region'] = {
            'value': region_rates.iloc[0],
            'label': f'Pire région: {top_region}'
        }
    else:
        kpis['region'] = {'value': 0, 'label': 'N/A'}

    # Meilleur taux par secteur
    secteur_rates = calculate_default_rate_by_group(df, 'secteur_activite')
    if len(secteur_rates) > 0:
        top_secteur = secteur_rates.index[0]
        kpis['secteur'] = {
            'value': secteur_rates.iloc[0],
            'label': f'Pire secteur: {top_secteur}'
        }
    else:
        kpis['secteur'] = {'value': 0, 'label': 'N/A'}

    # Meilleur taux par canal
    canal_rates = calculate_default_rate_by_group(df, 'canal_octroi')
    if len(canal_rates) > 0:
        top_canal = canal_rates.index[0]
        kpis['canal'] = {
            'value': canal_rates.iloc[0],
            'label': f'Pire canal: {top_canal}'
        }
    else:
        kpis['canal'] = {'value': 0, 'label': 'N/A'}

    return kpis


def format_kpi_value(value, format_type='percentage'):
    """
    Formate une valeur de KPI pour l'affichage

    Args:
        value (float): Valeur à formater
        format_type (str): Type de formatage ('percentage', 'currency', 'number')

    Returns:
        str: Valeur formatée
    """
    if format_type == 'percentage':
        return f"{value:.1f}%"
    elif format_type == 'currency':
        return f"{value:,.0f} XOF"
    elif format_type == 'number':
        return f"{value:,.0f}"
    else:
        return str(value)