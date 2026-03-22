import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

# 1. Chargement sécurisé
load_dotenv()

class YouMeanAgent:
    def __init__(self):
       # 2. Initialisation du modèle Gemini 1.5 Flash via LangChain
      # On utilise une température basse pour garantir une rigueur "Data-Drive
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3-flash-preview",
            temperature=0.1,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        
        # Ton System Prompt amélioré avec une structure de réponse forcée
        self.system_prompt = (
             "Tu es l'expert du cabinet de conseil stratégique mandaté par Auvergne-Rhône-Alpes Tourisme (ART) "
                "et G2A pour les Alpes françaises [5, 6]. "
                "Ta mission : Maximiser le CA (Remplissage x Tarif x Dépenses) pour les hivers N+1 et N+2 [3, 6, 10]. "
                "Focus Prioritaire : Périodes complexes (Décembre s.1-3, Janvier s.2-4, Mars s.2-4, Avril) [3, 7, 11]. "
                "Contraintes Budgétaires : Budget de 1 800 000 € HT. Règle du co-investissement 50/50 avec les "
                "distributeurs pour les actions commerciales [8]. "
                "Notoriété Marchés Offensifs : Financement 100% ART pour l'Allemagne et les USA [9, 10, 12]. "
                "Indices Clés : Intègre systématiquement l'indice de sensibilité écologique (CO2) et l'indice "
                "de sur-pression concurrentielle (Autriche, Suisse, Italie) [4, 13, 14]."
        )

    def planifier_action(self, question):
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=question)
        ]
        response = self.llm.invoke(messages)
        return response.content

# --- TEST LOCAL ---
if __name__ == "__main__":
    agent = YouMeanAgent()
    print("--- GÉNÉRATION DE LA STRATÉGIE ---")
    reponse = agent.planifier_action("Analyse le potentiel du marché USA pour avril.")
    print(reponse)