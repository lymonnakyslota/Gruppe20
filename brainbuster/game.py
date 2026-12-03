from questions import questions


def start_game():
    score = 0

    print("==========================")
    print("      BRAINBUSTERS")
    print("==========================")
    print("Willkommen zum Quiz!")
    print()

    for question in questions:
        print("Kategorie:", question["category"])
        print()
        print(question["question"])

        for letter, answer in question["answers"].items():
            print(letter + ":", answer)

        print()
        user_answer = input("Deine Antwort (A, B, C oder D): ")
        user_answer = user_answer.upper()

        if user_answer == question["correct_answer"]:
            print("Richtig! Gut gemacht!")
            score += question["points"]
        else:
            print("Leider falsch!")
            print("Die richtige Antwort ist:",
                  question["correct_answer"])

        print("--------------------------")

    print("Das Quiz ist beendet!")
    print("Deine Punktzahl:", score, "von",
          len(questions) * 10)


start_game()