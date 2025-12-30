"""
Module de prétraitement des données pour la modélisation
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from config import (
    COL_TARGET, COLS_NUMERIQUES, COLS_IDENTITY,
    TEST_SIZE, RANDOM_STATE
)


def prepare_features_target(df, target_col=COL_TARGET, feature_cols=None):
    """
    Sépare les features et la target

    Args:
        df (pd.DataFrame): DataFrame
        target_col (str): Nom de la colonne cible
        feature_cols (list): Liste des colonnes features (None = toutes numériques)

    Returns:
        tuple: (X, y)
    """
    if feature_cols is None:
        # Utiliser toutes les colonnes numériques sauf la target
        feature_cols = [col for col in COLS_NUMERIQUES if col in df.columns]

    X = df[feature_cols].copy()
    y = df[target_col].copy()

    return X, y


def handle_missing_values(df, strategy='mean'):
    """
    Gère les valeurs manquantes

    Args:
        df (pd.DataFrame): DataFrame
        strategy (str): Stratégie ('mean', 'median', 'drop')

    Returns:
        pd.DataFrame: DataFrame sans valeurs manquantes
    """
    df_clean = df.copy()

    if strategy == 'drop':
        df_clean = df_clean.dropna()
    elif strategy == 'mean':
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        df_clean[numeric_cols] = df_clean[numeric_cols].fillna(df_clean[numeric_cols].mean())
    elif strategy == 'median':
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        df_clean[numeric_cols] = df_clean[numeric_cols].fillna(df_clean[numeric_cols].median())

    return df_clean


def encode_categorical_variables(df, categorical_cols=None):
    """
    Encode les variables catégorielles

    Args:
        df (pd.DataFrame): DataFrame
        categorical_cols (list): Liste des colonnes à encoder

    Returns:
        tuple: (DataFrame encodé, dict des encoders)
    """
    df_encoded = df.copy()
    encoders = {}

    if categorical_cols is None:
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

    for col in categorical_cols:
        if col in df_encoded.columns:
            le = LabelEncoder()
            df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
            encoders[col] = le

    return df_encoded, encoders


def split_train_test(X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE):
    """
    Divise les données en ensembles d'entraînement et de test

    Args:
        X (pd.DataFrame): Features
        y (pd.Series): Target
        test_size (float): Proportion du test set
        random_state (int): Graine aléatoire

    Returns:
        tuple: (X_train, X_test, y_train, y_test)
    """
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=test_size,
        random_state=random_state,
        stratify=y  # Préserve la proportion de la classe cible
    )

    return X_train, X_test, y_train, y_test


def standardize_features(X_train, X_test):
    """
    Standardise les features (moyenne=0, écart-type=1)

    Args:
        X_train (pd.DataFrame): Features d'entraînement
        X_test (pd.DataFrame): Features de test

    Returns:
        tuple: (X_train_scaled, X_test_scaled, scaler)
    """
    scaler = StandardScaler()

    # Fit sur train, transform train et test
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Convertir en DataFrame pour garder les noms de colonnes
    X_train_scaled = pd.DataFrame(
        X_train_scaled,
        columns=X_train.columns,
        index=X_train.index
    )
    X_test_scaled = pd.DataFrame(
        X_test_scaled,
        columns=X_test.columns,
        index=X_test.index
    )

    return X_train_scaled, X_test_scaled, scaler


def prepare_data_for_modeling(df, target_col=COL_TARGET, scale=True):
    """
    Pipeline complet de préparation des données

    Args:
        df (pd.DataFrame): DataFrame brut
        target_col (str): Nom de la colonne cible
        scale (bool): Appliquer la standardisation

    Returns:
        dict: Dictionnaire contenant toutes les données préparées
    """
    # 1. Gestion des valeurs manquantes
    df_clean = handle_missing_values(df, strategy='mean')

    # 2. Séparer features et target
    X, y = prepare_features_target(df_clean, target_col)

    # 3. Split train/test
    X_train, X_test, y_train, y_test = split_train_test(X, y)

    # 4. Standardisation (optionnelle)
    scaler = None
    if scale:
        X_train, X_test, scaler = standardize_features(X_train, X_test)

    # Résultats
    result = {
        'X_train': X_train,
        'X_test': X_test,
        'y_train': y_train,
        'y_test': y_test,
        'scaler': scaler,
        'feature_names': X.columns.tolist()
    }

    return result


def create_feature_from_client_data(client_data, feature_names, scaler=None):
    """
    Crée un vecteur de features à partir des données d'un client

    Args:
        client_data (dict): Dictionnaire des données client
        feature_names (list): Liste des noms de features
        scaler (StandardScaler): Scaler pour standardiser

    Returns:
        pd.DataFrame: DataFrame d'une ligne prête pour la prédiction
    """
    # Créer un DataFrame avec les features dans le bon ordre
    X_new = pd.DataFrame([client_data], columns=feature_names)

    # Remplir les valeurs manquantes avec 0
    X_new = X_new.fillna(0)

    # Standardiser si scaler fourni
    if scaler is not None:
        X_new = pd.DataFrame(
            scaler.transform(X_new),
            columns=feature_names
        )

    return X_new


def get_data_quality_report(df):
    """
    Génère un rapport de qualité des données

    Args:
        df (pd.DataFrame): DataFrame

    Returns:
        dict: Rapport de qualité
    """
    report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'missing_values': {},
        'duplicates': df.duplicated().sum(),
        'data_types': df.dtypes.to_dict(),
        'numeric_summary': df.describe().to_dict(),
    }

    # Valeurs manquantes par colonne
    for col in df.columns:
        missing = df[col].isnull().sum()
        if missing > 0:
            report['missing_values'][col] = {
                'count': missing,
                'percentage': (missing / len(df)) * 100
            }

    return report