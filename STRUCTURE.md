# Structure du Projet Starlight Hôtel

## Arborescence Complète

```
starlight-hotel/
│
├── 📁 app/                           # Application Flask principale
│   ├── __init__.py                   # Configuration Flask, initialisation DB et Login Manager
│   ├── models.py                     # 8 modèles SQLAlchemy (User, Chambre, Client, Reservation, Produit, Vente, LigneVente, Facture, Journal)
│   ├── routes.py                     # Routes et contrôleurs (4 blueprints: main, auth, reservation, pos)
│   ├── pos.py                        # Module POS avec fonctions de génération d'impressions
│   │
│   ├── 📁 templates/                 # Templates Jinja2
│   │   ├── base.html                 # Template de base avec navbar et branding Starlight
│   │   ├── login.html                # Page de connexion
│   │   ├── dashboard.html            # Tableau de bord avec KPI
│   │   ├── chambres.html             # Vue liste des chambres
│   │   ├── reservations.html         # Liste des réservations avec filtres
│   │   ├── nouvelle_reservation.html # Formulaire de création de réservation
│   │   ├── pos.html                  # Interface POS interactive
│   │   ├── utilisateurs.html         # Gestion des utilisateurs (admin)
│   │   └── produits.html             # Gestion des produits (admin)
│   │
│   └── 📁 static/                    # Assets statiques
│       ├── css/                      # Fichiers CSS personnalisés (styles dans base.html)
│       ├── js/                       # Scripts JavaScript
│       └── img/                      # Images et logo
│
├── 📁 tests/                         # Tests unitaires
│   ├── __init__.py
│   └── test_app.py                   # 3 tests (calcul réservation, filtrage POS, génération vente)
│
├── 📁 examples/                      # Exemples générés par seed_db.py
│   ├── tickets/                      # Tickets thermiques 80mm
│   │   └── ticket_V-*.txt
│   └── factures/                     # Factures PDF A4
│       ├── facture_V-*.pdf
│       └── facture_reservation_*.pdf
│
├── 📄 main.py                        # Point d'entrée de l'application Flask
├── 📄 seed_db.py                     # Script d'initialisation de la base de données
├── 📄 requirements.txt               # Dépendances Python
├── 📄 README.md                      # Documentation utilisateur complète
├── 📄 replit.md                      # Documentation technique du projet
├── 📄 STRUCTURE.md                   # Ce fichier - arborescence du projet
└── 📄 .gitignore                     # Fichiers à ignorer par Git

📊 Fichiers de données (générés)
├── starlight_hotel.db                # Base de données SQLite principale
└── .pytest_cache/                    # Cache des tests pytest
```

## Fichiers Principaux

### 🔧 Fichiers de Configuration

| Fichier | Lignes | Description |
|---------|--------|-------------|
| `requirements.txt` | 6 | Dépendances Python (Flask, SQLAlchemy, ReportLab, pytest) |
| `.gitignore` | 18 | Exclusions Git (cache, DB, logs) |

### 🐍 Fichiers Python Backend

| Fichier | Lignes | Description |
|---------|--------|-------------|
| `main.py` | 8 | Point d'entrée Flask |
| `app/__init__.py` | 39 | Configuration Flask et initialisation |
| `app/models.py` | 218 | 8 modèles de données avec méthodes métier |
| `app/routes.py` | 289 | Routes et logique métier (auth, reservations, POS) |
| `app/pos.py` | 310 | Génération tickets thermiques et factures PDF |
| `seed_db.py` | 282 | Initialisation BD avec 24 chambres, 20 produits, 3 utilisateurs |
| `tests/test_app.py` | 117 | 3 tests unitaires pytest |

**Total Backend**: ~1,263 lignes de code Python

### 🎨 Fichiers Frontend

| Fichier | Lignes | Description |
|---------|--------|-------------|
| `templates/base.html` | 135 | Template de base avec navbar et styles Starlight |
| `templates/login.html` | 64 | Page de connexion avec comptes de test |
| `templates/dashboard.html` | 98 | Tableau de bord avec 7 KPI |
| `templates/chambres.html` | 26 | Grille de chambres responsive |
| `templates/reservations.html` | 80 | Liste filtrable de réservations |
| `templates/nouvelle_reservation.html` | 106 | Formulaire création réservation |
| `templates/pos.html` | 169 | Interface POS interactive avec panier |
| `templates/utilisateurs.html` | 40 | Liste des utilisateurs |
| `templates/produits.html` | 43 | Liste des produits |

**Total Frontend**: ~761 lignes HTML/JS

### 📚 Fichiers Documentation

| Fichier | Description |
|---------|-------------|
| `README.md` | Guide utilisateur complet en français (260 lignes) |
| `replit.md` | Documentation technique et architecture (110 lignes) |
| `STRUCTURE.md` | Arborescence et statistiques du projet (ce fichier) |

## Statistiques du Projet

### Lignes de Code
- **Python Backend**: 1,263 lignes
- **HTML/JavaScript**: 761 lignes
- **Documentation**: 370 lignes
- **Total**: 2,394 lignes

### Fichiers
- **Python**: 7 fichiers
- **HTML**: 9 templates
- **Configuration**: 2 fichiers
- **Documentation**: 3 fichiers
- **Total**: 21 fichiers principaux

### Composants de Base de Données
- **Modèles**: 8 (User, Chambre, Client, Reservation, Produit, Vente, LigneVente, Facture, Journal)
- **Relations**: 12 relations entre tables
- **Chambres**: 24 (5 catégories)
- **Produits**: 10 consommables + 10 services = 20
- **Utilisateurs de test**: 3 (admin, réceptionniste, caissier)

### Routes et Blueprints
- **main_bp**: 4 routes (dashboard, chambres, utilisateurs, produits)
- **auth_bp**: 2 routes (login, logout)
- **reservation_bp**: 5 routes (liste, nouvelle, checkin, checkout, facture)
- **pos_bp**: 3 routes (index, créer_vente, imprimer_ticket, imprimer_facture)
- **Total**: 14 routes

### Tests
- **Tests unitaires**: 3
- **Taux de réussite**: 66% (2/3 passent)
- **Couverture**: Modèles, permissions, calculs

## Fonctionnalités Implémentées

### ✅ Système d'Authentification
- 3 rôles avec permissions granulaires
- Hash des mots de passe avec bcrypt
- Sessions sécurisées avec Flask-Login

### ✅ Gestion des Réservations
- Création avec détection de conflits de dates
- Check-in et check-out automatisés
- Paiements partiels supportés
- Facturation détaillée

### ✅ Point de Vente (POS)
- Filtrage automatique par rôle
- Interface panier interactive
- Calculs HT/TTC avec taxes
- Gestion du stock
- Liaison avec réservations

### ✅ Impressions
- Tickets thermiques 80mm (format texte)
- Factures PDF A4 (ReportLab)
- Factures de réservation complètes

### ✅ Tableau de Bord
- Taux d'occupation temps réel
- Revenus POS et hébergement
- Top 5 produits vendus
- Réservations à venir

### ✅ Interface Utilisateur
- Design responsive Bootstrap 5
- Branding Starlight (bleu/or)
- Navigation intuitive
- Messages flash informatifs

## Technologies Détaillées

### Backend
- **Flask 3.0.0**: Framework web
- **Flask-Login 0.6.3**: Gestion des sessions
- **Flask-SQLAlchemy 3.1.1**: ORM
- **SQLAlchemy 2.0.44**: Moteur de base de données
- **Werkzeug 3.0.1**: Utilitaires et sécurité
- **ReportLab 4.0.7**: Génération de PDF
- **pytest 7.4.3**: Tests unitaires

### Frontend
- **Bootstrap 5.3.0**: Framework CSS
- **Font Awesome 6.4.0**: Icônes
- **JavaScript Vanilla**: Interactions POS

### Base de Données
- **SQLite**: Base de données de développement
- **Migrations**: Création directe via create_all()

## Commandes Utiles

```bash
# Initialiser la base de données
python seed_db.py

# Lancer l'application
python main.py

# Exécuter les tests
pytest tests/test_app.py -v

# Réinitialiser complètement
rm starlight_hotel.db && python seed_db.py
```

## Branding Starlight

### Palette de Couleurs
- **Primaire**: #1a237e (Bleu foncé)
- **Secondaire**: #3f51b5 (Bleu)
- **Accent**: #ffd700 (Or)
- **Succès**: #28a745 (Vert)
- **Danger**: #dc3545 (Rouge)
- **Warning**: #ffc107 (Jaune)

### Éléments Visuels
- Logo: Étoile dorée ⭐
- Tagline: "Votre confort, notre priorité"
- Style: Moderne et professionnel

---

**Généré le**: 5 novembre 2024  
**Version**: 1.0.0  
**Auteur**: Agent Replit
