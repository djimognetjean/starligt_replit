"""
Module POS pour Starlight Hôtel
Gère les impressions de tickets thermiques et factures PDF
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime
import os

def generer_ticket_thermique(vente):
    """
    Génère un ticket thermique 80mm en format texte
    Retourne le chemin du fichier généré
    """
    # Créer le dossier tickets s'il n'existe pas
    os.makedirs('examples/tickets', exist_ok=True)
    
    # Nom du fichier
    filename = f'examples/tickets/ticket_{vente.numero}.txt'
    
    # Largeur du ticket (environ 32 caractères pour 80mm)
    width = 32
    
    with open(filename, 'w', encoding='utf-8') as f:
        # En-tête
        f.write("=" * width + "\n")
        f.write("    STARLIGHT HÔTEL\n".center(width))
        f.write("=" * width + "\n")
        f.write(f"Ticket: {vente.numero}\n")
        f.write(f"Date: {vente.date_vente.strftime('%d/%m/%Y %H:%M')}\n")
        f.write(f"Vendeur: {vente.vendeur.nom}\n")
        f.write("-" * width + "\n")
        
        # Lignes de vente
        for ligne in vente.lignes:
            nom_produit = ligne.produit.nom[:20]  # Limiter à 20 caractères
            f.write(f"{nom_produit}\n")
            prix_ligne = f"{ligne.prix_total_ttc:,.0f} FCFA"
            quantite_prix = f"{ligne.quantite}x{ligne.prix_unitaire:,.0f}"
            f.write(f"  {quantite_prix}".ljust(width - len(prix_ligne)) + prix_ligne + "\n")
        
        f.write("-" * width + "\n")
        
        # Totaux
        f.write(f"Sous-total HT:".ljust(width - 12) + f"{vente.montant_ht:>12,.0f}\n")
        f.write(f"Taxes:".ljust(width - 12) + f"{vente.montant_taxe:>12,.0f}\n")
        
        if vente.remise > 0:
            f.write(f"Remise:".ljust(width - 12) + f"-{vente.remise:>11,.0f}\n")
        
        f.write("=" * width + "\n")
        f.write(f"TOTAL TTC:".ljust(width - 12) + f"{vente.montant_ttc:>12,.0f}\n")
        f.write("=" * width + "\n")
        
        # Paiement
        f.write(f"Mode: {vente.mode_paiement.upper()}\n")
        
        if vente.reservation:
            f.write(f"Réservation: #{vente.reservation.id}\n")
        
        # Pied de page
        f.write("\n")
        f.write("Merci de votre visite!\n".center(width))
        f.write("À bientôt\n".center(width))
        f.write("=" * width + "\n")
    
    return filename

def generer_facture_pdf(vente):
    """
    Génère une facture PDF format A4 pour une vente POS
    Retourne le chemin du fichier généré
    """
    # Créer le dossier factures s'il n'existe pas
    os.makedirs('examples/factures', exist_ok=True)
    
    filename = f'examples/factures/facture_{vente.numero}.pdf'
    
    # Créer le document PDF
    doc = SimpleDocTemplate(filename, pagesize=A4)
    story = []
    styles = getSampleStyleSheet()
    
    # Style personnalisé pour le titre
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # En-tête
    story.append(Paragraph("STARLIGHT HÔTEL", title_style))
    story.append(Paragraph("Facture de Vente", styles['Heading2']))
    story.append(Spacer(1, 0.5*cm))
    
    # Informations facture
    info_data = [
        ['Numéro de facture:', vente.numero],
        ['Date:', vente.date_vente.strftime('%d/%m/%Y %H:%M')],
        ['Vendeur:', vente.vendeur.nom],
        ['Mode de paiement:', vente.mode_paiement.capitalize()],
    ]
    
    if vente.reservation:
        info_data.append(['Réservation:', f'#{vente.reservation.id}'])
        info_data.append(['Client:', vente.reservation.client.nom_complet])
    
    info_table = Table(info_data, colWidths=[5*cm, 10*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 1*cm))
    
    # Tableau des produits
    produits_data = [['Produit', 'Qté', 'Prix Unit.', 'Taxe', 'Total TTC']]
    
    for ligne in vente.lignes:
        produits_data.append([
            ligne.produit.nom,
            str(ligne.quantite),
            f'{ligne.prix_unitaire:,.0f} FCFA',
            f'{ligne.taxe_taux}%',
            f'{ligne.prix_total_ttc:,.0f} FCFA'
        ])
    
    produits_table = Table(produits_data, colWidths=[7*cm, 2*cm, 3*cm, 2*cm, 3*cm])
    produits_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(produits_table)
    story.append(Spacer(1, 1*cm))
    
    # Totaux
    totaux_data = [
        ['Sous-total HT:', f'{vente.montant_ht:,.0f} FCFA'],
        ['Taxes:', f'{vente.montant_taxe:,.0f} FCFA'],
    ]
    
    if vente.remise > 0:
        totaux_data.append(['Remise:', f'-{vente.remise:,.0f} FCFA'])
    
    totaux_data.append(['TOTAL TTC:', f'{vente.montant_ttc:,.0f} FCFA'])
    
    totaux_table = Table(totaux_data, colWidths=[10*cm, 5*cm])
    totaux_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 14),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e3f2fd')),
        ('LINEABOVE', (0, -1), (-1, -1), 2, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(totaux_table)
    story.append(Spacer(1, 2*cm))
    
    # Pied de page
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey
    )
    story.append(Paragraph("Merci de votre confiance", footer_style))
    story.append(Paragraph("Starlight Hôtel - Votre confort, notre priorité", footer_style))
    
    # Construire le PDF
    doc.build(story)
    
    return filename

def generer_facture_reservation_pdf(reservation):
    """
    Génère une facture PDF format A4 pour une réservation
    Retourne le chemin du fichier généré
    """
    # Créer le dossier factures s'il n'existe pas
    os.makedirs('examples/factures', exist_ok=True)
    
    filename = f'examples/factures/facture_reservation_{reservation.id}.pdf'
    
    # Créer le document PDF
    doc = SimpleDocTemplate(filename, pagesize=A4)
    story = []
    styles = getSampleStyleSheet()
    
    # Style personnalisé pour le titre
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # En-tête
    story.append(Paragraph("STARLIGHT HÔTEL", title_style))
    story.append(Paragraph("Facture d'Hébergement", styles['Heading2']))
    story.append(Spacer(1, 0.5*cm))
    
    # Informations client et réservation
    info_data = [
        ['Réservation:', f'#{reservation.id}'],
        ['Date d\'émission:', datetime.now().strftime('%d/%m/%Y')],
        ['Client:', reservation.client.nom_complet],
        ['Téléphone:', reservation.client.telephone or 'N/A'],
        ['Email:', reservation.client.email or 'N/A'],
        ['Chambre:', f'{reservation.chambre.numero} - {reservation.chambre.categorie}'],
        ['Date d\'arrivée:', reservation.date_arrivee.strftime('%d/%m/%Y')],
        ['Date de départ:', reservation.date_depart.strftime('%d/%m/%Y')],
        ['Nombre de nuits:', str(reservation.nombre_nuits)],
    ]
    
    info_table = Table(info_data, colWidths=[5*cm, 10*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e3f2fd')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 1*cm))
    
    # Tableau des services
    services_data = [['Description', 'Quantité', 'Prix Unitaire', 'Total']]
    
    # Ajouter les nuitées
    services_data.append([
        f'Hébergement - {reservation.chambre.categorie}',
        str(reservation.nombre_nuits),
        f'{reservation.chambre.prix_nuit:,.0f} FCFA',
        f'{reservation.calculer_montant_total():,.0f} FCFA'
    ])
    
    # Ajouter les ventes POS liées
    montant_services_pos = 0
    for vente in reservation.ventes:
        for ligne in vente.lignes:
            services_data.append([
                ligne.produit.nom,
                str(ligne.quantite),
                f'{ligne.prix_unitaire:,.0f} FCFA',
                f'{ligne.prix_total_ttc:,.0f} FCFA'
            ])
            montant_services_pos += ligne.prix_total_ttc
    
    services_table = Table(services_data, colWidths=[7*cm, 3*cm, 3*cm, 4*cm])
    services_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(services_table)
    story.append(Spacer(1, 1*cm))
    
    # Totaux
    montant_total_global = reservation.montant_total + montant_services_pos
    
    totaux_data = [
        ['Hébergement:', f'{reservation.montant_total:,.0f} FCFA'],
    ]
    
    if montant_services_pos > 0:
        totaux_data.append(['Services et consommations:', f'{montant_services_pos:,.0f} FCFA'])
    
    totaux_data.append(['TOTAL:', f'{montant_total_global:,.0f} FCFA'])
    totaux_data.append(['Montant payé:', f'{reservation.montant_paye:,.0f} FCFA'])
    totaux_data.append(['Reste à payer:', f'{montant_total_global - reservation.montant_paye:,.0f} FCFA'])
    
    totaux_table = Table(totaux_data, colWidths=[10*cm, 5*cm])
    totaux_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, -3), (-1, -3), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -3), (-1, -3), 14),
        ('BACKGROUND', (0, -3), (-1, -3), colors.HexColor('#e3f2fd')),
        ('LINEABOVE', (0, -3), (-1, -3), 2, colors.black),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(totaux_table)
    story.append(Spacer(1, 2*cm))
    
    # Pied de page
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey
    )
    story.append(Paragraph("Merci de votre visite", footer_style))
    story.append(Paragraph("Starlight Hôtel - Votre confort, notre priorité", footer_style))
    
    # Construire le PDF
    doc.build(story)
    
    return filename
