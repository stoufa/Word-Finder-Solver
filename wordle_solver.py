#!/usr/bin/env python3

import re
import string

class WordleSolver:
    def __init__(self, word_file="words.txt"):
        self.words = self.load_words(word_file)
        self.remaining_words = self.words.copy()
        self.known_positions = {}  # position -> letter
        self.yellow_letters = {}   # letter -> positions where it cannot be
        self.gray_letters = set()  # letters that are not in the word
        
    def load_words(self, word_file):
        """Load and filter 5-letter words from the file"""
        words = set()
        try:
            with open(word_file, 'r') as f:
                for line in f:
                    word = line.strip().lower()
                    # Remove punctuation and keep only alphabetic 5-letter words
                    clean_word = ''.join(c for c in word if c.isalpha())
                    if len(clean_word) == 5:
                        words.add(clean_word)
        except FileNotFoundError:
            print(f"Error: Could not find {word_file}")
            print("Please make sure the file exists in the current directory.")
            exit(1)
        return sorted(words)
    
    def count_unique_letters(self, word):
        """Count the number of unique letters in a word"""
        return len(set(word))
    
    def rank_words(self, words):
        """Rank words by diversity of letters (more unique letters = better)"""
        # Create list of (unique_letter_count, word) tuples
        ranked = [(self.count_unique_letters(word), word) for word in words]
        # Sort by unique letter count (descending), then alphabetically
        ranked.sort(key=lambda x: (-x[0], x[1]))
        # Return just the words in ranked order
        return [word for _, word in ranked]
    
    def parse_guess(self, guess_input):
        """
        Parse the guess input format:
        (x) : yellow letter
        [x] : green letter  
        x   : gray letter
        """
        green_positions = {}  # position -> letter
        yellow_letters = {}   # letter -> positions where it cannot be
        gray_letters = set()  # letters to exclude
        
        i = 0
        pos = 0
        while pos < 5 and i < len(guess_input):
            if guess_input[i] == '[':  # Green letter
                if i + 2 < len(guess_input) and guess_input[i + 2] == ']' and guess_input[i + 1].isalpha():
                    green_positions[pos] = guess_input[i + 1].lower()
                    i += 3  # Skip past [x]
                    pos += 1
                else:
                    i += 1
            elif guess_input[i] == '(':  # Yellow letter
                if i + 2 < len(guess_input) and guess_input[i + 2] == ')' and guess_input[i + 1].isalpha():
                    letter = guess_input[i + 1].lower()
                    if letter not in yellow_letters:
                        yellow_letters[letter] = set()
                    yellow_letters[letter].add(pos)
                    i += 3  # Skip past (x)
                    pos += 1
                else:
                    i += 1
            elif guess_input[i].isalpha():  # Gray letter
                gray_letters.add(guess_input[i].lower())
                i += 1
                pos += 1
            else:
                i += 1  # Skip other characters
        
        return green_positions, yellow_letters, gray_letters
    
    def update_constraints(self, green_positions, yellow_letters, gray_letters):
        """Update the solver's constraints based on new information"""
        # Update known positions (green letters)
        self.known_positions.update(green_positions)
        
        # Update yellow letters
        for letter, positions in yellow_letters.items():
            if letter in self.yellow_letters:
                self.yellow_letters[letter].update(positions)
            else:
                self.yellow_letters[letter] = positions.copy()
        
        # Update gray letters (but don't add letters that are known to be in the word)
        for letter in gray_letters:
            if letter not in self.known_positions.values() and letter not in self.yellow_letters:
                self.gray_letters.add(letter)
    
    def filter_words(self):
        """Filter the remaining words based on current constraints"""
        filtered_words = []
        
        for word in self.remaining_words:
            valid = True
            
            # Check green letters (known positions)
            for pos, letter in self.known_positions.items():
                if word[pos] != letter:
                    valid = False
                    break
            
            if not valid:
                continue
            
            # Check gray letters (excluded letters)
            for letter in self.gray_letters:
                if letter in word:
                    # But only invalid if the letter isn't required elsewhere
                    if letter not in self.known_positions.values() and letter not in self.yellow_letters:
                        valid = False
                        break
            
            if not valid:
                continue
            
            # Check yellow letters (must be in word but not in certain positions)
            for letter, forbidden_positions in self.yellow_letters.items():
                if letter not in word:
                    valid = False
                    break
                # Check if the letter is in a forbidden position
                for pos in range(5):
                    if word[pos] == letter and pos in forbidden_positions:
                        valid = False
                        break
                if not valid:
                    break
            
            if valid:
                filtered_words.append(word)
        
        self.remaining_words = filtered_words
        return filtered_words
    
    def print_suggestions(self, words, max_display=10):
        """Print word suggestions, prioritizing words with diverse letters"""
        if not words:
            print("No words match the current constraints!")
            return
        
        # Rank words by letter diversity
        ranked_words = self.rank_words(words)
        
        print(f"Potential words ({len(words)}): ", end="")
        display_words = ranked_words[:max_display]
        
        # Show unique letter count for displayed words
        displayed_with_count = []
        for word in display_words:
            unique_count = self.count_unique_letters(word)
            displayed_with_count.append(f"{word}({unique_count})")
        
        print(", ".join(displayed_with_count), end="")
        if len(words) > max_display:
            print(f", ... ({len(words) - max_display} more)")
        else:
            print()
    
    def get_best_guess(self, words):
        """Get the best guess from the available words (most diverse letters)"""
        if not words:
            return None
        ranked_words = self.rank_words(words)
        return ranked_words[0]
    
    def interactive_solve(self):
        """Run the interactive solving session"""
        print(f"Loaded {len(self.words)} 5-letter words")
        print("Enter your guesses in the format:")
        print("  (x) for yellow letters")
        print("  [x] for green letters") 
        print("  x for gray letters")
        print("Example: c[r][a]n(e) means:")
        print("  c: gray, r: green, a: green, n: gray, e: yellow")
        print("Words are ranked by letter diversity (higher = better)")
        print("Type 'quit' to exit\n")
        
        # Show initial suggestions
        self.print_suggestions(self.remaining_words)
        
        while True:
            try:
                user_input = input("\n> ").strip()
                
                if user_input.lower() == 'quit':
                    break
                
                if not user_input:
                    continue
                
                # Parse the guess
                green_positions, yellow_letters, gray_letters = self.parse_guess(user_input)
                
                # Update constraints
                self.update_constraints(green_positions, yellow_letters, gray_letters)
                
                # Filter words
                remaining = self.filter_words()
                
                # Show results
                self.print_suggestions(remaining)
                
                # Suggest the best next guess
                if len(remaining) > 1:
                    best_guess = self.get_best_guess(remaining)
                    unique_count = self.count_unique_letters(best_guess)
                    print(f"💡 Recommended guess: '{best_guess}' ({unique_count} unique letters)")
                
                if len(remaining) == 1:
                    print("\n🎉 Found the word!")
                elif len(remaining) == 0:
                    print("\n❌ No words match all constraints. Check your inputs.")
                    break
                    
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"Error processing input: {e}")
                print("Please use the correct format, e.g.: c[r][a]n(e)")

def main():
    solver = WordleSolver()
    solver.interactive_solve()

if __name__ == "__main__":
    main()

