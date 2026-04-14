import tkinter as tk
from tkinter import messagebox
import json
import random

class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Pro Quiz System")
        self.root.geometry("900x700")
        self.root.configure(bg="#F8F9FA")

        # Global Variables
        self.score = 0
        self.q_no = 0
        self.timer_sec = 15
        self.current_file = ""
        self.current_data = []
        self.attempted = 0
        self.timer_job = None
        self.quiz_img = None 

        self.show_instructions()

    def clear_screen(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_instructions(self):
        self.clear_screen()
        card = tk.Frame(self.root, bg="white", padx=60, pady=50, highlightbackground="#DEE2E6", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=650)

        tk.Label(card, text="QUIZ INSTRUCTIONS", font=("Segoe UI", 24, "bold"), bg="white", fg="#212529").pack(pady=(0, 20))
        
        rules = [
            "• Right Answer: +4 Points",
            "• Wrong Answer: -1 Point",
            "• Time Limit: 15 Seconds per question",
            "• Feedback: Immediate Red/Green validation",
            "• Navigation: Auto-next after selection"
        ]
        
        for rule in rules:
            tk.Label(card, text=rule, font=("Segoe UI", 13), bg="white", fg="#495057", pady=10).pack(anchor="w")

        btn = tk.Button(card, text="I AM READY", command=self.show_categories, 
                        bg="#007BFF", fg="white", font=("Segoe UI", 12, "bold"), 
                        padx=40, pady=15, bd=0, cursor="hand2", 
                        activebackground="#0056b3", activeforeground="white")
        btn.pack(pady=(40, 0))

    def show_categories(self):
        self.clear_screen()
        # Card width for balanced layout
        card = tk.Frame(self.root, bg="white", padx=30, pady=50, highlightbackground="#DEE2E6", highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=850, height=500)

        # Left Container: Buttons aligned to the left
        left_container = tk.Frame(card, bg="white")
        left_container.pack(side="left", fill="both", expand=True, padx=(40, 0))

        tk.Label(left_container, text="SELECT CATEGORY", font=("Segoe UI", 22, "bold"), 
                 bg="white", fg="#212529").pack(anchor="w", pady=(0, 40))

        categories = [
            ("Python Basics", "python_basics.json"),
            ("Data Structures", "python_ds.json"),
            ("Functions & Modules", "python_adv.json")
        ]
        
        for name, filename in categories:
            # Width ko wapas 30 kar diya hai taaki options bade dikhein
            btn = tk.Button(left_container, text=name, command=lambda f=filename: self.start_quiz(f),
                            width=30, bg="#F1F3F5", fg="#212529", font=("Segoe UI", 12), 
                            pady=15, bd=0, cursor="hand2", 
                            activebackground="#007BFF", activeforeground="white")
            btn.pack(anchor="w", pady=12)
            
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#82CAFF", fg="white")) 
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#F1F3F5", fg="#212529"))

        # Right Container: For the quiz image
        right_container = tk.Frame(card, bg="white")
        right_container.pack(side="right", padx=(0, 40), fill="both", expand=True)

        try:
            # JPG ki jagah PNG use karein (Paint se convert karke)
            self.quiz_img = tk.PhotoImage(file="quiz.png")
            img_label = tk.Label(right_container, image=self.quiz_img, bg="white")
            img_label.pack(expand=True, anchor="e") 
        except Exception:
            # Agar abhi bhi error aaye toh ye text dikhega
            tk.Label(right_container, text="[Convert quiz.jpg to quiz.png]", fg="gray", bg="white").pack(expand=True)

    def start_quiz(self, filename):
        self.current_file = filename
        try:
            with open(filename, 'r') as f:
                self.current_data = json.load(f)
            random.shuffle(self.current_data)
            self.score = 0
            self.q_no = 0
            self.attempted = 0
            self.setup_quiz_ui()
            self.display_question()
        except FileNotFoundError:
            messagebox.showerror("Error", f"File '{filename}' not found.")

    def setup_quiz_ui(self):
        self.clear_screen()
        
        # 1. Header: Height badhane ke liye pady=25
        self.header = tk.Frame(self.root, bg="#212529", pady=25) 
        self.header.pack(fill="x")
        
        # Score aur Timer bada aur bold
        self.score_lbl = tk.Label(self.header, text=f"Score: {self.score}", 
                                 bg="#212529", fg="white", 
                                 font=("Segoe UI", 18, "bold"))
        self.score_lbl.pack(side="right", padx=60)

        self.timer_lbl = tk.Label(self.header, text="Time: 15s", 
                                 bg="#212529", fg="#FFC107", 
                                 font=("Segoe UI", 18, "bold"))
        self.timer_lbl.pack(side="left", padx=60)

        # 2. Main Quiz Card
        self.quiz_card = tk.Frame(self.root, bg="white", padx=50, pady=40, 
                                 highlightbackground="#DEE2E6", highlightthickness=1)
        self.quiz_card.place(relx=0.5, rely=0.5, anchor="center", width=750)

        # Question Label
        self.ques_lbl = tk.Label(self.quiz_card, text="", font=("Segoe UI", 18), 
                                bg="white", wraplength=650, fg="#212529")
        self.ques_lbl.pack(pady=(0, 30))

        # 3. Important: Buttons Loop (Isse hi options dikhenge)
        self.btns = []
        for i in range(4):
            btn = tk.Button(self.quiz_card, text="", font=("Segoe UI", 12), bg="#F8F9FA", 
                           anchor="w", padx=30, pady=15, bd=1, width=65, fg="#495057",
                           relief="flat", cursor="hand2", command=lambda idx=i: self.handle_answer(idx))
            btn.pack(pady=8)
            
            # Options Hover Effect
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#E9ECEF") if b['state'] == 'normal' else None)
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#F8F9FA") if b['state'] == 'normal' else None)
            
            self.btns.append(btn)

    def display_question(self):
        if self.q_no < len(self.current_data):
            self.timer_sec = 15
            q = self.current_data[self.q_no]
            self.ques_lbl.config(text=f"Question {self.q_no + 1} of 6\n\n{q['question']}")
            
            for i in range(4):
                self.btns[i].config(text=q['options'][i], bg="#F8F9FA", state="normal", fg="#495057")
            
            self.run_countdown()
        else:
            self.show_score_modal()

    def run_countdown(self):
        if self.timer_sec >= 0:
            self.timer_lbl.config(text=f"Time: {self.timer_sec}s")
            self.timer_sec -= 1
            self.timer_job = self.root.after(1000, self.run_countdown)
        else:
            self.q_no += 1 
            self.display_question()

    def handle_answer(self, idx):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
        
        self.attempted += 1
        selected = self.btns[idx].cget("text")
        correct = self.current_data[self.q_no]['answer']

        for btn in self.btns: btn.config(state="disabled")

        if selected == correct:
            self.btns[idx].config(bg="#D4EDDA", fg="#155724") 
            self.score += 4
        else:
            self.btns[idx].config(bg="#F8D7DA", fg="#721C24") 
            for btn in self.btns:
                if btn.cget("text") == correct:
                    btn.config(bg="#D4EDDA", fg="#155724")
            self.score -= 1

        self.score_lbl.config(text=f"Score: {self.score}")
        self.root.after(1500, self.move_next)

    def move_next(self):
        self.q_no += 1
        self.display_question()

    def show_leaderboard_ui(self):
        lb_window = tk.Toplevel(self.root)
        lb_window.title("Leaderboard")
        lb_window.geometry("400x500")
        lb_window.configure(bg="white")

        tk.Label(lb_window, text="PAST SCORES", font=("Segoe UI", 16, "bold"), bg="white", pady=20).pack()

        list_frame = tk.Frame(lb_window, bg="white")
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        lb_list = tk.Listbox(list_frame, font=("Segoe UI", 11), bd=0, yscrollcommand=scrollbar.set)
        lb_list.pack(fill="both", expand=True)
        scrollbar.config(command=lb_list.yview)

        try:
            with open("leaderboard.txt", "r") as f:
                lines = f.readlines()
                for line in reversed(lines):
                    lb_list.insert(tk.END, line.strip())
        except FileNotFoundError:
            lb_list.insert(tk.END, "No records found yet!")

        tk.Button(lb_window, text="CLOSE", command=lb_window.destroy, bg="#dc3545", fg="white", bd=0, pady=10, width=15).pack(pady=20)

    def show_score_modal(self):
        self.clear_screen()
        with open("leaderboard.txt", "a") as f:
            f.write(f"Category: {self.current_file.replace('.json', '').replace('_', ' ').title()} | Score: {self.score}\n")

        modal = tk.Frame(self.root, bg="white", padx=60, pady=50, highlightbackground="#DEE2E6", highlightthickness=1)
        modal.place(relx=0.5, rely=0.5, anchor="center", width=550)

        tk.Label(modal, text="QUIZ COMPLETED", font=("Segoe UI", 22, "bold"), bg="white", fg="#28A745").pack(pady=10)
        
        info = f"Final Score: {self.score}\nQuestions Attempted: {self.attempted} / 6"
        tk.Label(modal, text=info, font=("Segoe UI", 15), bg="white", fg="#495057", pady=20).pack()

        btn_frame = tk.Frame(modal, bg="white")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="VIEW LEADERBOARD", command=self.show_leaderboard_ui,
                  bg="#FFC107", fg="#212529", font=("Segoe UI", 10, "bold"), padx=15, pady=10, bd=0, cursor="hand2").pack(pady=5)

        tk.Button(btn_frame, text="RETRY", command=lambda: self.start_quiz(self.current_file),
                  bg="#17A2B8", fg="white", font=("Segoe UI", 10, "bold"), padx=25, pady=10, bd=0, activeforeground="white").pack(side="left", padx=10, pady=10)
        
        tk.Button(btn_frame, text="CATEGORIES", command=self.show_categories,
                  bg="#6C757D", fg="white", font=("Segoe UI", 10, "bold"), padx=25, pady=10, bd=0, activeforeground="white").pack(side="left", padx=10, pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()