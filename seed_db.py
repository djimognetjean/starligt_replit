"""
Script d'initialisation de la base de données
Crée toutes les données de démonstration pour Starlight Hôtel
"""
from app import create_app, db
from app.models import User, Chambre, Client, Reservation, Produit, Vente, LigneVente, Journal
from datetime import datetime, date, timedelta

def seed_database():
    app = create_app()
    
    with app.app_context():
        # Supprimer toutes les données existantes
        print("🗑️  Nettoyage de la base de données...")
        db.drop_all()
        db.create_all()
        
        # Créer les utilisateurs
        print("👤 Création des utilisateurs...")
        admin = User(nom='Administrateur', email='admin@example.com', role='admin')
        admin.set_password('Admin123!')
        
        receptionniste = User(nom='Réceptionniste', email='reception@example.com', role='receptionniste')
        receptionniste.set_password('Reception123!')
        
        caissier = User(nom='Caissier', email='caissier@example.com', role='caissier')
        caissier.set_password('Caissier123!')
        
        db.session.add_all([admin, receptionniste, caissier])
        db.session.commit()
        
        # Créer les chambres selon le plan fourni
        print("🛏️  Création des chambres...")
        chambres_data = [
            # Élégance (30,000 FCFA)
            ('101', 'Élégance', 30000),
            ('104', 'Élégance', 30000),
            ('201', 'Élégance', 30000),
            ('204', 'Élégance', 30000),
            
            # Deluxe (50,000 FCFA)
            ('102', 'Deluxe', 50000),
            ('106', 'Deluxe', 50000),
            ('108', 'Deluxe', 50000),
            ('202', 'Deluxe', 50000),
            ('206', 'Deluxe', 50000),
            ('208', 'Deluxe', 50000),
            
            # Premium (40,000 FCFA)
            ('103', 'Premium', 40000),
            ('105', 'Premium', 40000),
            ('107', 'Premium', 40000),
            ('203', 'Premium', 40000),
            ('205', 'Premium', 40000),
            ('207', 'Premium', 40000),
            
            # Suite (70,000 FCFA)
            ('301', 'Suite', 70000),
            ('302', 'Suite', 70000),
            ('303', 'Suite', 70000),
            ('304', 'Suite', 70000),
            
            # Confort (20,000 FCFA)
            ('305', 'Confort', 20000),
            ('306', 'Confort', 20000),
            ('307', 'Confort', 20000),
            ('308', 'Confort', 20000),
        ]
        
        for numero, categorie, prix in chambres_data:
            chambre = Chambre(
                numero=numero,
                categorie=categorie,
                prix_nuit=prix,
                statut='disponible',
                description=f'Chambre {categorie} avec tout le confort moderne'
            )
            db.session.add(chambre)
        
        db.session.commit()
        
        # Créer des produits consommables
        print("🍕 Création des produits consommables...")
        produits_consommables = [
            ('Eau minérale', 'Bouteille 1.5L', 500, 5, 100),
            ('Coca-Cola', 'Canette 33cl', 750, 5, 80),
            ('Jus d\'orange', 'Bouteille 1L', 1500, 5, 60),
            ('Café', 'Tasse', 1000, 5, 50),
            ('Pizza Margherita', 'Pizza moyenne', 5000, 10, 30),
            ('Pizza 4 Fromages', 'Pizza moyenne', 6000, 10, 30),
            ('Sandwich Club', 'Sandwich complet', 3500, 10, 40),
            ('Salade César', 'Grande portion', 4000, 10, 25),
            ('Chips', 'Paquet', 1000, 5, 100),
            ('Chocolat', 'Tablette', 1500, 5, 60),
        ]
        
        for nom, description, prix, taxe, stock in produits_consommables:
            produit = Produit(
                nom=nom,
                description=description,
                type='consommable',
                prix_unitaire=prix,
                taxe_taux=taxe,
                stock=stock
            )
            db.session.add(produit)
        
        # Créer des services
        print("🏊 Création des services...")
        services = [
            ('Accès Piscine', 'Accès piscine pour la journée', 5000, 0),
            ('Spa - Massage', 'Massage relaxant 1h', 15000, 10),
            ('Spa - Hammam', 'Séance hammam', 8000, 10),
            ('Restaurant - Petit déjeuner', 'Buffet petit déjeuner', 5000, 10),
            ('Restaurant - Déjeuner', 'Menu du jour', 8000, 10),
            ('Restaurant - Dîner', 'Menu gastronomique', 12000, 10),
            ('Blanchisserie', 'Service de blanchisserie (par pièce)', 2000, 5),
            ('Navette Aéroport', 'Transport aller simple', 10000, 0),
            ('Location Salle', 'Location salle de réunion (par heure)', 15000, 10),
            ('Service en Chambre', 'Frais de service en chambre', 3000, 5),
        ]
        
        for nom, description, prix, taxe in services:
            service = Produit(
                nom=nom,
                description=description,
                type='service',
                prix_unitaire=prix,
                taxe_taux=taxe,
                stock=0
            )
            db.session.add(service)
        
        db.session.commit()
        
        # Créer des clients de démonstration
        print("👥 Création des clients...")
        clients_data = [
            ('Diallo', 'Amadou', '+237 690 123 456', 'amadou.diallo@email.com', 'CNI123456'),
            ('Nguyen', 'Marie', '+237 691 234 567', 'marie.nguyen@email.com', 'CNI234567'),
            ('Kamga', 'Pierre', '+237 692 345 678', 'pierre.kamga@email.com', 'CNI345678'),
        ]
        
        for nom, prenom, tel, email, piece in clients_data:
            client = Client(
                nom=nom,
                prenom=prenom,
                telephone=tel,
                email=email,
                piece_identite=piece
            )
            db.session.add(client)
        
        db.session.commit()
        
        # Créer des réservations de démonstration
        print("📅 Création des réservations...")
        
        # Réservation 1 - En cours
        client1 = Client.query.first()
        chambre_deluxe = Chambre.query.filter_by(numero='102').first()
        
        reservation1 = Reservation(
            client_id=client1.id,
            chambre_id=chambre_deluxe.id,
            date_arrivee=date.today() - timedelta(days=1),
            date_depart=date.today() + timedelta(days=2),
            statut='en_cours',
            date_checkin=datetime.now() - timedelta(days=1)
        )
        db.session.add(reservation1)
        db.session.flush()
        
        reservation1.montant_total = reservation1.calculer_montant_total()
        reservation1.montant_paye = reservation1.montant_total * 0.5
        chambre_deluxe.statut = 'occupée'
        
        # Réservation 2 - Confirmée
        client2 = Client.query.offset(1).first()
        chambre_suite = Chambre.query.filter_by(numero='301').first()
        
        reservation2 = Reservation(
            client_id=client2.id,
            chambre_id=chambre_suite.id,
            date_arrivee=date.today() + timedelta(days=3),
            date_depart=date.today() + timedelta(days=7),
            statut='confirmée'
        )
        db.session.add(reservation2)
        db.session.flush()
        
        reservation2.montant_total = reservation2.calculer_montant_total()
        reservation2.montant_paye = 70000
        
        # Réservation 3 - Terminée
        client3 = Client.query.offset(2).first()
        chambre_premium = Chambre.query.filter_by(numero='103').first()
        
        reservation3 = Reservation(
            client_id=client3.id,
            chambre_id=chambre_premium.id,
            date_arrivee=date.today() - timedelta(days=5),
            date_depart=date.today() - timedelta(days=2),
            statut='terminée',
            date_checkin=datetime.now() - timedelta(days=5),
            date_checkout=datetime.now() - timedelta(days=2)
        )
        db.session.add(reservation3)
        db.session.flush()
        
        reservation3.montant_total = reservation3.calculer_montant_total()
        reservation3.montant_paye = reservation3.montant_total
        
        db.session.commit()
        
        # Créer une vente de démonstration
        print("💰 Création d'une vente POS de démonstration...")
        
        numero_vente = f'V-{datetime.now().strftime("%Y%m%d%H%M%S")}'
        vente = Vente(
            numero=numero_vente,
            vendeur_id=caissier.id,
            reservation_id=reservation1.id,
            mode_paiement='espèces'
        )
        db.session.add(vente)
        db.session.flush()
        
        # Ajouter des lignes de vente
        pizza = Produit.query.filter_by(nom='Pizza Margherita').first()
        coca = Produit.query.filter_by(nom='Coca-Cola').first()
        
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
        pizza.stock -= 2
        coca.stock -= 3
        
        vente.calculer_totaux()
        db.session.commit()
        
        # Générer des exemples de tickets et factures
        print("📄 Génération des exemples de tickets et factures...")
        from app.pos import generer_ticket_thermique, generer_facture_pdf, generer_facture_reservation_pdf
        
        # Générer ticket thermique
        ticket_path = generer_ticket_thermique(vente)
        print(f"   ✅ Ticket thermique généré: {ticket_path}")
        
        # Générer facture PDF de la vente
        facture_path = generer_facture_pdf(vente)
        print(f"   ✅ Facture PDF vente générée: {facture_path}")
        
        # Générer facture de réservation
        facture_reservation_path = generer_facture_reservation_pdf(reservation3)
        print(f"   ✅ Facture réservation générée: {facture_reservation_path}")
        
        print("\n✨ Base de données initialisée avec succès!")
        print("\n📊 Résumé:")
        print(f"   - {User.query.count()} utilisateurs")
        print(f"   - {Chambre.query.count()} chambres")
        print(f"   - {Client.query.count()} clients")
        print(f"   - {Reservation.query.count()} réservations")
        print(f"   - {Produit.query.count()} produits/services")
        print(f"   - {Vente.query.count()} ventes")
        
        print("\n🔐 Comptes de test:")
        print("   Admin: admin@example.com / Admin123!")
        print("   Réceptionniste: reception@example.com / Reception123!")
        print("   Caissier: caissier@example.com / Caissier123!")

if __name__ == '__main__':
    seed_database()
