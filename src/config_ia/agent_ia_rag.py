import os
import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_core.messages import HumanMessage
# Ajout de CSVLoader qui manquait à l'appel
from langchain_community.document_loaders import PyPDFLoader, UnstructuredExcelLoader, CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class FrenchAlpsKnowledgeEngine:
    def __init__(self, data_folder="C:/Users/sadio/Downloads/Hackaton/data/"):
        self.data_folder = data_folder
        # FIX : Définition du nom de dossier pour la sauvegarde FAISS
        # Cela force la création dans le dossier config_ia, à côté du script
        self.index_path = os.path.join(os.path.dirname(__file__), "faiss_index")
        
        # Modèle multimodal Gemini 2
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-2-preview",
            task_type="retrieval_document" 
        )
        
        self.llm = ChatGoogleGenerativeAI(
        model="models/gemini-3-flash-preview", # Utilise le préfixe models/ pour la sécurité
        temperature=0.1,
        google_api_key=os.getenv("GOOGLE_API_KEY")
)
        # Initialisation de la base
        self.vectorstore = self._get_or_build_db()
        
        self.retriever = self.vectorstore.as_retriever(
            search_type="mmr", # MMR est meilleur pour diversifier les sources
            search_kwargs={"k": 7}
        )

    def _get_or_build_db(self):
        """Charge l'index local s'il existe, sinon scanne le dossier data."""
        # On vérifie si le fichier index.faiss existe dans le dossier
        if os.path.exists(os.path.join(self.index_path, "index.faiss")):
            print(f" Chargement de la base persistante depuis {self.index_path}...")
            return FAISS.load_local(
                self.index_path, 
                self.embeddings, 
                allow_dangerous_deserialization=True
            )
        
        print("🔨 Création d'une nouvelle base de connaissance...")
        return self._build_knowledge_base()

    def _build_knowledge_base(self):
        """Scanne les fichiers et optimise le découpage."""
        all_docs = []
        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

        if not os.path.exists(self.data_folder):
            os.makedirs(self.data_folder)

        for file in os.listdir(self.data_folder):
            path = os.path.join(self.data_folder, file)
            try:
                if file.endswith(".pdf"):
                    loader = PyPDFLoader(path)
                elif file.endswith((".xlsx", ".xls")):
                    loader = UnstructuredExcelLoader(path, mode="elements")
                elif file.endswith(".csv"):
                    loader = CSVLoader(path)
                else:
                    continue
                
                docs = loader.load()
                all_docs.extend(splitter.split_documents(docs))
            except Exception as e:
                print(f" Erreur sur {file}: {e}")

        if not all_docs:
            print(" Aucun document trouvé. Initialisation d'une base vide.")
            return FAISS.from_texts(["Base de connaissance YouMean vide"], self.embeddings)
            
        db = FAISS.from_documents(all_docs, self.embeddings)
        db.save_local(self.index_path)
        print(f"Base sauvegardée localement dans '{self.index_path}'")
        return db

    def get_strategy_chain(self):
        # On définit les Personas comme une constante métier
        personas_context = """
        LOGIQUE PERSONAS (RÉFÉRENTIEL) :
        - Ultra-Skieur US : CSP++, East Coast, Vol long-courrier (CO2 Élevé). Dépenses : Luxe/Gastronomie. Financement : 100% ART.
        - Éco-Famille Benelux : Famille 4 pers, Rail-Lover (CO2 Bas). Dépenses : Packages tout compris. Financement : Co-investissement 50/50.
        - City-Breaker UK : Jeune pro, Londres, Vol court (CO2 Moyen). Dépenses : After-ski/Sorties. Financement : Co-investissement 50/50.
        """

        # Le template utilise {{context}} pour ne pas entrer en conflit avec le f-string
        system_instruction = f"""Tu es l'Expert Stratégique YouMean pour ART et G2A. 
        Ta mission : Maximiser le CA (Remplissage x Tarif x Dépenses) sur l'enveloppe de 1.8M€ HT.

        {personas_context}

        PROTOCOLE DE RÉPONSE OBLIGATOIRE :
        1. ANALYSE PERSONA : Identifier le profil cible et son impact carbone.
        2. FILTRE CONCURRENCE : Si l'Indice de Sur-pression (Zermatt/Arlberg) est 'Critique' ou 'Haut', INTERDICTION de brader les prix. Justifier un tarif 'Premium France'.
        3. VALIDATION TIMING : Vérifier le 'Window Booking' (ex: 120j pour US). Si on est hors délai, proposer une action corrective.
        4. ARBITRAGE BUDGÉTAIRE : Calculer le coût pour ART (100% ou 50%). Justifier par rapport aux 1.8M€ globaux.
        5. VÉRIFICATION HISTORIQUE : Appliquer impérativement une leçon du 'Bilan 24/25'.

        SOURCES : Cite tes sources [Bilan 24/25], [Booking], [Benchmark].
        TON : Directif, expert, chiffré.

        CONTEXTE : {{context}}
        QUESTION : {{question}}
        
        RÉPONSE STRATÉGIQUE YOU-MEAN :"""

        prompt = ChatPromptTemplate.from_template(system_instruction)
        
        return (
            {"context": self.retriever, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
    def generate_global_report(self, data_points):
        """
        Liaison Membre 1 (Data) -> Membre 2 (IA) -> Membre 3 (Budget)
        Génère le livrable final pour le Membre 4.
        """
        rapport_final = f"#  DASHBOARD STRATÉGIQUE YOU-MEAN - {datetime.date.today()}\n"
        rapport_final += f"Analyse automatisée de {len(data_points)} segments de marché.\n\n"
        
        for point in data_points:
            # 1. Calcul de l'orientation (Aide à la décision pour le LLM)
            orientation = "OFFENSIVE (Relance agressive)" if point['score_IOC'] < 50 else "YIELD (Optimisation des marges)"
            
            # 2. Requête structurée combinant Données Brutes + Protocole Expert
            query = f"""
            DONNÉES : Marché {point['marché']} | Période {point['periode']} 
            INDICATEURS : IOC {point['score_IOC']}/100 | Remplissage {point['remplissage_actuel']}.
            ORIENTATION : {orientation}.

            PROTOCOLE DÉCISIONNEL OBLIGATOIRE :
            1. PERSONA : Identifie le profil (USA, Benelux ou UK) et son impact carbone.
            2. CONCURRENCE : Utilise le Benchmark (Zermatt/Arlberg) pour justifier le prix.
            3. TIMING : Alerte si le 'Window Booking' est dépassé pour {point['periode']}.
            4. BUDGET : Applique 100% ART (USA/AL) ou 50/50 co-investi (Maturité) sur les 1.8M€.
            5. TENDANCES : Ajuste selon le fichier 06_Tendances_Actuelles.csv (Météo/Trends).
            """
            
            try:
                print(f"Analyse de {point['marché']} ({point['periode']})...")
                recommandation = self.get_strategy_chain().invoke(query)
                
                # Formatage Markdown pour le Membre 4
                rapport_final += f"##  {point['marché']} - {point['periode']}\n"
                rapport_final += f"**IOC :** {point['score_IOC']}/100 | **Remplissage :** {point['remplissage_actuel']} | **Axe :** {orientation}\n\n"
                rapport_final += f"{recommandation}\n\n"
                rapport_final += "---\n\n"
                
            except Exception as e:
                rapport_final += f" Erreur sur {point['marché']} : {str(e)}\n\n"

        # Exportation automatique du fichier
        with open("LIVRABLE_STRATEGIQUE_M2.md", "w", encoding="utf-8") as f:
            f.write(rapport_final)
            
        # Utilise le même dossier que l'index FAISS (config_ia)
        file_path = os.path.join(self.index_path, "LIVRABLE_STRATEGIQUE_M2.md")
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(rapport_final)
            
        print(f" Livrable généré ici : {file_path}")
        return rapport_final

if __name__ == "__main__":
    chemin_data = "C:/Users/sadio/Downloads/Hackaton/data/"
    engine = FrenchAlpsKnowledgeEngine(data_folder=chemin_data)
    
    # 1. TEST UNITAIRE (Question directe)
    print("\n--- TEST UNITAIRE : ANALYSE USA VS BELGIQUE ---")
    query = "Le marché Belge en mars est-il plus rentable que le marché US en avril ?"
    print(engine.get_strategy_chain().invoke(query))

    # 2. GÉNÉRATION DU LIVRABLE (Automatisation pour Membre 4)
    # Simulation des données envoyées par le Membre 1
    matrice_test = [
        {"marché": "USA", "periode": "Avril", "score_IOC": 35, "remplissage_actuel": "45%"},
        {"marché": "Belgique", "periode": "Mars", "score_IOC": 82, "remplissage_actuel": "70%"},
        {"marché": "UK", "periode": "Janvier", "score_IOC": 60, "remplissage_actuel": "55%"}
    ]
    
    print("\n--- GÉNÉRATION DU RAPPORT GLOBAL ---")
    engine.generate_global_report(matrice_test)