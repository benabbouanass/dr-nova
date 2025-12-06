"""
Lanceur Simple - Agent Médical Flask
Script de démarrage sans caractères Unicode
"""

import os
import sys
import subprocess

def run_flask():
    """Lance l'application Flask"""
    print("Lancement de MediCare AI - Application Flask...")
    print("Interface web professionnelle")
    print("Acces: http://localhost:5000")
    
    try:
        # Lancer directement app.py
        os.system("python app.py")
    except Exception as e:
        print(f"Erreur: {e}")
        print("Installation de Flask...")
        subprocess.run([sys.executable, "-m", "pip", "install", "flask"])
        os.system("python app.py")

if __name__ == "__main__":
    print("AGENT MEDICAL INTELLIGENT - FLASK")
    print("=" * 50)
    run_flask()