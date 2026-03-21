import pandas as pd
import numpy as np

# Configuration de l'affichage des nombres 
pd.options.display.float_format = '{:.2f}'.format

# =============================================================================
# 1. PARAMÉTRAGE DES MARCHÉS ET CALENDRIERS SCOLAIRES
# =============================================================================
print("--- INITIALISATION DES PARAMÈTRES MARCHÉS ---")

# Semaines de vacances par marché cible (Données externes pdf)
calendrier_vacances = {
    'France': ['S52', 'S1', 'S7', 'S8', 'S9', 'S10', 'S15', 'S16', 'S17'],
    'Allemagne': ['S6', 'S7', 'S8', 'S14', 'S15'],
    'Royaume-Uni': ['S7', 'S14', 'S15'],
    'Espagne': ['S50', 'S52', 'S1', 'S14'], 
    'Pologne': ['S4', 'S5', 'S6', 'S7'],
    'Pays-Bas': ['S8', 'S17']
}

# Liste des marchés cibles prioritaires et offensifs issues du word aura
MARCHES_CIBLES = ['France', 'Royaume-Uni', 'Allemagne', 'États-Unis', 'Pays-Bas', 'Belgique', 'Pologne']

print(f"Marchés configurés : {len(MARCHES_CIBLES)}")

# =============================================================================
# 2. CHARGEMENT ET TRAITEMENT DES DONNÉES DE FLUX (G2A)
# =============================================================================
print("\n--- ÉTAPE 1 : ANALYSE DU BESOIN HISTORIQUE (G2A) ---")

# Chargement des nuitées historiques (H19 à H25)
df_brut_nuitees = pd.read_excel('NUITEES_MOYEN_TERME_HIVER.xlsb', engine='pyxlsb', sheet_name='FREQ_GLOBALE', skiprows=11)
df_besoin = df_brut_nuitees.iloc[0:17, [1, 5, 6, 7, 8, 9, 10, 11]].copy()
df_besoin.columns = ['Semaine', 'H19', 'H20', 'H21', 'H22', 'H23', 'H24', 'H25']

# Nettoyage des données : suppression des espaces insécables et conversion numérique
colonnes_historiques = ['H19', 'H20', 'H21', 'H22', 'H23', 'H24', 'H25']
for col in colonnes_historiques:
    df_besoin[col] = df_besoin[col].astype(str).str.replace(' ', '').str.replace('\xa0', '')
    df_besoin[col] = pd.to_numeric(df_besoin[col], errors='coerce').fillna(0)

# Calcul de la moyenne historique et de l'Indice de Besoin (Priorité aux périodes creuses)
df_besoin['Moyenne_Historique'] = df_besoin[colonnes_historiques].mean(axis=1)
df_besoin['Indice_Besoin'] = 1 - (df_besoin['Moyenne_Historique'] / df_besoin['Moyenne_Historique'].max())

print("Aperçu de l'Indice de Besoin (Remplissage inversé) :")
print(df_besoin[['Semaine', 'Indice_Besoin']].head())

# =============================================================================
# 3. ANALYSE DES TARIFS (ADR 2026)
# =============================================================================
print("\n--- ÉTAPE 2 : ANALYSE DES TARIFS HEBDOMADAIRES (ADR) ---")

df_tarifs = pd.read_excel('CA_hebergement_2026.xlsx', skiprows=11).iloc[:, [0, 1]]
df_tarifs.columns = ['Date', 'Prix_Moyen']
print("Données de tarifs chargées, aperçu :")
print(df_tarifs.head())

# Conversion des prix en format numérique
df_tarifs['Prix_Moyen'] = pd.to_numeric(df_tarifs['Prix_Moyen'].astype(str).str.replace(' €', '').str.replace(',', '.'), errors='coerce').fillna(0)
print("Tarifs nettoyés et convertis en numérique.") 

# Extraction de la semaine ISO à partir de la date
df_tarifs['Semaine'] = 'S' + pd.to_datetime(df_tarifs['Date']).dt.isocalendar().week.astype(str)
dictionnaire_tarifs = df_tarifs.groupby('Semaine')['Prix_Moyen'].mean().to_dict()
print("Aperçu des tarifs par semaine chargés :")
print(dictionnaire_tarifs)

# =============================================================================
# 4. ANALYSE DE L'ANTICIPATION (WINDOW BOOKING)
# =============================================================================
print("\n--- ÉTAPE 3 : CALCUL DU WINDOW BOOKING RÉEL ---")
df_anticipation = pd.read_excel('anticipation_moyenne_resa_etr_2026.xlsx', skiprows=11)
# Création d'un dictionnaire Pays -> Jours d'anticipation moyen
dictionnaire_anticipation = df_anticipation.groupby(df_anticipation.columns[0])[df_anticipation.columns[1]].mean().to_dict()
print("Données d'anticipation chargées et moyennées par pays :")
print(dictionnaire_anticipation)

# =============================================================================
# 5. CONSOLIDATION DES DÉPENSES (MASTERCARD)
# =============================================================================
print("\n--- ÉTAPE 4 : CONSOLIDATION MASTERCARD ET REDRESSEMENT STRATÉGIQUE ---")

def extraire_valeur_mastercard(nom_fichier):
    """Nettoie et extrait la dépense moyenne par pays à partir des fichiers Mastercard"""
    df = pd.read_excel(nom_fichier, skiprows=12)
    df = df[df[df.columns[0]].isin(MARCHES_CIBLES)]
    return df.groupby(df.columns[0])[df.columns[1]].mean()

# Fusion des données Provenances et Commerces
valeur_provenance = extraire_valeur_mastercard('depenses_provenances_etr_moyen_terme.xlsx')
valeur_commerce = extraire_valeur_mastercard('depenses_commerces_moyen_terme.xlsx')
indices_valeur_bruts = (valeur_provenance.add(valeur_commerce, fill_value=0)) / 2
print("Indices de valeur client bruts calculés à partir des données Mastercard.")   
print(indices_valeur_bruts.sort_values(ascending=False).head(10))

# REDRESSEMENT STRATÉGIQUE (Boost des marchés à fort potentiel : USA et Allemagne)
indices_valeur_bruts['États-Unis'] = indices_valeur_bruts.get('États-Unis', 1) * 5.0 
indices_valeur_bruts['Allemagne'] = indices_valeur_bruts.get('Allemagne', 1) * 2.0

# Normalisation par rapport à la France (Base 1.0)
valeur_reference_france = indices_valeur_bruts.get('France', 1)
dictionnaire_valeur_client = (indices_valeur_bruts / valeur_reference_france).to_dict()
print("Indices de valeur client redressés et normalisés par rapport à la France :")
print(pd.Series(dictionnaire_valeur_client).sort_values(ascending=False).head(10))

# =============================================================================
# 6. CONSTRUCTION DE LA MATRICE DE PILOTAGE DYNAMIQUE
# =============================================================================
print("\n--- ÉTAPE 5 : GÉNÉRATION DE LA MATRICE DE SCORE ---")

BUDGET_GLOBAL_HT = 1800000 
donnees_matrice = []

for pays in MARCHES_CIBLES:
    # Paramètres de frein (Écologie et Concurrence)
    frein_ecologique = 2.8 if pays == 'États-Unis' else 1.0
    frein_concurrence = 2.0 if pays == 'Allemagne' else 1.2
    valeur_marche = dictionnaire_valeur_client.get(pays, 1.0)
    
    # Délai de réservation moyen
    jours_anticipation = dictionnaire_anticipation.get(pays, 45)
    
    for _, ligne in df_besoin.iterrows():
        sem = ligne['Semaine']
        besoin = ligne['Indice_Besoin']
        prix_adr = dictionnaire_tarifs.get(sem, 100)
        
        # Logique des Bonus Vacances (Priorité aux décalages de calendriers)
        est_vac_pays = sem in calendrier_vacances.get(pays, [])
        est_vac_france = sem in calendrier_vacances.get('France', [])
        
        # Bonus fort (3.0) si le marché est en vacances mais PAS la France (Période complexe)
        if est_vac_pays and not est_vac_france:
            bonus_vacances = 3.0
        elif est_vac_pays:
            bonus_vacances = 1.5
        else:
            bonus_vacances = 1.0
        
        # Calcul du Score d'Opportunité Final
        score_final = (besoin * valeur_marche * prix_adr * bonus_vacances) / (frein_ecologique * frein_concurrence)
        
        donnees_matrice.append({
            'Semaine': sem,
            'Marché': pays,
            'Score_Opportunité': score_final,
            'Indice_Besoin': besoin,
            'Prix_ADR': prix_adr,
            'Anticipation_Jours': int(jours_anticipation),
            'Trigger_Activation': f"J-{int(jours_anticipation)}"
        })

df_matrice_finale = pd.DataFrame(donnees_matrice)

# Répartition budgétaire (Modèle co-investi 50/50)
somme_scores = df_matrice_finale['Score_Opportunité'].sum()
df_matrice_finale['Budget_Action_Total'] = (df_matrice_finale['Score_Opportunité'] / somme_scores) * BUDGET_GLOBAL_HT
df_matrice_finale['Investissement_Agence_50%'] = df_matrice_finale['Budget_Action_Total'] * 0.5
df_matrice_finale['Investissement_Partenaires_50%'] = df_matrice_finale['Budget_Action_Total'] * 0.5

# =============================================================================
# 7. AFFICHAGE DES RÉSULTATS FINAUX
# =============================================================================
print("\n" + "="*110)
print("RESULTATS : TOP 10 PRIORITÉS OPÉRATIONNELLES (DISPOSITIF CO-INVESTI)")
top_10 = df_matrice_finale.sort_values(by='Score_Opportunité', ascending=False).head(10)
colonnes_affichage = ['Semaine', 'Marché', 'Score_Opportunité', 'Trigger_Activation', 'Investissement_Agence_50%']
print(top_10[colonnes_affichage])

print("\n" + "="*110)
print(f"BUDGET TOTAL MOBILISÉ (Levier inclus) : {df_matrice_finale['Budget_Action_Total'].sum():,.0f} €")
print(f"PART FINANCÉE PAR L'AGENCE (ART) : {df_matrice_finale['Investissement_Agence_50%'].sum():,.0f} €")
print("="*110)