"""
🧠 Orchestrateur IA - Moteur principal de l'Agent Médical
Coordonne toutes les APIs et le LLM pour fournir des réponses intelligentes
"""

import json
import re
from typing import Dict, List, Any
from api.diseases_api import DiagnosticAPI
from api.medicines_api import MedicinesAPI
from api.care_api import CareAPI
from api.hospitals_api import HospitalsAPI
from api.pharmacy_api import PharmacyAPI
from api.medical_profile_api import MedicalProfileAPI
from transformers import pipeline

class MedicalOrchestrator:
    def __init__(self):
        # Initialiser les APIs
        self.diagnostic_api = DiagnosticAPI()
        self.medicines_api = MedicinesAPI()
        self.care_api = CareAPI()
        self.hospitals_api = HospitalsAPI()
        self.pharmacy_api = PharmacyAPI()
        self.profile_api = MedicalProfileAPI()
        
        # LLM pour analyse de texte
        self.llm = pipeline("text-classification", model="distilbert-base-uncased")
        
    def analyze_user_input(self, text: str) -> Dict[str, Any]:
        """Analyse le texte utilisateur pour extraire symptômes et intentions"""
        
        # Dictionnaire de symptômes
        symptoms_dict = {
            "fièvre": ["fièvre", "température", "chaud", "frisson"],
            "mal de tête": ["mal de tête", "céphalée", "migraine", "tête"],
            "mal de gorge": ["mal de gorge", "gorge", "avaler", "déglutition"],
            "toux": ["toux", "tousse", "expectoration"],
            "fatigue": ["fatigue", "fatigué", "épuisé", "faiblesse"],
            "douleur": ["douleur", "mal", "souffrance", "douloureux"],
            "nausée": ["nausée", "envie de vomir", "mal au cœur"],
            "diarrhée": ["diarrhée", "selles", "intestin"]
        }
        
        detected_symptoms = []
        text_lower = text.lower()
        
        for symptom, keywords in symptoms_dict.items():
            if any(keyword in text_lower for keyword in keywords):
                detected_symptoms.append(symptom)
        
        # Détecter l'intention
        intentions = {
            "diagnostic": ["diagnostic", "maladie", "qu'est-ce que j'ai", "symptômes"],
            "medicament": ["médicament", "traitement", "soigner", "guérir"],
            "urgence": ["urgence", "grave", "hôpital", "docteur"],
            "pharmacie": ["pharmacie", "acheter", "où trouver"]
        }
        
        detected_intentions = []
        for intention, keywords in intentions.items():
            if any(keyword in text_lower for keyword in keywords):
                detected_intentions.append(intention)
        
        return {
            "symptoms": detected_symptoms,
            "intentions": detected_intentions,
            "original_text": text
        }
    
    def process_medical_query(self, user_input: str, user_location: str = None) -> Dict[str, Any]:
        """Traite une requête médicale complète"""
        
        # 1. Analyser l'entrée utilisateur
        analysis = self.analyze_user_input(user_input)
        
        response = {
            "symptoms_detected": analysis["symptoms"],
            "possible_diseases": [],
            "recommended_medicines": [],
            "care_advice": [],
            "nearby_hospitals": [],
            "nearby_pharmacies": [],
            "urgency_level": "normal"
        }
        
        # 2. Diagnostic si symptômes détectés
        if analysis["symptoms"]:
            diseases = self.diagnostic_api.get_possible_diseases(analysis["symptoms"])
            response["possible_diseases"] = diseases
            
            # Déterminer niveau d'urgence
            urgent_symptoms = ["fièvre", "douleur", "nausée"]
            if any(symptom in urgent_symptoms for symptom in analysis["symptoms"]):
                response["urgency_level"] = "urgent"
        
        # 3. Recommandations médicamenteuses
        if "medicament" in analysis["intentions"] or analysis["symptoms"]:
            medicines = self.medicines_api.get_recommended_medicines(analysis["symptoms"])
            response["recommended_medicines"] = medicines
        
        # 4. Conseils de soins
        care_advice = self.care_api.get_care_advice(analysis["symptoms"])
        response["care_advice"] = care_advice
        
        # 5. Localisation si demandée ou urgence
        if user_location and ("urgence" in analysis["intentions"] or response["urgency_level"] == "urgent"):
            hospitals = self.hospitals_api.find_nearby_hospitals(user_location)
            response["nearby_hospitals"] = hospitals
        
        if user_location and "pharmacie" in analysis["intentions"]:
            pharmacies = self.pharmacy_api.find_nearby_pharmacies(user_location)
            response["nearby_pharmacies"] = pharmacies
        
        return response
    
    def generate_response_text(self, analysis_result: Dict[str, Any]) -> str:
        """Génère une réponse textuelle structurée"""
        
        response_parts = []
        
        # Diagnostic
        if analysis_result["possible_diseases"]:
            response_parts.append("🩺 **Diagnostic probable :**")
            for disease in analysis_result["possible_diseases"][:3]:  # Top 3
                response_parts.append(f"• {disease['name']} ({disease['probability']}%)")
        
        # Médicaments
        if analysis_result["recommended_medicines"]:
            response_parts.append("\n💊 **Traitement recommandé :**")
            for medicine in analysis_result["recommended_medicines"][:2]:  # Top 2
                response_parts.append(f"• {medicine['name']} - {medicine['dosage']}")
        
        # Conseils de soins
        if analysis_result["care_advice"]:
            response_parts.append("\n🩹 **Conseils de soins :**")
            for advice in analysis_result["care_advice"]:
                response_parts.append(f"• {advice}")
        
        # Hôpitaux proches
        if analysis_result["nearby_hospitals"]:
            response_parts.append("\n🏥 **Hôpitaux proches :**")
            for hospital in analysis_result["nearby_hospitals"][:2]:
                response_parts.append(f"• {hospital['name']} ({hospital['distance']} km)")
        
        # Pharmacies proches
        if analysis_result["nearby_pharmacies"]:
            response_parts.append("\n💊 **Pharmacies ouvertes :**")
            for pharmacy in analysis_result["nearby_pharmacies"][:2]:
                response_parts.append(f"• {pharmacy['name']} - {pharmacy['status']}")
        
        # Avertissement
        urgency_msg = ""
        if analysis_result["urgency_level"] == "urgent":
            urgency_msg = "\n🚨 **URGENT** : Consultez rapidement un médecin !"
        
        response_parts.append(f"{urgency_msg}\n\n⚠️ Ces informations sont indicatives. Consultez un professionnel de santé.")
        
        return "\n".join(response_parts)

# Instance globale
orchestrator = MedicalOrchestrator()