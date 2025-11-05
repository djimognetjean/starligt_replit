from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, send_file
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Chambre, Client, Reservation, Produit, Vente, LigneVente, Facture, Journal
from datetime import datetime, date, timedelta
from functools import wraps
from app.pos import generer_ticket_thermique, generer_facture_pdf
from sqlalchemy import func, and_

# Blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
reservation_bp = Blueprint('reservation', __name__, url_prefix='/reservations')
pos_bp = Blueprint('pos', __name__, url_prefix='/pos')

# Décorateurs pour les permissions
def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Accès refusé. Vous devez être administrateur.', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def receptionniste_or_admin(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.can_manage_reservations():
            flash('Accès refusé. Vous n\'avez pas les permissions nécessaires.', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Routes d'authentification
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password) and user.actif:
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Bienvenue {user.nom}!', 'success')
            return redirect(next_page if next_page else url_for('main.dashboard'))
        else:
            flash('Email ou mot de passe incorrect.', 'danger')
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('auth.login'))

# Routes principales
@main_bp.route('/')
@login_required
def dashboard():
    # Calculer les KPI
    today = date.today()
    
    # Taux d'occupation
    total_chambres = Chambre.query.count()
    chambres_occupees = Chambre.query.filter_by(statut='occupée').count()
    taux_occupation = (chambres_occupees / total_chambres * 100) if total_chambres > 0 else 0
    
    # Revenus du jour
    revenus_pos_jour = db.session.query(func.sum(Vente.montant_ttc)).filter(
        func.date(Vente.date_vente) == today
    ).scalar() or 0
    
    # Revenus hébergement du mois
    start_of_month = today.replace(day=1)
    revenus_hebergement_mois = db.session.query(func.sum(Reservation.montant_paye)).filter(
        Reservation.date_checkin >= start_of_month
    ).scalar() or 0
    
    # Réservations à venir
    reservations_a_venir = Reservation.query.filter(
        Reservation.date_arrivee >= today,
        Reservation.statut == 'confirmée'
    ).order_by(Reservation.date_arrivee).limit(5).all()
    
    # Top 5 produits vendus
    top_produits = db.session.query(
        Produit.nom,
        func.sum(LigneVente.quantite).label('total_ventes')
    ).join(LigneVente).group_by(Produit.id).order_by(func.sum(LigneVente.quantite).desc()).limit(5).all()
    
    # Chambres disponibles
    chambres_disponibles = Chambre.query.filter_by(statut='disponible').count()
    
    # Réservations en cours
    reservations_en_cours = Reservation.query.filter_by(statut='en_cours').count()
    
    return render_template('dashboard.html',
                         taux_occupation=taux_occupation,
                         revenus_pos_jour=revenus_pos_jour,
                         revenus_hebergement_mois=revenus_hebergement_mois,
                         reservations_a_venir=reservations_a_venir,
                         top_produits=top_produits,
                         chambres_disponibles=chambres_disponibles,
                         reservations_en_cours=reservations_en_cours)

@main_bp.route('/chambres')
@login_required
def chambres():
    chambres = Chambre.query.order_by(Chambre.numero).all()
    return render_template('chambres.html', chambres=chambres)

# Routes de réservation
@reservation_bp.route('/')
@receptionniste_or_admin
def liste():
    statut_filtre = request.args.get('statut', 'tous')
    
    query = Reservation.query
    if statut_filtre != 'tous':
        query = query.filter_by(statut=statut_filtre)
    
    reservations = query.order_by(Reservation.date_arrivee.desc()).all()
    return render_template('reservations.html', reservations=reservations, statut_filtre=statut_filtre)

@reservation_bp.route('/nouvelle', methods=['GET', 'POST'])
@receptionniste_or_admin
def nouvelle():
    if request.method == 'POST':
        # Créer ou récupérer le client
        client_id = request.form.get('client_id')
        
        if not client_id:
            # Nouveau client
            client = Client(
                nom=request.form.get('nom'),
                prenom=request.form.get('prenom'),
                telephone=request.form.get('telephone'),
                email=request.form.get('email'),
                piece_identite=request.form.get('piece_identite')
            )
            db.session.add(client)
            db.session.flush()
        else:
            client = Client.query.get(client_id)
        
        # Créer la réservation
        chambre_id = request.form.get('chambre_id')
        date_arrivee = datetime.strptime(request.form.get('date_arrivee'), '%Y-%m-%d').date()
        date_depart = datetime.strptime(request.form.get('date_depart'), '%Y-%m-%d').date()
        
        # Vérifier les conflits
        conflit = Reservation.query.filter(
            Reservation.chambre_id == chambre_id,
            Reservation.statut.in_(['confirmée', 'en_cours']),
            and_(
                Reservation.date_arrivee < date_depart,
                Reservation.date_depart > date_arrivee
            )
        ).first()
        
        if conflit:
            flash('Cette chambre est déjà réservée pour ces dates.', 'danger')
            return redirect(url_for('reservation.nouvelle'))
        
        reservation = Reservation(
            client_id=client.id,
            chambre_id=chambre_id,
            date_arrivee=date_arrivee,
            date_depart=date_depart,
            notes=request.form.get('notes')
        )
        
        # Calculer le montant total
        reservation.montant_total = reservation.calculer_montant_total()
        reservation.montant_paye = float(request.form.get('montant_paye', 0))
        
        db.session.add(reservation)
        db.session.commit()
        
        # Journal
        journal = Journal(
            utilisateur_id=current_user.id,
            type_action='reservation',
            description=f'Nouvelle réservation #{reservation.id} pour {client.nom_complet}'
        )
        db.session.add(journal)
        db.session.commit()
        
        flash('Réservation créée avec succès!', 'success')
        return redirect(url_for('reservation.liste'))
    
    # GET
    chambres = Chambre.query.filter_by(statut='disponible').all()
    clients = Client.query.order_by(Client.nom).all()
    return render_template('nouvelle_reservation.html', chambres=chambres, clients=clients)

@reservation_bp.route('/<int:id>/checkin', methods=['POST'])
@receptionniste_or_admin
def checkin(id):
    reservation = Reservation.query.get_or_404(id)
    
    if reservation.statut != 'confirmée':
        flash('Cette réservation ne peut pas être enregistrée.', 'warning')
        return redirect(url_for('reservation.liste'))
    
    reservation.statut = 'en_cours'
    reservation.date_checkin = datetime.now()
    reservation.chambre.statut = 'occupée'
    
    db.session.commit()
    
    # Journal
    journal = Journal(
        utilisateur_id=current_user.id,
        type_action='checkin',
        description=f'Check-in réservation #{reservation.id}'
    )
    db.session.add(journal)
    db.session.commit()
    
    flash(f'Check-in effectué pour la chambre {reservation.chambre.numero}.', 'success')
    return redirect(url_for('reservation.liste'))

@reservation_bp.route('/<int:id>/checkout', methods=['POST'])
@receptionniste_or_admin
def checkout(id):
    reservation = Reservation.query.get_or_404(id)
    
    if reservation.statut != 'en_cours':
        flash('Cette réservation n\'est pas en cours.', 'warning')
        return redirect(url_for('reservation.liste'))
    
    reservation.statut = 'terminée'
    reservation.date_checkout = datetime.now()
    reservation.chambre.statut = 'disponible'
    
    # Générer une facture si non existante
    if not reservation.factures:
        numero_facture = f'FAC-{datetime.now().strftime("%Y%m%d")}-{reservation.id}'
        facture = Facture(
            numero=numero_facture,
            reservation_id=reservation.id,
            montant_total=reservation.montant_total
        )
        db.session.add(facture)
    
    db.session.commit()
    
    # Journal
    journal = Journal(
        utilisateur_id=current_user.id,
        type_action='checkout',
        description=f'Check-out réservation #{reservation.id}'
    )
    db.session.add(journal)
    db.session.commit()
    
    flash(f'Check-out effectué pour la chambre {reservation.chambre.numero}.', 'success')
    return redirect(url_for('reservation.liste'))

# Routes POS
@pos_bp.route('/')
@login_required
def index():
    # Filtrer les produits selon le rôle
    if current_user.role == 'caissier':
        produits = Produit.query.filter_by(type='consommable', actif=True).all()
    elif current_user.role == 'receptionniste':
        produits = Produit.query.filter_by(type='service', actif=True).all()
    else:  # admin
        produits = Produit.query.filter_by(actif=True).all()
    
    # Récupérer les réservations en cours pour la liaison
    reservations_en_cours = Reservation.query.filter_by(statut='en_cours').all()
    
    return render_template('pos.html', produits=produits, reservations=reservations_en_cours)

@pos_bp.route('/vente', methods=['POST'])
@login_required
def creer_vente():
    data = request.get_json()
    
    # Créer la vente
    numero_vente = f'V-{datetime.now().strftime("%Y%m%d%H%M%S")}'
    vente = Vente(
        numero=numero_vente,
        vendeur_id=current_user.id,
        reservation_id=data.get('reservation_id'),
        remise=float(data.get('remise', 0)),
        mode_paiement=data.get('mode_paiement', 'espèces')
    )
    
    db.session.add(vente)
    db.session.flush()
    
    # Ajouter les lignes de vente
    for item in data.get('items', []):
        produit = Produit.query.get(item['produit_id'])
        
        # Vérifier les permissions
        if produit.type == 'consommable' and not current_user.can_access_pos_products():
            return jsonify({'error': 'Accès refusé aux produits consommables'}), 403
        
        if produit.type == 'service' and not current_user.can_access_pos_services():
            return jsonify({'error': 'Accès refusé aux services'}), 403
        
        ligne = LigneVente(
            vente_id=vente.id,
            produit_id=produit.id,
            quantite=item['quantite'],
            prix_unitaire=produit.prix_unitaire,
            taxe_taux=produit.taxe_taux
        )
        db.session.add(ligne)
        
        # Déduire du stock si consommable
        if produit.type == 'consommable' and produit.stock >= item['quantite']:
            produit.stock -= item['quantite']
    
    # Calculer les totaux
    vente.calculer_totaux()
    
    db.session.commit()
    
    # Journal
    journal = Journal(
        utilisateur_id=current_user.id,
        type_action='vente',
        description=f'Vente {vente.numero} - Montant: {vente.montant_ttc} FCFA'
    )
    db.session.add(journal)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'vente_id': vente.id,
        'numero': vente.numero,
        'montant_ttc': vente.montant_ttc
    })

@pos_bp.route('/vente/<int:id>/ticket')
@login_required
def imprimer_ticket(id):
    vente = Vente.query.get_or_404(id)
    
    # Générer le ticket thermique
    chemin_ticket = generer_ticket_thermique(vente)
    
    # Journal
    journal = Journal(
        utilisateur_id=current_user.id,
        type_action='impression',
        description=f'Impression ticket {vente.numero}'
    )
    db.session.add(journal)
    db.session.commit()
    
    return send_file(chemin_ticket, as_attachment=True, download_name=f'ticket_{vente.numero}.txt')

@pos_bp.route('/vente/<int:id>/facture')
@login_required
def imprimer_facture(id):
    if not current_user.can_print_invoice_a4():
        flash('Vous n\'avez pas la permission d\'imprimer des factures A4.', 'danger')
        return redirect(url_for('pos.index'))
    
    vente = Vente.query.get_or_404(id)
    
    # Générer la facture PDF
    chemin_pdf = generer_facture_pdf(vente)
    
    # Journal
    journal = Journal(
        utilisateur_id=current_user.id,
        type_action='impression',
        description=f'Impression facture A4 {vente.numero}'
    )
    db.session.add(journal)
    db.session.commit()
    
    return send_file(chemin_pdf, as_attachment=True, download_name=f'facture_{vente.numero}.pdf')

@reservation_bp.route('/<int:id>/facture')
@receptionniste_or_admin
def facture_reservation(id):
    reservation = Reservation.query.get_or_404(id)
    
    # Générer une facture si elle n'existe pas
    if not reservation.factures:
        numero_facture = f'FAC-{datetime.now().strftime("%Y%m%d")}-{reservation.id}'
        facture = Facture(
            numero=numero_facture,
            reservation_id=reservation.id,
            montant_total=reservation.montant_total
        )
        db.session.add(facture)
        db.session.commit()
    
    facture = reservation.factures[0]
    
    # Générer le PDF de la facture de réservation
    from app.pos import generer_facture_reservation_pdf
    chemin_pdf = generer_facture_reservation_pdf(reservation)
    
    # Journal
    journal = Journal(
        utilisateur_id=current_user.id,
        type_action='impression',
        description=f'Impression facture réservation #{reservation.id}'
    )
    db.session.add(journal)
    db.session.commit()
    
    return send_file(chemin_pdf, as_attachment=True, download_name=f'facture_reservation_{reservation.id}.pdf')

# Route admin pour gérer les utilisateurs
@main_bp.route('/utilisateurs')
@admin_required
def utilisateurs():
    users = User.query.all()
    return render_template('utilisateurs.html', users=users)

@main_bp.route('/produits')
@admin_required
def produits():
    produits = Produit.query.all()
    return render_template('produits.html', produits=produits)
