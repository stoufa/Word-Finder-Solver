#!/usr/bin/env python3
import argparse
import re
from itertools import permutations


def load_dictionary(dictionary_path):
    """
    Load a text file containing valid English words, one per line.
    Returns a set of lowercase words for fast lookup.
    """
    with open(dictionary_path, 'r', encoding='utf-8') as f:
        return set(word.strip().lower() for word in f if word.strip())


def generate_words(letters, word_length):
    """
    Generate all possible words of a given length from the provided letters,
    without repetition.
    """
    if word_length > len(letters):
        raise ValueError("Word length cannot exceed number of available letters.")
    return [''.join(p) for p in permutations(letters, word_length)]


def match_pattern(word, pattern):
    """
    Check if a word matches the given pattern.
    Underscores '_' in the pattern match any character.
    """
    # Convert the pattern to a regex: "_" -> ".", and make it case-insensitive
    regex = '^' + pattern.replace('_', '.') + '$'
    return re.match(regex, word, re.IGNORECASE)


def main():
    parser = argparse.ArgumentParser(
        description="Generate all possible words from given letters (no repetition), filter by dictionary, and optional pattern."
    )
    parser.add_argument("--letters", required=True, help="Letters to use (e.g. shrti)")
    parser.add_argument("--length", required=True, type=int, help="Length of words to generate")
    parser.add_argument("--dict", default="words.txt", help="Path to dictionary file (default: words.txt)")
    parser.add_argument("--pattern", help="Optional pattern (use _ as wildcard, e.g. t__s)")

    args = parser.parse_args()

    # Load dictionary
    dictionary = load_dictionary(args.dict)

    try:
        all_words = generate_words(list(args.letters.lower()), args.length)
        valid_words = [w for w in all_words if w.lower() in dictionary]

        # Apply pattern filter if provided
        if args.pattern:
            valid_words = [w for w in valid_words if match_pattern(w, args.pattern.lower())]

        print(f"Total generated combinations: {len(all_words)}")
        print(f"Valid English words found: {len(valid_words)}\n")

        for word in valid_words:
            print(word)

    except ValueError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()


# references
# # https://github.com/dwyl/english-words

