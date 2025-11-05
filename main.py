"""
Point d'entrée principal pour Starlight Hôtel
Application de gestion hôtelière complète
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
