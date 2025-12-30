"""
Module de chargement et de mise en cache des données
"""

import pandas as pd
import os
from config import COL_TARGET, COLS_NUMERIQUES

# Cache des données pour éviter de recharger à chaque callback
_cached_data = None

def load_data(filepath='data/microfinance_data.csv'):
    """
    Charge les données depuis un fichier CSV avec mise en cache

    Args:
        filepath (str): Chemin vers le fichier CSV

    Returns:
        pd.DataFrame: DataFrame contenant les données
    """
    global _cached_data

    # Si déjà en cache, retourner directement
    if _cached_data is not None:
        return _cached_data.copy()

    # Vérifier que le fichier existe
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Le fichier {filepath} n'existe pas")

    # Charger les données
    df = pd.read_csv(filepath,sep=';')

    # Vérifications de base
    if df.empty:
        raise ValueError("Le fichier CSV est vide")

    if COL_TARGET not in df.columns:
        raise ValueError(f"La colonne cible '{COL_TARGET}' n'existe pas dans le dataset")

    # Mettre en cache
    _cached_data = df.copy()

    print(f" Données chargées : {len(df)} lignes, {len(df.columns)} colonnes")

    return df.copy()


def get_data_summary(df):
    """
    Retourne un résumé des données

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        dict: Dictionnaire contenant les statistiques
    """
    summary = {
        'n_rows': len(df),
        'n_cols': len(df.columns),
        'missing_values': df.isnull().sum().sum(),
        'duplicates': df.duplicated().sum(),
        'memory_usage': df.memory_usage(deep=True).sum() / 1024 ** 2  # En MB
    }

    return summary


def get_unique_values(df, column):
    """
    Retourne les valeurs uniques d'une colonne triées

    Args:
        df (pd.DataFrame): DataFrame
        column (str): Nom de la colonne

    Returns:
        list: Liste des valeurs uniques
    """
    if column not in df.columns:
        return []

    values = df[column].dropna().unique()
    return sorted(values)


def filter_data(df, region=None, secteur=None, canal=None, montant_range=None):
    """
    Filtre le DataFrame selon les critères spécifiés

    Args:
        df (pd.DataFrame): DataFrame à filtrer
        region (list): Liste des régions à inclure
        secteur (list): Liste des secteurs à inclure
        canal (list): Liste des canaux à inclure
        montant_range (tuple): (min, max) du montant du prêt

    Returns:
        pd.DataFrame: DataFrame filtré
    """
    df_filtered = df.copy()

    # Filtre région
    if region and len(region) > 0:
        df_filtered = df_filtered[df_filtered['region'].isin(region)]

    # Filtre secteur
    if secteur and len(secteur) > 0:
        df_filtered = df_filtered[df_filtered['secteur_activite'].isin(secteur)]

    # Filtre canal
    if canal and len(canal) > 0:
        df_filtered = df_filtered[df_filtered['canal_octroi'].isin(canal)]

    # Filtre montant
    if montant_range:
        min_val, max_val = montant_range
        df_filtered = df_filtered[
            (df_filtered['montant_pret_xof'] >= min_val) &
            (df_filtered['montant_pret_xof'] <= max_val)
            ]

    return df_filtered


def get_numeric_columns(df):
    """
    Retourne la liste des colonnes numériques du DataFrame

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        list: Liste des noms de colonnes numériques
    """
    return df.select_dtypes(include=['int64', 'float64']).columns.tolist()


def get_categorical_columns(df):
    """
    Retourne la liste des colonnes catégorielles du DataFrame

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        list: Liste des noms de colonnes catégorielles
    """
    return df.select_dtypes(include=['object', 'category']).columns.tolist()