#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent_langchain import MedicalAgent

def test_individual_functions():
    """Test des fonctions individuelles de l'agent"""
    print("=== Test des fonctions individuelles ===\n")
    
    agent = MedicalAgent()
    
    # Test 1: Recherche de médicament
    print("1. Test recherche médicament (aspirine):")
    result1 = agent.get_drug_info("aspirine")
    print(f"Résultat: {result1}\n")
    
    # Test 2: Conseil médical
    print("2. Test conseil médical:")
    result2 = agent.generate_medical_advice("Que faire en cas de mal de tête?")
    print(f"Résultat: {result2}\n")
    
    # Test 3: Test API FDA
    print("3. Test API FDA (ibuprofène):")
    fda_result = agent.search_fda_api("ibuprofen")
    if fda_result:
        print(f"Nom: {fda_result['nom']}")
        print(f"Usage: {fda_result['usage'][:100]}...")
    else:
        print("Aucun résultat FDA")
    
    print("\n=== Tests terminés ===")

def test_simple_queries():
    """Test avec des requêtes simples sans l'agent LangChain"""
    print("\n=== Test requêtes simples ===\n")
    
    agent = MedicalAgent()
    
    queries = [
        "aspirine",
        "ibuprofène", 
        "paracétamol"
    ]
    
    for query in queries:
        print(f"Recherche: {query}")
        result = agent.get_drug_info(query)
        print(f"Résultat: {result}\n")

if __name__ == "__main__":
    try:
        test_individual_functions()
        test_simple_queries()
    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()