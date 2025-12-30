"""
utils/modeling.py


"""

import pandas as pd
import numpy as np
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_curve, auc
import plotly.graph_objects as go
from config import COLOR_DEFAUT, COLOR_NON_DEFAUT

def train_and_evaluate_models(X_train, X_test, y_train, y_test):
    """
    Entraîne les modèles LDA et QDA et retourne leurs résultats
    """
    results = {}

    # ========== LDA ==========
    print("🔵 Entraînement LDA...")
    lda = LinearDiscriminantAnalysis()
    lda.fit(X_train, y_train)

    # Prédictions
    y_pred_lda = lda.predict(X_test)
    y_proba_lda = lda.predict_proba(X_test)

    # Métriques
    results['lda'] = {
        'model': lda,
        'y_pred': y_pred_lda,
        'y_proba': y_proba_lda,
        'y_test': y_test,  # AJOUTÉ pour la courbe ROC
        'metrics': {
            'accuracy': accuracy_score(y_test, y_pred_lda),
            'precision': precision_score(y_test, y_pred_lda, zero_division=0),
            'recall': recall_score(y_test, y_pred_lda, zero_division=0),
            'f1_score': f1_score(y_test, y_pred_lda, zero_division=0),
            'confusion_matrix': confusion_matrix(y_test, y_pred_lda)
        }
    }

    print(f"  ✅ Accuracy: {results['lda']['metrics']['accuracy']:.2%}")
    print(f"  ✅ Precision: {results['lda']['metrics']['precision']:.2%}")
    print(f"  ✅ Recall: {results['lda']['metrics']['recall']:.2%}")
    print(f"  ✅ F1-Score: {results['lda']['metrics']['f1_score']:.2%}")

    # ========== QDA AVEC CORRECTION ==========
    print("\n🟣 Entraînement QDA (avec régularisation)...")


    qda = QuadraticDiscriminantAnalysis(reg_param=0.3)
    qda.fit(X_train, y_train)

    # Prédictions avec probabilités
    y_proba_qda = qda.predict_proba(X_test)


    y_pred_qda_default = qda.predict(X_test)

    if (y_pred_qda_default == 1).sum() == 0:
        print("  ⚠️ QDA ne détecte aucun défaut avec seuil 0.5")
        print("  🔧 Ajustement du seuil de décision à 0.3...")

        # Utiliser un seuil de 0.3 au lieu de 0.5
        SEUIL_QDA = 0.3
        y_pred_qda = (y_proba_qda[:, 1] >= SEUIL_QDA).astype(int)
        print(f"  ✅ Avec seuil {SEUIL_QDA}: {(y_pred_qda == 1).sum()} défauts détectés")
    else:
        y_pred_qda = y_pred_qda_default
        SEUIL_QDA = 0.5

    # Métriques
    results['qda'] = {
        'model': qda,
        'y_pred': y_pred_qda,
        'y_proba': y_proba_qda,
        'y_test': y_test,  # AJOUTÉ pour la courbe ROC
        'seuil': SEUIL_QDA,  # Sauvegarder le seuil utilisé
        'metrics': {
            'accuracy': accuracy_score(y_test, y_pred_qda),
            'precision': precision_score(y_test, y_pred_qda, zero_division=0),
            'recall': recall_score(y_test, y_pred_qda, zero_division=0),
            'f1_score': f1_score(y_test, y_pred_qda, zero_division=0),
            'confusion_matrix': confusion_matrix(y_test, y_pred_qda)
        }
    }

    print(f"  ✅ Accuracy: {results['qda']['metrics']['accuracy']:.2%}")
    print(f"  ✅ Precision: {results['qda']['metrics']['precision']:.2%}")
    print(f"  ✅ Recall: {results['qda']['metrics']['recall']:.2%}")
    print(f"  ✅ F1-Score: {results['qda']['metrics']['f1_score']:.2%}")

    # Afficher un warning si les métriques sont encore nulles
    if results['qda']['metrics']['precision'] == 0:
        print("  ⚠️ ATTENTION: QDA a encore des problèmes de prédiction")
        print("  💡 Vérifiez le déséquilibre des classes ou la qualité des données")

    return results


def predict_new_client(models_results, client_features, feature_names, scaler):
    """
    Prédit le risque de défaut pour un nouveau client
    """
    # Créer le dataframe avec les bonnes colonnes dans le bon ordre
    client_df = pd.DataFrame([client_features])[feature_names]

    # Normaliser
    client_scaled = scaler.transform(client_df)

    predictions = {}

    for model_name in ['lda', 'qda']:
        model_info = models_results[model_name]
        model = model_info['model']

        # Prédire les probabilités
        y_proba = model.predict_proba(client_scaled)[0]

        # Utiliser le bon seuil selon le modèle
        if model_name == 'qda' and 'seuil' in model_info:
            seuil = model_info['seuil']
            y_pred = 1 if y_proba[1] >= seuil else 0
        else:
            y_pred = model.predict(client_scaled)[0]

        # Probabilité de défaut (classe 1)
        proba_defaut = y_proba[1] if len(y_proba) > 1 else 0

        # Niveau de risque
        if proba_defaut < 0.3:
            niveau_risque = "Faible"
        elif proba_defaut < 0.6:
            niveau_risque = "Modéré"
        else:
            niveau_risque = "Élevé"

        predictions[model_name] = {
            'prediction': int(y_pred),
            'proba_defaut': float(proba_defaut),
            'proba_non_defaut': float(y_proba[0]) if len(y_proba) > 0 else 1 - proba_defaut,
            'niveau_risque': niveau_risque
        }

    return predictions


def get_best_model(models_results, metric='f1_score'):
    """
    Retourne le nom du meilleur modèle selon une métrique donnée
    """
    best_model = None
    best_score = -1

    for model_name, results in models_results.items():
        score = results['metrics'].get(metric, 0)
        if score > best_score:
            best_score = score
            best_model = model_name

    return best_model


def get_feature_importance_lda(lda_model, feature_names):
    """
    Calcule l'importance des variables pour LDA
    """
    try:
        # Coefficients du discriminant linéaire
        if hasattr(lda_model, 'coef_'):
            coefficients = np.abs(lda_model.coef_[0])
        elif hasattr(lda_model, 'scalings_'):
            coefficients = np.abs(lda_model.scalings_[:, 0])
        else:
            print("⚠️ Impossible d'extraire les coefficients du modèle LDA")
            return pd.DataFrame()

        # Créer le DataFrame
        importance_df = pd.DataFrame({
            'feature': feature_names[:len(coefficients)],
            'importance': coefficients
        })

        # Normaliser
        if importance_df['importance'].sum() > 0:
            importance_df['importance'] = importance_df['importance'] / importance_df['importance'].sum()

        # Trier
        importance_df = importance_df.sort_values('importance', ascending=False)

        return importance_df

    except Exception as e:
        print(f" Erreur lors du calcul de l'importance : {e}")
        return pd.DataFrame()


def create_confusion_matrix_plot(cm, model_name):
    """
    Crée un graphique de matrice de confusion
    """
    fig = go.Figure(data=go.Heatmap(
        z=cm,
        x=['Non Défaut', 'Défaut'],
        y=['Non Défaut', 'Défaut'],
        text=cm,
        texttemplate='%{text}',
        textfont={"size": 16},
        colorscale=[[0, '#e8f5e9'], [1, '#c62828']],
        showscale=False
    ))

    fig.update_layout(
        title=f'Matrice de Confusion - {model_name}',
        xaxis_title='Prédiction',
        yaxis_title='Réalité',
        height=400,
        template='plotly_white'
    )

    return fig


def create_roc_curve_plot(models_results):
    """
    Crée la courbe ROC pour comparer les modèles
    """
    fig = go.Figure()

    # Ligne de référence (modèle aléatoire)
    fig.add_trace(go.Scatter(
        x=[0, 1], y=[0, 1],
        mode='lines',
        line=dict(dash='dash', color='gray'),
        name='Aléatoire (AUC=0.5)',
        showlegend=True
    ))

    colors = {'lda': '#1976d2', 'qda': '#9c27b0'}

    for model_name, results in models_results.items():
        if 'y_proba' not in results or 'y_test' not in results:
            continue

        y_test = results['y_test']
        y_proba = results['y_proba'][:, 1]  # Probabilités pour la classe 1

        # Calculer la courbe ROC
        fpr, tpr, _ = roc_curve(y_test, y_proba)
        roc_auc = auc(fpr, tpr)

        fig.add_trace(go.Scatter(
            x=fpr, y=tpr,
            mode='lines',
            name=f"{model_name.upper()} (AUC={roc_auc:.3f})",
            line=dict(color=colors.get(model_name, 'blue'), width=2)
        ))

    fig.update_layout(
        title='Courbe ROC - Comparaison des modèles',
        xaxis_title='Taux de Faux Positifs (FPR)',
        yaxis_title='Taux de Vrais Positifs (TPR)',
        height=500,
        template='plotly_white',
        hovermode='x unified',
        xaxis=dict(range=[0, 1]),
        yaxis=dict(range=[0, 1])
    )

    return fig


def create_metrics_comparison_plot(models_results):
    """
    Crée un graphique de comparaison des métriques
    """
    metrics_names = ['accuracy', 'precision', 'recall', 'f1_score']

    lda_scores = [models_results['lda']['metrics'][m] for m in metrics_names]
    qda_scores = [models_results['qda']['metrics'][m] for m in metrics_names]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name='LDA',
        x=['Accuracy', 'Precision', 'Recall', 'F1-Score'],
        y=lda_scores,
        marker_color='#1976d2',
        text=[f'{s:.1%}' for s in lda_scores],
        textposition='outside'
    ))

    fig.add_trace(go.Bar(
        name='QDA',
        x=['Accuracy', 'Precision', 'Recall', 'F1-Score'],
        y=qda_scores,
        marker_color='#9c27b0',
        text=[f'{s:.1%}' for s in qda_scores],
        textposition='outside'
    ))

    fig.update_layout(
        title='Comparaison des Performances',
        yaxis_title='Score',
        barmode='group',
        height=450,
        template='plotly_white',
        yaxis=dict(range=[0, 1.1])
    )

    return fig