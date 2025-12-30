"""
Configuration globale du dashboard RISKORA Analytics
"""

# ==================== INFORMATIONS ENTREPRISE ====================
COMPANY_NAME = "RISKORA Analytics"
COMPANY_TAGLINE = "Solutions analytiques pour la microfinance"

# Équipe
TEAM_MEMBERS = [
    {
        "role": "Responsable Analyse & Risque",
        "name": "Dr. Ndeye Khary SALL",
        "description": "Supervise la méthodologie d'analyse et valide les indicateurs de risque.",
        "icon": ""
    },
    {
        "role": "Data Scientist",
        "name": "M. Marc MARE",
        "description": "Chargé de la modélisation (LDA/QDA) et de l'interprétation des résultats.",
        "icon": ""
    },
    {
        "role": "Développeur Data / Dash",
        "name": "Mme Awa GUEYE",
        "description": "Responsable de la conception du dashboard interactif.",
        "icon": ""
    },
    {
        "role": "Responsable Crédit",
        "name": "M. Mamadou TRAORE",
        "description": "Apporte la vision opérationnelle et assure l'adéquation de l'outil.",
        "icon": ""
    }
]

# Vision & Mission
VISION = "Offrir aux institutions de microfinance des outils analytiques fiables et accessibles pour une gestion durable du risque de crédit."

MISSION = [
    "Analyser les données clients et crédits",
    "Concevoir des tableaux de bord décisionnels",
    "Développer des modèles de prédiction du défaut",
    "Accompagner les responsables crédit dans leurs décisions"
]

VALEURS = [
    "Rigueur analytique",
    "Transparence des résultats",
    "Innovation utile",
    "Responsabilité financière"
]

# ==================== PARAMÈTRES MODÉLISATION ====================
TEST_SIZE = 0.25
RANDOM_STATE = 42
SEUIL_PROBA_DEFAUT = 0.5

# Seuils métier
SEUIL_DSTI_ALERTE = 40  # %
SEUIL_RETARD_CRITIQUE = 30  # jours

# Seuils de risque (nouveaux)
SEUIL_RISQUE_FAIBLE = 0.10  # < 10%
SEUIL_RISQUE_MOYEN = 0.25   # 10-25%
# > 25% = Élevé

# Paramètres coût/bénéfice
TAUX_PERTE_SI_DEFAUT = 0.6  # 60% du montant perdu en moyenne
COUT_OPPORTUNITE_REFUS = 0.05  # 5% du gain potentiel perdu si refus à tort

# ==================== COULEURS DASHBOARD ====================
COLOR_DEFAUT = '#e74c3c'      # Rouge
COLOR_NON_DEFAUT = '#2ecc71'  # Vert
COLOR_PRIMARY = '#3498db'     # Bleu
COLOR_WARNING = '#f39c12'     # Orange
COLOR_BACKGROUND = '#ecf0f1'  # Gris clair

# Palette pour graphiques
PLOTLY_TEMPLATE = "plotly_white"
COLOR_SCALE = ['#2ecc71', '#f39c12', '#e74c3c']

# ==================== COLONNES DATASET ====================
COLS_IDENTITY = ['region', 'secteur_activite', 'canal_octroi']
COLS_PROFIL = ['age', 'revenu_mensuel_xof', 'nb_dependants', 'usage_mobile_money_score']
COLS_HISTORIQUE = ['anciennete_relation_mois', 'historique_credit_mois', 'jours_retard_12m']
COLS_PRET = ['montant_pret_xof', 'duree_mois', 'taux_interet_annuel_pct', 'pret_groupe']
COLS_RATIOS = ['dsti_pct']
COL_TARGET = 'defaut_90j'

COLS_NUMERIQUES = COLS_PROFIL + COLS_HISTORIQUE + COLS_PRET + COLS_RATIOS

# ==================== MESSAGES ====================
WELCOME_MESSAGE = """
Bienvenue sur le tableau de bord de **RISKORA Analytics**. 

Cette plateforme interactive a été conçue pour accompagner les institutions 
de microfinance dans l'analyse, la maîtrise et la prédiction du risque de crédit.
"""

# Labels français
LABELS_FR = {
    'defaut_90j': 'Statut de défaut',
    'dsti_pct': 'Ratio DSTI (%)',
    'montant_pret_xof': 'Montant du prêt (XOF)',
    'revenu_mensuel_xof': 'Revenu mensuel (XOF)',
    'age': 'Âge',
    'duree_mois': 'Durée (mois)',
    'jours_retard_12m': 'Jours de retard (12m)',
    'region': 'Région',
    'secteur_activite': "Secteur d'activité",
    'canal_octroi': "Canal d'octroi",
    'nb_dependants': 'Nombre de dépendants',
    'anciennete_relation_mois': 'Ancienneté (mois)',
    'taux_interet_annuel_pct': "Taux d'intérêt (%)"
}