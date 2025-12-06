"""
🗄️ Gestionnaire de Base de Données - PostgreSQL/Supabase
Configuration pour base de données cloud ou locale
"""

import os
import json
from typing import Dict, List, Optional
from datetime import datetime

# Configuration pour différents types de BDD
DATABASE_TYPE = os.getenv("DATABASE_TYPE", "local")  # local, postgresql, supabase

class DatabaseManager:
    def __init__(self):
        self.db_type = DATABASE_TYPE
        
        if self.db_type == "postgresql":
            self._init_postgresql()
        elif self.db_type == "supabase":
            self._init_supabase()
        else:
            self._init_local()
    
    def _init_local(self):
        """Initialisation base de données locale (JSON)"""
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        
        self.tables = {
            "patients": "data/patients.json",
            "consultations": "data/consultations.json",
            "medicines": "data/medicines.json",
            "hospitals": "data/hospitals.json",
            "pharmacies": "data/pharmacies.json"
        }
        
        # Créer les fichiers s'ils n'existent pas
        for table, filepath in self.tables.items():
            if not os.path.exists(filepath):
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump([], f)
    
    def _init_postgresql(self):
        """Initialisation PostgreSQL"""
        try:
            import psycopg2
            from psycopg2.extras import RealDictCursor
            
            self.conn = psycopg2.connect(
                host=os.getenv("DB_HOST", "localhost"),
                database=os.getenv("DB_NAME", "medical_agent"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", ""),
                port=os.getenv("DB_PORT", "5432")
            )
            self.cursor = self.conn.cursor(cursor_factory=RealDictCursor)
            self._create_tables()
            
        except ImportError:
            print("psycopg2 non installé. Utilisation de la base locale.")
            self._init_local()
        except Exception as e:
            print(f"Erreur PostgreSQL: {e}. Utilisation de la base locale.")
            self._init_local()
    
    def _init_supabase(self):
        """Initialisation Supabase"""
        try:
            from supabase import create_client, Client
            
            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_ANON_KEY")
            
            if not url or not key:
                raise Exception("Clés Supabase manquantes")
            
            self.supabase: Client = create_client(url, key)
            
        except ImportError:
            print("supabase-py non installé. Utilisation de la base locale.")
            self._init_local()
        except Exception as e:
            print(f"Erreur Supabase: {e}. Utilisation de la base locale.")
            self._init_local()
    
    def _create_tables(self):
        """Crée les tables PostgreSQL"""
        tables_sql = [
            """
            CREATE TABLE IF NOT EXISTS patients (
                id SERIAL PRIMARY KEY,
                profile_id VARCHAR(100) UNIQUE NOT NULL,
                nom VARCHAR(100),
                prenom VARCHAR(100),
                age INTEGER,
                sexe VARCHAR(10),
                telephone VARCHAR(20),
                email VARCHAR(100),
                maladies_connues TEXT[],
                allergies TEXT[],
                medicaments_actuels TEXT[],
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS consultations (
                id SERIAL PRIMARY KEY,
                patient_id VARCHAR(100) REFERENCES patients(profile_id),
                symptoms TEXT[],
                diagnosis TEXT[],
                medicines TEXT[],
                advice TEXT[],
                urgency_level VARCHAR(20),
                consultation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS medicines_cache (
                id SERIAL PRIMARY KEY,
                name VARCHAR(200),
                usage TEXT,
                side_effects TEXT,
                dosage TEXT,
                cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        
        for sql in tables_sql:
            try:
                self.cursor.execute(sql)
                self.conn.commit()
            except Exception as e:
                print(f"Erreur création table: {e}")
    
    # Méthodes CRUD génériques
    def insert_patient(self, patient_data: Dict) -> bool:
        """Insère un nouveau patient"""
        if self.db_type == "postgresql":
            return self._insert_patient_postgresql(patient_data)
        elif self.db_type == "supabase":
            return self._insert_patient_supabase(patient_data)
        else:
            return self._insert_patient_local(patient_data)
    
    def get_patient(self, profile_id: str) -> Optional[Dict]:
        """Récupère un patient par ID"""
        if self.db_type == "postgresql":
            return self._get_patient_postgresql(profile_id)
        elif self.db_type == "supabase":
            return self._get_patient_supabase(profile_id)
        else:
            return self._get_patient_local(profile_id)
    
    def insert_consultation(self, consultation_data: Dict) -> bool:
        """Insère une nouvelle consultation"""
        if self.db_type == "postgresql":
            return self._insert_consultation_postgresql(consultation_data)
        elif self.db_type == "supabase":
            return self._insert_consultation_supabase(consultation_data)
        else:
            return self._insert_consultation_local(consultation_data)
    
    # Implémentations PostgreSQL
    def _insert_patient_postgresql(self, data: Dict) -> bool:
        try:
            sql = """
            INSERT INTO patients (profile_id, nom, prenom, age, sexe, telephone, email, 
                                maladies_connues, allergies, medicaments_actuels)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(sql, (
                data["id"], data["nom"], data["prenom"], data["age"],
                data["sexe"], data["telephone"], data["email"],
                data["maladies_connues"], data["allergies"], data["medicaments_actuels"]
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Erreur insertion patient: {e}")
            return False
    
    def _get_patient_postgresql(self, profile_id: str) -> Optional[Dict]:
        try:
            sql = "SELECT * FROM patients WHERE profile_id = %s"
            self.cursor.execute(sql, (profile_id,))
            result = self.cursor.fetchone()
            return dict(result) if result else None
        except Exception as e:
            print(f"Erreur récupération patient: {e}")
            return None
    
    def _insert_consultation_postgresql(self, data: Dict) -> bool:
        try:
            sql = """
            INSERT INTO consultations (patient_id, symptoms, diagnosis, medicines, advice, urgency_level)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(sql, (
                data["patient_id"], data["symptoms"], data["diagnosis"],
                data["medicines"], data["advice"], data["urgency_level"]
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Erreur insertion consultation: {e}")
            return False
    
    # Implémentations Supabase
    def _insert_patient_supabase(self, data: Dict) -> bool:
        try:
            result = self.supabase.table("patients").insert(data).execute()
            return len(result.data) > 0
        except Exception as e:
            print(f"Erreur Supabase insertion: {e}")
            return False
    
    def _get_patient_supabase(self, profile_id: str) -> Optional[Dict]:
        try:
            result = self.supabase.table("patients").select("*").eq("profile_id", profile_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Erreur Supabase récupération: {e}")
            return None
    
    def _insert_consultation_supabase(self, data: Dict) -> bool:
        try:
            result = self.supabase.table("consultations").insert(data).execute()
            return len(result.data) > 0
        except Exception as e:
            print(f"Erreur Supabase consultation: {e}")
            return False
    
    # Implémentations locales (JSON)
    def _insert_patient_local(self, data: Dict) -> bool:
        try:
            patients = self._load_json("patients")
            patients.append(data)
            self._save_json("patients", patients)
            return True
        except Exception as e:
            print(f"Erreur insertion locale: {e}")
            return False
    
    def _get_patient_local(self, profile_id: str) -> Optional[Dict]:
        try:
            patients = self._load_json("patients")
            for patient in patients:
                if patient.get("id") == profile_id:
                    return patient
            return None
        except Exception as e:
            print(f"Erreur récupération locale: {e}")
            return None
    
    def _insert_consultation_local(self, data: Dict) -> bool:
        try:
            consultations = self._load_json("consultations")
            data["id"] = len(consultations) + 1
            data["date"] = datetime.now().isoformat()
            consultations.append(data)
            self._save_json("consultations", consultations)
            return True
        except Exception as e:
            print(f"Erreur consultation locale: {e}")
            return False
    
    def _load_json(self, table: str) -> List[Dict]:
        """Charge les données JSON"""
        filepath = self.tables.get(table, f"data/{table}.json")
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def _save_json(self, table: str, data: List[Dict]):
        """Sauvegarde les données JSON"""
        filepath = self.tables.get(table, f"data/{table}.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def close(self):
        """Ferme les connexions"""
        if hasattr(self, 'conn'):
            self.conn.close()

# Instance globale
db = DatabaseManager()