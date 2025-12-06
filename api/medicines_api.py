"""
💊 API Médicaments - Recommandations et informations pharmaceutiques
Utilise OpenFDA et base de données locale
"""

import requests
import json
from typing import List, Dict
from config import FDA_API_URL, DRUGBANK_API_URL

class MedicinesAPI:
    def __init__(self):
        self.fda_url = FDA_API_URL
        self.drugbank_url = DRUGBANK_API_URL
        
        # Dataset DrugBank Lite étendu (gratuit)
        self.drugbank_lite = self._load_drugbank_dataset()
        
        # Base de données locale de médicaments
        self.medicines_db = {
            "fièvre": [
                {"name": "Paracétamol", "dosage": "500mg toutes les 6h", "type": "antipyrétique"},
                {"name": "Ibuprofène", "dosage": "400mg toutes les 8h", "type": "anti-inflammatoire"}
            ],
            "mal de tête": [
                {"name": "Paracétamol", "dosage": "1g toutes les 6h max", "type": "analgésique"},
                {"name": "Aspirine", "dosage": "500mg toutes les 4h", "type": "analgésique"}
            ],
            "mal de gorge": [
                {"name": "Strepsils", "dosage": "1 pastille toutes les 2h", "type": "antiseptique local"},
                {"name": "Ibuprofène", "dosage": "400mg toutes les 8h", "type": "anti-inflammatoire"}
            ],
            "toux": [
                {"name": "Sirop antitussif", "dosage": "15ml 3 fois/jour", "type": "antitussif"},
                {"name": "Miel + citron", "dosage": "1 cuillère 4 fois/jour", "type": "naturel"}
            ],
            "douleur": [
                {"name": "Paracétamol", "dosage": "1g toutes les 6h", "type": "analgésique"},
                {"name": "Ibuprofène", "dosage": "400mg toutes les 8h", "type": "anti-inflammatoire"}
            ],
            "nausée": [
                {"name": "Domperidone", "dosage": "10mg avant repas", "type": "antiémétique"},
                {"name": "Gingembre", "dosage": "Infusion 3 fois/jour", "type": "naturel"}
            ]
        }
    
    def get_recommended_medicines(self, symptoms: List[str]) -> List[Dict]:
        """Retourne les médicaments recommandés pour les symptômes"""
        
        all_medicines = []
        
        for symptom in symptoms:
            if symptom in self.medicines_db:
                medicines = self.medicines_db[symptom]
                for medicine in medicines:
                    medicine["for_symptom"] = symptom
                    all_medicines.append(medicine)
        
        # Supprimer doublons en gardant le premier
        unique_medicines = {}
        for med in all_medicines:
            name = med["name"]
            if name not in unique_medicines:
                unique_medicines[name] = med
        
        # Prioriser les médicaments sans ordonnance d'abord
        otc_medicines = [m for m in unique_medicines.values() if not m.get("prescription", True)]
        prescription_medicines = [m for m in unique_medicines.values() if m.get("prescription", True)]
        
        # Combiner avec priorité aux médicaments sans ordonnance
        result = otc_medicines[:2] + prescription_medicines[:2]
        return result[:4]
    
    def _load_drugbank_dataset(self) -> Dict:
        """Charge le dataset DrugBank Lite (gratuit)"""
        # Dataset simplifié basé sur DrugBank public
        return {
            "paracetamol": {
                "name": "Paracétamol",
                "brand_names": ["Doliprane", "Efferalgan", "Dafalgan"],
                "indication": "Analgésique et antipyrétique",
                "mechanism": "Inhibition de la cyclooxygénase dans le SNC",
                "half_life": "1-4 heures",
                "metabolism": "Hépatique",
                "contraindications": ["Insuffisance hépatique sévère"],
                "max_daily_dose": "4000mg"
            },
            "ibuprofen": {
                "name": "Ibuprofène",
                "brand_names": ["Advil", "Nurofen", "Spedifen"],
                "indication": "Anti-inflammatoire non stéroïdien",
                "mechanism": "Inhibition non sélective des COX-1 et COX-2",
                "half_life": "2-4 heures",
                "metabolism": "Hépatique",
                "contraindications": ["Ulcère gastroduodénal", "Insuffisance rénale"],
                "max_daily_dose": "1200mg (sans ordonnance)"
            }
        }
    
    def get_medicine_details(self, medicine_name: str) -> Dict:
        """Récupère les détails d'un médicament via multiple sources"""
        
        # 1. Vérifier DrugBank Lite d'abord
        drugbank_info = self._get_drugbank_info(medicine_name)
        if drugbank_info:
            return drugbank_info
        
        # 2. Essayer FDA API
        try:
            fda_info = self._query_fda_api(medicine_name)
            if fda_info:
                return fda_info
        except Exception as e:
            print(f"Erreur FDA: {e}")
        
        # 3. Fallback avec base locale
        return self._get_local_medicine_info(medicine_name)
    
    def _get_drugbank_info(self, medicine_name: str) -> Dict:
        """Récupère les infos depuis DrugBank Lite"""
        name_lower = medicine_name.lower().replace("é", "e")
        
        if name_lower in self.drugbank_lite:
            drug = self.drugbank_lite[name_lower]
            return {
                "name": drug["name"],
                "brand_names": drug["brand_names"],
                "usage": drug["indication"],
                "mechanism": drug["mechanism"],
                "side_effects": "Consultez la notice pour les effets secondaires complets",
                "dosage": f"Dose maximale: {drug['max_daily_dose']}",
                "contraindications": drug["contraindications"],
                "half_life": drug["half_life"]
            }
        return None
    
    def _query_fda_api(self, medicine_name: str) -> Dict:
        """Requête vers FDA API avec gestion d'erreurs améliorée"""
        params = {
            "search": f"openfda.brand_name:{medicine_name}",
            "limit": 1
        }
        
        response = requests.get(f"{self.fda_url}/drug/label.json", params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("results"):
                result = data["results"][0]
                return {
                    "name": medicine_name,
                    "usage": result.get("indications_and_usage", ["Usage non spécifié"])[0][:300],
                    "side_effects": result.get("adverse_reactions", ["Effets non spécifiés"])[0][:300],
                    "dosage": result.get("dosage_and_administration", ["Dosage non spécifié"])[0][:300],
                    "warnings": result.get("warnings", ["Aucun avertissement spécifié"])[0][:200]
                }
        return None
    
    def _get_local_medicine_info(self, medicine_name: str) -> Dict:
        """Informations locales sur les médicaments courants"""
        
        local_info = {
            "paracétamol": {
                "name": "Paracétamol",
                "usage": "Traitement de la douleur et de la fièvre",
                "side_effects": "Rares aux doses thérapeutiques. Hépatotoxicité en surdosage",
                "dosage": "Adulte: 1g toutes les 6h, max 4g/jour"
            },
            "ibuprofène": {
                "name": "Ibuprofène", 
                "usage": "Anti-inflammatoire pour douleur, inflammation et fièvre",
                "side_effects": "Troubles gastro-intestinaux, risques cardiovasculaires",
                "dosage": "400mg toutes les 8h, max 1200mg/jour"
            },
            "aspirine": {
                "name": "Aspirine",
                "usage": "Analgésique, antipyrétique et anti-inflammatoire",
                "side_effects": "Troubles digestifs, risque hémorragique",
                "dosage": "500mg à 1g toutes les 4-6h"
            }
        }
        
        name_lower = medicine_name.lower()
        return local_info.get(name_lower, {
            "name": medicine_name,
            "usage": "Informations non disponibles",
            "side_effects": "Consultez la notice",
            "dosage": "Suivez les recommandations médicales"
        })
    
    def check_interactions(self, medicines: List[str]) -> List[str]:
        """Vérifie les interactions médicamenteuses"""
        
        interactions = {
            ("aspirine", "ibuprofène"): "Risque accru de troubles gastro-intestinaux",
            ("paracétamol", "alcool"): "Risque hépatotoxique majoré",
            ("ibuprofène", "anticoagulant"): "Risque hémorragique accru"
        }
        
        warnings = []
        for i, med1 in enumerate(medicines):
            for med2 in medicines[i+1:]:
                key = tuple(sorted([med1.lower(), med2.lower()]))
                if key in interactions:
                    warnings.append(f"⚠️ {med1} + {med2}: {interactions[key]}")
        
        return warnings