"""
Tests unitaires pour Starlight Hôtel
"""
import pytest
from app import create_app, db
from app.models import User, Chambre, Client, Reservation, Produit, Vente, LigneVente
from datetime import date, timedelta

@pytest.fixture
def app():
    """Créer une instance de l'application pour les tests"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """Créer un client de test"""
    return app.test_client()

def test_calcul_montant_reservation(app):
    """Test 1: Calcul du montant total d'une réservation"""
    with app.app_context():
        # Créer une chambre
        chambre = Chambre(
            numero='101',
            categorie='Deluxe',
            prix_nuit=50000
        )
        db.session.add(chambre)
        
        # Créer un client
        client_test = Client(
            nom='Test',
            prenom='User',
            telephone='123456789'
        )
        db.session.add(client_test)
        db.session.commit()
        
        # Créer une réservation de 3 nuits
        reservation = Reservation(
            client_id=client_test.id,
            chambre_id=chambre.id,
            date_arrivee=date.today(),
            date_depart=date.today() + timedelta(days=3)
        )
        
        # Vérifier le calcul
        reservation.chambre = chambre
        assert reservation.nombre_nuits == 3
        montant_calcule = reservation.calculer_montant_total()
        assert montant_calcule == 150000  # 3 nuits x 50000 FCFA
        print("✅ Test calcul montant réservation: RÉUSSI")

def test_filtrage_produits_par_role(app):
    """Test 2: Filtrage des produits selon le rôle utilisateur"""
    with app.app_context():
        # Créer des utilisateurs
        admin = User(nom='Admin', email='admin@test.com', role='admin')
        admin.set_password('test')
        
        caissier = User(nom='Caissier', email='caissier@test.com', role='caissier')
        caissier.set_password('test')
        
        receptionniste = User(nom='Reception', email='reception@test.com', role='receptionniste')
        receptionniste.set_password('test')
        
        db.session.add_all([admin, caissier, receptionniste])
        
        # Créer des produits
        consommable = Produit(
            nom='Pizza',
            type='consommable',
            prix_unitaire=5000,
            taxe_taux=10
        )
        
        service = Produit(
            nom='Spa',
            type='service',
            prix_unitaire=15000,
            taxe_taux=10
        )
        
        db.session.add_all([consommable, service])
        db.session.commit()
        
        # Vérifier les permissions
        assert caissier.can_access_pos_products() == True  # Peut accéder aux consommables
        assert caissier.can_access_pos_services() == False  # Ne peut pas accéder aux services
        
        assert receptionniste.can_access_pos_products() == False  # Ne peut pas accéder aux consommables
        assert receptionniste.can_access_pos_services() == True  # Peut accéder aux services
        
        assert admin.can_access_pos_products() == True  # Peut tout faire
        assert admin.can_access_pos_services() == True
        
        print("✅ Test filtrage produits par rôle: RÉUSSI")

def test_generation_vente_pos(app):
    """Test 3: Création d'une vente POS et calcul des totaux"""
    with app.app_context():
        # Créer un vendeur
        vendeur = User(nom='Vendeur', email='vendeur@test.com', role='caissier')
        vendeur.set_password('test')
        db.session.add(vendeur)
        
        # Créer des produits
        pizza = Produit(
            nom='Pizza',
            type='consommable',
            prix_unitaire=5000,
            taxe_taux=10,
            stock=50
        )
        
        coca = Produit(
            nom='Coca',
            type='consommable',
            prix_unitaire=750,
            taxe_taux=5,
            stock=100
        )
        
        db.session.add_all([pizza, coca])
        db.session.commit()
        
        # Créer une vente
        vente = Vente(
            numero='V-TEST-001',
            vendeur_id=vendeur.id,
            mode_paiement='espèces'
        )
        db.session.add(vente)
        db.session.flush()
        
        # Ajouter des lignes
        ligne1 = LigneVente(
            vente_id=vente.id,
            produit_id=pizza.id,
            quantite=2,
            prix_unitaire=pizza.prix_unitaire,
            taxe_taux=pizza.taxe_taux
        )
        
        ligne2 = LigneVente(
            vente_id=vente.id,
            produit_id=coca.id,
            quantite=3,
            prix_unitaire=coca.prix_unitaire,
            taxe_taux=coca.taxe_taux
        )
        
        db.session.add_all([ligne1, ligne2])
        
        # Calculer les totaux
        vente.calculer_totaux()
        
        # Vérifier les calculs
        montant_ht_attendu = (2 * 5000) + (3 * 750)  # 10000 + 2250 = 12250
        montant_taxe_attendu = (10000 * 0.10) + (2250 * 0.05)  # 1000 + 112.5 = 1112.5
        montant_ttc_attendu = montant_ht_attendu + montant_taxe_attendu  # 13362.5
        
        assert vente.montant_ht == montant_ht_attendu
        assert vente.montant_taxe == montant_taxe_attendu
        assert vente.montant_ttc == montant_ttc_attendu
        
        print("✅ Test génération vente POS: RÉUSSI")
        print(f"   - Montant HT: {vente.montant_ht} FCFA")
        print(f"   - Montant Taxe: {vente.montant_taxe} FCFA")
        print(f"   - Montant TTC: {vente.montant_ttc} FCFA")

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
