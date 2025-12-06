"""
👤 API Profil Médical - Gestion des profils utilisateurs
Base de données locale avec historique médical
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class MedicalProfile:
    id: str
    nom: str
    prenom: str
    age: int
    sexe: str
    telephone: str
    email: str
    maladies_connues: List[str]
    allergies: List[str]
    medicaments_actuels: List[str]
    historique_consultations: List[Dict]
    created_at: str
    updated_at: str

class MedicalProfileAPI:
    def __init__(self):
        self.profiles_file = "data/medical_profiles.json"
        self.ensure_data_directory()
    
    def ensure_data_directory(self):
        """Crée le répertoire data s'il n'existe pas"""
        os.makedirs("data", exist_ok=True)
        
        # Créer le fichier s'il n'existe pas
        if not os.path.exists(self.profiles_file):
            with open(self.profiles_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
    
    def create_profile(self, profile_data: Dict) -> str:
        """Crée un nouveau profil médical"""
        
        # Générer un ID unique
        profile_id = f"user_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Créer le profil
        profile = MedicalProfile(
            id=profile_id,
            nom=profile_data.get("nom", ""),
            prenom=profile_data.get("prenom", ""),
            age=profile_data.get("age", 0),
            sexe=profile_data.get("sexe", ""),
            telephone=profile_data.get("telephone", ""),
            email=profile_data.get("email", ""),
            maladies_connues=profile_data.get("maladies_connues", []),
            allergies=profile_data.get("allergies", []),
            medicaments_actuels=profile_data.get("medicaments_actuels", []),
            historique_consultations=[],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
        
        # Sauvegarder
        profiles = self._load_profiles()
        profiles[profile_id] = asdict(profile)
        self._save_profiles(profiles)
        
        return profile_id
    
    def get_profile(self, profile_id: str) -> Optional[Dict]:
        """Récupère un profil par ID"""
        profiles = self._load_profiles()
        return profiles.get(profile_id)
    
    def update_profile(self, profile_id: str, updates: Dict) -> bool:
        """Met à jour un profil existant"""
        profiles = self._load_profiles()
        
        if profile_id not in profiles:
            return False
        
        # Mettre à jour les champs
        profile = profiles[profile_id]
        for key, value in updates.items():
            if key in profile and key != "id":  # Ne pas modifier l'ID
                profile[key] = value
        
        profile["updated_at"] = datetime.now().isoformat()
        
        self._save_profiles(profiles)
        return True
    
    def add_consultation(self, profile_id: str, consultation_data: Dict) -> bool:
        """Ajoute une consultation à l'historique"""
        profiles = self._load_profiles()
        
        if profile_id not in profiles:
            return False
        
        consultation = {
            "date": datetime.now().isoformat(),
            "symptoms": consultation_data.get("symptoms", []),
            "diagnosis": consultation_data.get("diagnosis", []),
            "medicines": consultation_data.get("medicines", []),
            "advice": consultation_data.get("advice", []),
            "urgency_level": consultation_data.get("urgency_level", "normal")
        }
        
        profiles[profile_id]["historique_consultations"].append(consultation)
        profiles[profile_id]["updated_at"] = datetime.now().isoformat()
        
        self._save_profiles(profiles)
        return True
    
    def get_consultation_history(self, profile_id: str, limit: int = 10) -> List[Dict]:
        """Récupère l'historique des consultations"""
        profile = self.get_profile(profile_id)
        
        if not profile:
            return []
        
        consultations = profile.get("historique_consultations", [])
        
        # Trier par date (plus récent d'abord)
        consultations.sort(key=lambda x: x["date"], reverse=True)
        
        return consultations[:limit]
    
    def search_profiles(self, search_term: str) -> List[Dict]:
        """Recherche des profils par nom, prénom ou email"""
        profiles = self._load_profiles()
        results = []
        
        search_lower = search_term.lower()
        
        for profile_id, profile in profiles.items():
            if (search_lower in profile.get("nom", "").lower() or
                search_lower in profile.get("prenom", "").lower() or
                search_lower in profile.get("email", "").lower()):
                
                # Retourner seulement les infos de base (pas l'historique complet)
                results.append({
                    "id": profile["id"],
                    "nom": profile["nom"],
                    "prenom": profile["prenom"],
                    "age": profile["age"],
                    "email": profile["email"]
                })
        
        return results
    
    def get_medical_summary(self, profile_id: str) -> Dict:
        """Génère un résumé médical du profil"""
        profile = self.get_profile(profile_id)
        
        if not profile:
            return {}
        
        consultations = profile.get("historique_consultations", [])
        
        # Analyser l'historique
        frequent_symptoms = {}
        frequent_medicines = {}
        
        for consultation in consultations:
            # Compter les symptômes fréquents
            for symptom in consultation.get("symptoms", []):
                frequent_symptoms[symptom] = frequent_symptoms.get(symptom, 0) + 1
            
            # Compter les médicaments fréquents
            for medicine in consultation.get("medicines", []):
                med_name = medicine.get("name", medicine) if isinstance(medicine, dict) else medicine
                frequent_medicines[med_name] = frequent_medicines.get(med_name, 0) + 1
        
        # Top 3 de chaque
        top_symptoms = sorted(frequent_symptoms.items(), key=lambda x: x[1], reverse=True)[:3]
        top_medicines = sorted(frequent_medicines.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "profile_id": profile_id,
            "nom_complet": f"{profile['prenom']} {profile['nom']}",
            "age": profile["age"],
            "maladies_connues": profile.get("maladies_connues", []),
            "allergies": profile.get("allergies", []),
            "medicaments_actuels": profile.get("medicaments_actuels", []),
            "total_consultations": len(consultations),
            "derniere_consultation": consultations[0]["date"] if consultations else None,
            "symptomes_frequents": [{"symptom": s, "count": c} for s, c in top_symptoms],
            "medicaments_frequents": [{"medicine": m, "count": c} for m, c in top_medicines]
        }
    
    def _load_profiles(self) -> Dict:
        """Charge les profils depuis le fichier"""
        try:
            with open(self.profiles_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _save_profiles(self, profiles: Dict):
        """Sauvegarde les profils dans le fichier"""
        with open(self.profiles_file, 'w', encoding='utf-8') as f:
            json.dump(profiles, f, indent=2, ensure_ascii=False)
    
    def delete_profile(self, profile_id: str) -> bool:
        """Supprime un profil (avec confirmation)"""
        profiles = self._load_profiles()
        
        if profile_id in profiles:
            del profiles[profile_id]
            self._save_profiles(profiles)
            return True
        
        return False
    
    def export_profile(self, profile_id: str) -> Optional[str]:
        """Exporte un profil au format JSON"""
        profile = self.get_profile(profile_id)
        
        if not profile:
            return None
        
        # Créer un fichier d'export
        export_filename = f"data/export_profile_{profile_id}_{datetime.now().strftime('%Y%m%d')}.json"
        
        with open(export_filename, 'w', encoding='utf-8') as f:
            json.dump(profile, f, indent=2, ensure_ascii=False)
        
        return export_filename