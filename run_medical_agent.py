"""
🚀 Lanceur Principal - Agent Médical Intelligent
Script de démarrage avec différents modes d'exécution
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def install_dependencies():
    """Installe les dépendances nécessaires"""
    print("📦 Installation des dépendances...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dépendances installées avec succès")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur installation: {e}")
        return False

def run_streamlit():
    """Lance l'interface Streamlit standard"""
    print("🚀 Lancement de l'Agent Médical Streamlit...")
    try:
        subprocess.run(["streamlit", "run", "streamlit_app.py", "--server.port=8501"], check=True)
    except subprocess.CalledProcessError:
        print("❌ Erreur: Streamlit non trouvé. Installation...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"])
        subprocess.run(["streamlit", "run", "streamlit_app.py"])

def run_flask():
    """Lance l'application Flask professionnelle"""
    print("🎆 Lancement de MediCare AI - Application Flask...")
    try:
        subprocess.run([sys.executable, "app.py"], check=True)
    except subprocess.CalledProcessError:
        print("❌ Erreur: Flask non trouvé. Installation...")
        subprocess.run([sys.executable, "-m", "pip", "install", "flask"])
        subprocess.run([sys.executable, "app.py"])

def run_streamlit_pro():
    """Lance l'interface Streamlit professionnelle"""
    print("🎆 Lancement de MediCare AI - Interface Professionnelle...")
    try:
        subprocess.run(["streamlit", "run", "streamlit_app_pro.py", "--server.port=8502", "--theme.base=light"], check=True)
    except subprocess.CalledProcessError:
        print("❌ Erreur: Streamlit non trouvé. Installation...")
        subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"])
        subprocess.run(["streamlit", "run", "streamlit_app_pro.py", "--server.port=8502"])

def run_console():
    """Lance l'interface console"""
    print("💬 Lancement de l'interface console...")
    from orchestrator import orchestrator
    
    print("🏥 Agent Médical - Mode Console")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. 💊 Consultation médicale")
        print("2. 🔍 Recherche médicament")
        print("3. 🏥 Trouver hôpitaux")
        print("4. 💊 Trouver pharmacies")
        print("5. ❌ Quitter")
        
        choix = input("\nVotre choix (1-5): ").strip()
        
        if choix == "1":
            symptomes = input("Décrivez vos symptômes: ")
            location = input("Votre ville (optionnel): ") or None
            
            print("\n🧠 Analyse en cours...")
            result = orchestrator.process_medical_query(symptomes, location)
            response = orchestrator.generate_response_text(result)
            
            print("\n" + "="*50)
            print("📋 RÉSULTAT DE L'ANALYSE")
            print("="*50)
            print(response)
            
        elif choix == "2":
            from api.medicines_api import MedicinesAPI
            medicines_api = MedicinesAPI()
            
            medicament = input("Nom du médicament: ")
            info = medicines_api.get_medicine_details(medicament)
            
            print(f"\n💊 {info['name']}")
            print(f"Usage: {info['usage']}")
            print(f"Dosage: {info['dosage']}")
            print(f"Effets secondaires: {info['side_effects']}")
            
        elif choix == "3":
            from api.hospitals_api import HospitalsAPI
            hospitals_api = HospitalsAPI()
            
            location = input("Votre ville: ")
            hospitals = hospitals_api.find_nearby_hospitals(location)
            
            print(f"\n🏥 Hôpitaux près de {location}:")
            for hospital in hospitals[:3]:
                print(f"• {hospital['name']} - {hospital['distance']} km")
                print(f"  📍 {hospital['address']}")
                
        elif choix == "4":
            from api.pharmacy_api import PharmacyAPI
            pharmacy_api = PharmacyAPI()
            
            location = input("Votre ville: ")
            pharmacies = pharmacy_api.find_nearby_pharmacies(location)
            
            print(f"\n💊 Pharmacies près de {location}:")
            for pharmacy in pharmacies[:3]:
                print(f"• {pharmacy['name']} - {pharmacy['status']}")
                print(f"  📍 {pharmacy['address']}")
                
        elif choix == "5":
            print("👋 Au revoir!")
            break
        else:
            print("❌ Choix invalide")

def run_gui():
    """Lance l'interface graphique Tkinter"""
    print("🖥️ Lancement de l'interface graphique...")
    try:
        from medical_agent_main import main
        main()
    except ImportError as e:
        print(f"❌ Erreur import GUI: {e}")
        print("Utilisation du mode console à la place...")
        run_console()

def run_tests():
    """Lance les tests de l'agent"""
    print("🧪 Lancement des tests...")
    try:
        from test_agent import test_individual_functions, test_simple_queries
        test_individual_functions()
        test_simple_queries()
        print("✅ Tests terminés")
    except Exception as e:
        print(f"❌ Erreur tests: {e}")

def setup_environment():
    """Configure l'environnement"""
    print("⚙️ Configuration de l'environnement...")
    
    # Créer les dossiers nécessaires
    os.makedirs("data", exist_ok=True)
    
    # Créer le fichier .env s'il n'existe pas
    env_file = ".env"
    if not os.path.exists(env_file):
        env_content = """# Configuration Agent Médical
DATABASE_TYPE=local
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
APIMEDIC_USERNAME=your_apimedic_username
APIMEDIC_PASSWORD=your_apimedic_password
"""
        with open(env_file, 'w') as f:
            f.write(env_content)
        print(f"✅ Fichier {env_file} créé")
    
    print("✅ Environnement configuré")

def main():
    parser = argparse.ArgumentParser(description="Agent Médical Intelligent")
    parser.add_argument("--mode", choices=["flask", "streamlit", "streamlit-pro", "console", "gui", "test", "install"], 
                       default="flask", help="Mode d'exécution")
    parser.add_argument("--setup", action="store_true", help="Configuration initiale")
    
    args = parser.parse_args()
    
    print("🏥 AGENT MÉDICAL INTELLIGENT")
    print("=" * 50)
    
    # Configuration initiale si demandée
    if args.setup:
        setup_environment()
        return
    
    # Vérifier que les fichiers nécessaires existent
    required_files = ["orchestrator.py", "config.py"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ Fichiers manquants: {missing_files}")
        print("Exécutez avec --setup pour configurer l'environnement")
        return
    
    # Exécuter selon le mode choisi
    if args.mode == "install":
        install_dependencies()
    elif args.mode == "streamlit":
        run_streamlit()
    elif args.mode == "streamlit-pro":
        print("🎆 Démarrage de MediCare AI - Version Professionnelle")
        print("Interface moderne avec design bleu professionnel")
        print("Accès: http://localhost:8502")
        run_streamlit_pro()
    elif args.mode == "flask":
        print("🎆 Démarrage de MediCare AI - Application Flask")
        print("Interface web professionnelle avec HTML/CSS/JS avancé")
        print("Accès: http://localhost:5000")
        run_flask()
    elif args.mode == "console":
        run_console()
    elif args.mode == "gui":
        run_gui()
    elif args.mode == "test":
        run_tests()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Arrêt de l'application...")
    except Exception as e:
        print(f"❌ Erreur fatale: {e}")
        input("Appuyez sur Entrée pour quitter...")