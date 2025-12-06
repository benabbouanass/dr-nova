"""
🏥 MediCare AI - Application Flask Professionnelle
Interface web moderne avec HTML/CSS/JS avancé
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json
import os
from datetime import datetime
from orchestrator import orchestrator
from api.medical_profile_api import MedicalProfileAPI

# Configuration Flask
app = Flask(__name__)
app.secret_key = 'medicare_ai_secret_key_2024'
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Initialiser les APIs
profile_api = MedicalProfileAPI()

@app.route('/')
def index():
    """Page d'accueil principale"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Tableau de bord utilisateur"""
    if 'current_profile' not in session:
        return redirect(url_for('index'))
    
    profile = profile_api.get_profile(session['current_profile'])
    summary = profile_api.get_medical_summary(session['current_profile'])
    
    return render_template('dashboard.html', profile=profile, summary=summary)

@app.route('/consultation')
def consultation():
    """Page de consultation médicale"""
    return render_template('consultation.html')

@app.route('/urgences')
def urgences():
    """Page des services d'urgence"""
    return render_template('urgences.html')

@app.route('/pharmacies')
def pharmacies():
    """Page de recherche de pharmacies"""
    return render_template('pharmacies.html')

@app.route('/medicaments')
def medicaments():
    """Page d'information sur les médicaments"""
    return render_template('medicaments.html')

# API Routes
@app.route('/api/consultation', methods=['POST'])
def api_consultation():
    """API pour traiter une consultation médicale"""
    try:
        data = request.get_json()
        user_input = data.get('symptoms', '')
        location = data.get('location', '')
        save_consultation = data.get('save_consultation', False)
        
        if not user_input:
            return jsonify({'error': 'Symptômes requis'}), 400
        
        # Traitement avec l'orchestrateur
        result = orchestrator.process_medical_query(user_input, location if location else None)
        response_text = orchestrator.generate_response_text(result)
        
        # Sauvegarder si demandé
        if save_consultation and 'current_profile' in session:
            consultation_data = {
                "symptoms": result["symptoms_detected"],
                "diagnosis": [d["name"] for d in result["possible_diseases"]],
                "medicines": [m["name"] if isinstance(m, dict) else m for m in result["recommended_medicines"]],
                "advice": result["care_advice"],
                "urgency_level": result["urgency_level"]
            }
            
            profile_api.add_consultation(session['current_profile'], consultation_data)
        
        return jsonify({
            'success': True,
            'result': result,
            'response_text': response_text
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/profile/create', methods=['POST'])
def api_create_profile():
    """API pour créer un profil utilisateur"""
    try:
        data = request.get_json()
        
        profile_data = {
            "nom": data.get("nom", ""),
            "prenom": data.get("prenom", ""),
            "age": data.get("age", 0),
            "sexe": data.get("sexe", ""),
            "telephone": data.get("telephone", ""),
            "email": data.get("email", ""),
            "maladies_connues": data.get("maladies_connues", []),
            "allergies": data.get("allergies", []),
            "medicaments_actuels": data.get("medicaments_actuels", [])
        }
        
        profile_id = profile_api.create_profile(profile_data)
        session['current_profile'] = profile_id
        
        return jsonify({
            'success': True,
            'profile_id': profile_id,
            'message': 'Profil créé avec succès'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/profile/load', methods=['POST'])
def api_load_profile():
    """API pour charger un profil existant"""
    try:
        data = request.get_json()
        profile_id = data.get('profile_id', '')
        
        profile = profile_api.get_profile(profile_id)
        if profile:
            session['current_profile'] = profile_id
            return jsonify({
                'success': True,
                'profile': profile,
                'message': f'Profil chargé: {profile["prenom"]} {profile["nom"]}'
            })
        else:
            return jsonify({'error': 'Profil non trouvé'}), 404
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hospitals', methods=['POST'])
def api_hospitals():
    """API pour rechercher des hôpitaux"""
    try:
        data = request.get_json()
        location = data.get('location', '')
        
        if not location:
            return jsonify({'error': 'Localisation requise'}), 400
        
        from api.hospitals_api import HospitalsAPI
        hospitals_api = HospitalsAPI()
        hospitals = hospitals_api.find_nearby_hospitals(location)
        
        return jsonify({
            'success': True,
            'hospitals': hospitals
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/pharmacies', methods=['POST'])
def api_pharmacies():
    """API pour rechercher des pharmacies"""
    try:
        data = request.get_json()
        location = data.get('location', '')
        search_type = data.get('search_type', 'all')
        
        if not location:
            return jsonify({'error': 'Localisation requise'}), 400
        
        from api.pharmacy_api import PharmacyAPI
        pharmacy_api = PharmacyAPI()
        
        if search_type == 'night':
            pharmacies = pharmacy_api.find_night_pharmacies(location)
        else:
            pharmacies = pharmacy_api.find_nearby_pharmacies(location)
        
        return jsonify({
            'success': True,
            'pharmacies': pharmacies
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/medicine', methods=['POST'])
def api_medicine():
    """API pour rechercher des informations sur un médicament"""
    try:
        data = request.get_json()
        medicine_name = data.get('medicine_name', '')
        
        if not medicine_name:
            return jsonify({'error': 'Nom du médicament requis'}), 400
        
        from api.medicines_api import MedicinesAPI
        medicines_api = MedicinesAPI()
        medicine_info = medicines_api.get_medicine_details(medicine_name)
        
        # Vérifier les interactions si profil connecté
        interactions = []
        if 'current_profile' in session:
            profile = profile_api.get_profile(session['current_profile'])
            current_medicines = profile.get('medicaments_actuels', [])
            
            if current_medicines:
                all_medicines = current_medicines + [medicine_name]
                interactions = medicines_api.check_interactions(all_medicines)
        
        return jsonify({
            'success': True,
            'medicine': medicine_info,
            'interactions': interactions
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/profile/current')
def api_current_profile():
    """API pour obtenir le profil actuel"""
    if 'current_profile' in session:
        profile = profile_api.get_profile(session['current_profile'])
        return jsonify({
            'success': True,
            'profile': profile
        })
    else:
        return jsonify({
            'success': False,
            'message': 'Aucun profil connecté'
        })

@app.route('/logout')
def logout():
    """Déconnexion utilisateur"""
    session.pop('current_profile', None)
    return redirect(url_for('index'))

# Filtres Jinja2 personnalisés
@app.template_filter('datetime_format')
def datetime_format(value):
    """Formate une date ISO en format lisible"""
    if value:
        dt = datetime.fromisoformat(value)
        return dt.strftime('%d/%m/%Y %H:%M')
    return 'N/A'

# Gestionnaire d'erreurs
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Créer les dossiers nécessaires
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/img', exist_ok=True)
    
    # Lancement en mode développement (sans rechargement automatique pour éviter les conflits)
    app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)