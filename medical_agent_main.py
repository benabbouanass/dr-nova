#!/usr/bin/env python3
"""
Agent Médical Principal - Interface utilisateur complète
Intègre l'agent LangChain avec une interface graphique moderne
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import queue
import json
import os
from datetime import datetime
from agent_langchain import MedicalAgent

class MedicalAgentGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Agent Médical Intelligent")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        # Queue pour la communication entre threads
        self.response_queue = queue.Queue()
        
        # Initialiser l'agent médical
        self.agent = None
        self.init_agent_thread()
        
        # Historique des conversations
        self.conversation_history = []
        
        self.setup_ui()
        self.setup_styles()
        
    def init_agent_thread(self):
        """Initialise l'agent médical dans un thread séparé"""
        def init_agent():
            try:
                self.agent = MedicalAgent()
                self.response_queue.put(("agent_ready", "Agent médical initialisé avec succès!"))
            except Exception as e:
                self.response_queue.put(("agent_error", f"Erreur d'initialisation: {str(e)}"))
        
        thread = threading.Thread(target=init_agent)
        thread.daemon = True
        thread.start()
        
        # Vérifier périodiquement les messages
        self.check_queue()
    
    def setup_styles(self):
        """Configure les styles de l'interface"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Style pour les boutons
        style.configure('Medical.TButton',
                       background='#4CAF50',
                       foreground='white',
                       font=('Arial', 10, 'bold'))
        
        # Style pour les labels
        style.configure('Title.TLabel',
                       font=('Arial', 16, 'bold'),
                       background='#f0f0f0')
    
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        # Titre principal
        title_frame = tk.Frame(self.root, bg='#f0f0f0')
        title_frame.pack(fill='x', padx=10, pady=5)
        
        title_label = ttk.Label(title_frame, 
                               text="🏥 Agent Médical Intelligent", 
                               style='Title.TLabel')
        title_label.pack()
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Initialisation en cours...")
        status_label = ttk.Label(title_frame, textvariable=self.status_var)
        status_label.pack()
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Zone de conversation
        conv_frame = tk.LabelFrame(main_frame, text="Conversation", bg='#f0f0f0')
        conv_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        self.conversation_text = scrolledtext.ScrolledText(
            conv_frame,
            wrap=tk.WORD,
            height=20,
            font=('Arial', 10),
            bg='white',
            fg='black'
        )
        self.conversation_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Zone de saisie
        input_frame = tk.LabelFrame(main_frame, text="Votre question", bg='#f0f0f0')
        input_frame.pack(fill='x', pady=(0, 10))
        
        self.question_text = tk.Text(
            input_frame,
            height=3,
            font=('Arial', 10),
            wrap=tk.WORD
        )
        self.question_text.pack(fill='x', padx=5, pady=5)
        
        # Boutons
        button_frame = tk.Frame(input_frame, bg='#f0f0f0')
        button_frame.pack(fill='x', padx=5, pady=5)
        
        self.send_button = ttk.Button(
            button_frame,
            text="Envoyer",
            command=self.send_question,
            style='Medical.TButton'
        )
        self.send_button.pack(side='left', padx=(0, 5))
        
        self.audio_var = tk.BooleanVar(value=True)
        audio_check = ttk.Checkbutton(
            button_frame,
            text="Réponse vocale",
            variable=self.audio_var
        )
        audio_check.pack(side='left', padx=(0, 5))
        
        clear_button = ttk.Button(
            button_frame,
            text="Effacer",
            command=self.clear_conversation
        )
        clear_button.pack(side='left', padx=(0, 5))
        
        save_button = ttk.Button(
            button_frame,
            text="Sauvegarder",
            command=self.save_conversation
        )
        save_button.pack(side='right')
        
        # Raccourcis clavier
        self.root.bind('<Control-Return>', lambda e: self.send_question())
        self.question_text.bind('<Control-Return>', lambda e: self.send_question())
        
        # Exemples de questions
        examples_frame = tk.LabelFrame(main_frame, text="Exemples de questions", bg='#f0f0f0')
        examples_frame.pack(fill='x')
        
        examples = [
            "Quels sont les effets secondaires de l'aspirine?",
            "Comment traiter un mal de tête?",
            "Informations sur l'ibuprofène",
            "Que faire en cas de fièvre?"
        ]
        
        for i, example in enumerate(examples):
            btn = ttk.Button(
                examples_frame,
                text=example,
                command=lambda q=example: self.set_question(q)
            )
            btn.pack(side='left', padx=2, pady=2, fill='x', expand=True)
    
    def check_queue(self):
        """Vérifie les messages dans la queue"""
        try:
            while True:
                msg_type, message = self.response_queue.get_nowait()
                
                if msg_type == "agent_ready":
                    self.status_var.set("Agent prêt - Posez votre question")
                    self.send_button.configure(state='normal')
                    self.add_to_conversation("Système", message, "system")
                    
                elif msg_type == "agent_error":
                    self.status_var.set("Erreur d'initialisation")
                    self.add_to_conversation("Erreur", message, "error")
                    
                elif msg_type == "response":
                    self.add_to_conversation("Agent", message, "agent")
                    self.status_var.set("Agent prêt - Posez votre question")
                    self.send_button.configure(state='normal')
                    
        except queue.Empty:
            pass
        
        # Programmer la prochaine vérification
        self.root.after(100, self.check_queue)
    
    def set_question(self, question):
        """Définit une question dans la zone de saisie"""
        self.question_text.delete(1.0, tk.END)
        self.question_text.insert(1.0, question)
    
    def send_question(self):
        """Envoie une question à l'agent"""
        if not self.agent:
            messagebox.showwarning("Attention", "L'agent n'est pas encore initialisé")
            return
        
        question = self.question_text.get(1.0, tk.END).strip()
        if not question:
            messagebox.showwarning("Attention", "Veuillez saisir une question")
            return
        
        # Ajouter la question à la conversation
        self.add_to_conversation("Vous", question, "user")
        
        # Effacer la zone de saisie
        self.question_text.delete(1.0, tk.END)
        
        # Désactiver le bouton pendant le traitement
        self.send_button.configure(state='disabled')
        self.status_var.set("Traitement en cours...")
        
        # Traiter la question dans un thread séparé
        def process_question():
            try:
                response = self.agent.process_query(question, self.audio_var.get())
                self.response_queue.put(("response", response))
            except Exception as e:
                self.response_queue.put(("response", f"Erreur: {str(e)}"))
        
        thread = threading.Thread(target=process_question)
        thread.daemon = True
        thread.start()
    
    def add_to_conversation(self, sender, message, msg_type):
        """Ajoute un message à la conversation"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Couleurs selon le type de message
        colors = {
            "user": "#0066CC",
            "agent": "#009900",
            "system": "#666666",
            "error": "#CC0000"
        }
        
        # Ajouter à l'historique
        self.conversation_history.append({
            "timestamp": timestamp,
            "sender": sender,
            "message": message,
            "type": msg_type
        })
        
        # Afficher dans l'interface
        self.conversation_text.configure(state='normal')
        
        # Ligne de séparation si ce n'est pas le premier message
        if len(self.conversation_history) > 1:
            self.conversation_text.insert(tk.END, "\n" + "-"*50 + "\n")
        
        # En-tête du message
        header = f"[{timestamp}] {sender}:\n"
        self.conversation_text.insert(tk.END, header)
        self.conversation_text.tag_add(f"header_{len(self.conversation_history)}", 
                                      f"end-{len(header)+1}c", "end-1c")
        self.conversation_text.tag_config(f"header_{len(self.conversation_history)}", 
                                         foreground=colors.get(msg_type, "#000000"), 
                                         font=('Arial', 10, 'bold'))
        
        # Contenu du message
        self.conversation_text.insert(tk.END, f"{message}\n")
        
        self.conversation_text.configure(state='disabled')
        self.conversation_text.see(tk.END)
    
    def clear_conversation(self):
        """Efface la conversation"""
        if messagebox.askyesno("Confirmation", "Effacer toute la conversation?"):
            self.conversation_text.configure(state='normal')
            self.conversation_text.delete(1.0, tk.END)
            self.conversation_text.configure(state='disabled')
            self.conversation_history.clear()
    
    def save_conversation(self):
        """Sauvegarde la conversation"""
        if not self.conversation_history:
            messagebox.showinfo("Information", "Aucune conversation à sauvegarder")
            return
        
        filename = f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join("data", filename)
        
        try:
            os.makedirs("data", exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Succès", f"Conversation sauvegardée: {filename}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur de sauvegarde: {str(e)}")
    
    def run(self):
        """Lance l'application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\nArrêt de l'application...")
        except Exception as e:
            print(f"Erreur fatale: {e}")

def main():
    """Point d'entrée principal"""
    print("🏥 Démarrage de l'Agent Médical Intelligent...")
    print("=" * 50)
    
    try:
        app = MedicalAgentGUI()
        app.run()
    except Exception as e:
        print(f"Erreur lors du démarrage: {e}")
        input("Appuyez sur Entrée pour quitter...")

if __name__ == "__main__":
    main()