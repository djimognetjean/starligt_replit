from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, receptionniste, caissier
    actif = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    ventes = db.relationship('Vente', backref='vendeur', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def can_access_pos_products(self):
        """Vérifie si l'utilisateur peut accéder aux produits consommables"""
        return self.role in ['admin', 'caissier']
    
    def can_access_pos_services(self):
        """Vérifie si l'utilisateur peut accéder aux services"""
        return self.role in ['admin', 'receptionniste']
    
    def can_manage_reservations(self):
        """Vérifie si l'utilisateur peut gérer les réservations"""
        return self.role in ['admin', 'receptionniste']
    
    def can_print_invoice_a4(self):
        """Vérifie si l'utilisateur peut imprimer des factures A4"""
        return self.role in ['admin', 'receptionniste']
    
    def __repr__(self):
        return f'<User {self.email}>'

class Chambre(db.Model):
    __tablename__ = 'chambres'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(10), unique=True, nullable=False)
    categorie = db.Column(db.String(50), nullable=False)  # Confort, Élégance, Premium, Deluxe, Suite
    prix_nuit = db.Column(db.Float, nullable=False)
    statut = db.Column(db.String(20), default='disponible')  # disponible, occupée, maintenance
    description = db.Column(db.Text)
    
    # Relations
    reservations = db.relationship('Reservation', backref='chambre', lazy=True)
    
    def __repr__(self):
        return f'<Chambre {self.numero} - {self.categorie}>'

class Client(db.Model):
    __tablename__ = 'clients'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    adresse = db.Column(db.Text)
    piece_identite = db.Column(db.String(50))
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    reservations = db.relationship('Reservation', backref='client', lazy=True)
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"
    
    def __repr__(self):
        return f'<Client {self.nom_complet}>'

class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    chambre_id = db.Column(db.Integer, db.ForeignKey('chambres.id'), nullable=False)
    date_arrivee = db.Column(db.Date, nullable=False)
    date_depart = db.Column(db.Date, nullable=False)
    statut = db.Column(db.String(20), default='confirmée')  # confirmée, en_cours, terminée, annulée
    montant_total = db.Column(db.Float)
    montant_paye = db.Column(db.Float, default=0)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_checkin = db.Column(db.DateTime)
    date_checkout = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    
    # Relations
    ventes = db.relationship('Vente', backref='reservation', lazy=True)
    factures = db.relationship('Facture', backref='reservation', lazy=True)
    
    @property
    def nombre_nuits(self):
        return (self.date_depart - self.date_arrivee).days
    
    @property
    def montant_restant(self):
        return self.montant_total - self.montant_paye
    
    def calculer_montant_total(self):
        """Calcule le montant total incluant les nuitées"""
        return self.nombre_nuits * self.chambre.prix_nuit
    
    def __repr__(self):
        return f'<Reservation {self.id} - {self.client.nom_complet}>'

class Produit(db.Model):
    __tablename__ = 'produits'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)  # consommable, service
    prix_unitaire = db.Column(db.Float, nullable=False)
    taxe_taux = db.Column(db.Float, default=0)  # Taux de taxe en pourcentage
    stock = db.Column(db.Integer, default=0)
    actif = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    lignes_vente = db.relationship('LigneVente', backref='produit', lazy=True)
    
    @property
    def prix_ttc(self):
        return self.prix_unitaire * (1 + self.taxe_taux / 100)
    
    def __repr__(self):
        return f'<Produit {self.nom} - {self.type}>'

class Vente(db.Model):
    __tablename__ = 'ventes'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    date_vente = db.Column(db.DateTime, default=datetime.utcnow)
    vendeur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    reservation_id = db.Column(db.Integer, db.ForeignKey('reservations.id'))
    montant_ht = db.Column(db.Float, default=0)
    montant_taxe = db.Column(db.Float, default=0)
    montant_ttc = db.Column(db.Float, default=0)
    remise = db.Column(db.Float, default=0)
    mode_paiement = db.Column(db.String(20))  # espèces, carte
    statut = db.Column(db.String(20), default='payée')
    
    # Relations
    lignes = db.relationship('LigneVente', backref='vente', lazy=True, cascade='all, delete-orphan')
    
    def calculer_totaux(self):
        """Calcule les totaux HT, taxe et TTC"""
        self.montant_ht = sum(ligne.prix_total for ligne in self.lignes)
        self.montant_taxe = sum(ligne.montant_taxe for ligne in self.lignes)
        self.montant_ttc = self.montant_ht + self.montant_taxe - self.remise
    
    def __repr__(self):
        return f'<Vente {self.numero}>'

class LigneVente(db.Model):
    __tablename__ = 'lignes_vente'
    
    id = db.Column(db.Integer, primary_key=True)
    vente_id = db.Column(db.Integer, db.ForeignKey('ventes.id'), nullable=False)
    produit_id = db.Column(db.Integer, db.ForeignKey('produits.id'), nullable=False)
    quantite = db.Column(db.Integer, nullable=False)
    prix_unitaire = db.Column(db.Float, nullable=False)
    taxe_taux = db.Column(db.Float, default=0)
    
    @property
    def prix_total(self):
        return self.quantite * self.prix_unitaire
    
    @property
    def montant_taxe(self):
        return self.prix_total * (self.taxe_taux / 100)
    
    @property
    def prix_total_ttc(self):
        return self.prix_total + self.montant_taxe
    
    def __repr__(self):
        return f'<LigneVente {self.produit.nom} x{self.quantite}>'

class Facture(db.Model):
    __tablename__ = 'factures'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(20), unique=True, nullable=False)
    date_emission = db.Column(db.DateTime, default=datetime.utcnow)
    reservation_id = db.Column(db.Integer, db.ForeignKey('reservations.id'), nullable=False)
    montant_total = db.Column(db.Float, nullable=False)
    statut = db.Column(db.String(20), default='émise')  # émise, payée, annulée
    chemin_pdf = db.Column(db.String(255))
    
    def __repr__(self):
        return f'<Facture {self.numero}>'

class Journal(db.Model):
    __tablename__ = 'journaux'
    
    id = db.Column(db.Integer, primary_key=True)
    date_action = db.Column(db.DateTime, default=datetime.utcnow)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    type_action = db.Column(db.String(50), nullable=False)  # vente, reservation, checkin, checkout, impression
    description = db.Column(db.Text)
    
    utilisateur = db.relationship('User', backref='actions')
    
    def __repr__(self):
        return f'<Journal {self.type_action} - {self.date_action}>'
