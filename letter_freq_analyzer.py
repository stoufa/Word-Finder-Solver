import re
from collections import Counter

def analyze_letter_requirements(filename):
    """
    Analyzes a text file of words to determine the minimum number of each letter
    needed to spell any single word in the file.
    
    Args:
        filename: Path to the text file containing words (one per line or space-separated)
    
    Returns:
        dict: Letter counts needed for the alphabet game
    """
    # Dictionary to store the maximum count needed for each letter
    max_letter_counts = {}
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split into words and clean them
        words = content.split()
        
        print(f"Analyzing {len(words)} words...\n")
        
        # Track the word that requires the most of each letter
        max_word_for_letter = {}
        
        for word in words:
            # Convert to uppercase and remove non-letter characters
            clean_word = re.sub(r'[^A-Za-z]', '', word).upper()
            
            if not clean_word:  # Skip if nothing left after cleaning
                continue
            
            # Count letters in this word
            letter_counts = Counter(clean_word)
            
            # Update maximum counts
            for letter, count in letter_counts.items():
                if letter not in max_letter_counts or count > max_letter_counts[letter]:
                    max_letter_counts[letter] = count
                    max_word_for_letter[letter] = clean_word
        
        # Print results
        print("=" * 60)
        print("MINIMUM LETTER REQUIREMENTS FOR ALPHABET GAME")
        print("=" * 60)
        
        total_letters = sum(max_letter_counts.values())
        print(f"\nTotal letters needed: {total_letters}\n")
        
        # Sort by letter
        for letter in sorted(max_letter_counts.keys()):
            count = max_letter_counts[letter]
            example = max_word_for_letter[letter]
            print(f"{letter}: {count:2d} {'tile' if count == 1 else 'tiles':6s} (e.g., '{example}')")
        
        print("\n" + "=" * 60)
        
        # Summary for purchasing/manufacturing
        print("\nSUMMARY FOR GAME PRODUCTION:")
        print("-" * 60)
        for letter in sorted(max_letter_counts.keys()):
            print(f"{letter}: {max_letter_counts[letter]}")
        
        return max_letter_counts
        
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found!")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def get_letter_breakdown(max_counts):
    """
    Provides additional statistics about the letter distribution.
    """
    if not max_counts:
        return
    
    print("\n" + "=" * 60)
    print("ADDITIONAL STATISTICS")
    print("=" * 60)
    
    # Letters by frequency requirement
    freq_groups = {}
    for letter, count in max_counts.items():
        if count not in freq_groups:
            freq_groups[count] = []
        freq_groups[count].append(letter)
    
    print("\nLetters grouped by quantity needed:")
    for count in sorted(freq_groups.keys(), reverse=True):
        letters = ', '.join(sorted(freq_groups[count]))
        print(f"  {count} tiles: {letters}")


# Example usage
if __name__ == "__main__":
    # Replace 'words.txt' with your actual filename
    filename = input("Enter the path to your word list file: ").strip()
    
    if not filename:
        filename = "words.txt"  # Default filename
    
    result = analyze_letter_requirements(filename)
    
    if result:
        get_letter_breakdown(result)
        
        print("\n" + "=" * 60)
        print("Analysis complete!")
        print("=" * 60)
