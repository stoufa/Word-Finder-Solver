#!/usr/bin/env python3
"""
Word Finder Web Application
A comprehensive web-based word finder with three tools:
1. Find Words: Generate words from letters with patterns
2. Word Finder: Find words from a dictionary with given letters
3. Wordle Solver: Solve Wordle puzzles with constraint-based filtering
"""

from flask import Flask, render_template, request, jsonify
from collections import Counter, defaultdict
from itertools import permutations
import re

app = Flask(__name__)

# Global dictionary storage
WORD_DICT = set()
WORD_LIST = []

def load_dictionary(dictionary_path='words.txt'):
    """Load dictionary into memory, filtering out words with special characters"""
    global WORD_DICT, WORD_LIST
    try:
        with open(dictionary_path, 'r', encoding='utf-8') as f:
            words = []
            for word in f:
                word = word.strip().lower()
                if not word:
                    continue
                # Filter out words with quotes, dashes, dots, apostrophes, etc.
                if any(char in word for char in ["'", '"', '-', '.', ',', ';', ':', '!', '?']):
                    continue
                # Only keep words with alphabetic characters
                if word.isalpha():
                    words.append(word)
            WORD_DICT = set(words)
            WORD_LIST = sorted(words)
        return True
    except FileNotFoundError:
        return False

# Load dictionary on startup
load_dictionary()

# Letter frequency in English (from Cornell study)
# Source: https://pi.math.cornell.edu/~mec/2003-2004/cryptography/subs/frequencies.html
LETTER_FREQUENCY = {
    'e': 12.02, 't': 9.10, 'a': 8.12, 'o': 7.68, 'i': 7.31,
    'n': 6.95, 's': 6.28, 'r': 6.02, 'h': 5.92, 'd': 4.32,
    'l': 3.98, 'u': 2.88, 'c': 2.71, 'm': 2.61, 'f': 2.30,
    'y': 2.11, 'w': 2.09, 'g': 2.03, 'p': 1.82, 'b': 1.49,
    'v': 1.11, 'k': 0.69, 'x': 0.17, 'q': 0.11, 'j': 0.10, 'z': 0.07
}


# ============================================================================
# TOOL 1: FIND WORDS (with pattern matching)
# ============================================================================

def match_pattern(word, pattern):
    """Check if a word matches the given pattern (underscore as wildcard)"""
    if not pattern:
        return True
    regex = '^' + pattern.replace('_', '.') + '$'
    return re.match(regex, word, re.IGNORECASE) is not None


def suggest_best_letters(word_length, pattern=None, exclude_letters='', num_suggestions=5):
    """
    Suggest the best letters to try for Hangman based on:
    1. Letter frequency in English
    2. Which letters are already excluded
    3. Which letters are already in the pattern

    Returns list of (letter, frequency) tuples
    """
    # Get letters already used (in pattern or excluded)
    used_letters = set(exclude_letters.lower())
    if pattern:
        used_letters.update(c.lower() for c in pattern if c.isalpha())

    # Filter words by length and pattern
    matching_words = []
    for word in WORD_LIST:
        if len(word) == word_length:
            if pattern and not match_pattern(word, pattern):
                continue
            # Skip words containing excluded letters
            if any(letter in word for letter in exclude_letters.lower()):
                continue
            matching_words.append(word)

    if not matching_words:
        # Fallback to general frequency if no matches
        suggestions = [
            (letter, freq) for letter, freq in sorted(LETTER_FREQUENCY.items(),
                                                      key=lambda x: x[1], reverse=True)
            if letter not in used_letters
        ]
        return suggestions[:num_suggestions]

    # Count letter frequency in matching words
    letter_counts = Counter()
    for word in matching_words:
        # Count each letter once per word (not total occurrences)
        for letter in set(word):
            if letter not in used_letters:
                letter_counts[letter] += 1

    # Calculate percentage of matching words containing each letter
    total_words = len(matching_words)
    letter_percentages = {
        letter: (count / total_words) * 100
        for letter, count in letter_counts.items()
    }

    # Sort by percentage (most common in matching words first)
    suggestions = sorted(letter_percentages.items(), key=lambda x: x[1], reverse=True)

    return suggestions[:num_suggestions]


def find_words_with_pattern(letters, word_length, pattern=None, max_results=1000):
    """
    Find words from given letters and pattern
    Uses fast dictionary search when pattern exists, permutations otherwise
    Returns list of valid words
    """
    valid_words = []
    total_checked = 0

    # OPTIMIZATION: If pattern exists, use direct dictionary search (much faster!)
    if pattern:
        # Fast path: search dictionary directly
        for word in WORD_LIST:
            if len(word) != word_length:
                continue

            # Check if word matches pattern
            if not match_pattern(word, pattern):
                continue

            # Check if word can be made from available letters
            # Build available letter pool (considering letters used in pattern)
            word_lower = word.lower()
            available = Counter(letters)

            # For each letter in word, check if we have it available
            can_make = True
            for i, char in enumerate(word_lower):
                # If this position has a fixed letter in pattern, skip it
                if pattern[i] != '_' and pattern[i].lower() == char:
                    continue
                # Otherwise check if we have this letter available
                if available[char] > 0:
                    available[char] -= 1
                else:
                    can_make = False
                    break

            if can_make:
                valid_words.append(word_lower)
                total_checked += 1

                if len(valid_words) >= max_results:
                    break

        return sorted(set(valid_words)), total_checked

    # Original path: no pattern, use permutations
    from math import factorial
    n = len(letters)
    r = word_length
    if r > n:
        return [], 0

    expected = factorial(n) // factorial(n - r) if r <= n else 0

    # Safety check for very large operations
    if expected > 10000000:
        return None, expected

    # Generate and check permutations
    for perm in permutations(letters, word_length):
        total_checked += 1
        word = ''.join(perm).lower()

        if word in WORD_DICT:
            if word not in valid_words:
                valid_words.append(word)

        # Limit results
        if len(valid_words) >= max_results:
            break

    return sorted(set(valid_words)), total_checked


# ============================================================================
# TOOL 2: WORD FINDER (from letter pool)
# ============================================================================

def find_words_from_letters(input_letters):
    """Find all words that can be made from the given letters"""
    input_letters = input_letters.lower().strip()
    available_counts = Counter(input_letters)

    found_words = defaultdict(list)

    for word in WORD_LIST:
        word_counts = Counter(word)

        # Check if we have enough of each letter
        can_make_word = all(
            available_counts[char] >= count
            for char, count in word_counts.items()
        )

        if can_make_word:
            found_words[len(word)].append(word)

    return found_words


# ============================================================================
# TOOL 3: WORDLE SOLVER
# ============================================================================

BEST_OPENERS = [
    "salet", "slate", "trace", "crane", "raise",
    "stare", "aeros", "soare"
]


class WordleSolver:
    def __init__(self):
        self.reset()

    def reset(self):
        """Reset all constraints"""
        self.known_positions = {}      # position -> letter (green)
        self.yellow_letters = {}       # letter -> forbidden positions
        self.gray_letters = set()      # excluded letters
        self.remaining_words = [w for w in WORD_LIST if len(w) == 5]

    def count_unique_letters(self, word):
        """Count unique letters in a word"""
        return len(set(word))

    def rank_words(self, words):
        """Rank words by unique letter count"""
        ranked = [(self.count_unique_letters(w), w) for w in words]
        ranked.sort(key=lambda x: (-x[0], x[1]))
        return [w for _, w in ranked]

    def update_constraints(self, green, yellow, gray):
        """
        Update constraints based on feedback
        green: {position: letter}
        yellow: {letter: [positions]}
        gray: [letters]
        """
        self.known_positions.update(green)

        for letter, positions in yellow.items():
            if letter not in self.yellow_letters:
                self.yellow_letters[letter] = set()
            self.yellow_letters[letter].update(positions)

        for letter in gray:
            # Only add to gray if not in green or yellow
            if letter not in self.known_positions.values() and letter not in self.yellow_letters:
                self.gray_letters.add(letter)

    def filter_words(self):
        """Filter remaining words based on current constraints"""
        filtered = []

        for word in self.remaining_words:
            valid = True

            # Check green letters (must be in exact positions)
            for pos, letter in self.known_positions.items():
                if word[pos] != letter:
                    valid = False
                    break

            if not valid:
                continue

            # Check gray letters (must not appear in word)
            for letter in self.gray_letters:
                if letter in word:
                    valid = False
                    break

            if not valid:
                continue

            # Check yellow letters (must appear but not in specific positions)
            for letter, bad_positions in self.yellow_letters.items():
                if letter not in word:
                    valid = False
                    break
                for pos in bad_positions:
                    if word[pos] == letter:
                        valid = False
                        break

            if valid:
                filtered.append(word)

        self.remaining_words = filtered

    def get_suggestions(self, limit=50):
        """Get ranked word suggestions"""
        ranked = self.rank_words(self.remaining_words)
        return ranked[:limit]

    def get_best_guess(self):
        """Get the best next guess"""
        ranked = self.rank_words(self.remaining_words)
        for word in ranked:
            if self.count_unique_letters(word) >= 4:
                return word
        return ranked[0] if ranked else None


# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html', word_count=len(WORD_LIST))


@app.route('/find-words')
def find_words_page():
    """Find words tool page"""
    return render_template('find_words.html')


@app.route('/word-finder')
def word_finder_page():
    """Word finder tool page"""
    return render_template('word_finder.html')


@app.route('/wordle-solver')
def wordle_solver_page():
    """Wordle solver tool page"""
    return render_template('wordle_solver.html', openers=BEST_OPENERS)


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/find-words', methods=['POST'])
def api_find_words():
    """API endpoint for finding words with pattern"""
    data = request.json
    letters = data.get('letters', '').lower()
    length = data.get('length', 0)
    pattern = data.get('pattern', '').lower()
    exclude = data.get('exclude', '').lower()

    # Handle exclusions
    if exclude:
        alphabet = 'abcdefghijklmnopqrstuvwxyz'
        if not letters or letters == alphabet:
            letters = ''.join(ch for ch in alphabet if ch not in exclude)

    # Infer length from pattern
    if pattern and not length:
        length = len(pattern)

    if not letters or not length:
        return jsonify({'error': 'Please provide letters and length'}), 400

    try:
        length = int(length)
        if length <= 0 or length > 15:
            return jsonify({'error': 'Length must be between 1 and 15'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid length'}), 400

    # Find words
    words, total_checked = find_words_with_pattern(
        list(letters),
        length,
        pattern if pattern else None,
        max_results=1000
    )

    if words is None:
        # Too many combinations - suggest best letters instead
        suggestions = suggest_best_letters(
            word_length=length,
            pattern=pattern if pattern else None,
            exclude_letters=exclude,
            num_suggestions=10
        )

        return jsonify({
            'error': f'Too many combinations to check ({total_checked:,}).',
            'expected': total_checked,
            'suggestions': [
                {
                    'letter': letter.upper(),
                    'percentage': round(percentage, 2)
                }
                for letter, percentage in suggestions
            ],
            'help': 'Try these letters in Hangman (sorted by likelihood):'
        }), 200  # Changed to 200 so we can show suggestions

    # Always suggest best next letter for Hangman (even when we found words)
    suggestions = suggest_best_letters(
        word_length=length,
        pattern=pattern if pattern else None,
        exclude_letters=exclude,
        num_suggestions=10
    )

    return jsonify({
        'words': words,
        'count': len(words),
        'total_checked': total_checked,
        'suggestions': [
            {
                'letter': letter.upper(),
                'percentage': round(percentage, 2)
            }
            for letter, percentage in suggestions
        ] if suggestions else []
    })


@app.route('/api/word-finder', methods=['POST'])
def api_word_finder():
    """API endpoint for word finder"""
    data = request.json
    letters = data.get('letters', '').lower()

    if not letters:
        return jsonify({'error': 'Please provide letters'}), 400

    found_words = find_words_from_letters(letters)

    # Convert to sorted list format
    results = []
    for length in sorted(found_words.keys(), reverse=True):
        results.append({
            'length': length,
            'words': sorted(found_words[length]),
            'count': len(found_words[length])
        })

    total_count = sum(item['count'] for item in results)

    return jsonify({
        'results': results,
        'total_count': total_count
    })


# Wordle solver session storage (in production, use proper session management)
wordle_solvers = {}

@app.route('/api/wordle/reset', methods=['POST'])
def api_wordle_reset():
    """Reset wordle solver"""
    session_id = request.json.get('session_id', 'default')
    wordle_solvers[session_id] = WordleSolver()

    return jsonify({
        'message': 'Reset successful',
        'remaining_count': len(wordle_solvers[session_id].remaining_words),
        'suggestions': wordle_solvers[session_id].get_suggestions(50)
    })


@app.route('/api/wordle/update', methods=['POST'])
def api_wordle_update():
    """Update wordle constraints and get suggestions"""
    data = request.json
    session_id = data.get('session_id', 'default')

    # Get or create solver
    if session_id not in wordle_solvers:
        wordle_solvers[session_id] = WordleSolver()

    solver = wordle_solvers[session_id]

    # Parse constraints
    green = data.get('green', {})  # {position: letter}
    yellow = data.get('yellow', {})  # {letter: [positions]}
    gray = data.get('gray', [])  # [letters]

    # Convert string keys to int for positions
    green = {int(k): v for k, v in green.items()}
    yellow = {k: [int(p) for p in v] for k, v in yellow.items()}

    # Update and filter
    solver.update_constraints(green, yellow, gray)
    solver.filter_words()

    suggestions = solver.get_suggestions(50)
    best_guess = solver.get_best_guess()

    return jsonify({
        'remaining_count': len(solver.remaining_words),
        'suggestions': suggestions,
        'best_guess': best_guess,
        'constraints': {
            'green': solver.known_positions,
            'yellow': {k: list(v) for k, v in solver.yellow_letters.items()},
            'gray': list(solver.gray_letters)
        }
    })


@app.route('/api/wordle/submit-guess', methods=['POST'])
def api_wordle_submit_guess():
    """Submit a guess with feedback colors"""
    data = request.json
    session_id = data.get('session_id', 'default')
    guess = data.get('guess', '').lower()
    feedback = data.get('feedback', [])  # ['gray', 'yellow', 'green', ...]

    if len(guess) != 5 or len(feedback) != 5:
        return jsonify({'error': 'Invalid guess or feedback'}), 400

    # Get or create solver
    if session_id not in wordle_solvers:
        wordle_solvers[session_id] = WordleSolver()

    solver = wordle_solvers[session_id]

    # Parse feedback into constraints
    green = {}
    yellow = {}
    gray = []

    for i, (letter, color) in enumerate(zip(guess, feedback)):
        if color == 'green':
            green[i] = letter
        elif color == 'yellow':
            if letter not in yellow:
                yellow[letter] = []
            yellow[letter].append(i)
        elif color == 'gray':
            gray.append(letter)

    # Update and filter
    solver.update_constraints(green, yellow, gray)
    solver.filter_words()

    suggestions = solver.get_suggestions(50)
    best_guess = solver.get_best_guess()

    return jsonify({
        'remaining_count': len(solver.remaining_words),
        'suggestions': suggestions,
        'best_guess': best_guess,
        'solved': len(solver.remaining_words) == 1
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

