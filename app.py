from flask import Flask, render_template
from flask_cors import CORS
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(
        __name__,
        template_folder='frontend/templates',
        static_folder='frontend/static'
    )
    
    CORS(app)
    app.config['SECRET_KEY'] = 'dev-key'
    
    # Routes principales
    @app.route('/')
    def index():
        logger.info("Page accueil")
        return render_template('index.html')
    
    @app.route('/dashboard')
    def dashboard():
        logger.info("Page dashboard")
        return render_template('dashboard.html')
    
    @app.route('/analysis')
    def analysis():
        logger.info("Page analyse")
        return render_template('analytics.html')
    
    @app.route('/optimization')
    def optimization():
        logger.info("Page optimisation")
        return render_template('optimization.html')
    
    @app.route('/simulator')
    def simulator():
        logger.info("Page simulateur")
        return render_template('simulator.html')
    
    @app.route('/map')
    def map_view():
        logger.info("Page carte")
        return render_template('map.html')
    
    # Route de test API simple
    @app.route('/api/health')
    def health():
        return {"status": "ok", "message": "API fonctionnelle"}
    
    return app

if __name__ == '__main__':
    app = create_app()
    logger.info("🚀 Démarrage sur http://localhost:5001")
    app.run(debug=True, host='0.0.0.0', port=5001)