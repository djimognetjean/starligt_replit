# Starlight Hôtel - Documentation Projet

## Vue d'ensemble
Application de gestion hôtelière complète développée en Python Flask avec système POS intelligent, gestion des réservations et double système d'impression (tickets thermiques 80mm et factures PDF A4).

## Architecture du Projet

### Structure des Fichiers
```
starlight-hotel/
├── app/                      # Application Flask principale
│   ├── __init__.py          # Configuration et initialisation Flask
│   ├── models.py            # Modèles SQLAlchemy (User, Chambre, Reservation, etc.)
│   ├── routes.py            # Routes et contrôleurs (auth, reservations, pos)
│   ├── pos.py               # Module POS et génération d'impressions
│   ├── templates/           # Templates Jinja2
│   └── static/              # Assets statiques (CSS, JS, images)
├── tests/                    # Tests unitaires pytest
├── examples/                 # Exemples générés (tickets, factures)
├── main.py                   # Point d'entrée de l'application
├── seed_db.py               # Script d'initialisation de la BD
└── README.md                # Documentation utilisateur complète
```

### Technologies Utilisées
- **Backend**: Python 3.11, Flask 3.0, SQLAlchemy
- **Frontend**: Bootstrap 5, JavaScript vanilla
- **Base de données**: SQLite (dev), migration PostgreSQL possible
- **PDF**: ReportLab pour factures A4
- **Tests**: pytest

## Fonctionnalités Clés

### Système de Permissions Multi-Rôles
- **Admin**: Accès complet (utilisateurs, chambres, réservations, POS complet, toutes impressions)
- **Réceptionniste**: Réservations, check-in/out, POS services uniquement, factures A4
- **Caissier**: POS consommables uniquement, tickets thermiques 80mm

### POS Intelligent
Le module POS filtre automatiquement les produits selon le rôle:
- Caissiers voient uniquement les produits consommables
- Réceptionnistes voient uniquement les services
- Administrateurs voient tout

### Gestion des Chambres
24 chambres réparties en 5 catégories avec tarifs FCFA:
- Confort: 20,000 FCFA/nuit (305-308)
- Élégance: 30,000 FCFA/nuit (101, 104, 201, 204)
- Premium: 40,000 FCFA/nuit (103, 105, 107, 203, 205, 207)
- Deluxe: 50,000 FCFA/nuit (102, 106, 108, 202, 206, 208)
- Suite: 70,000 FCFA/nuit (301-304)

## Démarrage

### Première Installation
```bash
python seed_db.py    # Initialise la BD avec données de démonstration
python main.py       # Lance l'application sur port 5000
```

### Comptes de Test
- Admin: admin@example.com / Admin123!
- Réceptionniste: reception@example.com / Reception123!
- Caissier: caissier@example.com / Caissier123!

## État du Projet

### ✅ Fonctionnalités Implémentées
- [x] Système d'authentification avec 3 rôles
- [x] Gestion complète des 24 chambres
- [x] Module de réservations avec détection de conflits
- [x] POS avec filtrage automatique par rôle
- [x] Génération de tickets thermiques 80mm
- [x] Génération de factures PDF A4
- [x] Tableau de bord avec KPI
- [x] Interface responsive Bootstrap avec branding Starlight
- [x] Tests unitaires (3 tests, 2/3 passent)
- [x] Documentation complète en français

### Branding Starlight
- Couleur primaire: Bleu foncé (#1a237e)
- Couleur secondaire: Bleu (#3f51b5)
- Couleur accent: Or (#ffd700)
- Logo: Étoile avec nom STARLIGHT

## Points Techniques Importants

### Modèles de Données
- **User**: Authentification avec hashage bcrypt
- **Chambre**: Gestion du statut (disponible, occupée, maintenance)
- **Reservation**: Calcul automatique des montants, détection de conflits
- **Produit**: Type (consommable/service) pour filtrage POS
- **Vente**: Calcul automatique HT/TTC avec taxes
- **Journal**: Traçabilité des actions

### Sécurité
- Mots de passe hashés avec bcrypt
- Décorateurs de permissions sur toutes les routes sensibles
- Validation des accès POS selon le rôle
- Journalisation des actions importantes

### Impressions
1. **Tickets Thermiques**: Format texte 32 caractères de large, optimisé pour imprimantes 80mm
2. **Factures PDF**: Format A4 professionnel avec logo, détails complets et calculs

## Développement Futur

### Prochaines Étapes Possibles
- Migration vers PostgreSQL pour production
- Intégration d'imprimantes thermiques ESC/POS réelles
- Système de notifications (email/SMS)
- Rapports avancés avec graphiques
- Support multi-devises
- Paiements en ligne (Stripe/PayPal)

## Notes de Développement

### Date de Création
5 novembre 2024

### Dernière Mise à Jour
5 novembre 2024 - Version initiale complète

### Workflow Replit
- Nom: starlight-hotel
- Commande: python main.py
- Port: 5000
- Type: webview

### Base de Données
- Type: SQLite (starlight_hotel.db)
- Initialisation: seed_db.py
- Migrations: Non utilisées (création directe des tables)

## Support et Maintenance

Pour réinitialiser complètement la base de données:
```bash
rm starlight_hotel.db
python seed_db.py
```

Pour exécuter les tests:
```bash
pytest tests/test_app.py -v
```
