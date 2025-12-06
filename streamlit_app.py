"""
💬 Interface Streamlit - Agent Médical Intelligent
Interface utilisateur complète avec toutes les fonctionnalités
"""

import streamlit as st
import json
from datetime import datetime
from orchestrator import orchestrator
from api.medical_profile_api import MedicalProfileAPI

# Configuration de la page
st.set_page_config(
    page_title="🏥 Agent Médical IA",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
.main-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 15px;
    color: white;
    text-align: center;
    margin-bottom: 2rem;
    box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}
.result-card {
    background: #f8f9fa;
    padding: 1.5rem;
    border-radius: 10px;
    border-left: 4px solid #28a745;
    margin: 1rem 0;
    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}
.urgent-card {
    background: #fff3cd;
    border-left: 4px solid #ffc107;
}
.emergency-card {
    background: #f8d7da;
    border-left: 4px solid #dc3545;
}
</style>
""", unsafe_allow_html=True)

# Initialiser les APIs
if 'profile_api' not in st.session_state:
    st.session_state.profile_api = MedicalProfileAPI()

if 'current_profile' not in st.session_state:
    st.session_state.current_profile = None

# En-tête principal
st.markdown("""
<div class="main-header">
    <h1>🏥 Agent Médical Intelligent</h1>
    <p>Diagnostic IA • Recommandations • Localisation • Profil Médical</p>
</div>
""", unsafe_allow_html=True)

# Sidebar - Gestion du profil
with st.sidebar:
    st.header("👤 Profil Médical")
    
    # Sélection/Création de profil
    profile_option = st.selectbox(
        "Choisir une option",
        ["Nouveau profil", "Profil existant", "Consultation anonyme"]
    )
    
    if profile_option == "Nouveau profil":
        with st.expander("📝 Créer un profil"):
            nom = st.text_input("Nom")
            prenom = st.text_input("Prénom")
            age = st.number_input("Âge", min_value=0, max_value=120, value=30)
            sexe = st.selectbox("Sexe", ["Homme", "Femme", "Autre"])
            telephone = st.text_input("Téléphone")
            email = st.text_input("Email")
            
            maladies = st.text_area("Maladies connues (séparées par des virgules)")
            allergies = st.text_area("Allergies (séparées par des virgules)")
            medicaments = st.text_area("Médicaments actuels (séparés par des virgules)")
            
            if st.button("Créer le profil"):
                profile_data = {
                    "nom": nom,
                    "prenom": prenom,
                    "age": age,
                    "sexe": sexe,
                    "telephone": telephone,
                    "email": email,
                    "maladies_connues": [m.strip() for m in maladies.split(",") if m.strip()],
                    "allergies": [a.strip() for a in allergies.split(",") if a.strip()],
                    "medicaments_actuels": [m.strip() for m in medicaments.split(",") if m.strip()]
                }
                
                profile_id = st.session_state.profile_api.create_profile(profile_data)
                st.session_state.current_profile = profile_id
                st.success(f"Profil créé ! ID: {profile_id}")
                st.rerun()
    
    elif profile_option == "Profil existant":
        profile_id = st.text_input("ID du profil")
        if st.button("Charger le profil"):
            profile = st.session_state.profile_api.get_profile(profile_id)
            if profile:
                st.session_state.current_profile = profile_id
                st.success(f"Profil chargé: {profile['prenom']} {profile['nom']}")
            else:
                st.error("Profil non trouvé")
    
    # Affichage du profil actuel
    if st.session_state.current_profile:
        profile = st.session_state.profile_api.get_profile(st.session_state.current_profile)
        if profile:
            st.success(f"👤 {profile['prenom']} {profile['nom']}")
            st.write(f"📧 {profile['email']}")
            
            if st.button("Voir l'historique"):
                st.session_state.show_history = True
    
    st.markdown("---")
    
    # Localisation
    st.header("📍 Localisation")
    user_location = st.text_input(
        "Votre ville/adresse",
        placeholder="Ex: Casablanca, Maroc"
    )

# Interface principale
tab1, tab2, tab3, tab4 = st.tabs(["💬 Consultation", "📊 Historique", "🏥 Urgences", "ℹ️ Informations"])

with tab1:
    st.header("💬 Consultation Médicale")
    
    # Zone de saisie des symptômes
    col1, col2 = st.columns([2, 1])
    
    with col1:
        user_input = st.text_area(
            "Décrivez vos symptômes ou posez votre question médicale",
            placeholder="Ex: J'ai mal à la tête et de la fièvre depuis ce matin...",
            height=120
        )
        
        # Boutons d'exemples rapides
        st.write("**Exemples rapides:**")
        example_cols = st.columns(3)
        
        with example_cols[0]:
            if st.button("🤒 Fièvre + Mal de tête"):
                user_input = "J'ai de la fièvre et mal à la tête"
        
        with example_cols[1]:
            if st.button("😷 Mal de gorge"):
                user_input = "J'ai mal à la gorge et j'ai du mal à avaler"
        
        with example_cols[2]:
            if st.button("💊 Info médicament"):
                user_input = "Quels sont les effets secondaires de l'ibuprofène?"
    
    with col2:
        st.markdown("**Options:**")
        include_location = st.checkbox("Inclure localisation", value=bool(user_location))
        save_consultation = st.checkbox("Sauvegarder dans le profil", value=bool(st.session_state.current_profile))
    
    # Traitement de la consultation
    if st.button("🔍 Analyser", type="primary") and user_input:
        with st.spinner("🧠 Analyse en cours..."):
            
            # Traitement avec l'orchestrateur
            location = user_location if include_location else None
            result = orchestrator.process_medical_query(user_input, location)
            
            # Générer la réponse textuelle
            response_text = orchestrator.generate_response_text(result)
            
            # Affichage des résultats
            st.markdown("### 📋 Résultats de l'analyse")
            
            # Niveau d'urgence
            if result["urgency_level"] == "urgent":
                st.markdown("""
                <div class="result-card emergency-card">
                    <h4>🚨 ATTENTION - Situation urgente détectée</h4>
                    <p>Il est recommandé de consulter rapidement un professionnel de santé.</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Réponse principale
            st.markdown(f"""
            <div class="result-card">
                {response_text.replace('\n', '<br>')}
            </div>
            """, unsafe_allow_html=True)
            
            # Détails par sections
            col1, col2 = st.columns(2)
            
            with col1:
                if result["possible_diseases"]:
                    st.subheader("🩺 Diagnostics possibles")
                    for disease in result["possible_diseases"]:
                        st.write(f"• **{disease['name']}** ({disease['probability']}%)")
                
                if result["recommended_medicines"]:
                    st.subheader("💊 Médicaments suggérés")
                    for medicine in result["recommended_medicines"]:
                        if isinstance(medicine, dict):
                            st.write(f"• **{medicine['name']}** - {medicine['dosage']}")
                        else:
                            st.write(f"• {medicine}")
            
            with col2:
                if result["care_advice"]:
                    st.subheader("🩹 Conseils de soins")
                    for advice in result["care_advice"]:
                        st.write(f"• {advice}")
                
                if result["nearby_hospitals"]:
                    st.subheader("🏥 Hôpitaux proches")
                    for hospital in result["nearby_hospitals"]:
                        st.write(f"• **{hospital['name']}** ({hospital['distance']} km)")
                
                if result["nearby_pharmacies"]:
                    st.subheader("💊 Pharmacies")
                    for pharmacy in result["nearby_pharmacies"]:
                        st.write(f"• **{pharmacy['name']}** - {pharmacy['status']}")
            
            # Sauvegarder la consultation
            if save_consultation and st.session_state.current_profile:
                consultation_data = {
                    "symptoms": result["symptoms_detected"],
                    "diagnosis": [d["name"] for d in result["possible_diseases"]],
                    "medicines": [m["name"] if isinstance(m, dict) else m for m in result["recommended_medicines"]],
                    "advice": result["care_advice"],
                    "urgency_level": result["urgency_level"]
                }
                
                st.session_state.profile_api.add_consultation(
                    st.session_state.current_profile, 
                    consultation_data
                )
                st.success("✅ Consultation sauvegardée dans votre profil")

with tab2:
    st.header("📊 Historique des Consultations")
    
    if st.session_state.current_profile:
        history = st.session_state.profile_api.get_consultation_history(st.session_state.current_profile)
        
        if history:
            for i, consultation in enumerate(history):
                date = datetime.fromisoformat(consultation["date"]).strftime("%d/%m/%Y %H:%M")
                
                with st.expander(f"📅 Consultation du {date}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Symptômes:**", ", ".join(consultation["symptoms"]))
                        st.write("**Diagnostic:**", ", ".join(consultation["diagnosis"]))
                    
                    with col2:
                        st.write("**Médicaments:**", ", ".join(consultation["medicines"]))
                        st.write("**Urgence:**", consultation["urgency_level"])
        else:
            st.info("Aucune consultation dans l'historique")
    else:
        st.warning("Veuillez créer ou charger un profil pour voir l'historique")

with tab3:
    st.header("🚨 Services d'Urgence")
    
    if user_location:
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏥 Hôpitaux d'urgence")
            if st.button("Localiser les urgences"):
                with st.spinner("Recherche en cours..."):
                    from api.hospitals_api import HospitalsAPI
                    hospitals_api = HospitalsAPI()
                    emergency_services = hospitals_api.find_emergency_services(user_location)
                    
                    for service in emergency_services:
                        st.markdown(f"""
                        **{service['name']}**
                        - 📍 {service['address']}
                        - 📞 {service.get('phone', 'Non disponible')}
                        - 🚗 {service['distance']} km
                        """)
        
        with col2:
            st.subheader("💊 Pharmacies de garde")
            if st.button("Pharmacies 24h/24"):
                with st.spinner("Recherche en cours..."):
                    from api.pharmacy_api import PharmacyAPI
                    pharmacy_api = PharmacyAPI()
                    night_pharmacies = pharmacy_api.find_night_pharmacies(user_location)
                    
                    for pharmacy in night_pharmacies:
                        st.markdown(f"""
                        **{pharmacy['name']}**
                        - 📍 {pharmacy['address']}
                        - 🕐 {pharmacy.get('status', 'Statut inconnu')}
                        - 🚗 {pharmacy['distance']} km
                        """)
    else:
        st.warning("Veuillez renseigner votre localisation dans la barre latérale")
    
    # Numéros d'urgence
    st.subheader("📞 Numéros d'urgence")
    st.markdown("""
    - **🚑 SAMU:** 15
    - **🚒 Pompiers:** 18
    - **👮 Police:** 17
    - **🆘 Urgences européennes:** 112
    - **☎️ Centre antipoison:** 01 40 05 48 48
    """)

with tab4:
    st.header("ℹ️ Informations Médicales")
    
    # Recherche de médicaments
    st.subheader("💊 Recherche de médicaments")
    medicine_name = st.text_input("Nom du médicament")
    
    if medicine_name and st.button("Rechercher"):
        from api.medicines_api import MedicinesAPI
        medicines_api = MedicinesAPI()
        medicine_info = medicines_api.get_medicine_details(medicine_name)
        
        st.markdown(f"""
        **{medicine_info['name']}**
        
        **Usage:** {medicine_info['usage']}
        
        **Dosage:** {medicine_info['dosage']}
        
        **Effets secondaires:** {medicine_info['side_effects']}
        """)
    
    # Conseils généraux
    st.subheader("🩹 Conseils de santé généraux")
    st.markdown("""
    - **Hydratation:** Buvez au moins 1,5L d'eau par jour
    - **Sommeil:** 7-9h de sommeil par nuit
    - **Exercice:** 30 minutes d'activité physique par jour
    - **Alimentation:** 5 fruits et légumes par jour
    - **Hygiène:** Lavez-vous les mains régulièrement
    - **Stress:** Pratiquez la relaxation et la méditation
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    🏥 <strong>Agent Médical IA</strong> - Pour votre santé et votre bien-être<br>
    ⚠️ <em>Ces informations sont indicatives. Consultez toujours un professionnel de santé.</em>
</div>
""", unsafe_allow_html=True)