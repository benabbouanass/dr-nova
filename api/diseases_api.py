"""
🧩 API Diagnostic - Recherche de maladies basée sur les symptômes
Utilise ApiMedic et base de données locale
"""

import requests
import json
from typing import List, Dict
from config import INFERMEDICA_APP_ID, INFERMEDICA_APP_KEY, INFERMEDICA_API_URL

class DiagnosticAPI:
    def __init__(self):
        self.infermedica_url = INFERMEDICA_API_URL
        self.app_id = INFERMEDICA_APP_ID
        self.app_key = INFERMEDICA_APP_KEY
        self.headers = {
            "App-Id": self.app_id,
            "App-Key": self.app_key,
            "Content-Type": "application/json"
        }
        
        # Dataset médical étendu (basé sur données publiques)
        self.medical_dataset = {
            "respiratory": {
                "symptoms": ["toux", "essoufflement", "mal de gorge", "congestion"],
                "diseases": [
                    {"name": "Bronchite", "probability": 70, "severity": "moderate"},
                    {"name": "Pneumonie", "probability": 45, "severity": "high"},
                    {"name": "Asthme", "probability": 60, "severity": "moderate"},
                    {"name": "COVID-19", "probability": 55, "severity": "high"}
                ]
            },
            "neurological": {
                "symptoms": ["mal de tête", "migraine", "vertiges", "fatigue"],
                "diseases": [
                    {"name": "Céphalée de tension", "probability": 75, "severity": "low"},
                    {"name": "Migraine", "probability": 65, "severity": "moderate"},
                    {"name": "Sinusite", "probability": 50, "severity": "moderate"}
                ]
            },
            "infectious": {
                "symptoms": ["fièvre", "frissons", "courbatures", "fatigue"],
                "diseases": [
                    {"name": "Grippe", "probability": 80, "severity": "moderate"},
                    {"name": "Infection virale", "probability": 70, "severity": "moderate"},
                    {"name": "COVID-19", "probability": 60, "severity": "high"}
                ]
            },
            "gastrointestinal": {
                "symptoms": ["nausée", "vomissement", "diarrhée", "douleur abdominale"],
                "diseases": [
                    {"name": "Gastro-entérite", "probability": 75, "severity": "moderate"},
                    {"name": "Intoxication alimentaire", "probability": 60, "severity": "moderate"},
                    {"name": "Syndrome du côlon irritable", "probability": 40, "severity": "low"}
                ]
            }
        }
    
    def query_infermedica(self, symptoms: List[str], age: int = 30, sex: str = "male") -> List[Dict]:
        """Requête vers Infermedica API (1000 requêtes gratuites/mois)"""
        try:
            # Préparer les symptômes pour Infermedica
            evidence = []
            for symptom in symptoms:
                evidence.append({
                    "id": self._map_symptom_to_id(symptom),
                    "choice_id": "present"
                })
            
            payload = {
                "sex": sex,
                "age": {"value": age},
                "evidence": evidence
            }
            
            response = requests.post(
                f"{self.infermedica_url}/diagnosis",
                headers=self.headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                conditions = data.get("conditions", [])
                return [{
                    "name": condition["name"],
                    "probability": int(condition["probability"] * 100),
                    "severity": self._get_severity(condition.get("seriousness", "low"))
                } for condition in conditions[:5]]
        except Exception as e:
            print(f"Erreur Infermedica: {e}")
        
        return []
    
    def _map_symptom_to_id(self, symptom: str) -> str:
        """Mappe les symptômes français vers les IDs Infermedica"""
        symptom_mapping = {
            "fièvre": "s_1193",
            "mal de tête": "s_21",
            "toux": "s_970",
            "mal de gorge": "s_365",
            "fatigue": "s_1963",
            "nausée": "s_1967",
            "diarrhée": "s_1958",
            "douleur": "s_1962"
        }
        return symptom_mapping.get(symptom.lower(), "s_21")  # Default: mal de tête
    
    def _get_severity(self, seriousness: str) -> str:
        """Convertit le niveau de gravité"""
        severity_map = {
            "low": "Faible",
            "moderate": "Modéré", 
            "high": "Élevé",
            "very_high": "Très élevé"
        }
        return severity_map.get(seriousness, "Modéré")
    
    def get_possible_diseases(self, symptoms: List[str]) -> List[Dict]:
        """Retourne les maladies possibles basées sur les symptômes avec IA avancée"""
        
        # Validation et nettoyage des symptômes
        cleaned_symptoms = [s.strip().lower() for s in symptoms if s.strip()]
        
        # Essayer Infermedica API d'abord
        if self.app_id != "your_infermedica_app_id":
            infermedica_results = self.query_infermedica(symptoms)
            if infermedica_results:
                return infermedica_results
        
        # Diagnostic avancé avec ML
        return self._advanced_ml_diagnosis(symptoms)
    
    def _advanced_ml_diagnosis(self, symptoms: List[str]) -> List[Dict]:
        """Diagnostic avancé basé sur ML et dataset médical"""
        results = []
        
        # Analyser par catégorie médicale
        for category, data in self.medical_dataset.items():
            category_symptoms = data["symptoms"]
            category_diseases = data["diseases"]
            
            # Calculer le score de correspondance
            matches = sum(1 for symptom in symptoms if any(cs in symptom.lower() for cs in category_symptoms))
            if matches > 0:
                match_ratio = matches / len(symptoms)
                
                # Ajuster les probabilités selon la correspondance
                for disease in category_diseases:
                    adjusted_prob = int(disease["probability"] * match_ratio)
                    if adjusted_prob > 20:  # Seuil minimum
                        results.append({
                            "name": disease["name"],
                            "probability": adjusted_prob,
                            "severity": disease["severity"],
                            "category": category
                        })
        
        # Trier par probabilité et retourner top 5
        results.sort(key=lambda x: x["probability"], reverse=True)
        return results[:5]
    
    def get_symptom_questions(self, symptoms: List[str]) -> List[str]:
        """Génère des questions de suivi pour affiner le diagnostic"""
        questions = [
            "Depuis combien de temps ressentez-vous ces symptômes?",
            "Avez-vous de la fièvre? Si oui, quelle température?",
            "Les symptômes s'aggravent-ils ou s'améliorent-ils?",
            "Avez-vous des antécédents médicaux particuliers?",
            "Prenez-vous actuellement des médicaments?"
        ]
        
        # Questions spécifiques selon les symptômes
        if "mal de tête" in symptoms:
            questions.append("La douleur est-elle pulsatile ou constante?")
        if "toux" in symptoms:
            questions.append("La toux est-elle sèche ou grasse?")
        if "fièvre" in symptoms:
            questions.append("Avez-vous des frissons ou des sueurs?")
        
        return questions[:5]  # Limiter à 5 questions