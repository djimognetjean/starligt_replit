# 🌟 Starlight Hôtel - Système de Gestion Hôtelière

## 📋 Description

Starlight Hôtel est une application complète de gestion hôtelière développée en Python Flask. Elle offre une solution professionnelle pour gérer les réservations, le point de vente (POS), la facturation et le suivi des revenus d'un hôtel.

## ✨ Fonctionnalités Principales

### 🔐 Système d'Authentification Multi-Rôles

- **Administrateur**: Accès complet à toutes les fonctionnalités
- **Réceptionniste**: Gestion des réservations, check-in/out, POS services uniquement
- **Caissier**: Accès POS produits consommables uniquement, émission de tickets

### 🛏️ Gestion des Chambres

- **24 chambres** réparties en 5 catégories:
  - **Confort** (20,000 FCFA/nuit) - Chambres 305-308
  - **Élégance** (30,000 FCFA/nuit) - Chambres 101, 104, 201, 204
  - **Premium** (40,000 FCFA/nuit) - Chambres 103, 105, 107, 203, 205, 207
  - **Deluxe** (50,000 FCFA/nuit) - Chambres 102, 106, 108, 202, 206, 208
  - **Suite** (70,000 FCFA/nuit) - Chambres 301-304

### 📅 Gestion des Réservations

- Création de réservations avec gestion des clients
- Détection automatique des conflits de dates
- Check-in et check-out avec mise à jour automatique du statut
- Paiements partiels supportés
- Facturation détaillée (nuitées + services consommés)

### 💰 Point de Vente (POS) Intelligent

- **Filtrage automatique** selon le rôle:
  - Caissiers: Produits consommables uniquement
  - Réceptionnistes: Services uniquement
  - Administrateurs: Accès complet
- Gestion du stock pour les consommables
- Calcul automatique HT/TTC avec taxes
- Liaison possible avec les réservations en cours
- Application de remises

### 🖨️ Système d'Impression Dual

1. **Tickets Thermiques 80mm**
   - Format texte optimisé pour imprimantes thermiques
   - Détails complets de la transaction
   - Accessible aux caissiers

2. **Factures PDF A4**
   - Format professionnel avec logo Starlight
   - Détails client et réservation
   - Lignes de services/produits détaillées
   - Calculs de taxes et totaux
   - Réservé aux administrateurs et réceptionnistes

### 📊 Tableau de Bord et Rapports

- **KPI en temps réel**:
  - Taux d'occupation des chambres
  - Revenus POS du jour
  - Revenus hébergement du mois
  - Réservations à venir
  - Top 5 des produits vendus

## 🚀 Installation et Démarrage

### Prérequis

- Python 3.11+
- Replit (ou environnement local avec les dépendances)

### Installation

1. **Cloner ou ouvrir le projet sur Replit**

2. **Installer les dépendances**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialiser la base de données**:
   ```bash
   python seed_db.py
   ```
   
   Cette commande va:
   - Créer toutes les tables de la base de données
   - Insérer les 24 chambres avec leurs catégories et tarifs
   - Créer les comptes utilisateurs de test
   - Ajouter des produits et services de démonstration
   - Générer des exemples de réservations et ventes
   - Créer des exemples de tickets et factures dans le dossier `examples/`

4. **Lancer l'application**:
   ```bash
   python main.py
   ```
   
   L'application sera accessible sur `http://0.0.0.0:5000`

## 🔑 Comptes de Test

Utilisez ces comptes pour vous connecter:

| Rôle | Email | Mot de passe | Permissions |
|------|-------|--------------|-------------|
| **Admin** | admin@example.com | Admin123! | Accès complet |
| **Réceptionniste** | reception@example.com | Reception123! | Réservations + POS Services + Factures A4 |
| **Caissier** | caissier@example.com | Caissier123! | POS Consommables + Tickets thermiques |

## 📁 Structure du Projet

```
starlight-hotel/
├── app/
│   ├── __init__.py          # Configuration Flask
│   ├── models.py            # Modèles de base de données
│   ├── routes.py            # Routes et contrôleurs
│   ├── pos.py               # Module POS et impressions
│   ├── templates/           # Templates Jinja2
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── chambres.html
│   │   ├── reservations.html
│   │   ├── nouvelle_reservation.html
│   │   ├── pos.html
│   │   ├── utilisateurs.html
│   │   └── produits.html
│   └── static/              # Fichiers statiques (CSS, JS, images)
├── tests/
│   └── test_app.py          # Tests unitaires
├── examples/
│   ├── tickets/             # Exemples de tickets thermiques
│   └── factures/            # Exemples de factures PDF
├── main.py                  # Point d'entrée de l'application
├── seed_db.py               # Script d'initialisation de la BD
├── requirements.txt         # Dépendances Python
└── README.md                # Ce fichier
```

## 🧪 Tests

Exécuter les tests unitaires:

```bash
pytest tests/test_app.py -v
```

Les tests couvrent:
1. Calcul du montant total d'une réservation
2. Filtrage des produits selon le rôle utilisateur
3. Génération de ventes POS avec calculs de taxes

## 🖨️ Impressions

### Tickets Thermiques (80mm)

Les tickets thermiques sont générés au format texte (`.txt`) optimisé pour une largeur de 80mm.

**Accès**: POS → Créer une vente → Bouton "Imprimer ticket"

**Exemple**: `examples/tickets/ticket_V-20241105120000.txt`

### Factures PDF (A4)

Les factures sont générées au format PDF A4 avec le branding Starlight.

**Accès**: 
- Réservations → Check-out → Bouton "Facture"
- POS → Créer une vente → Bouton "Imprimer facture A4" (admin/réceptionniste uniquement)

**Exemples**: `examples/factures/`

## 📊 Base de Données

L'application utilise **SQLite** pour le développement. Les modèles incluent:

- **User**: Utilisateurs du système avec rôles
- **Chambre**: Chambres de l'hôtel
- **Client**: Clients de l'hôtel
- **Reservation**: Réservations avec dates et paiements
- **Produit**: Produits (consommables) et services
- **Vente**: Ventes du POS
- **LigneVente**: Détails des ventes
- **Facture**: Factures émises
- **Journal**: Journalisation des actions

## 🔒 Sécurité

- Mots de passe hashés avec **bcrypt**
- Sessions sécurisées avec Flask-Login
- Validation des permissions sur chaque route
- Journalisation des actions sensibles

## 🎨 Interface Utilisateur

- Design responsive avec **Bootstrap 5**
- Couleurs du branding Starlight:
  - Primaire: Bleu foncé (#1a237e)
  - Secondaire: Bleu (#3f51b5)
  - Accent: Or (#ffd700)
- Icônes **Font Awesome**
- Interface en français

## 📝 Permissions Détaillées

### Administrateur
✅ Gestion complète des utilisateurs
✅ Gestion complète des chambres
✅ Toutes les réservations (création, check-in, check-out)
✅ POS complet (tous produits et services)
✅ Impression tickets ET factures A4
✅ Accès aux rapports et statistiques

### Réceptionniste
✅ Gestion des réservations
✅ Check-in et check-out
✅ POS services uniquement
✅ Impression factures A4
❌ POS produits consommables
❌ Gestion des utilisateurs

### Caissier
✅ POS produits consommables uniquement
✅ Impression tickets thermiques 80mm
❌ Gestion des réservations
❌ Check-in/check-out
❌ POS services
❌ Impression factures A4

## 🛠️ Technologies Utilisées

- **Backend**: Python 3.11, Flask 3.0
- **ORM**: SQLAlchemy
- **Base de données**: SQLite
- **Templates**: Jinja2
- **Frontend**: Bootstrap 5, JavaScript vanilla
- **PDF**: ReportLab
- **Tests**: pytest
- **Authentification**: Flask-Login + Werkzeug

## 📞 Support

Pour toute question ou problème, veuillez consulter la documentation ou contacter l'équipe de développement.

---

**© 2024 Starlight Hôtel - Votre confort, notre priorité** ✨
