#!/usr/bin/env python3

import sys

BEST_OPENERS = [
    "salet", "slate", "trace", "crane", "raise",
    "stare", "aeros", "soare"
]

class WordleSolver:
    def __init__(self, word_file="words.txt"):
        self.words = self.load_words(word_file)
        self.remaining_words = self.words.copy()

        self.known_positions = {}      # position -> letter (green)
        self.yellow_letters = {}       # letter -> forbidden positions
        self.gray_letters = set()      # excluded letters

        self.page = 0
        self.page_size = 15

    # --------------------------------------------------
    # Loading & ranking
    # --------------------------------------------------
    def load_words(self, word_file):
        words = set()
        try:
            with open(word_file, "r") as f:
                for line in f:
                    w = "".join(c for c in line.strip().lower() if c.isalpha())
                    if len(w) == 5:
                        words.add(w)
        except FileNotFoundError:
            print(f"❌ Word file '{word_file}' not found.")
            sys.exit(1)
        return sorted(words)

    def count_unique_letters(self, word):
        return len(set(word))

    def rank_words(self, words):
        ranked = [(self.count_unique_letters(w), w) for w in words]
        ranked.sort(key=lambda x: (-x[0], x[1]))
        return [w for _, w in ranked]

    # --------------------------------------------------
    # UI helpers
    # --------------------------------------------------
    def show_best_openers(self):
        print("\n🔥 Best Wordle openers (high information gain):")
        print(", ".join(BEST_OPENERS))
        print("Tip: Favor E A R S T L C — avoid J Q Z X\n")

    def print_suggestions(self):
        if not self.remaining_words:
            print("❌ No words match the current constraints!")
            return

        ranked = self.rank_words(self.remaining_words)
        total = len(ranked)

        start = self.page * self.page_size
        end = start + self.page_size
        chunk = ranked[start:end]

        print(f"\n📖 Possible words ({total}) — page {self.page + 1}")
        print(", ".join(f"{w}({self.count_unique_letters(w)})" for w in chunk))

        if end < total:
            print("➡ type 'next' for more")
        if self.page > 0:
            print("⬅ type 'prev' to go back")
        print("📋 type 'all' to show everything")

    def get_best_guess(self):
        ranked = self.rank_words(self.remaining_words)
        for w in ranked:
            if self.count_unique_letters(w) >= 4:
                return w
        return ranked[0] if ranked else None

    # --------------------------------------------------
    # Parsing & constraints
    # --------------------------------------------------
    def parse_guess(self, guess):
        green = {}
        yellow = {}
        gray = set()

        i = 0
        pos = 0
        while pos < 5 and i < len(guess):
            if guess[i] == "[" and i + 2 < len(guess) and guess[i + 2] == "]":
                green[pos] = guess[i + 1].lower()
                i += 3
                pos += 1
            elif guess[i] == "(" and i + 2 < len(guess) and guess[i + 2] == ")":
                letter = guess[i + 1].lower()
                yellow.setdefault(letter, set()).add(pos)
                i += 3
                pos += 1
            elif guess[i].isalpha():
                gray.add(guess[i].lower())
                i += 1
                pos += 1
            else:
                i += 1

        return green, yellow, gray

    def exclude_letters(self, letters):
        for c in letters.lower():
            if c.isalpha():
                self.gray_letters.add(c)

    def update_constraints(self, green, yellow, gray):
        self.known_positions.update(green)

        for l, pos in yellow.items():
            self.yellow_letters.setdefault(l, set()).update(pos)

        for l in gray:
            if l not in self.known_positions.values() and l not in self.yellow_letters:
                self.gray_letters.add(l)

    def filter_words(self):
        filtered = []

        for w in self.remaining_words:
            valid = True

            for pos, l in self.known_positions.items():
                if w[pos] != l:
                    valid = False
                    break

            if not valid:
                continue

            for l in self.gray_letters:
                if l in w:
                    valid = False
                    break

            if not valid:
                continue

            for l, bad_pos in self.yellow_letters.items():
                if l not in w:
                    valid = False
                    break
                for p in bad_pos:
                    if w[p] == l:
                        valid = False
                        break

            if valid:
                filtered.append(w)

        self.remaining_words = filtered
        self.page = 0

    # --------------------------------------------------
    # Main loop
    # --------------------------------------------------
    def interactive_solve(self):
        print(f"✅ Loaded {len(self.words)} valid 5-letter words")
        print("Input format:")
        print("  [x] = green, (x) = yellow, x = gray")
        print("Commands: exclude abc | next | prev | all | quit")

        self.show_best_openers()
        self.print_suggestions()

        while True:
            try:
                cmd = input("\n> ").strip().lower()

                if cmd in ("quit", "exit"):
                    break

                if cmd.startswith("exclude "):
                    self.exclude_letters(cmd.split(maxsplit=1)[1])
                    self.filter_words()
                    self.print_suggestions()
                    continue

                if cmd == "next":
                    self.page += 1
                    self.print_suggestions()
                    continue

                if cmd == "prev":
                    self.page = max(0, self.page - 1)
                    self.print_suggestions()
                    continue

                if cmd == "all":
                    print(", ".join(self.rank_words(self.remaining_words)))
                    continue

                if not cmd:
                    continue

                green, yellow, gray = self.parse_guess(cmd)
                self.update_constraints(green, yellow, gray)
                self.filter_words()
                self.print_suggestions()

                if len(self.remaining_words) > 1:
                    best = self.get_best_guess()
                    if best:
                        print(f"💡 Recommended guess: {best} ({self.count_unique_letters(best)} unique letters)")

                if len(self.remaining_words) == 1:
                    print("\n🎉 Found the word!")

            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break


def main():
    WordleSolver().interactive_solve()


if __name__ == "__main__":
    main()

