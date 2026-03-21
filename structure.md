


french_alps_v2/
├── app.py                           # Application Flask
├── requirements.txt                 # Dépendances
├── README.md                        # Documentation
├── logs/app.log                     # Logs
│
├── backend/
│   ├── config.py                    # Configuration
│   ├── data_loader.py              # Chargement données
│   ├── analytics.py                # Analyse métier
│   └── __init__.py
│
└── frontend/
    ├── templates/
    │   ├── index.html              # Accueil
    │   ├── dashboard.html          # Tableau de bord
    │   ├── analysis.html           # Analyse
    │   ├── optimization.html       # Optimisation
    │   ├── simulator.html          # Simulateur
    │   ├── 404.html                # Erreur 404
    │   └── 500.html                # Erreur 500
    │
    └── static/
        ├── css/style.css           # Styles 
        └── js/
            ├── main.js             # Script principal 
            └── api.js              # Client API 

