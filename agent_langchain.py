import os
import json
import requests
from typing import Dict, Any, Optional
try:
    from langchain.agents import Tool, AgentExecutor, create_react_agent
    from langchain.prompts import PromptTemplate
    from langchain_community.llms import HuggingFacePipeline
except ImportError:
    print("Erreur d'import LangChain. Installation des versions compatibles...")
    import subprocess
    subprocess.run(["pip", "install", "langchain==0.2.16", "langchain-community==0.2.16"])
    from langchain.agents import Tool, AgentExecutor, create_react_agent
    from langchain.prompts import PromptTemplate
    from langchain_community.llms import HuggingFacePipeline

from transformers import GPT2LMHeadModel, GPT2Tokenizer, pipeline
import pyttsx3
import threading

class MedicalAgent:
    def __init__(self):
        self.knowledge_base_file = "data/knowledge_base.json"
        self.setup_gpt2()
        self.setup_tts()
        self.setup_tools()
        self.setup_agent()
        
    def setup_gpt2(self):
        """Initialise GPT-2 pour la génération de réponses"""
        print("Chargement de GPT-2...")
        self.tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
        self.tokenizer.pad_token = self.tokenizer.eos_token
        self.model = GPT2LMHeadModel.from_pretrained('gpt2')
        
        # Pipeline pour LangChain avec configuration explicite
        from transformers import GenerationConfig
        generation_config = GenerationConfig(
            max_new_tokens=50,
            temperature=0.7,
            do_sample=True,
            pad_token_id=self.tokenizer.eos_token_id
        )
        
        self.text_generator = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            generation_config=generation_config
        )
        
        self.llm = HuggingFacePipeline(
            pipeline=self.text_generator,
            model_kwargs={"max_new_tokens": 50}
        )
        
    def setup_tts(self):
        """Initialise le moteur de synthèse vocale"""
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        self.tts_engine.setProperty('volume', 0.9)
        
    def load_knowledge_base(self) -> Dict:
        """Charge la base de connaissances"""
        if os.path.exists(self.knowledge_base_file):
            with open(self.knowledge_base_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    
    def save_knowledge_base(self, base: Dict):
        """Sauvegarde la base de connaissances"""
        os.makedirs(os.path.dirname(self.knowledge_base_file), exist_ok=True)
        with open(self.knowledge_base_file, "w", encoding="utf-8") as f:
            json.dump(base, f, indent=4, ensure_ascii=False)
    
    def search_fda_api(self, drug_name: str) -> Optional[Dict]:
        """Recherche un médicament via l'API FDA"""
        url = "https://api.fda.gov/drug/label.json"
        params = {
            "search": f"openfda.brand_name:{drug_name}",
            "limit": 1
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json().get("results", [])
            
            if not data:
                return None
                
            result = data[0]
            openfda = result.get("openfda", {})
            
            return {
                "nom": openfda.get("brand_name", [drug_name])[0],
                "usage": result.get("indications_and_usage", ["Usage non spécifié."])[0],
                "effets_secondaires": result.get("adverse_reactions", ["Aucun effet secondaire spécifié."])[0],
                "dosage": result.get("dosage_and_administration", ["Dosage non spécifié."])[0]
            }
        except Exception as e:
            print(f"Erreur API FDA: {e}")
            return None
    
    def get_drug_info(self, drug_name: str) -> str:
        """Outil pour obtenir des informations sur un médicament"""
        base = self.load_knowledge_base()
        drug_key = drug_name.lower()
        
        # Vérifier la base locale
        if drug_key in base:
            info = base[drug_key]
            return f"Médicament: {info['nom']}\nUsage: {info['usage']}\nEffets secondaires: {info['effets_secondaires']}"
        
        # Rechercher via API FDA
        fda_result = self.search_fda_api(drug_name)
        if fda_result:
            base[drug_key] = fda_result
            self.save_knowledge_base(base)
            return f"Médicament: {fda_result['nom']}\nUsage: {fda_result['usage']}\nEffets secondaires: {fda_result['effets_secondaires']}"
        
        return f"Aucune information trouvée pour le médicament: {drug_name}"
    
    def generate_medical_advice(self, query: str) -> str:
        """Génère des conseils médicaux avec GPT-2"""
        prompt = f"Question médicale: {query}\nRéponse médicale professionnelle:"
        
        try:
            response = self.text_generator(prompt, max_new_tokens=50, num_return_sequences=1)
            generated_text = response[0]['generated_text']
            # Extraire seulement la réponse générée
            advice = generated_text.replace(prompt, "").strip()
            return advice if advice else "Je ne peux pas fournir de conseil médical spécifique. Consultez un professionnel de santé."
        except Exception as e:
            return "Erreur lors de la génération de la réponse. Consultez un médecin."
    
    def speak_text(self, text: str):
        """Synthèse vocale du texte"""
        def tts_thread():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"Erreur TTS: {e}")
        
        thread = threading.Thread(target=tts_thread)
        thread.daemon = True
        thread.start()
    
    def setup_tools(self):
        """Configure les outils pour l'agent"""
        self.tools = [
            Tool(
                name="Recherche_Medicament",
                func=self.get_drug_info,
                description="Recherche des informations sur un médicament spécifique via l'API FDA"
            ),
            Tool(
                name="Conseil_Medical",
                func=self.generate_medical_advice,
                description="Génère des conseils médicaux généraux avec GPT-2"
            ),
            Tool(
                name="Synthese_Vocale",
                func=self.speak_text,
                description="Convertit le texte en parole"
            )
        ]
    
    def setup_agent(self):
        """Configure l'agent LangChain"""
        template = """Tu es un assistant médical intelligent. Tu as accès aux outils suivants:

{tools}

Utilise le format suivant:

Question: la question d'entrée que tu dois répondre
Thought: tu dois toujours réfléchir à ce que tu dois faire
Action: l'action à prendre, doit être une de [{tool_names}]
Action Input: l'entrée de l'action
Observation: le résultat de l'action
... (ce Thought/Action/Action Input/Observation peut se répéter N fois)
Thought: Je connais maintenant la réponse finale
Final Answer: la réponse finale à la question originale

Question: {input}
{agent_scratchpad}"""

        prompt = PromptTemplate.from_template(template)
        
        agent = create_react_agent(self.llm, self.tools, prompt)
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
    
    def process_query(self, query: str, with_audio: bool = True) -> str:
        """Traite une requête médicale complète"""
        try:
            # Exécuter l'agent
            result = self.agent_executor.invoke({"input": query})
            response = result.get("output", "Désolé, je n'ai pas pu traiter votre demande.")
            
            # Synthèse vocale si demandée
            if with_audio:
                self.speak_text(response)
            
            return response
            
        except Exception as e:
            error_msg = f"Erreur lors du traitement: {str(e)}"
            if with_audio:
                self.speak_text(error_msg)
            return error_msg

# Exemple d'utilisation
if __name__ == "__main__":
    print("Initialisation de l'agent médical...")
    agent = MedicalAgent()
    
    # Test avec différentes requêtes
    queries = [
        "Donne-moi des informations sur l'aspirine",
        "Quels sont les effets secondaires de l'ibuprofène?",
        "Que faire en cas de mal de tête?"
    ]
    
    for query in queries:
        print(f"\n--- Question: {query} ---")
        response = agent.process_query(query, with_audio=False)
        print(f"Réponse: {response}")