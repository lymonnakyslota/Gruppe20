

# Programmbibliotheken für Fenster, Dateien, Zufall und Zeitmessung.
import tkinter as tk
from pathlib import Path
import sys
import random
import time


# Klassen und Hilfsfunktionen für das Quiz sowie die Rangliste.
from game_logic import QuizGame, kategorien_laden_aus_db
from rangliste import format_ranking, get_top, save_score, _name_key

# Pfade zu Accounts, Datenbank und Fragen werden für spätere Zugriffe festgelegt.
accounts_ordner = Path(__file__).resolve().parent / "Accounts"
if str(accounts_ordner) not in sys.path:
    sys.path.insert(0, str(accounts_ordner))
from Accounts.datenbank import init_db, create_user, login

# Datenbankverbindung wird beim Programmstart initialisiert.
account_db = init_db(
    db_file=str(accounts_ordner / "users.db"),
    schema_file=str(accounts_ordner / "schema.sql"),
)

# Das Modul import_questions liegt im Unterordner Questions.
questions_ordner = Path(__file__).resolve().parent / "Questions"
if str(questions_ordner) not in sys.path:
    sys.path.insert(0, str(questions_ordner))

# Hauptfenster und globale Benutzer-, Score- und Eingabevariablen werden erstellt.
root = tk.Tk()
root.title("Brainbuster")
root.geometry("1672x941")
aktueller_benutzername = ""
passwort_entry = None
letzter_score = None
letzter_score_spieler = None

# Hintergrundbild wird geladen und auf einem Canvas als Grundlage angezeigt.
Hintergrund = Path(__file__).resolve().parent / "Assets" / "Hintergrund.png"
bild1 = tk.PhotoImage(file=str(Hintergrund))

# 1. Canvas statt bild1_label verwenden (für echten transparenten Text)
canvas = tk.Canvas(root, width=1672, height=941, highlightthickness=0)
canvas.place(x=0, y=0, relwidth=1, relheight=1)
canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw")
letzte_canvas_groesse = (1672, 941)


# Zeichnet den Hintergrund auf dem Canvas oder aktualisiert das vorhandene Bild.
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
    canvas.tag_lower(canvas_bild_id)


# Passt beim Ändern der Fenstergröße alle Canvas-Elemente proportional an.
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
    # Alle Canvas-Texte sollen auch bei geänderter Fensterbreite mittig bleiben.
    for item in canvas.find_all():
        if canvas.type(item) == "text":
            koordinaten = canvas.coords(item)
            if koordinaten:
                canvas.coords(item, breite / 2, *koordinaten[1:])

    # Antwort-Rückmeldung und Punkte bleiben mit den festen Platzhalter-Positionen
    # im Verhältnis zum Fenster. So springen sie nicht nach einer Größenänderung.
    for item in canvas.find_withtag("feedback_status"):
        canvas.coords(item, breite / 2, hoehe * 770 / 941)
    for item in canvas.find_withtag("feedback_punkte"):
        canvas.coords(item, breite / 2, hoehe * 800 / 941)

    letzte_canvas_groesse = (breite, hoehe)
    Hintergrund_zeichnen()


# Verbindet Größenänderungen des Fensters mit der Anpassungsfunktion.
canvas.bind("<Configure>", Fenster_groesse_geaendert)

# Oberfläche für die Anmeldung: Benutzername, Status und Eingabefeld anzeigen.
# 2. Text völlig transparent direkt aufs Bild schreiben (ohne Kasten!)
canvas.create_text(836, 590, text="Benutzername:", font=("Arial", 16, "bold"), fill="white")

# Status-Text als Canvas-Objekt anlegen (am Anfang leer = komplett unsichtbar)
status_text_id = canvas.create_text(836, 685, text="", font=("Arial", 13, "bold"), fill="white")


benutzername_entry = tk.Entry(root, bg="white", fg="black", relief="solid", bd=2, font=("Arial", 14), justify="center")
benutzername_entry.place(relx=0.5, rely=0.68, anchor="center", width=260)
benutzername_entry.focus()

# Öffnet die Top-10-Rangliste und zeigt optional den letzten eigenen Score an.
def Rangliste_oeffnen():
    """Zeigt die Top-10-Rangliste auf dem Canvas an."""
    # Salem
    global canvas_bild_id

    # Anmeldefelder und bisherige Buttons entfernen
    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()

    # Canvas leeren und Hintergrund erneut anzeigen
    canvas.delete("all")
    canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw", tags="hintergrund")

    canvas.create_text(
        (836, 120),
        text="Rangliste",
        font=("Arial", 30, "bold"),
        fill="white"
    )

    eintraege = format_ranking(get_top(10))
    if eintraege:
        text = eintraege
    else:
        text = "Noch keine Ergebnisse gespeichert."

    canvas.create_text(
        (836, 420),
        text=text,
        font=("Arial", 18),
        fill="white",
        justify="left"
    )

    if (
        letzter_score is not None
        and _name_key(letzter_score_spieler) == _name_key(aktueller_benutzername)
    ):
        canvas.create_text(
            836, 740,
            text=f"Dein zuletzt gespielter Score: {letzter_score}",
            font=("Arial", 16, "bold"),
            fill="#4ade80",
        )

    tk.Button(
        root, text="Zurück",
        command=Persoenliche_Oberflaeche
    ).place(relx=0.5, rely=0.88, anchor="center")

# Zeigt nach erfolgreicher Anmeldung die persönliche Hauptoberfläche mit Menüs.
def Persoenliche_Oberflaeche():
    global canvas_bild_id
    # Anmeldefelder und bisherige Buttons entfernen
    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()

    # Canvas leeren und Hintergrund erneut anzeigen
    canvas.delete("all")
    canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw", tags="hintergrund")

    canvas.create_text(
        836, 450,
        text=f"Willkommen, {aktueller_benutzername}!",
        font=("Arial", 28, "bold"),
        fill="white"
    )

    Button_Spiel = tk.Button(
        root, text="Spiel starten",
        command=Spiel_starten
    )
    Button_Spiel.place(relx=0.5, rely=0.62, anchor="center")

    Button_Rangliste = tk.Button(
        root, text="Rangliste",
        command=Rangliste_oeffnen   # Hier wird die Funktion Rangliste öffnen aufgerufen
    )
    Button_Rangliste.place(relx=0.5, rely=0.70, anchor="center")

    Button_Ausloggen = tk.Button(
        root, text="Spiel beenden",
        command=lambda: root.destroy()  # Hier wird die Funktion Anmeldung zurück aufgerufen
    )
    Button_Ausloggen.place(relx=0.5, rely=0.78, anchor="center")
        

# Globale Spiel-, Runden-, Kategorien- und Timerdaten verwalten den Quizablauf.
spiel = None
aktuelle_frage_nummer = 0
spiel_gespeichert = False
antwort_buttons = []
spiel_fragen_attribut = None
spiel_kategorien = []
FRAGEN_PRO_RUNDE = 20
frage_startzeit = None
timer_after_id = None
timer_text_id = None


# Aktualisiert die angezeigte Antwortzeit während einer laufenden Frage.
def Timer_aktualisieren():
    global timer_after_id
    if frage_startzeit is None or timer_text_id is None:
        return
    vergangen = int(time.monotonic() - frage_startzeit)
    canvas.itemconfig(timer_text_id, text=f"Zeit: {vergangen} s")
    timer_after_id = root.after(200, Timer_aktualisieren)

# Startet eine neue Spielrunde und öffnet anschließend die Kategorieauswahl.
def Spiel_starten():
    global spiel, aktuelle_frage_nummer, spiel_gespeichert
    # QuizGame lädt Fragen und Kategorien ausschließlich aus der Datenbank.
    spiel = QuizGame()
    aktuelle_frage_nummer = 0
    spiel_gespeichert = False
    Kategorie_auswaehlen()


# Baut die Oberfläche mit zufälliger Auswahl, allen Kategorien und Einzelauswahl auf.
def Kategorie_auswaehlen():
    """Zeigt vor der ersten Frage die Kategorie-Auswahl an."""
    global canvas_bild_id, spiel_fragen_attribut, spiel_kategorien

    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()
    canvas.delete("all")
    canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw", tags="hintergrund")
    canvas.create_text(836, 180, text="Kategorie auswählen", font=("Arial", 28, "bold"), fill="white")

    spiel_fragen_attribut = None
    # Kategorien aus der gesamten Datenbank laden; die zufällige Spielrunde
    # enthält nur Fragen einer einzigen Kategorie.
    spiel_kategorien = kategorien_laden_aus_db()
    kategorieschluessel = ("category", "category_name", "kategorie")
    fragen = None
    for attribut, wert in vars(spiel).items():
        if isinstance(wert, list) and wert and all(isinstance(frage, dict) for frage in wert):
            if any(any(frage.get(key) for key in kategorieschluessel) for frage in wert):
                fragen = wert
                spiel_fragen_attribut = attribut
                break

    if not spiel_kategorien and fragen is not None:
        for frage in fragen:
            kategorie = next((frage.get(key) for key in kategorieschluessel if frage.get(key)), None)
            if kategorie is not None and str(kategorie) not in spiel_kategorien:
                spiel_kategorien.append(str(kategorie))

    tk.Button(root, text="Random", width=24, command=lambda: Kategorie_starten("random")).place(
        relx=0.5, rely=0.34, anchor="center"
    )
    tk.Button(root, text="Alle Kategorien", width=24, command=lambda: Kategorie_starten("all")).place(
        relx=0.5, rely=0.42, anchor="center"
    )
    for nummer, kategorie in enumerate(spiel_kategorien):
        tk.Button(root, text=kategorie, width=24,
                  command=lambda auswahl=kategorie: Kategorie_starten(auswahl)).place(
            relx=0.5, rely=0.50 + nummer * 0.07, anchor="center"
        )
    tk.Button(root, text="Zurück", width=24, command=Persoenliche_Oberflaeche).place(
        relx=0.5, rely=0.92, anchor="center"
    )


# Lädt die gewählte Kategorie und stellt die zwanzig Fragen für die Runde zusammen.
def Kategorie_starten(auswahl):
    global aktuelle_frage_nummer, spiel
    if auswahl == "random" and spiel_kategorien:
        auswahl = random.choice(spiel_kategorien)

    # Nicht aus dem zufällig geladenen Start-Fragensatz filtern: dieser Satz
    # stammt nur aus einer Kategorie. Stattdessen die gewählte Kategorie direkt
    # aus der Datenbank laden.
    if auswahl == "all":
        alle_fragen = []
        for kategorie in spiel_kategorien:
            alle_fragen.extend(QuizGame(kategorie=kategorie).fragen)
        if spiel_fragen_attribut:
            setattr(spiel, spiel_fragen_attribut, alle_fragen)
    elif auswahl in spiel_kategorien:
        spiel = QuizGame(kategorie=auswahl)

    fragen = getattr(spiel, spiel_fragen_attribut, None) if spiel_fragen_attribut else None
    if isinstance(fragen, list) and fragen:
        alle_fragen = list(fragen)
        fragenpool = list(alle_fragen)
        if auswahl != "all":
            schluessel = ("category", "category_name", "kategorie")
            gefiltert = [
                frage for frage in alle_fragen
                if str(next((frage.get(key) for key in schluessel if frage.get(key)), "")) == auswahl
            ]
            if gefiltert:
                fragenpool = gefiltert

        # Kategorie-Fragen zuerst verwenden und fehlende Plätze mit Fragen
        # aus allen Kategorien auffüllen, ohne Fragen zu wiederholen.
        rundenfragen = []
        gesehen = set()
        for pool in (fragenpool, alle_fragen):
            stapel = list(pool)
            random.shuffle(stapel)
            for frage in stapel:
                text = frage.get("question")
                identitaet = (
                    str(text).strip().casefold()
                    if text is not None
                    else str(frage.get("id", repr(frage)))
                )
                if identitaet in gesehen:
                    continue
                gesehen.add(identitaet)
                rundenfragen.append(frage)
                if len(rundenfragen) == FRAGEN_PRO_RUNDE:
                    break
            if len(rundenfragen) == FRAGEN_PRO_RUNDE:
                break
        if rundenfragen:
            setattr(spiel, spiel_fragen_attribut, rundenfragen)
    aktuelle_frage_nummer = 0
    Frage_anzeigen()


# Zeigt die aktuelle Frage, den Timer, den Score und die Antwortmöglichkeiten an.
def Frage_anzeigen():
    global aktuelle_frage_nummer, canvas_bild_id, spiel_gespeichert, antwort_buttons
    global frage_startzeit, timer_after_id, timer_text_id
    global letzter_score, letzter_score_spieler

    if timer_after_id is not None:
        root.after_cancel(timer_after_id)
        timer_after_id = None
    frage_startzeit = None
    timer_text_id = None

    # Alte Widgets entfernen und Hintergrund neu zeichnen
    for widget in root.winfo_children():
        if widget is not canvas:
            widget.destroy()

    canvas.delete("all")
    canvas_bild_id = canvas.create_image(0, 0, image=bild1, anchor="nw", tags="hintergrund")
    antwort_buttons = []

    frage = spiel.aktuelle_frage()

    if frage is None:

                # Salem: Punktzahl am Spielende speichern, damit die Rangliste sie findet
        spieler = aktueller_benutzername or "Gast"
        if not spiel_gespeichert:
            save_score(spieler, spiel.punkte)
            spiel_gespeichert = True
        letzter_score = spiel.punkte
        letzter_score_spieler = spieler

        # P4.3 (Must): Rangliste direkt am Spielende anzeigen, nicht nur per Button.
        # Salem: Platz am Bestwert des Spielers messen, nicht am letzten Lauf -
        # get_top() liefert pro Spieler nur den Bestwert.
        alle = get_top(1000)
        eigener_bestwert = max(
            (punkte for name, punkte in alle
             if _name_key(name) == _name_key(spieler)),
            default=spiel.punkte,
        )
        platz = 1 + sum(1 for _, punkte in alle if punkte > eigener_bestwert)
        neuer_rekord = platz == 1

        canvas.create_text(
            836, 200,
            text=f"Spiel beendet! Deine Punkte: {spiel.punkte}",
            font=("Arial", 24, "bold"),
            fill="white"
        )

        canvas.create_text(
            836, 250,
            text=f"Platz {platz} von {len(alle)}" + ("  ·  Neuer Rekord!" if neuer_rekord else ""),
            font=("Arial", 15, "bold"),
            fill="#4ade80" if neuer_rekord else "#f5c542"
        )

        canvas.create_text(
            836, 290,
            text=format_ranking(alle[:10]),
            font=("Arial", 14),
            fill="white",
            justify="left",
            anchor="n"
        )

        tk.Button(root, text="Nächste Runde", command=Spiel_starten).place(
            relx=0.5, rely=0.66, anchor="center"
        )
        tk.Button(root, text="Zurück zur Persönlichen Oberfläche", command=Persoenliche_Oberflaeche).place(
            relx=0.5, rely=0.74, anchor="center"
        )
        return

    aktuelle_frage_nummer += 1
    canvas.create_text(
        836, 70,
        text=f"Frage {aktuelle_frage_nummer} von {FRAGEN_PRO_RUNDE}    |    Score: {spiel.punkte}",
        font=("Arial", 18, "bold"),
        fill="white"
    )
    timer_text_id = canvas.create_text(
        836, 110, text="Zeit: 0 s", font=("Arial", 15, "bold"), fill="white"
    )
    frage_startzeit = time.monotonic()
    Timer_aktualisieren()

    canvas.create_text(
        836, 350,
        text=frage["question"],
        font=("Arial", 20, "bold"),
        fill="white",
        width=900
    )

    for nummer, antwort in enumerate(frage["answers"]):
        button = tk.Button(
            root,
            text=antwort,
            font=("Arial", 14),
            command=lambda auswahl=nummer: Antwort_geklickt(auswahl)
        )
        button.place(
            relx=0.5,
            rely=0.55 + nummer * 0.07,
            anchor="center",
            width=300
        )
        antwort_buttons.append(button)


# Prüft die gewählte Antwort und zeigt richtige, falsche sowie Punktwerte farbig an.
def Antwort_geklickt(auswahl):
    global timer_after_id
    # Antwort_pruefen kann die aktuelle Frage bereits weiterschalten (oder am
    # Spielende auf None setzen). Die Frage daher vorher sichern.
    frage = spiel.aktuelle_frage()
    if frage is None:
        return

    antwortzeit = time.monotonic() - frage_startzeit if frage_startzeit is not None else 0
    if timer_after_id is not None:
        root.after_cancel(timer_after_id)
        timer_after_id = None
    ergebnis = spiel.antwort_pruefen(auswahl, antwortzeit=antwortzeit)

    if not isinstance(ergebnis, dict):
        return

    richtige_antwort = None
    # Zuerst die Frage durchsuchen: Ergebnis-Dictionaries enthalten teils
    # "correct" als booleschen Status und nicht als Antwort.
    for quelle, schluessel_liste in (
        (frage, ("correct_answer", "correct_index", "richtige_antwort",
                "korrekte_antwort", "richtige_antwort_index", "answer", "correct")),
        (ergebnis, ("correct_answer", "correct_index", "richtige_antwort",
                    "korrekte_antwort", "richtige_antwort_index")),
    ):
        if not isinstance(quelle, dict):
            continue
        for schluessel in schluessel_liste:
            wert = quelle.get(schluessel)
            if wert is not None and not isinstance(wert, bool):
                richtige_antwort = wert
                break
        if richtige_antwort is not None:
            break

    if isinstance(richtige_antwort, int) and not isinstance(richtige_antwort, bool):
        richtige_nummer = richtige_antwort
    elif richtige_antwort in frage.get("answers", []):
        richtige_nummer = frage["answers"].index(richtige_antwort)
    else:
        richtige_nummer = None

    for nummer, button in enumerate(antwort_buttons):
        button.config(state="disabled")
        if ergebnis["richtig"] and nummer == auswahl:
            button.config(bg="#4ade80", activebackground="#4ade80")
        elif not ergebnis["richtig"] and nummer == auswahl:
            button.config(bg="#f87171", activebackground="#f87171")
        elif not ergebnis["richtig"] and nummer == richtige_nummer:
            button.config(bg="#4ade80", activebackground="#4ade80")

    meldung = "Richtig!" if ergebnis["richtig"] else "Falsch!"

    canvas.create_text(
        836, 770,
        text=meldung,
        font=("Arial", 18, "bold"),
        fill="#4ade80" if ergebnis["richtig"] else "#f87171",
        tags="feedback_status"
    )

    grundpunkte = ergebnis.get("punkte_dazu", 0) - ergebnis.get("zeitbonus", 0)
    bonus = ergebnis.get("zeitbonus", 0)
    if bonus:
        punkte_text = f"{grundpunkte} + {bonus} Bonus = {grundpunkte + bonus} Punkte"
        canvas.create_text(
            836, 800,
            text=punkte_text,
            font=("Arial", 16, "bold"),
            fill="#f5c542",
            tags="feedback_punkte"
        )
    else:
        canvas.create_text(
            836, 800,
            text=f"{grundpunkte} Punkte",
            font=("Arial", 16, "bold"),
            fill="white",
            tags="feedback_punkte"
        )

    tk.Button(
        root,
        text="Weiter",
        font=("Arial", 12, "bold"),
        command=Frage_anzeigen
    ).place(relx=0.5, rely=0.92, anchor="center", width=140)

# Prüft Login oder Registrierung und öffnet bei Erfolg die persönliche Oberfläche.
def Passwort_pruefen(passwort_entry, registrieren=False):
    global aktueller_benutzername
    benutzername = benutzername_entry.get().strip()
    passwort = passwort_entry.get()

    if registrieren:
        if create_user(account_db, benutzername, passwort):
            aktueller_benutzername = benutzername
            canvas.itemconfig(status_text_id, text="Konto erstellt! Quiz startet...", fill="#4ade80")
            root.after(1000, Persoenliche_Oberflaeche)
        else:
            canvas.itemconfig(
                status_text_id,
                text="Registrierung fehlgeschlagen. Benutzername bereits vergeben oder Eingaben ungültig.",
                fill="#f87171",
            )
    elif login(account_db, benutzername, passwort) is not None:
        aktueller_benutzername = benutzername
        canvas.itemconfig(status_text_id, text="Login erfolgreich! Quiz startet...", fill="#4ade80")
        root.after(1000, Persoenliche_Oberflaeche)
    else:
        canvas.itemconfig(status_text_id, text="Benutzername oder Passwort falsch!", fill="#f87171")


# Blendet das Passwortfeld ein und setzt den passenden Login- oder Registrieren-Button.
def Passwort_eingabe(registrieren=False):
    global passwort_entry, Button_Passwort
    if not benutzername_entry.get().strip():
        canvas.itemconfig(status_text_id, text="Bitte zuerst einen Benutzernamen eingeben.", fill="#f87171")
        return

    if passwort_entry is not None and passwort_entry.winfo_exists():
        passwort_entry.destroy()
    canvas.delete("passwort_label")
    canvas.create_text(
        836, 735, text="Passwort:", font=("Arial", 16, "bold"),
        fill="white", tags="passwort_label"
    )
    passwort_entry = tk.Entry(
        root, show="*", bg="white", fg="black", relief="solid", bd=2,
        font=("Arial", 14), justify="center"
    )
    passwort_entry.place(relx=0.5, rely=0.83, anchor="center", width=260)
    passwort_entry.focus()
    Button_Anmelden.place_forget()
    Button_Registrieren.place_forget()
    Button_Passwort = tk.Button(
        root,
        text="Registrieren" if registrieren else "Einloggen",
        font=("Arial", 12, "bold"),
        command=lambda: Passwort_pruefen(passwort_entry, registrieren),
        width=15,
    )
    Button_Passwort.place(relx=0.5, rely=0.89, anchor="center")

# Startet den normalen Login-Vorgang über das Passwortfeld.
def Anmelden():
    Passwort_eingabe(registrieren=False)

# Erstellt die Anmelde-, Registrier- und Beenden-Schaltflächen der Startseite.
Button_Anmelden = tk.Button(root, text="Weiter", font=("Arial", 12, "bold"), command=Anmelden, width=15)
Button_Anmelden.place(relx=0.5, rely=0.79, anchor="center")

#Hier wird die Schaltfläche "Registrieren" erstellt, die den Benutzer zur Passwort-Eingabe für die Registrierung weiterleitet. Die Schaltfläche wird auf dem Hauptfenster positioniert.
Button_Registrieren = tk.Button(
    root, text="Registrieren", font=("Arial", 12, "bold"),
    command=lambda: Passwort_eingabe(registrieren=True), width=15
)
Button_Registrieren.place(relx=0.5, rely=0.85, anchor="center")

Button_beenden = tk.Button(root, text="Beenden", font=("Arial", 11), command=root.destroy, width=15)
Button_beenden.place(relx=0.5, rely=0.95, anchor="center")


# Startet die Tkinter-Ereignisschleife und hält das Programmfenster geöffnet.
root.mainloop()
