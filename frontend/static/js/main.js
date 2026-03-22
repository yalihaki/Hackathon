console.log('Application French Alps Data Strategy démarrée');

// Vérification santé de l'API
async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        const statusDiv = document.getElementById('health-status');
        if (statusDiv) {
            statusDiv.innerHTML = `✅ Système opérationnel - ${data.message}`;
            statusDiv.style.background = '#d1fae5';
            statusDiv.style.padding = '0.5rem';
            statusDiv.style.borderRadius = '5px';
        }
    } catch (error) {
        const statusDiv = document.getElementById('health-status');
        if (statusDiv) {
            statusDiv.innerHTML = '⚠️ Erreur de connexion au serveur';
            statusDiv.style.background = '#fee2e2';
        }
    }
}

// Lancer la vérification
checkHealth();