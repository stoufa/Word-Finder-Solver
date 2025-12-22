#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <cctype>
#include <chrono>
#include <iomanip>
#include <sstream>
#include <filesystem>
#include <stack>
#include <queue>

namespace fs = std::filesystem;

// Configuration constants
const int MAX_DISTANCE = 2;
const int MIN_WORD_LENGTH = 3;
const int SAVE_INTERVAL = 10000; // Save progress every N comparisons
const std::string WORDS_FILE = "words.txt";
const std::string DISTANCES_FILE = "word_distances.dat";
const std::string PROGRESS_FILE = "progress.dat";
const std::string CLUSTERS_PREFIX = "clusters_";

// Convert string to lowercase
std::string toLower(const std::string& str) {
    std::string result = str;
    std::transform(result.begin(), result.end(), result.begin(),
                   [](unsigned char c) { return std::tolower(c); });
    return result;
}

// Levenshtein distance calculation
int levenshtein(const std::string& s1, const std::string& s2) {
    std::string str1 = toLower(s1);
    std::string str2 = toLower(s2);
    
    if (str1.length() < str2.length()) {
        std::swap(str1, str2);
    }
    
    if (str2.empty()) {
        return str1.length();
    }
    
    std::vector<int> prev(str2.length() + 1);
    std::vector<int> curr(str2.length() + 1);
    
    for (size_t j = 0; j <= str2.length(); ++j) {
        prev[j] = j;
    }
    
    for (size_t i = 0; i < str1.length(); ++i) {
        curr[0] = i + 1;
        for (size_t j = 0; j < str2.length(); ++j) {
            int cost = (str1[i] != str2[j]) ? 1 : 0;
            curr[j + 1] = std::min({
                prev[j + 1] + 1,    // deletion
                curr[j] + 1,         // insertion
                prev[j] + cost       // substitution
            });
        }
        std::swap(prev, curr);
    }
    
    return prev[str2.length()];
}

// Load words from file
std::vector<std::string> loadWords(const std::string& filename) {
    std::vector<std::string> words;
    std::ifstream file(filename);
    
    if (!file.is_open()) {
        std::cerr << "Error: Cannot open file " << filename << std::endl;
        return words;
    }
    
    std::string line;
    while (std::getline(file, line)) {
        // Trim whitespace
        line.erase(0, line.find_first_not_of(" \t\r\n"));
        line.erase(line.find_last_not_of(" \t\r\n") + 1);
        
        if (!line.empty() && line.length() >= MIN_WORD_LENGTH) {
            words.push_back(line);
        }
    }
    
    file.close();
    return words;
}

// Format time duration
std::string formatDuration(double seconds) {
    int hours = static_cast<int>(seconds / 3600);
    int minutes = static_cast<int>((seconds - hours * 3600) / 60);
    int secs = static_cast<int>(seconds) % 60;
    
    std::ostringstream oss;
    if (hours > 0) {
        oss << hours << "h " << minutes << "m " << secs << "s";
    } else if (minutes > 0) {
        oss << minutes << "m " << secs << "s";
    } else {
        oss << secs << "s";
    }
    return oss.str();
}

// Format large numbers with commas
std::string formatNumber(size_t num) {
    std::string str = std::to_string(num);
    int insertPosition = str.length() - 3;
    while (insertPosition > 0) {
        str.insert(insertPosition, ",");
        insertPosition -= 3;
    }
    return str;
}

// Progress tracking structure
struct Progress {
    size_t lastI;
    size_t lastJ;
    size_t totalComparisons;
    
    void save(const std::string& filename) {
        std::ofstream file(filename, std::ios::binary);
        file.write(reinterpret_cast<const char*>(&lastI), sizeof(lastI));
        file.write(reinterpret_cast<const char*>(&lastJ), sizeof(lastJ));
        file.write(reinterpret_cast<const char*>(&totalComparisons), sizeof(totalComparisons));
        file.close();
    }
    
    bool load(const std::string& filename) {
        if (!fs::exists(filename)) return false;
        
        std::ifstream file(filename, std::ios::binary);
        file.read(reinterpret_cast<char*>(&lastI), sizeof(lastI));
        file.read(reinterpret_cast<char*>(&lastJ), sizeof(lastJ));
        file.read(reinterpret_cast<char*>(&totalComparisons), sizeof(totalComparisons));
        file.close();
        return true;
    }
};

// Distance pair structure for saving
struct DistancePair {
    size_t word1_idx;
    size_t word2_idx;
    int distance;
};

// Compute and save word distances
void computeDistances(const std::vector<std::string>& words) {
    std::cout << "\n" << std::string(80, '=') << "\n";
    std::cout << "COMPUTING WORD DISTANCES\n";
    std::cout << std::string(80, '=') << "\n\n";
    
    size_t totalPairs = (words.size() * (words.size() - 1)) / 2;
    std::cout << "Total words: " << formatNumber(words.size()) << "\n";
    std::cout << "Total pairs to compare: " << formatNumber(totalPairs) << "\n";
    std::cout << "Estimated memory for results: ~" 
              << (totalPairs * sizeof(DistancePair) / (1024*1024)) << " MB\n\n";
    
    // Load progress if exists
    Progress progress{0, 1, 0};
    bool resuming = progress.load(PROGRESS_FILE);
    
    std::ofstream distFile;
    if (resuming) {
        std::cout << ">>> RESUMING from previous session <<<\n";
        std::cout << "Last processed: i=" << formatNumber(progress.lastI) 
                  << ", j=" << formatNumber(progress.lastJ) << "\n";
        std::cout << "Comparisons done: " << formatNumber(progress.totalComparisons) << "\n\n";
        distFile.open(DISTANCES_FILE, std::ios::binary | std::ios::app);
    } else {
        std::cout << ">>> STARTING fresh computation <<<\n\n";
        distFile.open(DISTANCES_FILE, std::ios::binary | std::ios::trunc);
    }
    
    auto startTime = std::chrono::high_resolution_clock::now();
    auto lastSaveTime = startTime;
    auto lastPrintTime = startTime;
    size_t comparisons = progress.totalComparisons;
    size_t validPairs = 0;
    size_t skippedPairs = 0;
    
    // Start from where we left off
    for (size_t i = progress.lastI; i < words.size(); ++i) {
        size_t startJ = (i == progress.lastI) ? progress.lastJ : i + 1;
        
        for (size_t j = startJ; j < words.size(); ++j) {
            // Skip if length difference exceeds max distance
            int lenDiff = std::abs(static_cast<int>(words[i].length()) - 
                                   static_cast<int>(words[j].length()));
            if (lenDiff > MAX_DISTANCE) {
                skippedPairs++;
                continue;
            }
            
            int dist = levenshtein(words[i], words[j]);
            comparisons++;
            
            // Save pairs within distance threshold
            if (dist > 0 && dist <= MAX_DISTANCE) {
                DistancePair pair{i, j, dist};
                distFile.write(reinterpret_cast<const char*>(&pair), sizeof(pair));
                validPairs++;
            }
            
            auto now = std::chrono::high_resolution_clock::now();
            auto elapsed = std::chrono::duration<double>(now - lastPrintTime).count();
            
            // Print progress every second
            if (elapsed >= 1.0) {
                double totalElapsed = std::chrono::duration<double>(now - startTime).count();
                double rate = comparisons / totalElapsed;
                size_t remainingPairs = totalPairs - comparisons;
                double eta = remainingPairs / rate;
                double percentDone = (100.0 * comparisons) / totalPairs;
                
                std::cout << "\r[" << std::fixed << std::setprecision(2) 
                          << percentDone << "%] "
                          << "i=" << formatNumber(i) << "/" << formatNumber(words.size())
                          << " | Cmp: " << formatNumber(comparisons) << "/" << formatNumber(totalPairs)
                          << " | Valid: " << formatNumber(validPairs)
                          << " | Skip: " << formatNumber(skippedPairs)
                          << " | Rate: " << std::setprecision(0) << formatNumber(static_cast<size_t>(rate)) << "/s"
                          << " | ETA: " << formatDuration(eta)
                          << "     " << std::flush;
                
                lastPrintTime = now;
            }
            
            // Save progress periodically
            auto saveElapsed = std::chrono::duration<double>(now - lastSaveTime).count();
            if (saveElapsed >= 10.0) { // Save every 10 seconds
                progress.lastI = i;
                progress.lastJ = j;
                progress.totalComparisons = comparisons;
                progress.save(PROGRESS_FILE);
                distFile.flush();
                lastSaveTime = now;
                
                std::cout << " [SAVED]" << std::flush;
            }
        }
    }
    
    distFile.close();
    
    auto endTime = std::chrono::high_resolution_clock::now();
    double totalTime = std::chrono::duration<double>(endTime - startTime).count();
    
    std::cout << "\n\n" << std::string(80, '=') << "\n";
    std::cout << "COMPUTATION COMPLETE!\n";
    std::cout << std::string(80, '=') << "\n";
    std::cout << "Total comparisons: " << formatNumber(comparisons) << "\n";
    std::cout << "Pairs skipped (length diff): " << formatNumber(skippedPairs) << "\n";
    std::cout << "Valid pairs found: " << formatNumber(validPairs) 
              << " (within distance " << MAX_DISTANCE << ")\n";
    std::cout << "Total time: " << formatDuration(totalTime) << "\n";
    std::cout << "Average rate: " << formatNumber(static_cast<size_t>(comparisons / totalTime)) 
              << " comparisons/second\n";
    std::cout << "Results saved to: " << DISTANCES_FILE << "\n\n";
    
    // Clean up progress file
    fs::remove(PROGRESS_FILE);
}

// Load computed distances
std::vector<DistancePair> loadDistances() {
    std::vector<DistancePair> distances;
    
    if (!fs::exists(DISTANCES_FILE)) {
        std::cerr << "Error: Distance file not found. Run computation first.\n";
        return distances;
    }
    
    std::cout << "Loading distance pairs from disk...\n";
    std::ifstream file(DISTANCES_FILE, std::ios::binary | std::ios::ate);
    size_t fileSize = file.tellg();
    size_t numPairs = fileSize / sizeof(DistancePair);
    
    std::cout << "File size: " << (fileSize / (1024*1024)) << " MB\n";
    std::cout << "Number of pairs: " << formatNumber(numPairs) << "\n";
    
    file.seekg(0);
    distances.resize(numPairs);
    file.read(reinterpret_cast<char*>(distances.data()), fileSize);
    file.close();
    
    std::cout << "✓ Loaded successfully.\n\n";
    return distances;
}

// ITERATIVE DFS using explicit stack to avoid stack overflow
void dfsIterative(size_t startNode,
                  const std::unordered_map<size_t, std::vector<size_t>>& adjList,
                  std::unordered_set<size_t>& visited,
                  std::vector<size_t>& cluster) {
    std::stack<size_t> stack;
    stack.push(startNode);
    
    while (!stack.empty()) {
        size_t node = stack.top();
        stack.pop();
        
        if (visited.count(node)) continue;
        
        visited.insert(node);
        cluster.push_back(node);
        
        auto it = adjList.find(node);
        if (it != adjList.end()) {
            for (size_t neighbor : it->second) {
                if (!visited.count(neighbor)) {
                    stack.push(neighbor);
                }
            }
        }
    }
}

// Cluster words based on distances
void clusterWords(const std::vector<std::string>& words,
                  const std::vector<DistancePair>& distances,
                  int maxDist,
                  int minClusterSize) {
    std::cout << "\n" << std::string(80, '=') << "\n";
    std::cout << "CLUSTERING ANALYSIS\n";
    std::cout << std::string(80, '=') << "\n";
    std::cout << "Parameters:\n";
    std::cout << "  - Max distance: " << maxDist << "\n";
    std::cout << "  - Min cluster size: " << minClusterSize << "\n\n";
    
    // Build adjacency list
    std::cout << "Building adjacency graph...\n";
    std::unordered_map<size_t, std::vector<size_t>> adjList;
    std::unordered_map<size_t, std::vector<std::pair<size_t, int>>> neighborsWithDist;
    
    size_t edgeCount = 0;
    for (const auto& pair : distances) {
        if (pair.distance <= maxDist) {
            adjList[pair.word1_idx].push_back(pair.word2_idx);
            adjList[pair.word2_idx].push_back(pair.word1_idx);
            neighborsWithDist[pair.word1_idx].push_back({pair.word2_idx, pair.distance});
            neighborsWithDist[pair.word2_idx].push_back({pair.word1_idx, pair.distance});
            edgeCount++;
        }
    }
    
    std::cout << "Graph statistics:\n";
    std::cout << "  - Nodes: " << formatNumber(adjList.size()) << "\n";
    std::cout << "  - Edges: " << formatNumber(edgeCount) << "\n";
    std::cout << "  - Avg degree: " << std::fixed << std::setprecision(2) 
              << (2.0 * edgeCount / adjList.size()) << "\n\n";
    
    // Find clusters using ITERATIVE DFS
    std::cout << "Finding connected components (using iterative DFS)...\n";
    std::unordered_set<size_t> visited;
    std::vector<std::vector<size_t>> clusters;
    
    size_t processedNodes = 0;
    auto startTime = std::chrono::high_resolution_clock::now();
    
    for (const auto& [word_idx, _] : adjList) {
        if (!visited.count(word_idx)) {
            std::vector<size_t> cluster;
            dfsIterative(word_idx, adjList, visited, cluster);
            
            if (cluster.size() >= minClusterSize) {
                clusters.push_back(cluster);
            }
            
            processedNodes++;
            if (processedNodes % 10000 == 0) {
                double progress = (100.0 * visited.size()) / adjList.size();
                std::cout << "\rProgress: " << std::fixed << std::setprecision(1) 
                          << progress << "% (" << formatNumber(visited.size()) 
                          << "/" << formatNumber(adjList.size()) << " nodes)"
                          << std::flush;
            }
        }
    }
    
    auto endTime = std::chrono::high_resolution_clock::now();
    double clusterTime = std::chrono::duration<double>(endTime - startTime).count();
    
    std::cout << "\n\n✓ Clustering complete in " << formatDuration(clusterTime) << "\n";
    std::cout << "Found " << formatNumber(clusters.size()) 
              << " clusters (size >= " << minClusterSize << ")\n\n";
    
    // Sort clusters by size
    std::sort(clusters.begin(), clusters.end(),
              [](const auto& a, const auto& b) { return a.size() > b.size(); });
    
    // Save results
    std::ostringstream filename;
    filename << CLUSTERS_PREFIX << "dist" << maxDist << "_minsize" << minClusterSize << ".txt";
    std::ofstream outFile(filename.str());
    
    outFile << "WORD SIMILARITY CLUSTERING RESULTS\n";
    outFile << std::string(80, '=') << "\n";
    outFile << "Max distance: " << maxDist << "\n";
    outFile << "Min cluster size: " << minClusterSize << "\n";
    outFile << "Total clusters: " << formatNumber(clusters.size()) << "\n";
    outFile << "Clustering time: " << formatDuration(clusterTime) << "\n\n";
    
    // Display top clusters
    int displayCount = std::min(20, static_cast<int>(clusters.size()));
    std::cout << "Top " << displayCount << " largest clusters:\n";
    std::cout << std::string(80, '-') << "\n";
    
    for (int i = 0; i < displayCount; ++i) {
        const auto& cluster = clusters[i];
        
        std::cout << "\nCluster " << (i + 1) << " (size: " 
                  << formatNumber(cluster.size()) << "):\n  ";
        outFile << "\nCluster " << (i + 1) << " (size: " 
                << formatNumber(cluster.size()) << "):\n";
        
        // Display first 20 words
        int showCount = std::min(20, static_cast<int>(cluster.size()));
        for (int j = 0; j < showCount; ++j) {
            std::cout << words[cluster[j]];
            outFile << words[cluster[j]];
            if (j < showCount - 1) {
                std::cout << ", ";
                outFile << ", ";
            }
        }
        
        if (cluster.size() > 20) {
            std::cout << " ... (+" << formatNumber(cluster.size() - 20) << " more)";
            outFile << " ... (+" << formatNumber(cluster.size() - 20) << " more)";
        }
        std::cout << "\n";
        outFile << "\n";
        
        // Write full cluster to file (sampled if too large)
        if (cluster.size() <= 1000) {
            outFile << "  Full list: ";
            for (size_t j = 0; j < cluster.size(); ++j) {
                outFile << words[cluster[j]];
                if (j < cluster.size() - 1) outFile << ", ";
            }
            outFile << "\n";
        } else {
            outFile << "  (Cluster too large - showing first 1000 words)\n";
            outFile << "  Sample: ";
            for (size_t j = 0; j < 1000; ++j) {
                outFile << words[cluster[j]];
                if (j < 999) outFile << ", ";
            }
            outFile << " ...\n";
        }
    }
    
    // Find words with most neighbors
    std::cout << "\n" << std::string(80, '-') << "\n";
    std::cout << "Words with most similar neighbors:\n";
    std::cout << std::string(80, '-') << "\n";
    
    std::vector<std::pair<size_t, size_t>> neighborCounts;
    for (const auto& [idx, neighbors] : neighborsWithDist) {
        neighborCounts.push_back({idx, neighbors.size()});
    }
    std::sort(neighborCounts.begin(), neighborCounts.end(),
              [](const auto& a, const auto& b) { return a.second > b.second; });
    
    outFile << "\n\nWords with most similar neighbors:\n";
    outFile << std::string(80, '-') << "\n";
    
    int topN = std::min(20, static_cast<int>(neighborCounts.size()));
    for (int i = 0; i < topN; ++i) {
        size_t wordIdx = neighborCounts[i].first;
        const auto& neighbors = neighborsWithDist[wordIdx];
        
        std::cout << "\n'" << words[wordIdx] << "' (" 
                  << formatNumber(neighbors.size()) << " neighbors):\n";
        outFile << "\n'" << words[wordIdx] << "' (" 
                << formatNumber(neighbors.size()) << " neighbors):\n";
        
        // Sort neighbors by distance
        auto sortedNeighbors = neighbors;
        std::sort(sortedNeighbors.begin(), sortedNeighbors.end(),
                  [](const auto& a, const auto& b) { return a.second < b.second; });
        
        int showN = std::min(15, static_cast<int>(sortedNeighbors.size()));
        for (int j = 0; j < showN; ++j) {
            std::cout << "  - " << words[sortedNeighbors[j].first] 
                      << " (dist: " << sortedNeighbors[j].second << ")\n";
            outFile << "  - " << words[sortedNeighbors[j].first] 
                    << " (dist: " << sortedNeighbors[j].second << ")\n";
        }
    }
    
    outFile.close();
    
    std::cout << "\n\n✓ Results saved to: " << filename.str() << "\n";
}

int main(int argc, char* argv[]) {
    std::cout << "\n" << std::string(80, '=') << "\n";
    std::cout << "WORD SIMILARITY ANALYZER (C++)\n";
    std::cout << std::string(80, '=') << "\n\n";
    
    // Load words
    std::cout << "Loading words from " << WORDS_FILE << "...\n";
    auto words = loadWords(WORDS_FILE);
    
    if (words.empty()) {
        std::cerr << "Error: No words loaded!\n";
        return 1;
    }
    
    std::cout << "✓ Loaded " << formatNumber(words.size()) << " words (length >= " 
              << MIN_WORD_LENGTH << ")\n";
    
    // Check if distances already computed
    bool distancesExist = fs::exists(DISTANCES_FILE);
    bool progressExists = fs::exists(PROGRESS_FILE);
    
    if (distancesExist && !progressExists) {
        std::cout << "\n>>> Distance computation already complete! <<<\n";
        std::cout << "Found existing file: " << DISTANCES_FILE << "\n";
        std::cout << "Skipping to clustering phase...\n";
    } else if (progressExists) {
        std::cout << "\n>>> Incomplete computation detected! <<<\n";
        std::cout << "Will resume from last saved progress...\n";
        computeDistances(words);
    } else {
        std::cout << "\n>>> No previous computation found <<<\n";
        std::cout << "Starting fresh distance computation...\n";
        
        std::cout << "\nPress Enter to begin (this will take a while)...";
        std::cin.get();
        
        computeDistances(words);
    }
    
    // Load distances
    auto distances = loadDistances();
    
    if (distances.empty()) {
        std::cerr << "Error: No distances loaded!\n";
        return 1;
    }
    
    // Interactive clustering
    while (true) {
        std::cout << "\n" << std::string(80, '=') << "\n";
        std::cout << "CLUSTERING OPTIONS\n";
        std::cout << std::string(80, '=') << "\n";
        std::cout << "1. Cluster with max distance 1, min size 3\n";
        std::cout << "2. Cluster with max distance 2, min size 3\n";
        std::cout << "3. Cluster with max distance 2, min size 5\n";
        std::cout << "4. Cluster with max distance 2, min size 10\n";
        std::cout << "5. Custom parameters\n";
        std::cout << "6. Exit\n";
        std::cout << "\nChoice: ";
        
        int choice;
        std::cin >> choice;
        
        int maxDist, minSize;
        
        switch (choice) {
            case 1:
                maxDist = 1; minSize = 3;
                break;
            case 2:
                maxDist = 2; minSize = 3;
                break;
            case 3:
                maxDist = 2; minSize = 5;
                break;
            case 4:
                maxDist = 2; minSize = 10;
                break;
            case 5:
                std::cout << "Enter max distance: ";
                std::cin >> maxDist;
                std::cout << "Enter min cluster size: ";
                std::cin >> minSize;
                break;
            case 6:
                std::cout << "\nGoodbye!\n";
                return 0;
            default:
                std::cout << "Invalid choice!\n";
                continue;
        }
        
        clusterWords(words, distances, maxDist, minSize);
    }
    
    return 0;
}

/*
# Compile
g++ -std=c++17 -O3 -o word_similarity word_similarity.cpp

# Run
./word_similarity
*/

