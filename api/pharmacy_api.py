"""
💊 API Pharmacies - Localisation des pharmacies ouvertes
Utilise Google Maps Places API et base locale
"""

import requests
from typing import List, Dict
from datetime import datetime, time
from config import OVERPASS_API_URL, NOMINATIM_API_URL

class PharmacyAPI:
    def __init__(self):
        self.overpass_url = OVERPASS_API_URL
        self.nominatim_url = NOMINATIM_API_URL
        
        # Base de données locale de pharmacies
        self.local_pharmacies = {
            "casablanca": [
                {"name": "Pharmacie Al Amal", "address": "Boulevard Mohammed V", "distance": 0.8, "phone": "+212522301234", "hours_24": True},
                {"name": "Pharmacie Centrale", "address": "Place des Nations Unies", "distance": 1.2, "phone": "+212522305678", "hours_24": False},
                {"name": "Pharmacie du Maarif", "address": "Boulevard Zerktouni", "distance": 2.1, "phone": "+212522309876", "hours_24": False},
                {"name": "Pharmacie de Garde", "address": "Avenue Hassan II", "distance": 1.5, "phone": "+212522307777", "hours_24": True}
            ],
            "rabat": [
                {"name": "Pharmacie Agdal", "address": "Avenue Allal Ben Abdellah", "distance": 1.1, "phone": "+212537671234", "hours_24": False},
                {"name": "Pharmacie Centrale Rabat", "address": "Avenue Mohammed V", "distance": 0.9, "phone": "+212537675678", "hours_24": True},
                {"name": "Pharmacie Hassan", "address": "Boulevard Hassan II", "distance": 2.3, "phone": "+212537679999", "hours_24": False}
            ],
            "marrakech": [
                {"name": "Pharmacie Gueliz", "address": "Avenue Mohammed V", "distance": 1.4, "phone": "+212524431234", "hours_24": False},
                {"name": "Pharmacie de la Médina", "address": "Place Jemaa el-Fna", "distance": 2.8, "phone": "+212524435678", "hours_24": True},
                {"name": "Pharmacie Majorelle", "address": "Route de Casablanca", "distance": 3.2, "phone": "+212524439876", "hours_24": False}
            ]
        }
        
        # Horaires standards
        self.standard_hours = {
            "weekday": {"open": time(8, 0), "close": time(20, 0)},
            "weekend": {"open": time(9, 0), "close": time(18, 0)}
        }
    
    def find_nearby_pharmacies(self, location: str, radius: int = 3000) -> List[Dict]:
        """Trouve les pharmacies proches avec OpenStreetMap (100% gratuit)"""
        
        # Essayer OpenStreetMap d'abord
        try:
            return self._search_openstreetmap(location, radius)
        except Exception as e:
            print(f"Erreur OpenStreetMap: {e}")
        
        # Fallback avec base locale
        return self._search_local_pharmacies(location)
    
    def _search_openstreetmap(self, location: str, radius: int) -> List[Dict]:
        """Recherche via OpenStreetMap Overpass API (100% gratuit)"""
        
        # 1. Géocoder avec Nominatim
        coords = self._geocode_nominatim(location)
        if not coords:
            raise Exception("Localisation non trouvée")
        
        lat, lng = coords["lat"], coords["lng"]
        
        # 2. Requête Overpass pour les pharmacies
        overpass_query = f"""
        [out:json][timeout:25];
        (
          node["amenity"="pharmacy"](around:{radius},{lat},{lng});
          way["amenity"="pharmacy"](around:{radius},{lat},{lng});
          relation["amenity"="pharmacy"](around:{radius},{lat},{lng});
        );
        out center meta;
        """
        
        response = requests.post(self.overpass_url, data=overpass_query, timeout=30)
        
        if response.status_code != 200:
            raise Exception("Erreur Overpass API")
        
        data = response.json()
        pharmacies = []
        
        for element in data.get("elements", [])[:8]:  # Top 8
            tags = element.get("tags", {})
            
            # Coordonnées de la pharmacie
            if element["type"] == "node":
                pharm_lat, pharm_lng = element["lat"], element["lon"]
            else:
                center = element.get("center", {})
                pharm_lat, pharm_lng = center.get("lat", lat), center.get("lon", lng)
            
            pharmacy = {
                "name": tags.get("name", "Pharmacie"),
                "address": self._format_address(tags),
                "phone": tags.get("phone", "Non disponible"),
                "website": tags.get("website", ""),
                "distance": self._calculate_distance(lat, lng, pharm_lat, pharm_lng),
                "status": self._get_pharmacy_status_osm(tags),
                "hours_24": "24/7" in tags.get("opening_hours", "")
            }
            pharmacies.append(pharmacy)
        
        return sorted(pharmacies, key=lambda x: (x["status"] != "Ouvert", x["distance"]))
    
    def _geocode_nominatim(self, location: str):
        """Géocodage avec Nominatim (gratuit)"""
        params = {
            "q": location,
            "format": "json",
            "limit": 1,
            "addressdetails": 1
        }
        
        headers = {
            "User-Agent": "MediCareAI/1.0 (medical.agent@example.com)"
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
    
    def _format_address(self, tags):
        """Formate l'adresse depuis les tags OSM"""
        address_parts = []
        
        if "addr:housenumber" in tags:
            address_parts.append(tags["addr:housenumber"])
        if "addr:street" in tags:
            address_parts.append(tags["addr:street"])
        if "addr:city" in tags:
            address_parts.append(tags["addr:city"])
        
        return ", ".join(address_parts) if address_parts else "Adresse non disponible"
    
    def _get_pharmacy_status_osm(self, tags):
        """Détermine le statut d'ouverture depuis les tags OSM"""
        opening_hours = tags.get("opening_hours", "")
        
        if "24/7" in opening_hours:
            return "Ouvert 24h/24"
        elif opening_hours:
            # Analyse simplifiée des horaires
            current_hour = datetime.now().hour
            if 8 <= current_hour <= 20:
                return "Ouvert"
            else:
                return "Fermé"
        else:
            return "Horaires non disponibles"
    
    def _search_local_pharmacies(self, location: str) -> List[Dict]:
        """Recherche dans la base locale avec statut d'ouverture"""
        
        location_lower = location.lower()
        
        # Trouver la ville
        pharmacies = []
        for city, city_pharmacies in self.local_pharmacies.items():
            if city in location_lower or location_lower in city:
                pharmacies = city_pharmacies
                break
        
        # Si pas trouvé, utiliser Casablanca par défaut
        if not pharmacies:
            pharmacies = self.local_pharmacies["casablanca"]
        
        # Ajouter le statut d'ouverture
        current_time = datetime.now().time()
        current_day = datetime.now().weekday()  # 0=Lundi, 6=Dimanche
        
        for pharmacy in pharmacies:
            pharmacy["status"] = self._get_pharmacy_status(pharmacy, current_time, current_day)
        
        # Trier par statut (ouvert d'abord) puis par distance
        return sorted(pharmacies, key=lambda x: (x["status"] != "Ouvert 24h/24" and x["status"] != "Ouvert", x["distance"]))
    
    def _get_pharmacy_status(self, pharmacy: Dict, current_time: time, current_day: int) -> str:
        """Détermine le statut d'ouverture d'une pharmacie"""
        
        # Pharmacies 24h/24
        if pharmacy.get("hours_24", False):
            return "Ouvert 24h/24"
        
        # Horaires standards
        is_weekend = current_day >= 5  # Samedi ou Dimanche
        hours = self.standard_hours["weekend"] if is_weekend else self.standard_hours["weekday"]
        
        if hours["open"] <= current_time <= hours["close"]:
            return "Ouvert"
        else:
            next_open = hours["open"]
            return f"Fermé (ouvre à {next_open.strftime('%H:%M')})"
    
    def _calculate_distance(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        """Calcule la distance entre deux points"""
        import math
        
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlng/2) * math.sin(dlng/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = 6371 * c
        
        return round(distance, 1)
    
    def find_night_pharmacies(self, location: str) -> List[Dict]:
        """Trouve spécifiquement les pharmacies de garde/nuit"""
        
        all_pharmacies = self.find_nearby_pharmacies(location)
        
        # Filtrer les pharmacies 24h/24 ou de garde
        night_pharmacies = []
        for pharmacy in all_pharmacies:
            if (pharmacy.get("hours_24", False) or 
                "24h/24" in pharmacy.get("status", "") or
                "garde" in pharmacy["name"].lower() or
                "Ouvert 24h/24" in pharmacy.get("status", "")):
                night_pharmacies.append({
                    **pharmacy,
                    "service_type": "Pharmacie de garde",
                    "availability": "Nuit et week-end"
                })
        
        return night_pharmacies[:3]  # Top 3
    
    def get_pharmacy_services(self, pharmacy_name: str) -> Dict:
        """Récupère les services d'une pharmacie"""
        
        # Services standards des pharmacies
        standard_services = [
            "Médicaments sur ordonnance",
            "Médicaments sans ordonnance", 
            "Conseils pharmaceutiques",
            "Matériel médical",
            "Produits de parapharmacie"
        ]
        
        # Services spéciaux selon le nom
        special_services = []
        name_lower = pharmacy_name.lower()
        
        if "centrale" in name_lower:
            special_services.extend(["Tests rapides", "Vaccination"])
        
        if "garde" in name_lower or "24h" in name_lower:
            special_services.extend(["Service d'urgence", "Disponible 24h/24"])
        
        return {
            "name": pharmacy_name,
            "services": standard_services + special_services,
            "payment_methods": ["Espèces", "Carte bancaire", "Chèque"],
            "languages": ["Français", "Arabe", "Anglais"]
        }