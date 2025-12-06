/**
 * MediCare AI - JavaScript Principal
 * Fonctionnalités communes et utilitaires
 */

// Configuration globale
const MediCareAI = {
    apiBaseUrl: '',
    currentProfile: null,
    
    // Initialisation
    init() {
        this.loadCurrentProfile();
        this.setupEventListeners();
        this.initializeAnimations();
    },
    
    // Chargement du profil actuel
    async loadCurrentProfile() {
        try {
            const response = await axios.get('/api/profile/current');
            if (response.data.success) {
                this.currentProfile = response.data.profile;
                this.updateProfileUI();
            }
        } catch (error) {
            console.log('Aucun profil connecté');
        }
    },
    
    // Mise à jour de l'interface utilisateur du profil
    updateProfileUI() {
        const profileName = document.getElementById('profile-name');
        if (profileName && this.currentProfile) {
            profileName.textContent = `${this.currentProfile.prenom} ${this.currentProfile.nom}`;
        }
        
        // Activer/désactiver les options de sauvegarde
        const saveCheckboxes = document.querySelectorAll('input[id*="save"]');
        saveCheckboxes.forEach(checkbox => {
            checkbox.disabled = !this.currentProfile;
            if (this.currentProfile) {
                checkbox.checked = true;
            }
        });
    },
    
    // Configuration des écouteurs d'événements
    setupEventListeners() {
        // Gestion des modals de profil
        this.setupProfileModals();
        
        // Gestion des notifications
        this.setupNotifications();
        
        // Gestion des formulaires
        this.setupForms();
    },
    
    // Configuration des modals de profil
    setupProfileModals() {
        // Modal de création de profil
        const createProfileForm = document.getElementById('create-profile-form');
        if (createProfileForm) {
            createProfileForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.createProfile(e.target);
            });
        }
        
        // Modal de chargement de profil
        const loadProfileForm = document.getElementById('load-profile-form');
        if (loadProfileForm) {
            loadProfileForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.loadProfile(e.target);
            });
        }
    },
    
    // Création d'un profil
    async createProfile(form) {
        const formData = new FormData(form);
        
        const profileData = {
            nom: formData.get('nom'),
            prenom: formData.get('prenom'),
            age: parseInt(formData.get('age')),
            sexe: formData.get('sexe'),
            telephone: formData.get('telephone'),
            email: formData.get('email'),
            maladies_connues: formData.get('maladies_connues').split(',').map(s => s.trim()).filter(s => s),
            allergies: formData.get('allergies').split(',').map(s => s.trim()).filter(s => s),
            medicaments_actuels: formData.get('medicaments_actuels').split(',').map(s => s.trim()).filter(s => s)
        };
        
        try {
            const response = await axios.post('/api/profile/create', profileData);
            
            if (response.data.success) {
                this.currentProfile = profileData;
                this.currentProfile.id = response.data.profile_id;
                this.updateProfileUI();
                
                // Fermer le modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('profileModal'));
                modal.hide();
                
                // Notification de succès
                this.showNotification(response.data.message, 'success');
                
                // Rediriger vers le dashboard
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 1500);
            }
        } catch (error) {
            this.showNotification('Erreur lors de la création du profil: ' + error.response?.data?.error, 'error');
        }
    },
    
    // Chargement d'un profil existant
    async loadProfile(form) {
        const formData = new FormData(form);
        const profileId = formData.get('profile_id');
        
        try {
            const response = await axios.post('/api/profile/load', { profile_id: profileId });
            
            if (response.data.success) {
                this.currentProfile = response.data.profile;
                this.updateProfileUI();
                
                // Fermer le modal
                const modal = bootstrap.Modal.getInstance(document.getElementById('loadProfileModal'));
                modal.hide();
                
                // Notification de succès
                this.showNotification(response.data.message, 'success');
                
                // Rediriger vers le dashboard
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 1500);
            }
        } catch (error) {
            this.showNotification('Erreur lors du chargement du profil: ' + error.response?.data?.error, 'error');
        }
    },
    
    // Configuration des notifications
    setupNotifications() {
        // Auto-hide des toasts après 5 secondes
        document.addEventListener('shown.bs.toast', function(e) {
            setTimeout(() => {
                const toast = bootstrap.Toast.getInstance(e.target);
                if (toast) {
                    toast.hide();
                }
            }, 5000);
        });
    },
    
    // Affichage des notifications
    showNotification(message, type = 'info') {
        const toast = document.getElementById('notification-toast');
        const toastBody = document.getElementById('toast-message');
        const toastHeader = toast.querySelector('.toast-header i');
        
        // Définir l'icône et la couleur selon le type
        const types = {
            success: { icon: 'fas fa-check-circle text-success', class: 'bg-success' },
            error: { icon: 'fas fa-exclamation-circle text-danger', class: 'bg-danger' },
            warning: { icon: 'fas fa-exclamation-triangle text-warning', class: 'bg-warning' },
            info: { icon: 'fas fa-info-circle text-primary', class: 'bg-primary' }
        };
        
        const config = types[type] || types.info;
        
        toastHeader.className = config.icon;
        toastBody.textContent = message;
        
        // Afficher le toast
        const bsToast = new bootstrap.Toast(toast);
        bsToast.show();
    },
    
    // Configuration des formulaires
    setupForms() {
        // Validation en temps réel
        document.querySelectorAll('input[required], textarea[required]').forEach(input => {
            input.addEventListener('blur', function() {
                this.classList.toggle('is-invalid', !this.value.trim());
                this.classList.toggle('is-valid', this.value.trim());
            });
        });
        
        // Formatage automatique des numéros de téléphone
        document.querySelectorAll('input[type="tel"]').forEach(input => {
            input.addEventListener('input', function() {
                let value = this.value.replace(/\D/g, '');
                if (value.startsWith('212')) {
                    value = '+' + value;
                } else if (value.startsWith('0')) {
                    value = '+212' + value.substring(1);
                }
                this.value = value;
            });
        });
    },
    
    // Initialisation des animations
    initializeAnimations() {
        // Intersection Observer pour les animations d'apparition
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };
        
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate');
                }
            });
        }, observerOptions);
        
        // Observer tous les éléments avec des classes d'animation
        document.querySelectorAll('.fade-in, .slide-in-left, .slide-in-right').forEach(el => {
            observer.observe(el);
        });
    },
    
    // Utilitaires pour les APIs
    async searchHospitals(location) {
        try {
            const response = await axios.post('/api/hospitals', { location });
            return response.data;
        } catch (error) {
            this.showNotification('Erreur lors de la recherche d\'hôpitaux', 'error');
            throw error;
        }
    },
    
    async searchPharmacies(location, searchType = 'all') {
        try {
            const response = await axios.post('/api/pharmacies', { location, search_type: searchType });
            return response.data;
        } catch (error) {
            this.showNotification('Erreur lors de la recherche de pharmacies', 'error');
            throw error;
        }
    },
    
    async searchMedicine(medicineName) {
        try {
            const response = await axios.post('/api/medicine', { medicine_name: medicineName });
            return response.data;
        } catch (error) {
            this.showNotification('Erreur lors de la recherche du médicament', 'error');
            throw error;
        }
    },
    
    // Utilitaires de formatage
    formatDate(dateString) {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleDateString('fr-FR', {
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    },
    
    formatDistance(distance) {
        if (distance < 1) {
            return Math.round(distance * 1000) + ' m';
        }
        return distance.toFixed(1) + ' km';
    },
    
    // Gestion des erreurs globales
    handleError(error) {
        console.error('Erreur MediCare AI:', error);
        
        let message = 'Une erreur inattendue s\'est produite';
        
        if (error.response) {
            message = error.response.data?.error || 'Erreur du serveur';
        } else if (error.request) {
            message = 'Problème de connexion réseau';
        }
        
        this.showNotification(message, 'error');
    }
};

// Fonctions utilitaires globales
window.showNotification = (message, type) => MediCareAI.showNotification(message, type);
window.formatDate = (date) => MediCareAI.formatDate(date);
window.formatDistance = (distance) => MediCareAI.formatDistance(distance);

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    MediCareAI.init();
    
    // Configuration d'Axios pour les erreurs globales
    axios.interceptors.response.use(
        response => response,
        error => {
            MediCareAI.handleError(error);
            return Promise.reject(error);
        }
    );
    
    // Smooth scrolling pour les liens d'ancrage
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Lazy loading des images
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    }
});

// Gestion des erreurs JavaScript globales
window.addEventListener('error', function(e) {
    console.error('Erreur JavaScript:', e.error);
    MediCareAI.showNotification('Une erreur technique s\'est produite', 'error');
});

// Export pour utilisation dans d'autres modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = MediCareAI;
}