"""
utils/pdf_generator.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime

def create_client_report_pdf(client_data, prediction_results, risk_analysis, filename):
    """
    Génère un rapport PDF complet pour un client

    Args:
        client_data: dict avec les infos du client (nom, prenom, age, revenu, etc.)
        prediction_results: dict avec proba_defaut et model_name
        risk_analysis: dict avec risk_score, risk_class, cost_analysis, alerts
        filename: chemin du fichier PDF à créer
    """

    try:
        # Créer le document
        doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )

        # Container pour les éléments du PDF
        elements = []

        # Styles
        styles = getSampleStyleSheet()

        # Style personnalisé pour le titre
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1976d2'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )

        # Style pour les sous-titres
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )

        # Style pour le texte normal
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            fontName='Helvetica'
        )

        # ========== EN-TÊTE ==========
        elements.append(Paragraph(" RAPPORT RISKORA Analysis", title_style))
        elements.append(Spacer(1, 0.3*cm))

        # Date et heure
        date_str = datetime.now().strftime("%d/%m/%Y à %H:%M")
        elements.append(Paragraph(f"<i>Généré le {date_str}</i>",
                                 ParagraphStyle('date', parent=normal_style, alignment=TA_CENTER, textColor=colors.grey)))
        elements.append(Spacer(1, 1*cm))

        # ========== SECTION 1 : INFORMATIONS CLIENT ==========
        elements.append(Paragraph(" INFORMATIONS DU CLIENT", subtitle_style))

        client_info = [
            ['Nom', f"{client_data['nom']} {client_data['prenom']}"],
            ['Âge', f"{client_data['age']} ans"],
            ['Revenu mensuel', f"{client_data['revenu_mensuel_xof']:,.0f} XOF"],
            ['Nombre de dépendants', str(client_data['nb_dependants'])],
            ['Ancienneté relation', f"{client_data['anciennete_relation_mois']} mois"],
            ['Jours de retard (12m)', f"{client_data['jours_retard_12m']} jours"],
        ]

        client_table = Table(client_info, colWidths=[6*cm, 10*cm])
        client_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(client_table)
        elements.append(Spacer(1, 1*cm))

        # ========== SECTION 2 : DÉTAILS DU PRÊT ==========
        elements.append(Paragraph(" DÉTAILS DU PRÊT DEMANDÉ", subtitle_style))

        loan_info = [
            ['Montant demandé', f"{client_data['montant_pret_xof']:,.0f} XOF"],
            ['Durée', f"{client_data['duree_mois']} mois"],
            ['Taux d\'intérêt annuel', f"{client_data['taux_interet_annuel_pct']:.1f}%"],
            ['Ratio DSTI', f"{client_data['dsti_pct']:.1f}%"],
        ]

        loan_table = Table(loan_info, colWidths=[6*cm, 10*cm])
        loan_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(loan_table)
        elements.append(Spacer(1, 1*cm))

        # ========== SECTION 3 : ANALYSE DE RISQUE ==========
        elements.append(Paragraph("⚠ ANALYSE DE RISQUE", subtitle_style))

        # Récupérer les valeurs
        proba_defaut = prediction_results.get('proba_defaut', 0)
        model_name = prediction_results.get('model_name', 'N/A').upper()
        risk_score = risk_analysis.get('risk_score', 0)
        risk_class = risk_analysis.get('risk_class', 'Inconnu')

        # Couleur selon le risque
        if proba_defaut < 0.3:
            risk_color = colors.HexColor('#2ecc71')  # Vert
        elif proba_defaut < 0.6:
            risk_color = colors.HexColor('#f39c12')  # Orange
        else:
            risk_color = colors.HexColor('#e74c3c')  # Rouge

        risk_info = [
            ['Modèle utilisé', model_name],
            ['Probabilité de défaut', f"{proba_defaut:.1%}"],
            ['Score de risque', f"{risk_score:.1f}/100"],
            ['Classe de risque', risk_class],
        ]

        risk_table = Table(risk_info, colWidths=[6*cm, 10*cm])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (1, 1), (1, 1), risk_color),  # Colorer la proba de défaut
            ('TEXTCOLOR', (1, 1), (1, 1), colors.white),
            ('FONTNAME', (1, 1), (1, 1), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(risk_table)
        elements.append(Spacer(1, 1*cm))

        # ========== SECTION 4 : ANALYSE COÛT/BÉNÉFICE ==========
        elements.append(Paragraph(" ANALYSE COÛT/BÉNÉFICE", subtitle_style))

        cost_analysis = risk_analysis.get('cost_analysis', {})
        revenu_attendu = cost_analysis.get('revenu_attendu', 0)
        perte_attendue = cost_analysis.get('perte_attendue', 0)
        gain_net = cost_analysis.get('gain_net', 0)

        cost_info = [
            ['Revenu attendu', f"{revenu_attendu:,.0f} XOF"],
            ['Perte attendue', f"{perte_attendue:,.0f} XOF"],
            ['Gain net attendu', f"{gain_net:,.0f} XOF"],
        ]

        cost_table = Table(cost_info, colWidths=[6*cm, 10*cm])
        cost_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BACKGROUND', (1, 2), (1, 2), colors.HexColor('#2ecc71') if gain_net > 0 else colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (1, 2), (1, 2), colors.white),
            ('FONTNAME', (1, 2), (1, 2), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(cost_table)
        elements.append(Spacer(1, 1*cm))

        # ========== SECTION 5 : ALERTES ==========
        alerts = risk_analysis.get('alerts', [])
        if alerts:
            elements.append(Paragraph(" ALERTES ET POINTS D'ATTENTION", subtitle_style))

            alert_text = "<br/>".join([f"• {alert}" for alert in alerts])
            alert_para = Paragraph(alert_text, ParagraphStyle(
                'alert',
                parent=normal_style,
                textColor=colors.HexColor('#e74c3c'),
                fontSize=10,
                leftIndent=20
            ))
            elements.append(alert_para)
            elements.append(Spacer(1, 1*cm))

        # ========== SECTION 6 : RECOMMANDATION ==========
        elements.append(Paragraph(" RECOMMANDATION", subtitle_style))

        if proba_defaut < 0.3:
            recommandation = " <b>ACCEPTATION RECOMMANDÉE</b> - Le dossier présente un risque faible."
            recommandation_color = colors.HexColor('#2ecc71')
        elif proba_defaut < 0.6:
            recommandation = "⚠ <b>ANALYSE APPROFONDIE REQUISE</b> - Le dossier présente un risque modéré. Une étude complémentaire est recommandée."
            recommandation_color = colors.HexColor('#f39c12')
        else:
            recommandation = " <b>REJET RECOMMANDÉ</b> - Le dossier présente un risque élevé de défaut."
            recommandation_color = colors.HexColor('#e74c3c')

        recommandation_para = Paragraph(recommandation, ParagraphStyle(
            'recommandation',
            parent=normal_style,
            fontSize=12,
            textColor=recommandation_color,
            alignment=TA_CENTER,
            spaceBefore=10,
            spaceAfter=10
        ))
        elements.append(recommandation_para)
        elements.append(Spacer(1, 1*cm))

        # ========== FOOTER ==========
        elements.append(Spacer(1, 2*cm))
        footer_text = """
        <i>Ce rapport a été généré automatiquement par le système d'analyse de crédit.
        Les résultats sont basés sur des modèles statistiques (LDA/QDA) et doivent être 
        complétés par une analyse humaine avant toute décision finale.</i>
        """
        elements.append(Paragraph(footer_text, ParagraphStyle(
            'footer',
            parent=normal_style,
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        )))

        # Construire le PDF
        doc.build(elements)

        print(f" PDF généré avec succès : {filename}")
        return True

    except Exception as e:
        print(f" Erreur lors de la génération du PDF : {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise e


# Fonction auxiliaire pour get_risk_class si elle n'existe pas
def get_risk_class(proba_defaut):
    """
    Convertit une probabilité de défaut en classe de risque

    Args:
        proba_defaut: Probabilité de défaut (0 à 1)

    Returns:
        Classe de risque (string)
    """
    if proba_defaut < 0.1:
        return "Risque Faible"
    elif proba_defaut < 0.25:
        return "Risque Modéré"
    else:
        return "Risque Élevé"