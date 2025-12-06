"""
Configuration de l'Agent Médical
Paramètres et constantes de l'application
"""

import os

# Chemins des fichiers
DATA_DIR = "data"
KNOWLEDGE_BASE_FILE = os.path.join(DATA_DIR, "knowledge_base.json")
CONVERSATIONS_DIR = os.path.join(DATA_DIR, "conversations")
LOGS_DIR = os.path.join(DATA_DIR, "logs")

# Configuration des APIs
FDA_API_URL = "https://api.fda.gov"
FDA_API_TIMEOUT = 10
FDA_API_LIMIT = 1

# Infermedica API (1000 requêtes/mois gratuites)
INFERMEDICA_APP_ID = "your_infermedica_app_id"
INFERMEDICA_APP_KEY = "your_infermedica_app_key"
INFERMEDICA_API_URL = "https://api.infermedica.com/v3"

# OpenStreetMap APIs (100% gratuites)
OVERPASS_API_URL = "https://overpass-api.de/api/interpreter"
NOMINATIM_API_URL = "https://nominatim.openstreetmap.org"

# DrugBank Lite (gratuit)
DRUGBANK_API_URL = "https://go.drugbank.com/public_api"

# LLM Local (gratuit)
LLM_MODEL = "microsoft/DialoGPT-medium"

# Configuration GPT-2
GPT2_MODEL_NAME = "gpt2"
GPT2_MAX_NEW_TOKENS = 50
GPT2_TEMPERATURE = 0.7
GPT2_DO_SAMPLE = True

# Configuration TTS
TTS_RATE = 150
TTS_VOLUME = 0.9

# Configuration LangChain Agent
AGENT_MAX_ITERATIONS = 3
AGENT_VERBOSE = True
AGENT_HANDLE_PARSING_ERRORS = True

# Interface utilisateur
UI_WINDOW_SIZE = "900x700"
UI_BACKGROUND_COLOR = "#f0f0f0"
UI_FONT_FAMILY = "Arial"
UI_FONT_SIZE = 10

# Messages système
SYSTEM_MESSAGES = {
    "init_success": "Agent médical initialisé avec succès!",
    "init_error": "Erreur d'initialisation de l'agent médical",
    "agent_ready": "Agent prêt - Posez votre question",
    "processing": "Traitement en cours...",
    "no_drug_info": "Aucune information trouvée pour ce médicament",
    "medical_disclaimer": "⚠️ Avertissement: Ces informations sont à titre informatif uniquement. Consultez toujours un professionnel de santé."
}

# Exemples de questions prédéfinies
EXAMPLE_QUESTIONS = [
    "Quels sont les effets secondaires de l'aspirine?",
    "Comment traiter un mal de tête?",
    "Informations sur l'ibuprofène",
    "Que faire en cas de fièvre?",
    "Dosage recommandé pour le paracétamol",
    "Interactions médicamenteuses courantes"
]

# Configuration des logs
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = os.path.join(LOGS_DIR, "medical_agent.log")

def ensure_directories():
    """Crée les répertoires nécessaires s'ils n'existent pas"""
    directories = [DATA_DIR, CONVERSATIONS_DIR, LOGS_DIR]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

# Créer les répertoires au chargement du module
ensure_directories()