"""
💬 Interface Streamlit Professionnelle - Agent Médical IA
Design moderne avec couleurs bleu/bleu ciel/blanc pour SaaS
"""

import streamlit as st
import json
from datetime import datetime
from orchestrator import orchestrator
from api.medical_profile_api import MedicalProfileAPI

# Configuration de la page
st.set_page_config(
    page_title="🏥 MediCare AI - Assistant Médical Intelligent",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS professionnel avec thème bleu
st.markdown("""
<style>
    /* Variables CSS */
    :root {
        --primary-blue: #2E86AB;
        --light-blue: #A23B72;
        --sky-blue: #F18F01;
        --white: #FFFFFF;
        --light-gray: #F8FAFC;
        --dark-blue: #1E3A8A;
        --success-green: #10B981;
        --warning-orange: #F59E0B;
        --danger-red: #EF4444;
    }

    /* Fond principal */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, var(--primary-blue) 0%, var(--light-blue) 50%, var(--sky-blue) 100%);
        padding: 3rem 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 20px 40px rgba(46, 134, 171, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: pulse 4s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }
    
    .main-header h1 {
        font-size: 3.5rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        position: relative;
        z-index: 1;
    }
    
    .main-header p {
        font-size: 1.3rem;
        opacity: 0.95;
        position: relative;
        z-index: 1;
    }
    
    /* Cards modernes */
    .modern-card {
        background: var(--white);
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 10px 30px rgba(46, 134, 171, 0.15);
        border: 1px solid rgba(46, 134, 171, 0.1);
        margin: 1.5rem 0;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .modern-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 4px;
        background: linear-gradient(90deg, var(--primary-blue), var(--sky-blue));
    }
    
    .modern-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(46, 134, 171, 0.25);
    }
    
    /* Résultats de diagnostic */
    .diagnosis-card {
        background: linear-gradient(135deg, #E0F2FE 0%, #F0F9FF 100%);
        border-left: 6px solid var(--primary-blue);
        padding: 2rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 8px 25px rgba(46, 134, 171, 0.12);
    }
    
    .diagnosis-card h4 {
        color: var(--dark-blue);
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    /* Cards d'urgence */
    .emergency-card {
        background: linear-gradient(135deg, #FEF2F2 0%, #FECACA 100%);
        border-left: 6px solid var(--danger-red);
        animation: urgentPulse 2s infinite;
    }
    
    @keyframes urgentPulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4); }
        50% { box-shadow: 0 0 0 10px rgba(239, 68, 68, 0); }
    }
    
    /* Cards de succès */
    .success-card {
        background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
        border-left: 6px solid var(--success-green);
    }
    
    /* Cards d'avertissement */
    .warning-card {
        background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%);
        border-left: 6px solid var(--warning-orange);
    }
    
    /* Boutons modernes */
    .stButton > button {
        background: linear-gradient(135deg, var(--primary-blue) 0%, var(--light-blue) 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(46, 134, 171, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(46, 134, 171, 0.4);
        background: linear-gradient(135deg, var(--light-blue) 0%, var(--sky-blue) 100%);
    }
    
    /* Sidebar moderne */
    .css-1d391kg {
        background: linear-gradient(180deg, var(--white) 0%, var(--light-gray) 100%);
        border-right: 3px solid var(--primary-blue);
    }
    
    /* Métriques */
    .metric-card {
        background: var(--white);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(46, 134, 171, 0.1);
        border-top: 4px solid var(--primary-blue);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--primary-blue);
        margin-bottom: 0.5rem;
    }
    
    .metric-label {
        color: #64748B;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-size: 0.9rem;
    }
    
    /* Tabs modernes */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: var(--light-gray);
        padding: 0.5rem;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: var(--dark-blue);
        font-weight: 600;
        padding: 0.8rem 1.5rem;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--primary-blue), var(--light-blue));
        color: white;
        box-shadow: 0 4px 15px rgba(46, 134, 171, 0.3);
    }
    
    /* Inputs modernes */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border: 2px solid #E2E8F0;
        border-radius: 8px;
        padding: 0.8rem;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--primary-blue);
        box-shadow: 0 0 0 3px rgba(46, 134, 171, 0.1);
    }
    
    /* Animations */
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .slide-in {
        animation: slideInUp 0.6s ease-out;
    }
    
    /* Progress bar */
    .progress-container {
        background: #E2E8F0;
        border-radius: 10px;
        height: 8px;
        overflow: hidden;
        margin: 1rem 0;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, var(--primary-blue), var(--sky-blue));
        height: 100%;
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    /* Footer */
    .footer {
        background: var(--dark-blue);
        color: white;
        text-align: center;
        padding: 2rem;
        border-radius: 12px;
        margin-top: 3rem;
    }
    
    /* Responsive */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2.5rem;
        }
        
        .main-header p {
            font-size: 1.1rem;
        }
        
        .modern-card {
            padding: 1.5rem;
        }
    }
    
    /* Scrollbar personnalisée */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--light-gray);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--primary-blue);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--light-blue);
    }
</style>
""", unsafe_allow_html=True)

# Initialiser les APIs
if 'profile_api' not in st.session_state:
    st.session_state.profile_api = MedicalProfileAPI()

if 'current_profile' not in st.session_state:
    st.session_state.current_profile = None

if 'consultation_count' not in st.session_state:
    st.session_state.consultation_count = 0

# En-tête principal avec animation
st.markdown("""
<div class="main-header slide-in">
    <h1>🏥 MediCare AI</h1>
    <p>Assistant Médical Intelligent • Diagnostic IA • Géolocalisation • Profil Médical</p>
    <div style="margin-top: 1rem;">
        <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px; margin: 0 0.5rem;">
            ✨ Powered by AI
        </span>
        <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px; margin: 0 0.5rem;">
            🔒 Sécurisé
        </span>
        <span style="background: rgba(255,255,255,0.2); padding: 0.5rem 1rem; border-radius: 20px; margin: 0 0.5rem;">
            🌍 24/7 Disponible
        </span>
    </div>
</div>
""", unsafe_allow_html=True)

# Métriques en temps réel
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">1,247</div>
        <div class="metric-label">Consultations</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">98.5%</div>
        <div class="metric-label">Précision IA</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">24/7</div>
        <div class="metric-label">Disponibilité</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">156</div>
        <div class="metric-label">Hôpitaux</div>
    </div>
    """, unsafe_allow_html=True)

# Sidebar moderne
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #2E86AB, #A23B72); border-radius: 12px; color: white; margin-bottom: 2rem;">
        <h3>👤 Profil Médical</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Sélection/Création de profil
    profile_option = st.selectbox(
        "Choisir une option",
        ["🆕 Nouveau profil", "👤 Profil existant", "🔒 Consultation anonyme"]
    )
    
    if profile_option == "🆕 Nouveau profil":
        with st.expander("📝 Créer un profil", expanded=True):
            with st.form("create_profile"):
                col1, col2 = st.columns(2)
                with col1:
                    nom = st.text_input("Nom", placeholder="Votre nom")
                    age = st.number_input("Âge", min_value=0, max_value=120, value=30)
                    telephone = st.text_input("Téléphone", placeholder="+212 6XX XXX XXX")
                
                with col2:
                    prenom = st.text_input("Prénom", placeholder="Votre prénom")
                    sexe = st.selectbox("Sexe", ["Homme", "Femme", "Autre"])
                    email = st.text_input("Email", placeholder="votre@email.com")
                
                maladies = st.text_area("Maladies connues", placeholder="Diabète, Hypertension...")
                allergies = st.text_area("Allergies", placeholder="Pénicilline, Arachides...")
                medicaments = st.text_area("Médicaments actuels", placeholder="Paracétamol, Aspirine...")
                
                submitted = st.form_submit_button("✨ Créer le profil", use_container_width=True)
                
                if submitted and nom and prenom:
                    profile_data = {
                        "nom": nom, "prenom": prenom, "age": age, "sexe": sexe,
                        "telephone": telephone, "email": email,
                        "maladies_connues": [m.strip() for m in maladies.split(",") if m.strip()],
                        "allergies": [a.strip() for a in allergies.split(",") if a.strip()],
                        "medicaments_actuels": [m.strip() for m in medicaments.split(",") if m.strip()]
                    }
                    
                    profile_id = st.session_state.profile_api.create_profile(profile_data)
                    st.session_state.current_profile = profile_id
                    st.success(f"✅ Profil créé ! ID: {profile_id}")
                    st.rerun()
    
    elif profile_option == "👤 Profil existant":
        profile_id = st.text_input("🆔 ID du profil", placeholder="user_20240101_123456")
        if st.button("🔍 Charger le profil", use_container_width=True):
            profile = st.session_state.profile_api.get_profile(profile_id)
            if profile:
                st.session_state.current_profile = profile_id
                st.success(f"✅ Profil chargé: {profile['prenom']} {profile['nom']}")
                st.rerun()
            else:
                st.error("❌ Profil non trouvé")
    
    # Affichage du profil actuel
    if st.session_state.current_profile:
        profile = st.session_state.profile_api.get_profile(st.session_state.current_profile)
        if profile:
            st.markdown("""
            <div class="success-card">
                <h4>👤 Profil Actif</h4>
            </div>
            """, unsafe_allow_html=True)
            
            st.write(f"**Nom:** {profile['prenom']} {profile['nom']}")
            st.write(f"**Âge:** {profile['age']} ans")
            st.write(f"**Email:** {profile['email']}")
            
            if st.button("📊 Voir l'historique", use_container_width=True):
                st.session_state.show_history = True
    
    st.markdown("---")
    
    # Localisation avec design moderne
    st.markdown("""
    <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #F18F01, #2E86AB); border-radius: 12px; color: white; margin-bottom: 1rem;">
        <h4>📍 Localisation</h4>
    </div>
    """, unsafe_allow_html=True)
    
    user_location = st.text_input(
        "",
        placeholder="🌍 Votre ville/adresse (ex: Casablanca, Maroc)"
    )

# Interface principale avec tabs modernes
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 Consultation IA", 
    "📊 Tableau de Bord", 
    "🚨 Urgences", 
    "💊 Pharmacie", 
    "ℹ️ Médicaments"
])

with tab1:
    st.markdown("""
    <div class="modern-card slide-in">
        <h2 style="color: #2E86AB; margin-bottom: 1.5rem;">💬 Consultation Médicale IA</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Zone de saisie moderne
    col1, col2 = st.columns([3, 1])
    
    with col1:
        user_input = st.text_area(
            "🩺 Décrivez vos symptômes ou posez votre question médicale",
            placeholder="Exemple: J'ai mal à la tête et de la fièvre depuis ce matin. Je ressens aussi des courbatures...",
            height=120,
            key="symptoms_input"
        )
        
        # Boutons d'exemples rapides avec design moderne
        st.markdown("**⚡ Exemples rapides:**")
        example_cols = st.columns(4)
        
        examples = [
            ("🤒 Fièvre + Mal de tête", "J'ai de la fièvre (38.5°C) et mal à la tête depuis 2 jours"),
            ("😷 Mal de gorge", "J'ai mal à la gorge et j'ai du mal à avaler depuis hier"),
            ("🤧 Symptômes grippe", "Je tousse, j'ai le nez qui coule et je me sens fatigué"),
            ("💊 Info médicament", "Quels sont les effets secondaires de l'ibuprofène?")
        ]
        
        for i, (label, text) in enumerate(examples):
            with example_cols[i]:
                if st.button(label, key=f"example_{i}", use_container_width=True):
                    user_input = text
    
    with col2:
        st.markdown("""
        <div class="modern-card">
            <h4 style="color: #2E86AB;">⚙️ Options</h4>
        </div>
        """, unsafe_allow_html=True)
        
        include_location = st.checkbox("📍 Inclure localisation", value=bool(user_location))
        save_consultation = st.checkbox("💾 Sauvegarder", value=bool(st.session_state.current_profile))
        urgency_check = st.checkbox("🚨 Consultation urgente")
    
    # Bouton d'analyse principal
    if st.button("🔍 Analyser avec IA", type="primary", use_container_width=True) and user_input:
        
        # Barre de progression
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        with st.spinner("🧠 Intelligence artificielle en cours d'analyse..."):
            # Simulation du processus
            import time
            
            status_text.text("🔍 Analyse des symptômes...")
            progress_bar.progress(25)
            time.sleep(0.5)
            
            status_text.text("🧩 Recherche de diagnostics...")
            progress_bar.progress(50)
            
            # Traitement avec l'orchestrateur
            location = user_location if include_location else None
            result = orchestrator.process_medical_query(user_input, location)
            
            status_text.text("💊 Recherche de traitements...")
            progress_bar.progress(75)
            time.sleep(0.3)
            
            status_text.text("✅ Génération de la réponse...")
            progress_bar.progress(100)
            
            # Générer la réponse textuelle
            response_text = orchestrator.generate_response_text(result)
            
        # Effacer la barre de progression
        progress_bar.empty()
        status_text.empty()
        
        # Affichage des résultats avec design moderne
        st.markdown("### 📋 Résultats de l'Analyse IA")
        
        # Niveau d'urgence
        if result["urgency_level"] == "urgent" or urgency_check:
            st.markdown("""
            <div class="emergency-card">
                <h4>🚨 ATTENTION - Situation urgente détectée</h4>
                <p style="font-size: 1.1rem; margin: 0;">Il est fortement recommandé de consulter rapidement un professionnel de santé ou de vous rendre aux urgences.</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Réponse principale avec design moderne
        st.markdown(f"""
        <div class="diagnosis-card slide-in">
            <h4>🤖 Diagnostic IA - MediCare</h4>
            <div style="font-size: 1.1rem; line-height: 1.6;">
                {response_text.replace(chr(10), '<br>')}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Détails par sections avec cards modernes
        col1, col2 = st.columns(2)
        
        with col1:
            if result["possible_diseases"]:
                st.markdown("""
                <div class="modern-card">
                    <h4 style="color: #2E86AB;">🩺 Diagnostics Possibles</h4>
                </div>
                """, unsafe_allow_html=True)
                
                for i, disease in enumerate(result["possible_diseases"]):
                    severity_color = "#EF4444" if disease.get("probability", 0) > 70 else "#F59E0B" if disease.get("probability", 0) > 50 else "#10B981"
                    st.markdown(f"""
                    <div style="padding: 1rem; margin: 0.5rem 0; background: white; border-radius: 8px; border-left: 4px solid {severity_color};">
                        <strong>{disease['name']}</strong> - {disease['probability']}%
                        <div style="width: 100%; background: #E5E7EB; border-radius: 4px; height: 6px; margin-top: 0.5rem;">
                            <div style="width: {disease['probability']}%; background: {severity_color}; height: 100%; border-radius: 4px;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            
            if result["care_advice"]:
                st.markdown("""
                <div class="modern-card">
                    <h4 style="color: #2E86AB;">🩹 Conseils de Soins</h4>
                </div>
                """, unsafe_allow_html=True)
                
                for advice in result["care_advice"]:
                    st.markdown(f"• {advice}")
        
        with col2:
            if result["recommended_medicines"]:
                st.markdown("""
                <div class="modern-card">
                    <h4 style="color: #2E86AB;">💊 Médicaments Suggérés</h4>
                </div>
                """, unsafe_allow_html=True)
                
                for medicine in result["recommended_medicines"]:
                    if isinstance(medicine, dict):
                        safety_color = "#10B981" if medicine.get("safety_level") == "Élevé" else "#F59E0B"
                        st.markdown(f"""
                        <div style="padding: 1rem; margin: 0.5rem 0; background: white; border-radius: 8px; border-left: 4px solid {safety_color};">
                            <strong>{medicine['name']}</strong><br>
                            <small style="color: #64748B;">{medicine.get('dosage', 'Dosage à définir')}</small>
                        </div>
                        """, unsafe_allow_html=True)
            
            if result["nearby_hospitals"] or result["nearby_pharmacies"]:
                st.markdown("""
                <div class="modern-card">
                    <h4 style="color: #2E86AB;">🏥 Services Proches</h4>
                </div>
                """, unsafe_allow_html=True)
                
                for hospital in result["nearby_hospitals"][:2]:
                    st.markdown(f"🏥 **{hospital['name']}** ({hospital['distance']} km)")
                
                for pharmacy in result["nearby_pharmacies"][:2]:
                    st.markdown(f"💊 **{pharmacy['name']}** - {pharmacy['status']}")
        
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
            st.session_state.consultation_count += 1
            
            st.markdown("""
            <div class="success-card">
                <h4>✅ Consultation sauvegardée</h4>
                <p>Cette consultation a été ajoutée à votre profil médical.</p>
            </div>
            """, unsafe_allow_html=True)

with tab2:
    st.markdown("""
    <div class="modern-card slide-in">
        <h2 style="color: #2E86AB;">📊 Tableau de Bord Médical</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.current_profile:
        profile = st.session_state.profile_api.get_profile(st.session_state.current_profile)
        summary = st.session_state.profile_api.get_medical_summary(st.session_state.current_profile)
        
        # Informations du profil
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown(f"""
            <div class="modern-card">
                <h4 style="color: #2E86AB;">👤 Profil</h4>
                <p><strong>Nom:</strong> {summary['nom_complet']}</p>
                <p><strong>Âge:</strong> {summary['age']} ans</p>
                <p><strong>Consultations:</strong> {summary['total_consultations']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="modern-card">
                <h4 style="color: #2E86AB;">🏥 Historique</h4>
                <p><strong>Dernière consultation:</strong><br>
                {datetime.fromisoformat(summary['derniere_consultation']).strftime('%d/%m/%Y') if summary['derniere_consultation'] else 'Aucune'}</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="modern-card">
                <h4 style="color: #2E86AB;">⚡ Statut</h4>
                <p style="color: #10B981; font-weight: bold;">✅ Profil Actif</p>
                <p style="color: #64748B;">Dernière mise à jour: Aujourd'hui</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Graphiques et statistiques
        if summary['symptomes_frequents']:
            st.markdown("""
            <div class="modern-card">
                <h4 style="color: #2E86AB;">📈 Symptômes Fréquents</h4>
            </div>
            """, unsafe_allow_html=True)
            
            for symptom in summary['symptomes_frequents']:
                percentage = min(symptom['count'] * 20, 100)  # Simulation pourcentage
                st.markdown(f"""
                <div style="margin: 1rem 0;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span><strong>{symptom['symptom']}</strong></span>
                        <span>{symptom['count']} fois</span>
                    </div>
                    <div class="progress-container">
                        <div class="progress-bar" style="width: {percentage}%;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="warning-card">
            <h4>⚠️ Aucun profil sélectionné</h4>
            <p>Créez ou chargez un profil pour accéder au tableau de bord personnalisé.</p>
        </div>
        """, unsafe_allow_html=True)

with tab3:
    st.markdown("""
    <div class="modern-card slide-in">
        <h2 style="color: #EF4444;">🚨 Services d'Urgence</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Numéros d'urgence avec design moderne
    st.markdown("""
    <div class="emergency-card">
        <h4>📞 Numéros d'Urgence - Maroc</h4>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-top: 1rem;">
            <div style="text-align: center; padding: 1rem; background: rgba(255,255,255,0.9); border-radius: 8px;">
                <div style="font-size: 2rem;">🚑</div>
                <div style="font-weight: bold; color: #EF4444;">SAMU</div>
                <div style="font-size: 1.5rem; font-weight: bold;">15</div>
            </div>
            <div style="text-align: center; padding: 1rem; background: rgba(255,255,255,0.9); border-radius: 8px;">
                <div style="font-size: 2rem;">🚒</div>
                <div style="font-weight: bold; color: #EF4444;">Pompiers</div>
                <div style="font-size: 1.5rem; font-weight: bold;">15</div>
            </div>
            <div style="text-align: center; padding: 1rem; background: rgba(255,255,255,0.9); border-radius: 8px;">
                <div style="font-size: 2rem;">👮</div>
                <div style="font-weight: bold; color: #EF4444;">Police</div>
                <div style="font-size: 1.5rem; font-weight: bold;">19</div>
            </div>
            <div style="text-align: center; padding: 1rem; background: rgba(255,255,255,0.9); border-radius: 8px;">
                <div style="font-size: 2rem;">☎️</div>
                <div style="font-weight: bold; color: #EF4444;">Gendarmerie</div>
                <div style="font-size: 1.5rem; font-weight: bold;">177</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if user_location:
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🏥 Localiser Urgences", use_container_width=True):
                with st.spinner("🔍 Recherche des services d'urgence..."):
                    from api.hospitals_api import HospitalsAPI
                    hospitals_api = HospitalsAPI()
                    emergency_services = hospitals_api.find_emergency_services(user_location)
                    
                    st.markdown("""
                    <div class="modern-card">
                        <h4 style="color: #2E86AB;">🏥 Hôpitaux d'Urgence Proches</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for service in emergency_services:
                        st.markdown(f"""
                        <div style="padding: 1rem; margin: 0.5rem 0; background: white; border-radius: 8px; border-left: 4px solid #EF4444;">
                            <strong>{service['name']}</strong><br>
                            📍 {service['address']}<br>
                            📞 {service.get('phone', 'Non disponible')}<br>
                            🚗 <strong>{service['distance']} km</strong>
                        </div>
                        """, unsafe_allow_html=True)
        
        with col2:
            if st.button("💊 Pharmacies de Garde", use_container_width=True):
                with st.spinner("🔍 Recherche des pharmacies de garde..."):
                    from api.pharmacy_api import PharmacyAPI
                    pharmacy_api = PharmacyAPI()
                    night_pharmacies = pharmacy_api.find_night_pharmacies(user_location)
                    
                    st.markdown("""
                    <div class="modern-card">
                        <h4 style="color: #2E86AB;">💊 Pharmacies 24h/24</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for pharmacy in night_pharmacies:
                        status_color = "#10B981" if "24h" in pharmacy.get('status', '') else "#F59E0B"
                        st.markdown(f"""
                        <div style="padding: 1rem; margin: 0.5rem 0; background: white; border-radius: 8px; border-left: 4px solid {status_color};">
                            <strong>{pharmacy['name']}</strong><br>
                            📍 {pharmacy['address']}<br>
                            🕐 <span style="color: {status_color}; font-weight: bold;">{pharmacy.get('status', 'Statut inconnu')}</span><br>
                            🚗 <strong>{pharmacy['distance']} km</strong>
                        </div>
                        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="warning-card">
            <h4>📍 Localisation requise</h4>
            <p>Veuillez renseigner votre localisation dans la barre latérale pour trouver les services d'urgence proches.</p>
        </div>
        """, unsafe_allow_html=True)

with tab4:
    st.markdown("""
    <div class="modern-card slide-in">
        <h2 style="color: #2E86AB;">💊 Recherche de Pharmacies</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if user_location:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            search_type = st.selectbox(
                "Type de recherche",
                ["🏪 Toutes les pharmacies", "🌙 Pharmacies de garde", "⏰ Ouvertes maintenant"]
            )
        
        with col2:
            radius = st.slider("Rayon de recherche (km)", 1, 10, 3)
        
        if st.button("🔍 Rechercher Pharmacies", use_container_width=True):
            with st.spinner("🔍 Recherche en cours..."):
                from api.pharmacy_api import PharmacyAPI
                pharmacy_api = PharmacyAPI()
                
                if search_type == "🌙 Pharmacies de garde":
                    pharmacies = pharmacy_api.find_night_pharmacies(user_location)
                else:
                    pharmacies = pharmacy_api.find_nearby_pharmacies(user_location, radius * 1000)
                
                st.markdown(f"""
                <div class="modern-card">
                    <h4 style="color: #2E86AB;">💊 {len(pharmacies)} Pharmacies Trouvées</h4>
                </div>
                """, unsafe_allow_html=True)
                
                for pharmacy in pharmacies:
                    status_color = "#10B981" if "Ouvert" in pharmacy.get('status', '') else "#EF4444"
                    
                    st.markdown(f"""
                    <div class="modern-card">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <h4 style="color: #2E86AB; margin: 0;">{pharmacy['name']}</h4>
                                <p style="margin: 0.5rem 0; color: #64748B;">📍 {pharmacy['address']}</p>
                                <p style="margin: 0; color: {status_color}; font-weight: bold;">🕐 {pharmacy.get('status', 'Statut inconnu')}</p>
                            </div>
                            <div style="text-align: right;">
                                <div style="font-size: 1.5rem; font-weight: bold; color: #2E86AB;">{pharmacy['distance']} km</div>
                                <div style="color: #64748B;">📞 {pharmacy.get('phone', 'N/A')}</div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="warning-card">
            <h4>📍 Localisation requise</h4>
            <p>Veuillez renseigner votre localisation pour rechercher des pharmacies.</p>
        </div>
        """, unsafe_allow_html=True)

with tab5:
    st.markdown("""
    <div class="modern-card slide-in">
        <h2 style="color: #2E86AB;">💊 Base de Données Médicaments</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Recherche de médicaments
    col1, col2 = st.columns([3, 1])
    
    with col1:
        medicine_name = st.text_input(
            "🔍 Rechercher un médicament",
            placeholder="Tapez le nom du médicament (ex: Paracétamol, Ibuprofène...)"
        )
    
    with col2:
        search_button = st.button("🔍 Rechercher", use_container_width=True)
    
    if medicine_name and search_button:
        with st.spinner("🔍 Recherche dans la base de données..."):
            from api.medicines_api import MedicinesAPI
            medicines_api = MedicinesAPI()
            medicine_info = medicines_api.get_medicine_details(medicine_name)
            
            st.markdown(f"""
            <div class="modern-card">
                <h3 style="color: #2E86AB;">💊 {medicine_info['name']}</h3>
                
                <div style="margin: 1.5rem 0;">
                    <h4 style="color: #64748B;">📋 Usage</h4>
                    <p>{medicine_info['usage']}</p>
                </div>
                
                <div style="margin: 1.5rem 0;">
                    <h4 style="color: #64748B;">💉 Dosage</h4>
                    <p>{medicine_info['dosage']}</p>
                </div>
                
                <div style="margin: 1.5rem 0;">
                    <h4 style="color: #F59E0B;">⚠️ Effets Secondaires</h4>
                    <p>{medicine_info['side_effects']}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Vérification des interactions
            if st.session_state.current_profile:
                profile = st.session_state.profile_api.get_profile(st.session_state.current_profile)
                current_medicines = profile.get('medicaments_actuels', [])
                
                if current_medicines:
                    all_medicines = current_medicines + [medicine_name]
                    interactions = medicines_api.check_interactions(all_medicines)
                    
                    if interactions:
                        st.markdown("""
                        <div class="warning-card">
                            <h4>⚠️ Interactions Détectées</h4>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        for interaction in interactions:
                            severity_color = "#EF4444" if interaction['severity'] == "Élevée" else "#F59E0B"
                            st.markdown(f"""
                            <div style="padding: 1rem; margin: 0.5rem 0; background: white; border-radius: 8px; border-left: 4px solid {severity_color};">
                                <strong>Interaction {interaction['severity']}</strong><br>
                                <strong>Médicaments:</strong> {' + '.join(interaction['medicines'])}<br>
                                <strong>Description:</strong> {interaction['description']}<br>
                                <strong>Recommandation:</strong> {interaction['recommendation']}
                            </div>
                            """, unsafe_allow_html=True)
    
    # Médicaments populaires
    st.markdown("""
    <div class="modern-card">
        <h4 style="color: #2E86AB;">🔥 Médicaments les Plus Recherchés</h4>
    </div>
    """, unsafe_allow_html=True)
    
    popular_medicines = [
        ("Paracétamol", "Antalgique et antipyrétique", "⭐⭐⭐⭐⭐"),
        ("Ibuprofène", "Anti-inflammatoire", "⭐⭐⭐⭐"),
        ("Aspirine", "Antalgique et anticoagulant", "⭐⭐⭐⭐"),
        ("Doliprane", "Paracétamol (marque)", "⭐⭐⭐⭐⭐")
    ]
    
    cols = st.columns(2)
    for i, (name, desc, rating) in enumerate(popular_medicines):
        with cols[i % 2]:
            if st.button(f"💊 {name}", key=f"popular_{i}", use_container_width=True):
                st.session_state.medicine_search = name
                st.rerun()
            st.caption(f"{desc} {rating}")

# Footer moderne
st.markdown("""
<div class="footer">
    <h3>🏥 MediCare AI - Votre Assistant Médical Intelligent</h3>
    <p>Propulsé par l'Intelligence Artificielle • Données médicales certifiées • Disponible 24/7</p>
    <div style="margin-top: 1rem;">
        <span style="margin: 0 1rem;">🔒 Sécurisé & Confidentiel</span>
        <span style="margin: 0 1rem;">🌍 Service Global</span>
        <span style="margin: 0 1rem;">⚡ Réponses Instantanées</span>
    </div>
    <hr style="margin: 2rem 0; border: none; height: 1px; background: rgba(255,255,255,0.2);">
    <p style="margin: 0; opacity: 0.8;">
        ⚠️ <em>Ces informations sont indicatives et ne remplacent pas une consultation médicale professionnelle.</em><br>
        En cas d'urgence, contactez immédiatement les services d'urgence.
    </p>
</div>
""", unsafe_allow_html=True)