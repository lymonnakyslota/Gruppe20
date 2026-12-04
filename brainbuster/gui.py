import tkinter as tk
from pathlib import Path


root = tk.Tk()
root.title("Brainbuster")
root.geometry("1672x941")

Hintergrund = Path(__file__).resolve().parent / "C:\\Users\\fredd\\OneDrive\\Dokumente\\Ausbildung\\ITECH 2025-2028\\Lernfeld 8\\Mitternachtsblauer Quiz-Hintergrund mit sanften Symbolen.png"
bild1 = tk.PhotoImage(file=Hintergrund)

# 1. Canvas statt bild1_label verwenden (für echten transparenten Text)
canvas = tk.Canvas(root, width=1672, height=941, highlightthickness=0)
canvas.place(x=0, y=0, relwidth=1, relheight=1)
canvas.create_image(0, 0, image=bild1, anchor="nw")

# 2. Text völlig transparent direkt aufs Bild schreiben (ohne Kasten!)
canvas.create_text(836, 590, text="Benutzername:", font=("Arial", 16, "bold"), fill="white")

# Status-Text als Canvas-Objekt anlegen (am Anfang leer = komplett unsichtbar)
status_text_id = canvas.create_text(836, 685, text="", font=("Arial", 13, "bold"), fill="white")

benutzername_entry = tk.Entry(root, bg="white", fg="black", relief="solid", bd=2, font=("Arial", 14), justify="center")
benutzername_entry.place(relx=0.5, rely=0.68, anchor="center", width=260)
benutzername_entry.focus()

def Persoenliche_Oberflaeche():
    name = benutzername_entry.get()

    # Anmeldefelder und bisherige Buttons entfernen
    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()

    # Canvas leeren und Hintergrund erneut anzeigen
    canvas.delete("all")
    canvas.create_image(0, 0, image=bild1, anchor="nw")

    canvas.create_text(
        836, 450,
        text=f"Willkommen, {name}!",
        font=("Arial", 28, "bold"),
        fill="white"
    )

    Button_Spiel = tk.Button(
        root, text="Spiel starten",
        command=lambda: root.Spielstarten()  # Hier wird die Funktion Spiels starten aufgerufen
    )
    Button_Spiel.place(relx=0.5, rely=0.62, anchor="center")

    Button_Rangliste = tk.Button(
        root, text="Rangliste",
        command=lambda: root.Rangliste_oeffnen()  # Hier wird die Funktion Rangliste öffnen aufgerufen
    )
    Button_Rangliste.place(relx=0.5, rely=0.70, anchor="center")

    Button_Ausloggen = tk.Button(
        root, text="Spiel beenden",
        command=lambda: root.destroy()  # Hier wird die Funktion Anmeldung zurück aufgerufen
    )
    Button_Ausloggen.place(relx=0.5, rely=0.78, anchor="center")
        

def Passwort_pruefen(passwort_entry):
    passwort = passwort_entry.get()

    if passwort == "1234":
        canvas.itemconfig(status_text_id, text="Login erfolgreich! Quiz startet...", fill="#4ade80")
        delay = 1000  # 1 Sekunde Verzögerung
        root.after(delay, Persoenliche_Oberflaeche)
    else:
        canvas.itemconfig(status_text_id, text="Passwort falsch! Bitte erneut versuchen.", fill="#f87171")

def Anmelden():
    benutzername = benutzername_entry.get()

    if benutzername == "1234":
        canvas.itemconfig(status_text_id, text="Benutzername korrekt! Passwort eingeben:", fill="#4ade80")
        benutzername_entry.config(state="disabled")

        # Passwort-Überschrift ebenfalls transparent aufs Bild schreiben
        canvas.create_text(836, 735, text="Passwort:", font=("Arial", 16, "bold"), fill="white")

        passwort_entry = tk.Entry(root, show="*", bg="white", fg="black", relief="solid", bd=2, font=("Arial", 14), justify="center")
        passwort_entry.place(relx=0.5, rely=0.83, anchor="center", width=260)
        passwort_entry.focus()

        Button_Anmelden.place_forget()
        global Button_Passwort
        Button_Passwort = tk.Button(root, text="Einloggen", font=("Arial", 12, "bold"), command=lambda: Passwort_pruefen(passwort_entry), width=15)
        Button_Passwort.place(relx=0.5, rely=0.89, anchor="center")
    else:
        canvas.itemconfig(status_text_id, text="Benutzername falsch!", fill="#f87171")

Button_Anmelden = tk.Button(root, text="Weiter", font=("Arial", 12, "bold"), command=Anmelden, width=15)
Button_Anmelden.place(relx=0.5, rely=0.79, anchor="center")

Button_beenden = tk.Button(root, text="Beenden", font=("Arial", 11), command=root.destroy, width=15)
Button_beenden.place(relx=0.5, rely=0.95, anchor="center")


root.mainloop()
