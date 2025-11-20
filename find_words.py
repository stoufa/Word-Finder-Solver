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


def match_pattern(word, pattern):
    """
    Check if a word matches the given pattern.
    Underscores '_' in the pattern match any character.
    """
    if not pattern:
        return True
    regex = '^' + pattern.replace('_', '.') + '$'
    return re.match(regex, word, re.IGNORECASE) is not None


def find_valid_words(letters, word_length, dictionary, pattern=None):
    """
    Generate words on-the-fly and check them immediately.
    This avoids storing all permutations in memory.
    """
    valid_words = []
    total_checked = 0
    
    # Generate and check permutations one at a time
    for perm in permutations(letters, word_length):
        total_checked += 1
        word = ''.join(perm).lower()
        
        # Check dictionary first (fastest check)
        if word in dictionary:
            # Then check pattern if provided
            if match_pattern(word, pattern):
                valid_words.append(word)
        
        # Optional: show progress for long operations
        if total_checked % 1000000 == 0:
            print(f"Checked {total_checked:,} combinations...", end='\r')
    
    return valid_words, total_checked


def main():
    parser = argparse.ArgumentParser(
        description="Generate all possible words from given letters (no repetition), filter by dictionary, and optional pattern."
    )
    parser.add_argument(
        "--letters",
        default="abcdefghijklmnopqrstuvwxyz",
        help="Letters to use (default: full English alphabet)"
    )
    parser.add_argument(
        "--length",
        type=int,
        help="Length of words to generate (optional if --pattern is provided)"
    )
    parser.add_argument(
        "--exclude",
        help="Letters to exclude (e.g. rstlne). Useful when you want to allow all letters except these."
    )
    parser.add_argument("--dict", default="words.txt", help="Path to dictionary file (default: words.txt)")
    parser.add_argument("--pattern", help="Optional pattern (use _ as wildcard, e.g. t__s)")

    args = parser.parse_args()

    alphabet = "abcdefghijklmnopqrstuvwxyz"
    
    # Determine final letters
    if args.letters != alphabet:
        final_letters = args.letters.lower()
    elif args.exclude:
        excluded = set(args.exclude.lower())
        final_letters = ''.join(ch for ch in alphabet if ch not in excluded)
    else:
        final_letters = alphabet

    args.letters = final_letters

    # If pattern is provided, infer the length from it
    if args.pattern:
        inferred_length = len(args.pattern)
        if args.length and args.length != inferred_length:
            print(f"Error: length={args.length} does not match pattern length={inferred_length}")
            return
        args.length = inferred_length

    if not args.length:
        print("Error: You must provide --length unless a --pattern is supplied.")
        return

    # Load dictionary
    try:
        dictionary = load_dictionary(args.dict)
    except FileNotFoundError:
        print(f"Error: Dictionary file '{args.dict}' not found.")
        return

    print(f"Using {len(args.letters)} letters: {args.letters}")
    print(f"Searching for {args.length}-letter words...")
    if args.pattern:
        print(f"Pattern: {args.pattern}")
    print()

    try:
        # Calculate expected permutations
        from math import perm
        expected = perm(len(args.letters), args.length)
        print(f"Expected permutations: {expected:,}")
        
        if expected > 100_000_000:
            print("WARNING: This will check over 100 million combinations. This may take a while.")
            response = input("Continue? (y/n): ")
            if response.lower() != 'y':
                return
        
        print()
        
        # Find valid words efficiently
        valid_words, total_checked = find_valid_words(
            list(args.letters.lower()), 
            args.length, 
            dictionary,
            args.pattern.lower() if args.pattern else None
        )

        print(f"\nTotal checked: {total_checked:,}")
        print(f"Valid English words found: {len(valid_words)}\n")

        for word in sorted(set(valid_words)):
            print(word)

    except ValueError as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()


# references
# https://github.com/dwyl/english-words

