import argparse
from collections import Counter, defaultdict

def find_words_from_letters(input_letters, file_path='words.txt'):
    # Normalize input and count available letters
    input_letters = input_letters.lower().strip()
    available_counts = Counter(input_letters)
    
    found_words = defaultdict(list)

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                word = line.strip()
                if not word:
                    continue
                
                word_lower = word.lower()
                word_counts = Counter(word_lower)
                
                # Logic: Ensure word counts are <= available counts
                can_make_word = True
                for char, count in word_counts.items():
                    if available_counts[char] < count:
                        can_make_word = False
                        break
                
                if can_make_word:
                    found_words[len(word)].append(word)
                    
        return found_words

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found in the current directory.")
        return None

def display_results(results):
    if not results:
        print("No words could be formed with those letters.")
        return

    # Sort lengths from longest to shortest
    sorted_lengths = sorted(results.keys(), reverse=True)
    
    for length in sorted_lengths:
        words = sorted(results[length])
        print(f"\n--- {length} Letter Words ---")
        # Format as a clean, comma-separated list
        print(", ".join(words))

def main():
    # Set up argument parsing
    parser = argparse.ArgumentParser(description="Find words from a dictionary using specific letters.")
    
    # Add the --letters flag
    parser.add_argument(
        '--letters', 
        type=str, 
        required=True, 
        help="The pool of letters to use (e.g., 'esdat')"
    )
    
    # Optional: Allow user to specify a different dictionary file
    parser.add_argument(
        '--dict', 
        type=str, 
        default='words.txt', 
        help="Path to the dictionary text file (default: words.txt)"
    )

    args = parser.parse_args()
    
    results = find_words_from_letters(args.letters, args.dict)
    
    if results is not None:
        display_results(results)

if __name__ == "__main__":
    main()

