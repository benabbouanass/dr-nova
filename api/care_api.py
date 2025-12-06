"""
🩹 API Conseils de Soins - Recommandations de soins immédiats
Moteur de règles pour conseils pratiques
"""

from typing import List, Dict

class CareAPI:
    def __init__(self):
        # Base de conseils de soins par symptôme
        self.care_rules = {
            "fièvre": [
                "Buvez beaucoup d'eau (2-3L/jour)",
                "Reposez-vous dans un endroit frais",
                "Portez des vêtements légers",
                "Surveillez votre température régulièrement",
                "Consultez si fièvre > 39°C ou persistante > 3 jours"
            ],
            "mal de tête": [
                "Reposez-vous dans un endroit calme et sombre",
                "Appliquez une compresse froide sur le front",
                "Massez doucement les tempes",
                "Évitez les écrans et la lumière vive",
                "Hydratez-vous bien"
            ],
            "mal de gorge": [
                "Gargarisez-vous avec de l'eau salée tiède",
                "Buvez des boissons chaudes (thé, tisane)",
                "Sucez des pastilles pour la gorge",
                "Évitez de fumer et les irritants",
                "Humidifiez l'air de votre chambre"
            ],
            "toux": [
                "Buvez beaucoup de liquides chauds",
                "Utilisez un humidificateur",
                "Évitez les irritants (fumée, poussière)",
                "Surélevez votre tête pendant le sommeil",
                "Miel et citron peuvent apaiser"
            ],
            "fatigue": [
                "Reposez-vous et dormez suffisamment (8h/nuit)",
                "Maintenez une alimentation équilibrée",
                "Évitez les efforts physiques intenses",
                "Prenez l'air et faites de légères promenades",
                "Gérez votre stress"
            ],
            "douleur": [
                "Appliquez du froid (15min) pour réduire l'inflammation",
                "Utilisez la chaleur pour détendre les muscles",
                "Reposez la zone douloureuse",
                "Évitez les mouvements qui aggravent",
                "Consultez si douleur intense ou persistante"
            ],
            "nausée": [
                "Mangez de petites portions fréquentes",
                "Évitez les aliments gras et épicés",
                "Buvez des liquides par petites gorgées",
                "Respirez de l'air frais",
                "Essayez le gingembre (tisane ou bonbons)"
            ],
            "diarrhée": [
                "Hydratez-vous avec des solutions de réhydratation",
                "Adoptez un régime BRAT (Banane, Riz, Applesauce, Toast)",
                "Évitez les produits laitiers temporairement",
                "Lavez-vous les mains fréquemment",
                "Consultez si sang dans les selles ou déshydratation"
            ]
        }
        
        # Conseils généraux de prévention
        self.general_care = [
            "Lavez-vous les mains régulièrement",
            "Maintenez une bonne hygiène de vie",
            "Dormez suffisamment (7-9h/nuit)",
            "Pratiquez une activité physique régulière",
            "Évitez le stress excessif",
            "Consultez un médecin en cas de doute"
        ]
    
    def get_care_advice(self, symptoms: List[str]) -> List[str]:
        """Retourne les conseils de soins pour les symptômes donnés"""
        
        all_advice = []
        
        # Conseils spécifiques par symptôme
        for symptom in symptoms:
            if symptom in self.care_rules:
                advice_list = self.care_rules[symptom]
                # Prendre les 3 premiers conseils les plus importants
                all_advice.extend(advice_list[:3])
        
        # Ajouter conseils généraux si pas de symptômes spécifiques
        if not all_advice:
            all_advice = self.general_care[:3]
        
        # Supprimer doublons tout en gardant l'ordre
        unique_advice = []
        seen = set()
        for advice in all_advice:
            if advice not in seen:
                unique_advice.append(advice)
                seen.add(advice)
        
        return unique_advice[:5]  # Max 5 conseils
    
    def get_emergency_signs(self, symptoms: List[str]) -> List[str]:
        """Retourne les signes d'urgence à surveiller"""
        
        emergency_signs = {
            "fièvre": [
                "Fièvre > 40°C",
                "Convulsions",
                "Difficultés respiratoires",
                "Confusion mentale"
            ],
            "mal de tête": [
                "Mal de tête soudain et intense",
                "Raideur de la nuque",
                "Troubles de la vision",
                "Perte de conscience"
            ],
            "douleur": [
                "Douleur thoracique intense",
                "Douleur abdominale sévère",
                "Douleur avec perte de mobilité",
                "Douleur avec signes d'infection"
            ],
            "toux": [
                "Toux avec sang",
                "Difficultés respiratoires sévères",
                "Douleur thoracique intense",
                "Fièvre élevée persistante"
            ]
        }
        
        urgent_signs = []
        for symptom in symptoms:
            if symptom in emergency_signs:
                urgent_signs.extend(emergency_signs[symptom])
        
        return list(set(urgent_signs))  # Supprimer doublons
    
    def get_when_to_consult(self, symptoms: List[str]) -> str:
        """Indique quand consulter un médecin"""
        
        consultation_rules = {
            "fièvre": "Consultez si fièvre > 39°C ou persistante > 3 jours",
            "mal de tête": "Consultez si mal de tête soudain, intense ou avec troubles visuels",
            "mal de gorge": "Consultez si difficultés à avaler ou fièvre élevée",
            "toux": "Consultez si toux avec sang ou difficultés respiratoires",
            "fatigue": "Consultez si fatigue extrême persistante > 2 semaines",
            "douleur": "Consultez si douleur intense, persistante ou limitant les mouvements",
            "nausée": "Consultez si vomissements persistants ou signes de déshydratation",
            "diarrhée": "Consultez si sang dans les selles ou déshydratation"
        }
        
        # Prendre le conseil le plus urgent
        for symptom in symptoms:
            if symptom in consultation_rules:
                return consultation_rules[symptom]
        
        return "Consultez un médecin si les symptômes persistent ou s'aggravent"