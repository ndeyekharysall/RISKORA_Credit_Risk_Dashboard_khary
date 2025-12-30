# 🏦 RISKORA Analytics - Credit Risk Dashboard

**Dashboard interactif de gestion du risque de crédit en microfinance**

Développé par RISKORA Analytics pour accompagner les institutions de microfinance dans l'analyse, la maîtrise et la prédiction du risque de crédit.

---

## 📋 Table des matières

1. [Présentation](#présentation)
2. [Fonctionnalités](#fonctionnalités)
3. [Installation](#installation)
4. [Utilisation](#utilisation)
5. [Structure du projet](#structure-du-projet)
6. [Technologies](#technologies)
7. [Auteurs](#auteurs)

---

## 🎯 Présentation

RISKORA Analytics est un tableau de bord interactif qui permet de :
- **Analyser** les facteurs de défaut de paiement
- **Segmenter** les profils clients à risque
- **Prédire** le défaut à partir d'un dossier client
- **Comparer** deux modèles statistiques : LDA et QDA

### Architecture du Dashboard

Le dashboard est structuré en **3 pages** :

#### 📄 **Page 0 - Présentation Institutionnelle**
- Présentation de l'entreprise RISKORA Analytics
- Vision, Mission et Valeurs
- Équipe projet
- Architecture du dashboard

#### 📊 **Page 1 - Analyse Exploratoire & Suivi du Risque**
- **KPIs clés** : Taux de défaut global, par région, secteur, canal
- **Filtres interactifs** : Région, secteur, canal, montant du prêt
- **Visualisations** :
  - Distribution du DSTI (histogramme, boxplot)
  - Scatter plot personnalisable
  - Taux de défaut par catégorie
  - Matrice de corrélation
- **Table interactive** : Exploration détaillée des données

#### 🤖 **Page 2 - Modélisation & Prédiction**
- **Bloc A - Comparaison des modèles** :
  - Métriques : Accuracy, Precision, Recall, F1-Score
  - Matrices de confusion (LDA vs QDA)
  - Courbe ROC
- **Bloc B - Prédiction d'un dossier client** :
  - Formulaire de saisie des caractéristiques
  - Prédiction du risque avec les deux modèles
  - Décision finale avec recommandation

---

## ✨ Fonctionnalités

### Analyse Exploratoire
- ✅ Calcul automatique des KPIs en temps réel
- ✅ Filtrage dynamique des données
- ✅ Visualisations interactives avec Plotly
- ✅ Export possible des données filtrées

### Modélisation
- ✅ Entraînement automatique des modèles LDA et QDA
- ✅ Évaluation comparative des performances
- ✅ Prédiction en temps réel pour un nouveau client
- ✅ Recommandation basée sur le meilleur modèle

### Interface
- ✅ Design moderne et responsive
- ✅ Navigation intuitive entre les pages
- ✅ Graphiques interactifs et zoomables
- ✅ Feedback utilisateur en temps réel

---

## 🛠️ Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le projet** (ou extraire l'archive)
```bash
cd RISKORA_Credit_Risk_Dashboard
```

2. **Créer un environnement virtuel** (recommandé)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Vérifier la présence des données**
- Assurez-vous que le fichier `microfinance_data.csv` est dans le dossier `data/`

---

## 🚀 Utilisation

### Lancer l'application

```bash
python app.py
```

L'application sera accessible à l'adresse : **http://127.0.0.1:8050**

### Navigation

1. **Page d'accueil** (`/`) : Présentation de RISKORA Analytics
2. **Analyse** (`/analyse`) : Exploration des données et KPIs
3. **Modélisation** (`/modelisation`) : Prédiction du risque

### Conseils d'utilisation

- **Filtres** : Utilisez les filtres pour affiner votre analyse
- **Graphiques** : Survolez les graphiques pour voir les détails
- **Prédiction** : Ajustez les valeurs du formulaire pour tester différents profils

---

## 📁 Structure du projet

```
RISKORA_Credit_Risk_Dashboard/
│
├── app.py                          # Point d'entrée principal
├── config.py                       # Configuration globale
├── requirements.txt                # Dépendances Python
├── README.md                       # Documentation
│
├── pages/                          # Pages du dashboard
│   ├── __init__.py
│   ├── home.py                     # Page 0 - Présentation
│   ├── analyse_exploration.py      # Page 1 - Analyse
│   └── modelisation_prediction.py  # Page 2 - Modélisation
│
├── utils/                          # Modules utilitaires
│   ├── __init__.py
│   ├── data_loader.py              # Chargement des données
│   ├── kpi_calculator.py           # Calcul des KPIs
│   ├── visualization.py            # Fonctions de graphiques
│   ├── preprocessing.py            # Prétraitement ML
│   └── modeling.py                 # Modèles LDA/QDA
│
├── assets/                         # Ressources statiques
│   └── style.css                   # Styles CSS
│
├── data/                           # Données
│   └── microfinance_data.csv       # Dataset principal
│
└── screenshots/                    # Captures d'écran
    ├── page0_home.png
    ├── page1_analyse.png
    └── page2_modelisation.png
```

---

## 🔧 Technologies utilisées

### Backend & Data Science
- **Python 3.8+**
- **Pandas** - Manipulation de données
- **NumPy** - Calculs numériques
- **Scikit-learn** - Machine Learning (LDA, QDA)

### Frontend & Visualisation
- **Dash** - Framework web interactif
- **Plotly** - Graphiques interactifs
- **Dash Bootstrap Components** - Design responsive

### Modèles statistiques
- **LDA** (Linear Discriminant Analysis) - Analyse discriminante linéaire
- **QDA** (Quadratic Discriminant Analysis) - Analyse discriminante quadratique

---

## 👥 Auteurs

### Équipe RISKORA Analytics

- **Dr. Aminata DIOP** - Responsable Analyse & Risque
- **Mamadou SECK** - Data Scientist
- **Fatou NDIAYE** - Développeur Data / Dash
- **Ibrahima FALL** - Responsable Crédit

---

## 📧 Contact

Pour toute question ou suggestion :
- Email : contact@riskora.com
- Site web : www.riskora-analytics.com

---

## 📜 Licence

© 2024 RISKORA Analytics - Tous droits réservés

Ce projet a été développé dans le cadre d'un projet académique de Licence 3.

---

## 🎓 Contexte Académique

**Projet Dash (L3) - Microfinance Credit Risk Dashboard**

Ce dashboard a été réalisé pour répondre aux objectifs suivants :
1. Comprendre les facteurs de défaut de paiement
2. Segmenter les profils clients
3. Prédire le défaut à partir d'un dossier client
4. Comparer deux modèles : LDA vs QDA

**Note** : Le projet met l'accent sur la créativité, l'interactivité et la qualité de l'analyse.

---

**Merci d'utiliser RISKORA Analytics ! 🚀**