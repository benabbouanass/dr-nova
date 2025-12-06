"""
🏥 API Hôpitaux - Localisation des hôpitaux et services d'urgence
Utilise Google Maps Places API
"""

import requests
import json
from typing import List, Dict, Optional
from config import OVERPASS_API_URL, NOMINATIM_API_URL

class HospitalsAPI:
    def __init__(self):
        self.overpass_url = OVERPASS_API_URL
        self.nominatim_url = NOMINATIM_API_URL
        
        # Base de données locale d'hôpitaux (fallback)
        self.local_hospitals = {
            "casablanca": [
                {"name": "CHU Ibn Rochd", "address": "1 Rue des Hôpitaux, Casablanca", "distance": 2.1, "phone": "+212522482626", "emergency": True},
                {"name": "Clinique Al Madina", "address": "Boulevard Zerktouni, Casablanca", "distance": 3.5, "phone": "+212522207070", "emergency": True},
                {"name": "Hôpital Cheikh Khalifa", "address": "Route de Nouaceur, Casablanca", "distance": 8.2, "phone": "+212522585858", "emergency": True}
            ],
            "rabat": [
                {"name": "Hôpital Militaire Mohammed V", "address": "Avenue Allal Ben Abdellah, Rabat", "distance": 1.8, "phone": "+212537671717", "emergency": True},
                {"name": "CHU Ibn Sina", "address": "Avenue Mohammed Belarbi Alaoui, Rabat", "distance": 4.2, "phone": "+212537682020", "emergency": True}
            ],
            "marrakech": [
                {"name": "CHU Mohammed VI", "address": "Avenue Ibn Sina, Marrakech", "distance": 3.1, "phone": "+212524307070", "emergency": True},
                {"name": "Polyclinique du Sud", "address": "Avenue Mohammed V, Marrakech", "distance": 2.7, "phone": "+212524434343", "emergency": True}
            ]
        }
    
    def find_nearby_hospitals(self, location: str, radius: int = 5000) -> List[Dict]:
        """Trouve les hôpitaux proches avec OpenStreetMap (100% gratuit)"""
        
        # Essayer d'abord OpenStreetMap
        try:
            return self._search_openstreetmap(location, radius)
        except Exception as e:
            print(f"Erreur OpenStreetMap: {e}")
        
        # Fallback avec base locale
        return self._search_local_hospitals(location)
    
    def _search_openstreetmap(self, location: str, radius: int) -> List[Dict]:
        """Recherche via OpenStreetMap Overpass API (100% gratuit)"""
        
        # 1. Géocoder avec Nominatim
        coords = self._geocode_nominatim(location)
        if not coords:
            raise Exception("Localisation non trouvée")
        
        lat, lng = coords["lat"], coords["lng"]
        
        # 2. Requête Overpass pour les hôpitaux
        overpass_query = f"""
        [out:json][timeout:25];
        (
          node["amenity"="hospital"](around:{radius},{lat},{lng});
          way["amenity"="hospital"](around:{radius},{lat},{lng});
          relation["amenity"="hospital"](around:{radius},{lat},{lng});
        );
        out center meta;
        """
        
        response = requests.post(self.overpass_url, data=overpass_query, timeout=30)
        
        if response.status_code != 200:
            raise Exception("Erreur Overpass API")
        
        data = response.json()
        hospitals = []
        
        for element in data.get("elements", [])[:8]:  # Top 8
            tags = element.get("tags", {})
            
            # Coordonnées de l'hôpital
            if element["type"] == "node":
                hosp_lat, hosp_lng = element["lat"], element["lon"]
            else:
                center = element.get("center", {})
                hosp_lat, hosp_lng = center.get("lat", lat), center.get("lon", lng)
            
            hospital = {
                "name": tags.get("name", "Hôpital"),
                "address": self._format_address(tags),
                "phone": tags.get("phone", "Non disponible"),
                "website": tags.get("website", ""),
                "emergency": tags.get("emergency", "yes") == "yes",
                "distance": self._calculate_distance(lat, lng, hosp_lat, hosp_lng),
                "capacity": tags.get("beds", "Non spécifié"),
                "specialties": self._get_specialties(tags)
            }
            hospitals.append(hospital)
        
        return sorted(hospitals, key=lambda x: x["distance"])
    
    def _geocode_nominatim(self, location: str) -> Optional[Dict]:
        """Géocodage avec Nominatim (gratuit)"""
        params = {
            "q": location,
            "format": "json",
            "limit": 1,
            "addressdetails": 1
        }
        
        headers = {
            "User-Agent": "MedicalAgent/1.0 (medical.agent@example.com)"
        }
        
        response = requests.get(f"{self.nominatim_url}/search", params=params, headers=headers)
        
        if response.status_code == 200:
            results = response.json()
            if results:
                return {
                    "lat": float(results[0]["lat"]),
                    "lng": float(results[0]["lon"])
                }
        return None
    
    def _format_address(self, tags: Dict) -> str:
        """Formate l'adresse depuis les tags OSM"""
        address_parts = []
        
        if "addr:housenumber" in tags:
            address_parts.append(tags["addr:housenumber"])
        if "addr:street" in tags:
            address_parts.append(tags["addr:street"])
        if "addr:city" in tags:
            address_parts.append(tags["addr:city"])
        
        return ", ".join(address_parts) if address_parts else "Adresse non disponible"
    
    def _get_specialties(self, tags: Dict) -> List[str]:
        """Extrait les spécialités médicales"""
        specialties = []
        
        if "healthcare:speciality" in tags:
            specialties.extend(tags["healthcare:speciality"].split(";"))
        
        # Spécialités communes
        if "emergency" in tags:
            specialties.append("Urgences")
        if "maternity" in tags:
            specialties.append("Maternité")
        if "psychiatric" in tags:
            specialties.append("Psychiatrie")
        
        return specialties[:3]  # Limiter à 3
    
    def _search_local_hospitals(self, location: str) -> List[Dict]:
        """Recherche dans la base locale"""
        
        location_lower = location.lower()
        
        # Rechercher par ville avec correspondance améliorée
        for city, hospitals in self.local_hospitals.items():
            if city in location_lower or location_lower in city:
                # Enrichir avec des données OSM si possible
                for hospital in hospitals:
                    hospital["source"] = "Base locale"
                    hospital["verified"] = False
                return hospitals
        
        # Recherche approximative
        for city, hospitals in self.local_hospitals.items():
            if any(word in location_lower for word in city.split()):
                return hospitals
        
        # Retourner Casablanca par défaut
        return self.local_hospitals["casablanca"]
    
    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calcule la distance approximative entre deux points (en km)"""
        import math
        
        # Formule de Haversine simplifiée
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlng/2) * math.sin(dlng/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = 6371 * c  # Rayon de la Terre en km
        
        return round(distance, 1)
    
    def get_hospital_details(self, hospital_name: str) -> Optional[Dict]:
        """Récupère les détails d'un hôpital spécifique"""
        
        # Rechercher dans toutes les villes
        for city, hospitals in self.local_hospitals.items():
            for hospital in hospitals:
                if hospital_name.lower() in hospital["name"].lower():
                    return {
                        **hospital,
                        "city": city.title(),
                        "services": ["Urgences", "Consultations", "Hospitalisation"],
                        "hours": "24h/24 pour les urgences"
                    }
        
        return None
    
    def find_emergency_services(self, location: str) -> List[Dict]:
        """Trouve spécifiquement les services d'urgence"""
        
        hospitals = self.find_nearby_hospitals(location)
        
        # Filtrer seulement ceux avec urgences
        emergency_services = []
        for hospital in hospitals:
            if hospital.get("emergency", False):
                emergency_services.append({
                    **hospital,
                    "service_type": "Urgences",
                    "availability": "24h/24"
                })
        
        return emergency_services[:3]  # Top 3 urgences