#!/usr/bin/env python3
import random
import json
from pathlib import Path
from datetime import datetime

# Deutsche Wortlisten
WORDLISTS = {
    4: ["haus", "baum", "wald", "wind", "rabe", "fisch", "stein", "wort", "hand", "tisch", "brot", "gold", "herz", "licht", "nacht", "pflanze", "sonne", "mond", "stern", "raum", "blau", "rot", "grün", "gelb", "schwarz", "weiß", "grau", "braun", "rosa", "orange"],
    5: ["wordle", "tiger", "berg", "fluss", "beruf", "musik", "farbe", "traum", "strasse", "schule", "freund", "liebe", "stadt", "land", "wasser", "feuer", "erde", "luft", "bahnhof", "kirche", "computer", "telefon", "fenster", "tür", "bett", "tisch", "stuhl", "lampe", "wagen", "fahrer"],
    6: ["deutschland", "englisch", "französisch", "spanisch", "portugiesisch", "italienisch", "holländisch", "schwedisch", "dänisch", "norwegisch", "polnisch", "russisch", "türkisch", "japanisch", "chinesisch", "koreanisch", "arabisch", "hebräisch", "griechisch", "latein", "botanik", "zoologie", "geologie", "chemie", "physik", "biologie", "mathematik", "geschichte", "geographie", "philosophie"],
    7: ["schloss", "brunnen", "garten", "bahnhof", "universität", "gymnasium", "grundschule", "bibliothek", "museum", "theater", "restaurant", "cafe", "baeckerei", "maetzgerei", "apotheke", "zahnarzt", "arzt", "krankhaus", "polizei", "feuerwehr", "rathaus", "kirche", "moschee", "synagoge", "kloster", "abtei"],
}

STATS_FILE = Path.home() / ".wordle_stats.json"

class Colors:
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    GRAY = "\033[90m"
    RESET = "\033[0m"
    BOLD = "\033[1m"
    CLEAR = "\033[2J\033[H"

def load_stats():
    if STATS_FILE.exists():
        with open(STATS_FILE) as f:
            return json.load(f)
    return {"games": 0, "wins": 0, "streak": 0, "best_streak": 0}

def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f)

def get_word_length():
    print("\n" + Colors.BOLD + "🎮 WORDLE 🎮" + Colors.RESET)
    print("\nWähle Wortlänge:")
    for length in sorted(WORDLISTS.keys()):
        print(f"  {length} — {length} Buchstaben")

    while True:
        try:
            choice = int(input("\nDeine Wahl: "))
            if choice in WORDLISTS:
                return choice
            print("❌ Ungültig, bitte erneut eingeben.")
        except ValueError:
            print("❌ Bitte eine Zahl eingeben.")

def evaluate_guess(word, guess):
    result = ["gray"] * len(word)
    word_chars = list(word)
    guess_chars = list(guess)

    # Grüne (richtig positioniert)
    for i in range(len(word)):
        if guess_chars[i] == word_chars[i]:
            result[i] = "green"
            word_chars[i] = None
            guess_chars[i] = None

    # Gelbe (falsch positioniert)
    for i in range(len(guess)):
        if guess_chars[i] is not None and guess_chars[i] in word_chars:
            result[i] = "yellow"
            word_chars[word_chars.index(guess_chars[i])] = None

    return result

def color_letter(letter, color):
    if color == "green":
        return Colors.GREEN + letter.upper() + Colors.RESET
    elif color == "yellow":
        return Colors.YELLOW + letter.upper() + Colors.RESET
    else:
        return Colors.GRAY + letter.upper() + Colors.RESET

def play_game(word_length):
    word = random.choice(WORDLISTS[word_length]).lower()
    guesses = []
    max_attempts = 6

    print(Colors.CLEAR)
    print(Colors.BOLD + f"🎮 WORDLE ({word_length} Buchstaben)" + Colors.RESET)
    print(f"Du hast {max_attempts} Versuche.\n")
    print("Legende:")
    print(f"  {Colors.GREEN}A{Colors.RESET} = richtig & richtige Position")
    print(f"  {Colors.YELLOW}A{Colors.RESET} = richtig aber falsche Position")
    print(f"  {Colors.GRAY}A{Colors.RESET} = nicht im Wort\n")

    while len(guesses) < max_attempts:
        while True:
            guess = input(f"\nVersuch {len(guesses) + 1}/{max_attempts}: ").strip().lower()
            if len(guess) == word_length and guess.isalpha():
                break
            print(f"❌ Bitte genau {word_length} Buchstaben eingeben.")

        result = evaluate_guess(word, guess)
        guesses.append((guess, result))

        # Anzeige
        colored_guess = " ".join(color_letter(guess[i], result[i]) for i in range(len(guess)))
        print(f"  {colored_guess}")

        if guess == word:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 GEWONNEN!{Colors.RESET}")
            print(f"Das Wort war: {Colors.GREEN}{word.upper()}{Colors.RESET}")
            print(f"Du hast {len(guesses)} Versuch(e) gebraucht!")
            return True

        # Statistik
        remaining = max_attempts - len(guesses)
        print(f"Noch {remaining} Versuch(e) übrig.")

    print(f"\n{Colors.GRAY}{Colors.BOLD}💀 GAME OVER{Colors.RESET}")
    print(f"Das Wort war: {Colors.GREEN}{word.upper()}{Colors.RESET}")
    return False

def main():
    stats = load_stats()

    while True:
        word_length = get_word_length()
        won = play_game(word_length)

        stats["games"] += 1
        if won:
            stats["wins"] += 1
            stats["streak"] += 1
            stats["best_streak"] = max(stats["best_streak"], stats["streak"])
        else:
            stats["streak"] = 0

        save_stats(stats)

        # Statistiken anzeigen
        win_rate = (stats["wins"] / stats["games"] * 100) if stats["games"] > 0 else 0
        print(f"\n{Colors.BOLD}📊 STATISTIK{Colors.RESET}")
        print(f"  Spiele: {stats['games']}")
        print(f"  Gewonnen: {stats['wins']} ({win_rate:.1f}%)")
        print(f"  Aktuelle Serie: {stats['streak']}")
        print(f"  Beste Serie: {stats['best_streak']}")

        again = input("\nNoch ein Spiel? (j/n): ").strip().lower()
        if again not in ["j", "ja", "y", "yes"]:
            print(f"\n{Colors.BOLD}Bis bald! 👋{Colors.RESET}\n")
            break

if __name__ == "__main__":
    main()
