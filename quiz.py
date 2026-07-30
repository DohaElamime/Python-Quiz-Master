import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
import sys
from datetime import datetime


COLORS = {
    "primary": "#4361ee",
    "secondary": "#3a0ca3",
    "accent": "#7209b7",
    "success": "#4cc9f0",
    "danger": "#f72585",
    "warning": "#f8961e",
    "light": "#f8f9fa",
    "dark": "#212529",
    "white": "#ffffff",
    "gray": "#6c757d",
    "light_gray": "#e9ecef"
}

FONTS = {
    "title": ("Arial", 24, "bold"),
    "heading": ("Arial", 18, "bold"),
    "subheading": ("Arial", 14),
    "normal": ("Arial", 12),
    "small": ("Arial", 10)
}


class ModernButton(tk.Button):
    """Bouton moderne personnalisé"""
    def __init__(self, parent, text="Button", command=None, **kwargs):
        bg = kwargs.pop('bg', COLORS['primary'])
        fg = kwargs.pop('fg', COLORS['white'])
        font = kwargs.pop('font', FONTS['normal'])
        width = kwargs.pop('width', 15)
        height = kwargs.pop('height', 2)
        
        super().__init__(parent, 
                        text=text,
                        command=command,
                        bg=bg,
                        fg=fg,
                        font=font,
                        width=width,
                        height=height,
                        relief=tk.FLAT,
                        cursor="hand2",
                        **kwargs)
        
        self.original_bg = bg
        self.hover_bg = COLORS['secondary']
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
    
    def on_enter(self, event):
        self['bg'] = self.hover_bg
    
    def on_leave(self, event):
        self['bg'] = self.original_bg


class User:
    def __init__(self, username="Guest"):
        self.username = username
        self.level = 1
        self.score = 0
        self.progress = 0
        self.quizzes_completed = 0
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'username': self.username,
            'level': self.level,
            'score': self.score,
            'progress': self.progress,
            'quizzes_completed': self.quizzes_completed,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data):
        user = cls(data.get('username', 'Guest'))
        user.level = data.get('level', 1)
        user.score = data.get('score', 0)
        user.progress = data.get('progress', 0)
        user.quizzes_completed = data.get('quizzes_completed', 0)
        user.created_at = data.get('created_at', datetime.now().isoformat())
        return user

class Question:
    def __init__(self, text, options, correct_index, explanation="", level=1):
        self.text = text
        self.options = options
        self.correct_index = correct_index
        self.explanation = explanation
        self.level = level
    
    def shuffle_options(self):
        """Mélange les options tout en conservant l'index de la bonne réponse"""
        correct_text = self.options[self.correct_index]
        
        indices = list(range(len(self.options)))
        random.shuffle(indices)
        
        new_options = [self.options[i] for i in indices]
        new_correct_index = new_options.index(correct_text)
        
        self.options = new_options
        self.correct_index = new_correct_index
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            text=data['question'],
            options=data['options'],
            correct_index=data['correct'],
            explanation=data.get('explanation', ''),
            level=data.get('level', 1)
        )

class Quiz:
    def __init__(self, name, difficulty, questions):
        self.name = name
        self.difficulty = difficulty
        self.questions = questions
        self.current_question = 0
        self.score = 0
        self.total_questions = len(questions)
        
        for question in self.questions:
            question.shuffle_options()
    
    def get_current_question(self):
        if self.current_question < self.total_questions:
            return self.questions[self.current_question]
        return None
    
    def check_answer(self, selected_index):
        question = self.get_current_question()
        if question:
            is_correct = (selected_index == question.correct_index)
            if is_correct:
                self.score += 10
            return is_correct, question.explanation
        return False, ""
    
    def next_question(self):
        if self.current_question < self.total_questions - 1:
            self.current_question += 1
            return True
        return False
    
    def get_progress(self):
        return (self.current_question / self.total_questions) * 100 if self.total_questions > 0 else 0


class DataManager:
    def __init__(self):
        self.data_dir = "quiz_data"
        self.profile_file = os.path.join(self.data_dir, "profile.json")
        self.questions_file = os.path.join(self.data_dir, "questions.json")
        
        self.create_data_directory()
        self.initialize_data()
    
    def create_data_directory(self):
        """Crée le dossier de données s'il n'existe pas"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            print(f"📁 Dossier de données créé: {self.data_dir}")
    
    def initialize_data(self):
        """Initialise les fichiers de données s'ils n'existent pas"""
        if not os.path.exists(self.profile_file):
            self.save_profile(User().to_dict())
        
        if not os.path.exists(self.questions_file):
            self.save_questions(self.get_default_questions())
    
    def save_profile(self, profile_data):
        """Sauvegarde le profil utilisateur"""
        try:
            with open(self.profile_file, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde du profil: {e}")
    
    def load_profile(self):
        """Charge le profil utilisateur"""
        try:
            with open(self.profile_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Erreur lors du chargement du profil: {e}")
            return User().to_dict()
    
    def save_questions(self, questions_data):
        """Sauvegarde les questions"""
        try:
            with open(self.questions_file, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde des questions: {e}")
    
    def load_questions(self):
        """Charge les questions"""
        try:
            with open(self.questions_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Erreur lors du chargement des questions: {e}")
            return self.get_default_questions()
    
    def get_default_questions(self):
        """Retourne les questions par défaut"""
        return {
            "easy": [
                {
                    "question": "Quel est le résultat de 5 + 3 * 2 en Python?",
                    "options": ["11", "16", "10", "13"],
                    "correct": 0,
                    "explanation": "La multiplication a la priorité sur l'addition: 3*2=6, puis 5+6=11"
                },
                {
                    "question": "Quelle fonction utilise-t-on pour afficher du texte en Python?",
                    "options": ["print()", "echo()", "display()", "show()"],
                    "correct": 0,
                    "explanation": "La fonction print() est utilisée pour afficher du texte en Python"
                },
                {
                    "question": "Comment déclare-t-on une variable en Python?",
                    "options": ["var x = 5", "int x = 5", "x = 5", "variable x = 5"],
                    "correct": 2,
                    "explanation": "Python est typé dynamiquement: on écrit simplement 'x = 5'"
                },
                {
                    "question": "Quel mot-clé utilise-t-on pour définir une fonction?",
                    "options": ["function", "def", "func", "define"],
                    "correct": 1,
                    "explanation": "Le mot-clé 'def' est utilisé pour définir une fonction en Python"
                },
                {
                    "question": "Comment commence un commentaire en Python?",
                    "options": ["//", "/*", "#", "<!--"],
                    "correct": 2,
                    "explanation": "Le symbole # est utilisé pour les commentaires en Python"
                }
            ],
            "medium": [
                {
                    "question": "Que fait la méthode append() sur une liste?",
                    "options": ["Supprime le dernier élément", "Ajoute un élément à la fin", "Insère un élément au début", "Trie la liste"],
                    "correct": 1,
                    "explanation": "La méthode append() ajoute un élément à la fin d'une liste"
                },
                {
                    "question": "Qu'est-ce qu'un dictionnaire en Python?",
                    "options": ["Une collection ordonnée", "Une collection de paires clé-valeur", "Une collection unique d'éléments", "Un tableau à deux dimensions"],
                    "correct": 1,
                    "explanation": "Un dictionnaire stocke des données sous forme de paires clé-valeur"
                },
                {
                    "question": "Comment gère-t-on les exceptions en Python?",
                    "options": ["try...catch", "try...except", "catch...exception", "error...handle"],
                    "correct": 1,
                    "explanation": "On utilise try...except pour gérer les exceptions en Python"
                },
                {
                    "question": "Que renvoie range(5)?",
                    "options": ["[0, 1, 2, 3, 4, 5]", "[1, 2, 3, 4, 5]", "[0, 1, 2, 3, 4]", "[5]"],
                    "correct": 2,
                    "explanation": "range(5) génère les nombres de 0 à 4 (5 non inclus)"
                },
                {
                    "question": "Comment importe-t-on un module?",
                    "options": ["include module", "import module", "require module", "use module"],
                    "correct": 1,
                    "explanation": "Le mot-clé 'import' est utilisé pour importer des modules"
                }
            ],
            "hard": [
                {
                    "question": "Qu'est-ce qu'un décorateur en Python?",
                    "options": ["Une fonction qui modifie d'autres fonctions", "Un type de commentaire", "Une variable spéciale", "Un module intégré"],
                    "correct": 0,
                    "explanation": "Un décorateur est une fonction qui modifie le comportement d'autres fonctions"
                },
                {
                    "question": "Comment crée-t-on un générateur?",
                    "options": ["Avec le mot-clé generator", "En utilisant yield dans une fonction", "Avec la classe Generator", "En important le module generator"],
                    "correct": 1,
                    "explanation": "On utilise le mot-clé yield dans une fonction pour créer un générateur"
                },
                {
                    "question": "Que fait @staticmethod?",
                    "options": ["Crée une méthode de classe", "Crée une méthode d'instance", "Crée une méthode statique", "Crée une propriété"],
                    "correct": 2,
                    "explanation": "@staticmethod transforme une méthode en méthode statique"
                },
                {
                    "question": "Qu'est-ce que le duck typing?",
                    "options": ["Vérification stricte des types", "Si ça marche comme un canard, c'est un canard", "Un design pattern", "Une bibliothèque de tests"],
                    "correct": 1,
                    "explanation": "Duck typing: on se concentre sur le comportement plutôt que le type"
                },
                {
                    "question": "Comment utilise-t-on les context managers?",
                    "options": ["with...as", "try...with", "context...manager", "using...as"],
                    "correct": 0,
                    "explanation": "On utilise with...as pour les context managers"
                }
            ]
        }


class PythonQuizMaster:
    def __init__(self):
        print("🚀 Lancement de Python Quiz Master...")
        
        
        self.data_manager = DataManager()
        self.user = User.from_dict(self.data_manager.load_profile())
        self.questions_data = self.data_manager.load_questions()
        
        self.root = tk.Tk()
        self.root.title("Python Quiz Master")
        self.root.geometry("1000x700")
        self.root.configure(bg=COLORS['light'])
        self.root.resizable(True, True)
        
        self.current_quiz = None
        self.selected_answer = tk.IntVar(value=-1)
        self.timer_running = False
        self.time_left = 30
        
        self.setup_ui()
        
        print("✅ Application prête!")
    
    def setup_ui(self):
        """Configure l'interface utilisateur"""
        
        self.create_header()
        
        self.main_container = tk.Frame(self.root, bg=COLORS['light'])
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.welcome_frame = None
        self.quiz_frame = None
        self.results_frame = None
        
        self.show_welcome_screen()
    
    def create_header(self):
        """Crée l'en-tête de l'application"""
        header = tk.Frame(self.root, bg=COLORS['primary'], height=70)
        header.pack(fill=tk.X)
        
        title_label = tk.Label(header,
                              text="🐍 Python Quiz Master",
                              font=FONTS['title'],
                              fg=COLORS['white'],
                              bg=COLORS['primary'])
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        restart_header_btn = tk.Button(header,
                                      text="🔄",
                                      font=("Arial", 14),
                                      bg=COLORS['accent'],
                                      fg=COLORS['white'],
                                      relief=tk.FLAT,
                                      cursor="hand2",
                                      command=self.restart_game,
                                      width=3,
                                      height=1)
        restart_header_btn.pack(side=tk.RIGHT, padx=5, pady=15)
        
        self.user_info_label = tk.Label(header,
                                       text=f"👤 {self.user.username} | ⭐ Niveau {self.user.level} | 🏆 {self.user.score} pts",
                                       font=FONTS['normal'],
                                       fg=COLORS['white'],
                                       bg=COLORS['primary'])
        self.user_info_label.pack(side=tk.RIGHT, padx=20, pady=15)
    
    def update_user_info(self):
        """Met à jour les informations utilisateur dans l'en-tête"""
        self.user_info_label.config(
            text=f"👤 {self.user.username} | ⭐ Niveau {self.user.level} | 🏆 {self.user.score} pts"
        )
    
    def clear_main_container(self):
        """Efface le conteneur principal"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_welcome_screen(self):
        """Affiche l'écran d'accueil"""
        self.clear_main_container()
        
        frame = tk.Frame(self.main_container, bg=COLORS['white'], bd=2, relief=tk.RAISED)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        welcome_label = tk.Label(frame,
                                text=f"Bienvenue, {self.user.username}!",
                                font=FONTS['title'],
                                fg=COLORS['primary'],
                                bg=COLORS['white'])
        welcome_label.pack(pady=(40, 10))
        
        subtitle_label = tk.Label(frame,
                                 text="Choisissez votre niveau de difficulté",
                                 font=FONTS['subheading'],
                                 fg=COLORS['gray'],
                                 bg=COLORS['white'])
        subtitle_label.pack(pady=(0, 40))
        
        buttons_frame = tk.Frame(frame, bg=COLORS['white'])
        buttons_frame.pack(pady=20)
        
        easy_btn = ModernButton(buttons_frame,
                               text="🎯 FACILE\n5 questions basiques",
                               font=FONTS['subheading'],
                               bg=COLORS['success'],
                               fg=COLORS['white'],
                               width=25,
                               height=3,
                               command=lambda: self.start_quiz("easy"))
        easy_btn.grid(row=0, column=0, padx=15, pady=15)
        
        medium_btn = ModernButton(buttons_frame,
                                 text="⚡ MOYEN\n5 questions intermédiaires",
                                 font=FONTS['subheading'],
                                 bg=COLORS['warning'],
                                 fg=COLORS['white'],
                                 width=25,
                                 height=3,
                                 command=lambda: self.start_quiz("medium"))
        medium_btn.grid(row=0, column=1, padx=15, pady=15)
        
        hard_btn = ModernButton(buttons_frame,
                               text="🔥 DIFFICILE\n5 questions avancées",
                               font=FONTS['subheading'],
                               bg=COLORS['danger'],
                               fg=COLORS['white'],
                               width=25,
                               height=3,
                               command=lambda: self.start_quiz("hard"))
        hard_btn.grid(row=0, column=2, padx=15, pady=15)
        
        stats_frame = tk.Frame(frame, bg=COLORS['light_gray'], bd=1, relief=tk.SUNKEN)
        stats_frame.pack(fill=tk.X, padx=50, pady=40)
        
        stats_title = tk.Label(stats_frame,
                              text="📊 VOS STATISTIQUES",
                              font=FONTS['subheading'],
                              fg=COLORS['primary'],
                              bg=COLORS['light_gray'])
        stats_title.pack(pady=(15, 10))
        
        stats_text = f"""
        • Niveau actuel: {self.user.level}
        • Score total: {self.user.score} points
        • Quiz complétés: {self.user.quizzes_completed}
        • Progression: {self.user.progress}%
        """
        
        stats_label = tk.Label(stats_frame,
                              text=stats_text,
                              font=FONTS['normal'],
                              fg=COLORS['dark'],
                              bg=COLORS['light_gray'],
                              justify=tk.LEFT)
        stats_label.pack(pady=(0, 15))
        
        self.welcome_frame = frame
    
    def start_quiz(self, difficulty):
        """Commence un nouveau quiz"""
        questions_data = self.questions_data.get(difficulty, [])
        questions = [Question.from_dict(q) for q in questions_data]
        
        difficulty_names = {
            "easy": "Facile",
            "medium": "Moyen",
            "hard": "Difficile"
        }
        
        self.current_quiz = Quiz(
            name=difficulty_names.get(difficulty, difficulty),
            difficulty=difficulty,
            questions=questions
        )
        
        self.show_quiz_screen()
    
    def show_quiz_screen(self):
        """Affiche l'écran du quiz"""
        self.clear_main_container()
        
        frame = tk.Frame(self.main_container, bg=COLORS['white'])
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        header_frame = tk.Frame(frame, bg=COLORS['light_gray'])
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.timer_label = tk.Label(header_frame,
                                   text="⏰ 30s",
                                   font=FONTS['heading'],
                                   fg=COLORS['primary'],
                                   bg=COLORS['light_gray'])
        self.timer_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        level_label = tk.Label(header_frame,
                              text=f"Niveau: {self.current_quiz.name}",
                              font=FONTS['normal'],
                              fg=COLORS['gray'],
                              bg=COLORS['light_gray'])
        level_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        self.score_label = tk.Label(header_frame,
                                   text=f"Score: {self.current_quiz.score}",
                                   font=FONTS['heading'],
                                   fg=COLORS['primary'],
                                   bg=COLORS['light_gray'])
        self.score_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
        progress_frame = tk.Frame(frame, bg=COLORS['light_gray'])
        progress_frame.pack(fill=tk.X, pady=(0, 20))
        
        progress_label = tk.Label(progress_frame,
                                 text="Progression:",
                                 font=FONTS['normal'],
                                 fg=COLORS['dark'],
                                 bg=COLORS['light_gray'])
        progress_label.pack(side=tk.LEFT, padx=(20, 10), pady=10)
        
        self.progress_bar = ttk.Progressbar(progress_frame,
                                          length=600,
                                          mode='determinate')
        self.progress_bar.pack(side=tk.LEFT, padx=(0, 20), pady=10)
        
        question_frame = tk.Frame(frame, bg=COLORS['white'], bd=2, relief=tk.GROOVE)
        question_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        self.question_num_label = tk.Label(question_frame,
                                          text="",
                                          font=FONTS['subheading'],
                                          fg=COLORS['primary'],
                                          bg=COLORS['white'])
        self.question_num_label.pack(pady=(20, 10))
        
        self.question_text_label = tk.Label(question_frame,
                                           text="",
                                           font=FONTS['normal'],
                                           fg=COLORS['dark'],
                                           bg=COLORS['white'],
                                           wraplength=800,
                                           justify=tk.LEFT)
        self.question_text_label.pack(pady=10, padx=20)
        
        self.option_buttons = []
        options_frame = tk.Frame(question_frame, bg=COLORS['white'])
        options_frame.pack(pady=30, padx=50, fill=tk.BOTH, expand=True)
        
        for i in range(4):
            option_btn = tk.Radiobutton(options_frame,
                                       text="",
                                       variable=self.selected_answer,
                                       value=i,
                                       font=FONTS['normal'],
                                       bg=COLORS['white'],
                                       fg=COLORS['dark'],
                                       selectcolor=COLORS['light_gray'],
                                       cursor="hand2",
                                       anchor=tk.W,
                                       justify=tk.LEFT)
            option_btn.pack(fill=tk.X, pady=5)
            self.option_buttons.append(option_btn)
        
        nav_frame = tk.Frame(frame, bg=COLORS['white'])
        nav_frame.pack(fill=tk.X, pady=10)
        
        self.prev_btn = ModernButton(nav_frame,
                                    text="◀ Précédent",
                                    bg=COLORS['gray'],
                                    command=self.previous_question)
        self.prev_btn.pack(side=tk.LEFT, padx=10)
        
        self.next_btn = ModernButton(nav_frame,
                                    text="Suivant ▶",
                                    bg=COLORS['primary'],
                                    command=self.next_question)
        self.next_btn.pack(side=tk.RIGHT, padx=10)
        
        self.submit_btn = ModernButton(nav_frame,
                                      text="✅ Soumettre",
                                      bg=COLORS['success'],
                                      command=self.submit_answer)
        self.submit_btn.pack(side=tk.RIGHT, padx=10)
        
        quit_btn = ModernButton(nav_frame,
                               text="❌ Quitter",
                               bg=COLORS['danger'],
                               command=self.show_welcome_screen)
        quit_btn.pack(side=tk.LEFT, padx=10)
        
        self.quiz_frame = frame
        
        self.show_current_question()
    
    def show_current_question(self):
        """Affiche la question actuelle"""
        if not self.current_quiz:
            return
        
        question = self.current_quiz.get_current_question()
        if not question:
            self.show_results()
            return
        
        self.question_num_label.config(
            text=f"Question {self.current_quiz.current_question + 1}/{self.current_quiz.total_questions}"
        )
        
        self.question_text_label.config(text=question.text)
        
        for i, option_text in enumerate(question.options):
            self.option_buttons[i].config(text=option_text)
        
        self.selected_answer.set(-1)
        
        progress = self.current_quiz.get_progress()
        self.progress_bar['value'] = progress
        
        self.prev_btn['state'] = tk.NORMAL if self.current_quiz.current_question > 0 else tk.DISABLED
        self.next_btn['state'] = tk.NORMAL if self.current_quiz.current_question < self.current_quiz.total_questions - 1 else tk.DISABLED
        
        self.start_timer()
    
    def start_timer(self):
        """Démarre le timer pour la question actuelle"""
        if self.timer_running:
            self.root.after_cancel(self.timer_id)
        
        self.timer_running = True
        self.time_left = 30
        self.update_timer()
    
    def update_timer(self):
        """Met à jour le timer"""
        if self.timer_running and self.time_left > 0:
            self.timer_label.config(text=f"⏰ {self.time_left}s")
            self.time_left -= 1
            self.timer_id = self.root.after(1000, self.update_timer)
        elif self.time_left == 0:
            self.timer_label.config(text="⏰ Temps écoulé!")
            self.next_question()
    
    def submit_answer(self):
        """Soumet la réponse sélectionnée"""
        if self.selected_answer.get() == -1:
            messagebox.showwarning("Aucune réponse", "Veuillez sélectionner une réponse avant de soumettre!")
            return
        
        is_correct, explanation = self.current_quiz.check_answer(self.selected_answer.get())
        
        if is_correct:
            messagebox.showinfo("Bonne réponse!", f"✅ Correct!\n\n{explanation}")
        else:
            question = self.current_quiz.get_current_question()
            correct_answer = question.options[question.correct_index]
            messagebox.showerror("Mauvaise réponse", 
                               f"❌ Incorrect!\n\nLa bonne réponse était: {correct_answer}\n\n{explanation}")
        
        self.score_label.config(text=f"Score: {self.current_quiz.score}")
        
        self.next_question()
    
    def next_question(self):
        """Passe à la question suivante"""
        self.timer_running = False
        
        if not self.current_quiz.next_question():
            self.show_results()
        else:
            self.show_current_question()
    
    def previous_question(self):
        """Retourne à la question précédente"""
        if self.current_quiz.current_question > 0:
            self.timer_running = False
            
            self.current_quiz.current_question -= 1
            
            self.show_current_question()
    
    def show_results(self):
        """Affiche les résultats du quiz"""
        self.timer_running = False
        
        self.user.quizzes_completed += 1
        self.user.score += self.current_quiz.score
        
        max_score = self.current_quiz.total_questions * 10
        score_percentage = (self.current_quiz.score / max_score) * 100
        
        if score_percentage >= 80:
            self.user.level += 1
            self.user.progress = 0
        else:
            self.user.progress = min(100, self.user.progress + 20)
        
        self.data_manager.save_profile(self.user.to_dict())
        
        self.update_user_info()
        
        self.clear_main_container()
        
        frame = tk.Frame(self.main_container, bg=COLORS['white'], bd=2, relief=tk.RAISED)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        results_title = tk.Label(frame,
                                text="🎉 RÉSULTATS DU QUIZ",
                                font=FONTS['title'],
                                fg=COLORS['primary'],
                                bg=COLORS['white'])
        results_title.pack(pady=(40, 20))
        
        score_label = tk.Label(frame,
                              text=f"{self.current_quiz.score}/{max_score}",
                              font=("Arial", 48, "bold"),
                              fg=COLORS['primary'],
                              bg=COLORS['white'])
        score_label.pack(pady=10)
        
        percentage_label = tk.Label(frame,
                                   text=f"{score_percentage:.1f}% de réussite",
                                   font=FONTS['heading'],
                                   fg=COLORS['gray'],
                                   bg=COLORS['white'])
        percentage_label.pack(pady=10)
        
        if score_percentage >= 90:
            message = "🎉 Excellent travail! Vous maîtrisez ce niveau!"
            color = COLORS['success']
        elif score_percentage >= 70:
            message = "👍 Bon travail! Continuez comme ça!"
            color = COLORS['warning']
        elif score_percentage >= 50:
            message = "👌 Pas mal! Quelques révisions pourraient aider."
            color = COLORS['warning']
        else:
            message = "📚 Continuez à pratiquer! Vous vous améliorerez!"
            color = COLORS['danger']
        
        message_label = tk.Label(frame,
                                text=message,
                                font=FONTS['subheading'],
                                fg=color,
                                bg=COLORS['white'])
        message_label.pack(pady=20)
        
        details_frame = tk.Frame(frame, bg=COLORS['light_gray'], bd=1, relief=tk.SUNKEN)
        details_frame.pack(fill=tk.X, padx=50, pady=30)
        
        details_text = f"""
        • Niveau: {self.current_quiz.name}
        • Questions correctes: {self.current_quiz.score // 10}/{self.current_quiz.total_questions}
        • Pourcentage: {score_percentage:.1f}%
        • Nouveau score total: {self.user.score} points
        • Quiz complétés: {self.user.quizzes_completed}
        """
        
        details_label = tk.Label(details_frame,
                                text=details_text,
                                font=FONTS['normal'],
                                fg=COLORS['dark'],
                                bg=COLORS['light_gray'],
                                justify=tk.LEFT)
        details_label.pack(pady=15, padx=15)
     
        buttons_frame = tk.Frame(frame, bg=COLORS['white'])
        buttons_frame.pack(pady=30)
        
        restart_btn = ModernButton(buttons_frame,
                                  text="🔄 Redémarrer le jeu",
                                  bg=COLORS['accent'],
                                  command=self.restart_game)
        restart_btn.pack(side=tk.LEFT, padx=10)
 
        retry_btn = ModernButton(buttons_frame,
                                text="🎯 Rejouer ce quiz",
                                bg=COLORS['primary'],
                                command=lambda: self.start_quiz(self.current_quiz.difficulty))
        retry_btn.pack(side=tk.LEFT, padx=10)
        
        menu_btn = ModernButton(buttons_frame,
                               text="🏠 Menu principal",
                               bg=COLORS['gray'],
                               command=self.show_welcome_screen)
        menu_btn.pack(side=tk.LEFT, padx=10)
        
        quit_app_btn = ModernButton(buttons_frame,
                                   text="❌ Quitter",
                                   bg=COLORS['danger'],
                                   command=self.root.quit)
        quit_app_btn.pack(side=tk.LEFT, padx=10)
        
        self.results_frame = frame
    
    def restart_game(self):
        """Redémarre complètement le jeu avec un nouvel utilisateur"""
        response = messagebox.askyesno(
            "Redémarrer le jeu",
            "Êtes-vous sûr de vouloir redémarrer le jeu?\n"
            "Toutes vos statistiques seront réinitialisées à zéro."
        )
        
        if response:
            self.user = User(username="Guest")
            
            self.data_manager.save_profile(self.user.to_dict())
            
            self.update_user_info()
            
            messagebox.showinfo(
                "Jeu redémarré",
                "Le jeu a été redémarré avec succès!\n"
                "Vos statistiques ont été réinitialisées."
            )
            
            self.show_welcome_screen()
    
    def run(self):
        """Lance l'application"""
        self.root.mainloop()



if __name__ == "__main__":
    try:
        app = PythonQuizMaster()
        app.run()
    except Exception as e:
        print(f"❌ Erreur critique: {e}")
        import traceback
        traceback.print_exc()
        input("Appuyez sur Entrée pour quitter...")