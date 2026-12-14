
#Hier wird die Konsole für das Brainbuster-Quizspiel implementiert. Sie ermöglicht Benutzern, sich anzumelden, zu registrieren, als Gast zu spielen, Fragen aus verschiedenen Kategorien zu beantworten und ihre Punktzahl in einer Rangliste zu speichern.
import argparse
import os
from pathlib import Path
import random
import subprocess
import sys
import time

def clear_screen():
	"""Leert das Terminal für eine aufgeräumte Anzeige (nur wenn interaktiv)."""
	if sys.stdout and hasattr(sys.stdout, "isatty") and sys.stdout.isatty():
		subprocess.run("cls" if os.name == "nt" else "clear", shell=True)

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
	try:
		sys.stdout.reconfigure(encoding="utf-8", errors="replace")
	except Exception:
		pass

from game_logic import QuizGame, kategorien_laden_aus_db
from rangliste import format_ranking, get_top, save_score

#Hier werden die Pfade zu den relevanten Verzeichnissen und Dateien festgelegt, einschließlich der Basisverzeichnisse für Konten und Fragen. Außerdem wird sichergestellt, dass diese Verzeichnisse im Systempfad enthalten sind, damit die entsprechenden Module importiert werden können.
BASE_DIR = Path(__file__).resolve().parent
ACCOUNTS_DIR = BASE_DIR / "Accounts"
QUESTIONS_DIR = BASE_DIR / "Questions"

# Die Datenbankmodule und der Fragenimport befinden sich in Unterordnern.
for folder in (BASE_DIR, ACCOUNTS_DIR, QUESTIONS_DIR):
	if str(folder) not in sys.path:
		sys.path.insert(0, str(folder))

from Accounts.datenbank import create_user, init_db, login

#Hier wird die Datenbank für Benutzerkonten initialisiert, indem die Funktion `init_db` aus dem Modul `Accounts.datenbank` aufgerufen wird. Die Datenbankdatei und das Schema werden aus den entsprechenden Pfaden geladen.
account_db = init_db(
	db_file=str(ACCOUNTS_DIR / "users.db"),
	schema_file=str(ACCOUNTS_DIR / "schema.sql"),
)

def create_argument_parser():
	parser = argparse.ArgumentParser(
		prog="Konsole.py",
		description="BrainBuster – Das interaktive Quiz- und Lernspiel (Konsolen-Version).",
		formatter_class=argparse.RawDescriptionHelpFormatter,
		epilog="""\
Steuerungshilfe im Spiel:
  In Menüs:   Nummer der gewünschten Option eingeben oder 'h' für Hilfe.
  Beim Quiz:  Nummer der gewünschten Antwort (1-4) eingeben oder 'q' zum Beenden.
  Ablauf:     Nach jeder Antwort geht es mit Enter zur nächsten Frage weiter.
""",
	)
	parser.add_argument(
		"-r", "--ranking",
		action="store_true",
		help="Zeigt direkt die Top-10-Rangliste an und beendet das Programm.",
	)
	parser.add_argument(
		"-g", "--guest",
		action="store_true",
		help="Startet das Spiel direkt als Gast (ohne Anmeldedialog).",
	)
	return parser


def show_help():
	parser = create_argument_parser()
	parser.print_help()

#Hier wird die Funktion `authenticate` definiert, die den Benutzer auffordert, sich entweder einzuloggen, ein neues Konto zu erstellen oder als Gast zu spielen. Die Funktion überprüft die Eingaben und gibt den Benutzernamen zurück, wenn die Authentifizierung erfolgreich ist.
def authenticate():
	while True:
		print("\n=== Brainbuster ===\n1. Einloggen\n2. Registrieren\n3. Als Gast spielen\nq. Beenden")
		choice = input("Auswahl: ").strip()
		if choice.lower() in ("q", "quit", "exit"):
			print("Auf Wiedersehen!")
			sys.exit(0)
		if choice == "3":
			return "Gast"
		if choice.lower() in ("h", "help"):
			show_help()
			continue
		if choice not in ("1", "2"):
			print("Bitte 1, 2, 3 oder 'q' eingeben (oder 'h' für Hilfe).")
			continue

		username = input("Benutzername: ").strip()
		password = input("Passwort: ")
		if choice == "1":
			if login(account_db, username, password) is not None:
				print(f"Willkommen, {username}!")
				return username
			print("Benutzername oder Passwort falsch.")
		elif create_user(account_db, username, password):
			print(f"Konto erstellt. Willkommen, {username}!")
			return username
		else:
			print("Registrierung fehlgeschlagen: Benutzername vergeben oder Passwort nicht mindestens 8 Zeichen lang.")

#Hier wird die Funktion `show_ranking` definiert, die die Top-Ergebnisse aus der Rangliste abruft und formatiert anzeigt. Wenn noch keine Ergebnisse gespeichert sind, wird eine entsprechende Nachricht ausgegeben.
def show_ranking():
	print("\n=== Rangliste ===")
	print(format_ranking(get_top(10)) or "Noch keine Ergebnisse gespeichert.")

#Hier wird die Funktion `find_question_list` definiert, die in einem `QuizGame`-Objekt nach einer Liste von Fragen sucht, die Kategorien enthalten. Sie gibt den Attributnamen und die gefundenen Kategorien zurück.
def find_question_list(game):
	"""Findet in QuizGame die Fragenliste samt eventuell vorhandenen Kategorien."""
	category_keys = ("category", "category_name", "kategorie")
	for attribute, questions in vars(game).items():
		if (isinstance(questions, list) and questions
				and all(isinstance(question, dict) for question in questions)
				and any(any(question.get(key) for key in category_keys) for question in questions)):
			categories = []
			for question in questions:
				category = next((question.get(key) for key in category_keys if question.get(key)), None)
				if category is not None and str(category) not in categories:
					categories.append(str(category))
			return attribute, categories
	return None, []

#Hier wird die Funktion `choose_category` definiert, die es dem Benutzer ermöglicht, eine Kategorie für das Quiz auszuwählen. Der Benutzer kann entweder alle Kategorien auswählen, eine zufällige Kategorie wählen oder eine spezifische Kategorie aus der Liste auswählen. Die ausgewählten Fragen werden dann im `QuizGame`-Objekt gefiltert.
def choose_category(game):
	attribute, loaded_categories = find_question_list(game)
	# Die Start-Fragenliste stammt eventuell nur aus einer zufälligen Kategorie.
	# Für die Auswahl die Kategorien daher vollständig aus der Datenbank holen.
	categories = kategorien_laden_aus_db() or loaded_categories
	if attribute is None:
		attribute = "fragen" if hasattr(game, "fragen") else None
	if attribute is None or not categories:
		return

	print("\n=== Kategorie auswählen ===\n0. Alle Kategorien\nr. Zufällige Kategorie")
	for number, category in enumerate(categories, start=1):
		print(f"{number}. {category}")
	print("q. Zurück zum Hauptmenü")

	while True:
		choice = input("Auswahl: ").strip().lower()
		if choice in ("q", "quit", "exit", "b"):
			return "abgebrochen"
		if choice == "0":
			selected = "all"
		elif choice == "r":
			selected = random.choice(categories) if categories else "all"
		elif choice.isdigit() and 1 <= int(choice) <= len(categories):
			selected = categories[int(choice) - 1]
		else:
			print("Ungültige Auswahl.")
			continue

		if selected == "all":
			questions = []
			for category in categories:
				category_game = QuizGame(kategorie=category)
				questions.extend(getattr(category_game, attribute, []))
			fragenpool = list(questions)
		else:
			category_game = QuizGame(kategorie=selected)
			fragenpool = list(getattr(category_game, attribute, []))
			questions = fragenpool

		# Wie in der GUI: Bis zu 20 Fragen mischen, zuerst aus der gewählten
		# Kategorie und fehlende Plätze mit Fragen aus allen Kategorien auffüllen.
		rundenfragen = []
		gesehen = set()
		for pool in (fragenpool, questions):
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
				if len(rundenfragen) == 20:
					break
			if len(rundenfragen) == 20:
				break

		if rundenfragen:
			setattr(game, attribute, rundenfragen)
		return


def correct_answer_index(question, result):
	fields = ("correct_answer", "correct_index", "richtige_antwort", "korrekte_antwort",
			  "richtige_antwort_index", "answer", "correct")
	for source in (question, result):
		if not isinstance(source, dict):
			continue
		for field in fields:
			value = source.get(field)
			if value is None or isinstance(value, bool):
				continue
			if isinstance(value, int):
				return value
			answers = question.get("answers", [])
			if value in answers:
				return answers.index(value)
	return None


def play_quiz(username):
	game = QuizGame()
	if choose_category(game) == "abgebrochen":
		return
	question_number = 0
	total_questions = len(getattr(game, "fragen", [])) or 20

	while True:
		question = game.aktuelle_frage()
		if question is None:
			clear_screen()
			print("\n" + "=" * 52)
			print(f"  SPIEL BEENDET! Deine Punkte: {game.punkte}")
			print("=" * 52 + "\n")
			save_score(username or "Gast", game.punkte)
			show_ranking()
			return

		question_number += 1
		clear_screen()
		print("=" * 52)
		print(f"  FRAGE {question_number:02d} / {total_questions:02d}   |   PUNKTESTAND: {game.punkte}")
		print("=" * 52)
		print(f"\n  {question['question']}\n")
		for number, answer in enumerate(question["answers"], start=1):
			print(f"    {number}) {answer}")
		print()

		answer_start = time.monotonic()
		while True:
			choice = input("  Deine Antwort [1-4]: ").strip()
			if choice.lower() in ("q", "quit", "exit", "x", ":q", "b", "beenden"):
				clear_screen()
				print(f"\nQuiz vorzeitig beendet! Deine Punkte: {game.punkte}\n")
				save_score(username or "Gast", game.punkte)
				show_ranking()
				return
			if choice.isdigit() and 1 <= int(choice) <= len(question["answers"]):
				selected = int(choice) - 1
				answer_time = time.monotonic() - answer_start
				break
			print("  Bitte wähle eine Zahl von 1 bis 4 (oder 'q' zum Beenden).")

		result = game.antwort_pruefen(selected, antwortzeit=answer_time)
		print()
		if isinstance(result, dict) and result.get("richtig"):
			print("  [✓] Richtig!")
			if result.get("zeitbonus", 0):
				print(f"      Zeitbonus: +{result['zeitbonus']} Punkte")
		else:
			correct = correct_answer_index(question, result)
			if correct is not None and 0 <= correct < len(question["answers"]):
				print(f"  [✗] Falsch! Richtige Lösung: {question['answers'][correct]}")
			else:
				print("  [✗] Falsch!")

		print()
		next_action = input("  Weiter mit [Enter]...").strip().lower()
		if next_action in ("q", "quit", "exit", "x", ":q", "b", "beenden"):
			clear_screen()
			print(f"\nQuiz vorzeitig beendet! Deine Punkte: {game.punkte}\n")
			save_score(username or "Gast", game.punkte)
			show_ranking()
			return


def main(initial_user=None):
	username = initial_user or authenticate()
	while True:
		print(f"\n=== Brainbuster — {username} ===\n1. Spiel starten\n2. Rangliste\n3. Beenden (oder 'q')")
		choice = input("Auswahl: ").strip()
		if choice == "1":
			play_quiz(username)
		elif choice == "2":
			show_ranking()
		elif choice.lower() in ("3", "q", "quit", "exit"):
			print("Auf Wiedersehen!")
			return
		elif choice.lower() in ("h", "help"):
			show_help()
		else:
			print("Bitte 1, 2, 3 oder 'q' eingeben (oder 'h' für Hilfe).")


if __name__ == "__main__":
	parser = create_argument_parser()
	args = parser.parse_args()

	if args.ranking:
		show_ranking()
	elif args.guest:
		main(initial_user="Gast")
	else:
		main()
