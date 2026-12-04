
import tkinter as tk
from questions import questions

# Hauptfenster
root = tk.Tk()
root.title("BrainBusters")
root.geometry("850x650")
root.configure(bg="#17172E")

# Spielvariablen
question_index = 0
punkte = 0

# Farben
BG = "#17172E"
PURPLE = "#7657E8"
WHITE = "#FFFFFF"
LIGHT = "#B8B8D9"

# Titel
title = tk.Label(
    root,
    text="BRAINBUSTERS",
    font=("Arial", 30, "bold"),
    fg=WHITE,
    bg=BG
)
title.pack(pady=25)

# Kategorie
category_label = tk.Label(
    root,
    text="",
    font=("Arial", 14, "bold"),
    fg="#A78BFA",
    bg=BG
)
category_label.pack(pady=10)

# Fortschritt
progress_label = tk.Label(
    root,
    text="",
    font=("Arial", 12),
    fg=LIGHT,
    bg=BG
)
progress_label.pack(pady=5)

# Frage
question_label = tk.Label(
    root,
    text="Willkommen bei BrainBusters!",
    font=("Arial", 19, "bold"),
    fg=WHITE,
    bg=BG,
    wraplength=700,
    justify="center"
)
question_label.pack(pady=25)

# Ergebnis der Antwort
feedback_label = tk.Label(
    root,
    text="Teste dein Wissen!",
    font=("Arial", 14),
    fg=LIGHT,
    bg=BG
)
feedback_label.pack(pady=10)

# Punktestand
score_label = tk.Label(
    root,
    text="Punkte: 0",
    font=("Arial", 13, "bold"),
    fg=WHITE,
    bg=BG
)
score_label.pack(pady=10)

# Antwort-Buttons
answer_buttons = []

def check_answer(answer_key):
    global punkte

    question = questions[question_index]
    correct = question["correct_answer"]

    # Buttons deaktivieren
    for button in answer_buttons:
        button.config(state="disabled")

    if answer_key == correct:
        punkte += question["points"]
        feedback_label.config(
            text=f"Richtig! +{question['points']} Punkte",
            fg="#4ADE80"
        )
    else:
        correct_text = question["answers"][correct]
        feedback_label.config(
            text=f"Leider falsch! Richtig ist: {correct_text}",
            fg="#F87171"
        )

    score_label.config(text=f"Punkte: {punkte}")

    root.after(1500, next_question)


def show_question():
    question = questions[question_index]

    category_label.config(
        text=f"Kategorie: {question['category']}"
    )

    progress_label.config(
        text=f"Frage {question_index + 1} von {len(questions)}"
    )

    question_label.config(text=question["question"])
    feedback_label.config(text="Wähle deine Antwort!", fg=LIGHT)

    for i, key in enumerate(["A", "B", "C", "D"]):
        answer_buttons[i].config(
            text=f"{key}: {question['answers'][key]}",
            state="normal",
            command=lambda k=key: check_answer(k)
        )


def next_question():
    global question_index

    question_index += 1

    if question_index < len(questions):
        show_question()
    else:
        show_result()


def show_result():
    category_label.config(text="Spiel beendet!")
    progress_label.config(text=f"{len(questions)} Fragen beantwortet")

    question_label.config(
        text=f"Dein Ergebnis: {punkte} von "
             f"{sum(q['points'] for q in questions)} Punkten!"
    )

    feedback_label.config(
        text="Gut gemacht! Danke fürs Spielen!",
        fg="#4ADE80"
    )

    for button in answer_buttons:
        button.pack_forget()

    start_button.config(
        text="NOCHMAL SPIELEN",
        command=start_game
    )
    start_button.pack(pady=30)


def start_game():
    global question_index, punkte

    question_index = 0
    punkte = 0

    score_label.config(text="Punkte: 0")
    start_button.pack_forget()

    for button in answer_buttons:
        button.pack(pady=8, ipadx=10, ipady=5)

    show_question()


# Vier Antwort-Buttons erstellen
for i in range(4):
    button = tk.Button(
        root,
        text="",
        font=("Arial", 13, "bold"),
        bg=PURPLE,
        fg=WHITE,
        activebackground="#9277F5",
        activeforeground=WHITE,
        width=55,
        cursor="hand2"
    )
    answer_buttons.append(button)

# Start-Button
start_button = tk.Button(
    root,
    text="START",
    font=("Arial", 17, "bold"),
    bg=PURPLE,
    fg=WHITE,
    width=20,
    height=2,
    cursor="hand2",
    command=start_game
)
start_button.pack(pady=35)

# Programm starten
root.mainloop()
