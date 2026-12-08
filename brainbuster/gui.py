
# Importiere die notwendigen Module
import tkinter as tk
from pathlib import Path

# Importiere die QuizGame-Klasse aus dem game_logic-Modul
from game_logic import QuizGame

# Erstelle das Hauptfenster der Anwendung
root = tk.Tk()
root.title("Brainbuster")
root.geometry("1672x941")
aktueller_benutzername = ""

# Lade das Hintergrundbild und erstelle ein Canvas-Widget, um es anzuzeigen. Das Canvas-Widget ermöglicht es, den Hintergrund und andere Elemente wie Text und Buttons darauf zu platzieren.
Hintergrund = Path(__file__).resolve().parent / "Assets" / "Hintergrund.png"
bild1 = tk.PhotoImage(file=str(Hintergrund))

# 1. Canvas statt bild1_label verwenden (für echten transparenten Text)
canvas = tk.Canvas(root, width=1672, height=941, highlightthickness=0)
canvas.place(x=0, y=0, relwidth=1, relheight=1)
canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw")
letzte_canvas_groesse = (1672, 941)

# Die Funktion Hintergrund_zeichnen überprüft, ob bereits ein Hintergrundbild auf dem Canvas vorhanden ist. Wenn ja, wird das vorhandene Bild aktualisiert, andernfalls wird ein neues Bild erstellt. Das Hintergrundbild wird immer im Hintergrund des Canvas platziert.
def Hintergrund_zeichnen():
    global canvas_bild_id
    hintergrund_ids = canvas.find_withtag("hintergrund")
    if hintergrund_ids:
        canvas_bild_id = hintergrund_ids[0]
        canvas.coords(canvas_bild_id, 0, 0)
        canvas.itemconfig(canvas_bild_id, image=bild1)
    else:
        canvas_bild_id = canvas.create_image(
            0, 0, image=bild1, anchor="nw", tags="hintergrund"
        )
    canvas.tag_lower(canvas_bild_id) # Hintergrund immer im Hintergrund des Canvas platzieren

# Die Funktion Fenster_groesse_geaendert wird aufgerufen, wenn die Größe des Fensters geändert wird. Sie berechnet die Skalierungsfaktoren für die Breite und Höhe des Canvas und skaliert alle Canvas-Elemente entsprechend. Dadurch bleibt das Layout der Anwendung auch bei Größenänderungen des Fensters konsistent.
def Fenster_groesse_geaendert(event):
    global letzte_canvas_groesse
    breite, hoehe = event.width, event.height
    alte_breite, alte_hoehe = letzte_canvas_groesse
    if breite < 2 or hoehe < 2 or alte_breite < 2 or alte_hoehe < 2:
        return

    faktor_x = breite / alte_breite
    faktor_y = hoehe / alte_hoehe
    # Canvas-Texte wie platzierte Buttons positionieren: Koordinaten mitskalieren,
    # Schriftgröße und Textbreite jedoch unverändert lassen.
    canvas.scale("all", 0, 0, faktor_x, faktor_y)

    letzte_canvas_groesse = (breite, hoehe)
    Hintergrund_zeichnen()

# Binde die Funktion Fenster_groesse_geaendert an das <Configure>-Ereignis des Canvas, sodass sie aufgerufen wird, wenn die Größe des Fensters geändert wird.
canvas.bind("<Configure>", Fenster_groesse_geaendert)

#Text transparent direkt aufs Bild schreiben 
canvas.create_text(836, 590, text="Benutzername:", font=("Arial", 16, "bold"), fill="white")

# Status-Text als Canvas-Objekt anlegen (am Anfang leer = komplett unsichtbar)
status_text_id = canvas.create_text(836, 685, text="", font=("Arial", 13, "bold"), fill="white")

#Definieren des Eingabefeldes für den Benutzernamen
benutzername_entry = tk.Entry(root, bg="white", fg="black", relief="solid", bd=2, font=("Arial", 14), justify="center")
benutzername_entry.place(relx=0.5, rely=0.68, anchor="center", width=260)
benutzername_entry.focus()


#Definieren der Funktion für die persönliche Oberfläche, die nach erfolgreicher Anmeldung angezeigt wird. Sie entfernt die Anmeldefelder und Buttons, zeigt den Hintergrund erneut an und erstellt Buttons für das Starten des Spiels, das Anzeigen der Rangliste und das Beenden des Spiels.
def Persoenliche_Oberflaeche():
    global canvas_bild_id
    # Anmeldefelder und bisherige Buttons entfernen
    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()

    # Canvas leeren und Hintergrund erneut anzeigen
    canvas.delete("all")
    canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw", tags="hintergrund")

    #canvas beschreibt den Text "Willkommen, {aktueller_benutzername}!" in der Mitte des Bildschirms, um den Benutzer nach erfolgreicher Anmeldung zu begrüßen.
    #der befehl canvas unterscheidet sich von canvas.create_text, da er den Text direkt auf dem Canvas platziert, während canvas.create_text ein neues Textobjekt erstellt. Der Text wird in weißer Farbe und mit einer Schriftgröße von 28 Punkten angezeigt.
    canvas.create_text(
        836, 450,
        text=f"Willkommen, {aktueller_benutzername}!",
        font=("Arial", 28, "bold"),
        fill="white"
    )
    #Die Buttons für das Starten des Spiels, das Anzeigen der Rangliste und das Beenden des Spiels werden erstellt und auf dem Canvas platziert. Jeder Button ist mit einer entsprechenden Funktion verknüpft, die beim Klicken auf den Button ausgeführt wird.
    Button_Spiel = tk.Button(
        root, text="Spiel starten",
        command=Spiel_starten
    )
    Button_Spiel.place(relx=0.5, rely=0.62, anchor="center")

    #Button für die Rangliste
    Button_Rangliste = tk.Button(
        root, text="Rangliste",
        command=lambda: root.Rangliste_oeffnen()  # Hier wird die Funktion Rangliste öffnen aufgerufen
    )
    Button_Rangliste.place(relx=0.5, rely=0.70, anchor="center")

    #Button für das Beenden des Spiels
    Button_Ausloggen = tk.Button(
        root, text="Spiel beenden",
        command=lambda: root.destroy()  # Hier wird die Funktion Anmeldung zurück aufgerufen
    )
    Button_Ausloggen.place(relx=0.5, rely=0.78, anchor="center")
        

spiel = None
aktuelle_frage_nummer = 0

#Die Funktion Spiel_starten initialisiert ein neues Quiz-Spiel, setzt die aktuelle Frage auf die erste Frage und ruft die Funktion Frage_anzeigen auf, um die erste Frage anzuzeigen.
def Spiel_starten():
    global spiel, aktuelle_frage_nummer
    spiel = QuizGame()
    aktuelle_frage_nummer = 0
    Frage_anzeigen()

#Die Funktion Frage_anzeigen zeigt die aktuelle Frage und die Antwortmöglichkeiten auf dem Canvas an. Wenn alle Fragen beantwortet wurden, wird eine Zusammenfassung des Spiels angezeigt und Buttons für die nächste Runde, die persönliche Oberfläche und die Rangliste erstellt.
def Frage_anzeigen():
    global aktuelle_frage_nummer, canvas_bild_id

    # Alte Widgets entfernen und Hintergrund neu zeichnen
    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()

    canvas.delete("all")
    canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw", tags="hintergrund")

    #Die aktuelle Frage wird aus dem Quiz-Spiel abgerufen. Wenn keine Frage mehr vorhanden ist (d.h. das Spiel ist beendet), wird eine Nachricht mit der Gesamtpunktzahl angezeigt und Buttons für die nächste Runde, die persönliche Oberfläche und die Rangliste erstellt. Andernfalls wird die aktuelle Frage und die Antwortmöglichkeiten auf dem Canvas angezeigt.
    frage = spiel.aktuelle_frage()

    if frage is None:
        canvas.create_text(
            836, 450,
            text=f"Spiel beendet! Deine Punkte: {spiel.punkte}",
            font=("Arial", 24, "bold"),
            fill="white"
        )

        tk.Button(root, text="Nächste Runde", command=Spiel_starten).place(
            relx=0.5, rely=0.60, anchor="center"
        )
        tk.Button(root, text="Zurück zur Persönlichen Oberfläche", command=Persoenliche_Oberflaeche).place(
            relx=0.5, rely=0.68, anchor="center"
        )
        tk.Button(root, text="Rangliste", command=lambda: root.Rangliste_oeffnen()).place(
            relx=0.5, rely=0.76, anchor="center"
        )
        return
    #Die aktuelle Frage wird angezeigt, einschließlich der Frage selbst und der Antwortmöglichkeiten. Die Frage wird in der Mitte des Bildschirms angezeigt, während die Antwortmöglichkeiten als Buttons unterhalb der Frage angezeigt werden. Jeder Button ist mit einer Funktion verknüpft, die überprüft, ob die ausgewählte Antwort korrekt ist.
    aktuelle_frage_nummer += 1
    canvas.create_text(
        836, 70,
        text=f"Frage {aktuelle_frage_nummer} von 20    |    Score: {spiel.punkte}",
        font=("Arial", 18, "bold"),
        fill="white"
    )

    canvas.create_text(
        836, 420,
        text=frage["question"],
        font=("Arial", 20, "bold"),
        fill="white",
        width=900
    )
    #Die Antwortmöglichkeiten werden als Buttons unterhalb der Frage angezeigt. Jeder Button ist mit einer Funktion verknüpft, die überprüft, ob die ausgewählte Antwort korrekt ist. Die Buttons werden gleichmäßig unterhalb der Frage platziert, wobei die Position jedes Buttons basierend auf seiner Nummer in der Liste der Antwortmöglichkeiten berechnet wird.
    for nummer, antwort in enumerate(frage["answers"]):
        button = tk.Button(
            root,
            text=antwort,
            font=("Arial", 14),
            command=lambda auswahl=nummer: Antwort_geklickt(auswahl)
        )
        button.place(
            relx=0.5,
            rely=0.60 + nummer * 0.07,
            anchor="center",
            width=300
        )


#Die Funktion Antwort_geklickt überprüft, ob die ausgewählte Antwort korrekt ist, aktualisiert die Punktzahl und zeigt eine Meldung an, ob die Antwort richtig oder falsch war. Nach einer kurzen Verzögerung wird die nächste Frage angezeigt.
def Antwort_geklickt(auswahl):
    ergebnis = spiel.antwort_pruefen(auswahl)

    if ergebnis is None:
        return

    meldung = "Richtig!" if ergebnis["richtig"] else "Falsch!"

    canvas.create_text(
        836, 740,
        text=meldung,
        font=("Arial", 18, "bold"),
        fill="white"
    )

    root.after(700, Frage_anzeigen)

#Die Funktion Passwort_pruefen überprüft, ob das eingegebene Passwort korrekt ist. Wenn das Passwort korrekt ist, wird eine Erfolgsmeldung angezeigt und nach einer kurzen Verzögerung die persönliche Oberfläche aufgerufen. Wenn das Passwort falsch ist, wird eine Fehlermeldung angezeigt.
def Passwort_pruefen(passwort_entry):
    passwort = passwort_entry.get()

    if passwort == "1234":
        canvas.itemconfig(status_text_id, text="Login erfolgreich! Quiz startet...", fill="#4ade80")
        delay = 1000  # 1 Sekunde Verzögerung
        root.after(delay, Persoenliche_Oberflaeche)
    else:
        canvas.itemconfig(status_text_id, text="Passwort falsch! Bitte erneut versuchen.", fill="#f87171")

#Die Funktion Anmelden überprüft, ob der eingegebene Benutzername korrekt ist. Wenn der Benutzername korrekt ist, wird eine Erfolgsmeldung angezeigt und das Passwort-Eingabefeld sowie der "Einloggen"-Button werden erstellt. Wenn der Benutzername falsch ist, wird eine Fehlermeldung angezeigt.
def Anmelden():
    global aktueller_benutzername
    benutzername = benutzername_entry.get()

    if benutzername == "1234":
        aktueller_benutzername = benutzername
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
