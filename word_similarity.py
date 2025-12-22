#!/usr/bin/env python3
"""
Word Similarity Analyzer using Levenshtein Distance
Clusters English words by their edit distance to find similar words.
"""

from collections import defaultdict
import time


def levenshtein_distance(s1, s2):
    """
    Calculate the Levenshtein distance between two strings.
    Uses dynamic programming with space optimization.
    """
    s1, s2 = s1.lower(), s2.lower()
    
    if len(s1) < len(s2):
        s1, s2 = s2, s1
    
    if len(s2) == 0:
        return len(s1)
    
    # Use only two rows for space efficiency
    prev_row = range(len(s2) + 1)
    
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            # Cost of insertions, deletions, or substitutions
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    
    return prev_row[-1]


def load_words(filename):
    """Load words from file, filtering invalid entries."""
    words = []
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip()
            if word and len(word) > 1:  # Skip empty and single-char entries
                words.append(word)
    return words


def find_similar_words(words, max_distance=2, min_word_length=3):
    """
    Find groups of similar words within max_distance edits.
    Only considers words with length >= min_word_length.
    Returns a dictionary mapping words to their similar neighbors.
    """
    # Filter words by length
    filtered_words = [w for w in words if len(w) >= min_word_length]
    
    print(f"Analyzing {len(filtered_words)} words (length >= {min_word_length})...")
    print(f"Total comparisons needed: {len(filtered_words) * (len(filtered_words) - 1) // 2:,}")
    
    similarity_map = defaultdict(list)
    total_comparisons = 0
    start_time = time.time()
    
    # Compare each pair of words only once (symmetric)
    for i in range(len(filtered_words)):
        word1 = filtered_words[i]
        
        # Progress indicator
        if i % 1000 == 0 and i > 0:
            elapsed = time.time() - start_time
            rate = total_comparisons / elapsed
            remaining = (len(filtered_words) - i) * i / 2
            eta = remaining / rate if rate > 0 else 0
            print(f"Progress: {i}/{len(filtered_words)} words, "
                  f"{total_comparisons:,} comparisons, "
                  f"ETA: {eta:.1f}s")
        
        for j in range(i + 1, len(filtered_words)):
            word2 = filtered_words[j]
            
            # Skip if length difference exceeds max_distance
            if abs(len(word1) - len(word2)) > max_distance:
                continue
            
            distance = levenshtein_distance(word1, word2)
            total_comparisons += 1
            
            if 0 < distance <= max_distance:
                similarity_map[word1].append((word2, distance))
                similarity_map[word2].append((word1, distance))
    
    elapsed = time.time() - start_time
    print(f"\nCompleted {total_comparisons:,} comparisons in {elapsed:.2f}s")
    print(f"Rate: {total_comparisons/elapsed:.0f} comparisons/second")
    
    return similarity_map


def cluster_similar_words(similarity_map, min_cluster_size=2):
    """
    Group words into clusters where each word is similar to at least one other.
    Returns clusters sorted by size.
    """
    visited = set()
    clusters = []
    
    def dfs(word, cluster):
        """Depth-first search to find connected components."""
        if word in visited:
            return
        visited.add(word)
        cluster.add(word)
        
        for neighbor, _ in similarity_map.get(word, []):
            if neighbor not in visited:
                dfs(neighbor, cluster)
    
    # Find all connected components
    for word in similarity_map:
        if word not in visited:
            cluster = set()
            dfs(word, cluster)
            if len(cluster) >= min_cluster_size:
                clusters.append(cluster)
    
    # Sort clusters by size (largest first)
    clusters.sort(key=len, reverse=True)
    return clusters


def display_results(similarity_map, clusters, top_n=20):
    """Display analysis results."""
    print("\n" + "="*70)
    print("WORD SIMILARITY ANALYSIS RESULTS")
    print("="*70)
    
    # Words with most similar neighbors
    print(f"\nTop {top_n} words with most similar neighbors:")
    print("-" * 70)
    most_similar = sorted(similarity_map.items(), 
                         key=lambda x: len(x[1]), 
                         reverse=True)[:top_n]
    
    for word, neighbors in most_similar:
        print(f"\n'{word}' ({len(neighbors)} similar words):")
        # Show first 10 neighbors
        for neighbor, dist in sorted(neighbors, key=lambda x: x[1])[:10]:
            print(f"  - {neighbor} (distance: {dist})")
    
    # Cluster analysis
    print("\n" + "="*70)
    print(f"CLUSTER ANALYSIS")
    print("="*70)
    print(f"\nTotal clusters found: {len(clusters)}")
    print(f"\nTop {min(10, len(clusters))} largest clusters:")
    print("-" * 70)
    
    for i, cluster in enumerate(clusters[:10], 1):
        cluster_list = sorted(cluster)
        print(f"\nCluster {i} (size: {len(cluster)}):")
        # Show first 20 words in cluster
        display_words = cluster_list[:20]
        print(f"  {', '.join(display_words)}")
        if len(cluster) > 20:
            print(f"  ... and {len(cluster) - 20} more words")


def main():
    """Main execution function."""
    # Configuration
    WORDS_FILE = 'words.txt'
    MAX_DISTANCE = 2  # Maximum edit distance to consider similar
    MIN_WORD_LENGTH = 3  # Minimum word length to analyze
    MIN_CLUSTER_SIZE = 3  # Minimum cluster size to report
    
    print("Loading words...")
    words = load_words(WORDS_FILE)
    print(f"Loaded {len(words)} words from {WORDS_FILE}")
    
    print(f"\nFinding similar words (max distance: {MAX_DISTANCE})...")
    similarity_map = find_similar_words(words, MAX_DISTANCE, MIN_WORD_LENGTH)
    
    print(f"\nFound {len(similarity_map)} words with similar neighbors")
    
    print("\nClustering similar words...")
    clusters = cluster_similar_words(similarity_map, MIN_CLUSTER_SIZE)
    
    display_results(similarity_map, clusters)
    
    # Optional: Save results to file
    print("\n" + "="*70)
    save = input("\nSave detailed results to file? (y/n): ").lower()
    if save == 'y':
        output_file = 'similarity_results.txt'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("WORD SIMILARITY ANALYSIS\n")
            f.write("="*70 + "\n\n")
            
            for word in sorted(similarity_map.keys()):
                neighbors = similarity_map[word]
                f.write(f"{word}: ")
                neighbor_strs = [f"{n}({d})" for n, d in sorted(neighbors, key=lambda x: x[1])]
                f.write(", ".join(neighbor_strs) + "\n")
        
        print(f"Results saved to {output_file}")


if __name__ == "__main__":
    main()
