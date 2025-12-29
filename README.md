# Word Finder Tools - Web Application

A comprehensive web-based word finder application with three powerful tools to help you find, create, and solve word puzzles.

## 🎯 Features

This web application combines three essential word-finding tools:

1. **Find Words** - Generate all possible words from given letters with pattern matching
2. **Word Finder** - Find all words that can be made from a pool of letters
3. **Wordle Solver** - Solve Wordle puzzles with intelligent constraint-based filtering

## 📋 Table of Contents

- [Installation](#installation)
- [Usage](#usage)
- [Tools Overview](#tools-overview)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)
- [Contributing](#contributing)
- [License](#license)

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Setup

1. Clone or navigate to the project directory:
```bash
cd word_finder_solver
```

2. Install required dependencies:
```bash
pip install flask
```

3. Ensure you have the `words.txt` dictionary file in the project root directory.

4. Run the application:
```bash
python app.py
```

5. Open your web browser and navigate to:
```
http://localhost:5000
```

## 📖 Usage

### Tool 1: Find Words

**Purpose:** Generate all possible words from a specific set of letters with optional pattern matching.

**How to Use:**
1. Navigate to the "Find Words" page
2. Enter letters you want to use (or leave blank for full alphabet)
3. Optionally exclude specific letters
4. Set the word length (or it will be inferred from pattern)
5. Optionally add a pattern using underscores (_) as wildcards
6. Click "Find Words"

**Example:**
- Letters: `abcde`
- Length: `4`
- Result: `abed`, `bead`, `cade`, etc.

**Pattern Example:**
- Pattern: `t__s`
- Result: All 4-letter words starting with 't' and ending with 's'

### Tool 2: Word Finder

**Purpose:** Find all words that can be made from a pool of letters (handles duplicates).

**How to Use:**
1. Navigate to the "Word Finder" page
2. Enter your available letters (duplicates allowed)
3. Click "Find Words"
4. Results are displayed grouped by word length (longest first)

**Example:**
- Input: `esdat`
- Output: 
  - 5 letters: `stead`
  - 4 letters: `sate`, `teas`, `eats`
  - 3 letters: `eat`, `tea`, `set`

### Tool 3: Wordle Solver

**Purpose:** Solve Wordle puzzles efficiently with smart suggestions.

**How to Use:**
1. Navigate to the "Wordle Solver" page
2. Enter your guess (or use one of the best opening words)
3. Click each letter to cycle through feedback colors:
   - **Gray** (⬜) - Letter not in word
   - **Yellow** (🟨) - Letter in word, wrong position
   - **Green** (🟩) - Letter in correct position
4. Click "Submit Guess"
5. View filtered suggestions and recommended next guess
6. Repeat until solved!

**Best Opening Words:**
- `salet`, `slate`, `trace`, `crane`, `raise`, `stare`, `aeros`, `soare`

**Tips:**
- Start with words containing common vowels (E, A, R, S, T)
- Use the recommended guess for maximum information gain
- Pay attention to unique letter counts in suggestions

## 🛠 Tools Overview

### Find Words
- Custom letter sets
- Pattern matching with wildcards
- Letter exclusion
- Specific word length
- Shows total permutations checked
- Maximum 1000 results for performance

### Word Finder
- Letter pool matching
- Handles duplicate letters correctly
- Results sorted by length
- Fast dictionary lookup
- Shows word count per length category

### Wordle Solver
- Visual feedback interface
- Smart guess recommendations
- Real-time constraint filtering
- Guess history tracking
- Current constraints display
- Session-based solving

## 📡 API Documentation

### Find Words API

**Endpoint:** `POST /api/find-words`

**Request Body:**
```json
{
  "letters": "abcde",
  "exclude": "xyz",
  "length": 4,
  "pattern": "t__s"
}
```

**Response:**
```json
{
  "words": ["abed", "bead", "cade", ...],
  "count": 42,
  "total_checked": 5040
}
```

### Word Finder API

**Endpoint:** `POST /api/word-finder`

**Request Body:**
```json
{
  "letters": "esdat"
}
```

**Response:**
```json
{
  "results": [
    {
      "length": 5,
      "words": ["stead"],
      "count": 1
    },
    {
      "length": 4,
      "words": ["sate", "teas", "eats"],
      "count": 3
    }
  ],
  "total_count": 10
}
```

### Wordle Solver APIs

**Reset Endpoint:** `POST /api/wordle/reset`

**Request Body:**
```json
{
  "session_id": "session_123"
}
```

**Submit Guess Endpoint:** `POST /api/wordle/submit-guess`

**Request Body:**
```json
{
  "session_id": "session_123",
  "guess": "slate",
  "feedback": ["gray", "yellow", "green", "gray", "yellow"]
}
```

**Response:**
```json
{
  "remaining_count": 42,
  "suggestions": ["crane", "trace", ...],
  "best_guess": "crane",
  "solved": false
}
```

## 📁 Project Structure

```
word_finder_solver/
│
├── app.py                      # Main Flask application
├── words.txt                   # Dictionary file
│
├── templates/                  # HTML templates
│   ├── base.html              # Base template with navigation
│   ├── index.html             # Home page
│   ├── find_words.html        # Find Words tool page
│   ├── word_finder.html       # Word Finder tool page
│   └── wordle_solver.html     # Wordle Solver tool page
│
├── static/                     # Static files
│   ├── css/
│   │   └── styles.css         # Main stylesheet
│   └── js/
│       ├── find_words.js      # Find Words functionality
│       ├── word_finder.js     # Word Finder functionality
│       └── wordle_solver.js   # Wordle Solver functionality
│
├── find_words.py              # Original CLI script
├── word_finder.py             # Original CLI script
├── wordle_solver_v2.py        # Original CLI script
│
└── README.md                  # This file
```

## 💻 Technologies Used

### Backend
- **Python 3.7+** - Programming language
- **Flask** - Web framework
- **itertools** - Permutation generation
- **collections** - Counter and defaultdict utilities
- **re** - Regular expressions for pattern matching

### Frontend
- **HTML5** - Markup
- **CSS3** - Styling with custom properties
- **JavaScript (ES6+)** - Interactivity
- **Fetch API** - AJAX requests

### Design
- **Responsive Grid Layout** - Mobile-friendly design
- **Custom CSS** - No external CSS frameworks
- **Modern UI/UX** - Clean and intuitive interface

## 🎨 Features in Detail

### Performance Optimizations
- Dictionary loaded into memory on startup for fast lookups
- Permutation limit of 10 million to prevent long operations
- Result limit of 1000 words for Find Words tool
- Session-based Wordle solving for multiple concurrent users

### User Experience
- Real-time feedback and validation
- Loading indicators for all operations
- Error handling with user-friendly messages
- Responsive design for mobile and desktop
- Keyboard shortcuts (Enter to submit)
- Click-to-use functionality for suggestions

### Visual Design
- Gradient backgrounds for modern look
- Card-based layout for organization
- Color-coded feedback for Wordle (standard colors)
- Hover effects and transitions
- Clear typography and spacing

## 🔧 Configuration

### Dictionary File
The application requires a `words.txt` file in the project root. This should contain one word per line. You can:
- Use the provided dictionary
- Download from [dwyl/english-words](https://github.com/dwyl/english-words)
- Use your own custom word list

### Server Configuration
Edit `app.py` to change server settings:
```python
if __name__ == '__main__':
    app.run(
        debug=True,      # Set to False in production
        host='0.0.0.0',  # Change to '127.0.0.1' for local only
        port=5000        # Change port if needed
    )
```

## 🐛 Troubleshooting

### Dictionary Not Found
**Error:** `Word file 'words.txt' not found`
**Solution:** Ensure `words.txt` is in the same directory as `app.py`

### No Words Found
**Issue:** Search returns no results
**Checks:**
- Verify dictionary file is properly formatted
- Check that constraints are not too restrictive
- Ensure word length matches pattern length

### Server Won't Start
**Issue:** Port already in use
**Solution:** Change the port in `app.py` or kill the process using port 5000

## 🚀 Deployment

### Local Network Access
To access from other devices on your network:
1. Set `host='0.0.0.0'` in `app.py`
2. Find your local IP address
3. Access via `http://YOUR_IP:5000`

### Production Deployment
For production deployment, consider:
- Using a production WSGI server (Gunicorn, uWSGI)
- Setting `debug=False`
- Using environment variables for configuration
- Adding proper session management
- Implementing rate limiting
- Using a reverse proxy (Nginx)

Example with Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📝 License

This project is provided as-is for educational and personal use.

## 🙏 Acknowledgments

- Dictionary sourced from various open-source word lists
- Wordle game concept by Josh Wardle
- Best opener words from Wordle strategy research

## 📞 Support

For issues, questions, or contributions, please refer to the project repository.

---

**Built with ❤️ for word game enthusiasts**

