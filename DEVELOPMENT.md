# Development Guide

Guide for developers who want to understand, modify, or extend the Word Finder Tools application.

## Table of Contents

- [Development Setup](#development-setup)
- [Architecture Overview](#architecture-overview)
- [Code Structure](#code-structure)
- [Adding New Features](#adding-new-features)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)

## Development Setup

### Prerequisites

- Python 3.7+
- pip
- Git (optional)
- Text editor or IDE (VS Code, PyCharm, etc.)

### Install Dependencies

```bash
pip install flask
```

For development:
```bash
pip install flask python-dotenv
```

### Running in Debug Mode

The application is configured to run in debug mode by default:

```python
# In app.py
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

Debug mode features:
- Auto-reload on code changes
- Detailed error messages
- Interactive debugger in browser

### Environment Variables

Create a `.env` file for configuration:

```env
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=your-secret-key-here
```

## Architecture Overview

### Backend Architecture

```
┌─────────────────────────────────────┐
│         Flask Application           │
│                                     │
│  ┌───────────────────────────────┐ │
│  │   Routes & View Functions     │ │
│  └───────────────────────────────┘ │
│                │                    │
│  ┌─────────────▼──────────────────┐│
│  │      API Endpoints             ││
│  │  - /api/find-words            ││
│  │  - /api/word-finder           ││
│  │  - /api/wordle/*              ││
│  └────────────────────────────────┘│
│                │                    │
│  ┌─────────────▼──────────────────┐│
│  │    Business Logic              ││
│  │  - find_words_with_pattern()  ││
│  │  - find_words_from_letters()  ││
│  │  - WordleSolver class         ││
│  └────────────────────────────────┘│
│                │                    │
│  ┌─────────────▼──────────────────┐│
│  │    Dictionary Storage          ││
│  │  - WORD_DICT (set)            ││
│  │  - WORD_LIST (sorted list)    ││
│  └────────────────────────────────┘│
└─────────────────────────────────────┘
```

### Frontend Architecture

```
┌─────────────────────────────────────┐
│         HTML Templates              │
│  (Jinja2 templating)               │
│                                     │
│  ┌───────────────────────────────┐ │
│  │    base.html                  │ │
│  │  - Navigation                 │ │
│  │  - Footer                     │ │
│  │  - Common structure           │ │
│  └───────────────────────────────┘ │
│         │        │        │         │
│  ┌──────▼──┐ ┌──▼───┐ ┌──▼──────┐ │
│  │ find_  │ │ word_│ │ wordle_ │ │
│  │ words  │ │finder│ │ solver  │ │
│  └────────┘ └──────┘ └─────────┘ │
└─────────────────────────────────────┘
         │         │         │
         ▼         ▼         ▼
┌─────────────────────────────────────┐
│        JavaScript Files             │
│                                     │
│  ┌───────────┐ ┌──────────────┐   │
│  │ API Calls │ │ DOM Updates  │   │
│  └───────────┘ └──────────────┘   │
│  ┌───────────┐ ┌──────────────┐   │
│  │  Events   │ │ UI Logic     │   │
│  └───────────┘ └──────────────┘   │
└─────────────────────────────────────┘
```

## Code Structure

### Backend Components

#### 1. Dictionary Loading (`app.py`)

```python
WORD_DICT = set()  # For fast lookups
WORD_LIST = []     # For iteration

def load_dictionary(dictionary_path='words.txt'):
    """Load dictionary into memory"""
    # Implementation loads words once at startup
```

**Key Points:**
- Dictionary loaded once at startup
- Uses set for O(1) lookup
- Uses list for iteration and sorting

#### 2. Find Words Logic

```python
def find_words_with_pattern(letters, word_length, pattern=None, max_results=1000):
    """
    Generate permutations and check against dictionary
    """
    # Uses itertools.permutations
    # Checks each permutation against WORD_DICT
    # Applies optional pattern matching
```

**Key Points:**
- Uses permutations (no repetition)
- Pattern matching with regex
- Limited to prevent long operations

#### 3. Word Finder Logic

```python
def find_words_from_letters(input_letters):
    """
    Find words that can be made from letter pool
    """
    # Uses Counter to track letter availability
    # Checks each dictionary word
    # Groups results by length
```

**Key Points:**
- Handles duplicate letters
- Uses Counter for efficient comparison
- Returns grouped by length

#### 4. Wordle Solver Class

```python
class WordleSolver:
    def __init__(self):
        self.known_positions = {}      # Green
        self.yellow_letters = {}       # Yellow
        self.gray_letters = set()      # Gray
        self.remaining_words = []
    
    def update_constraints(self, green, yellow, gray):
        # Update constraint tracking
    
    def filter_words(self):
        # Filter based on all constraints
    
    def rank_words(self, words):
        # Rank by unique letter count
```

**Key Points:**
- Maintains state for session
- Three constraint types
- Efficient filtering algorithm

### Frontend Components

#### 1. Base Template (`templates/base.html`)

```html
<!DOCTYPE html>
<html>
<head>
    <!-- Common head elements -->
</head>
<body>
    <nav><!-- Navigation --></nav>
    <main>
        {% block content %}{% endblock %}
    </main>
    <footer><!-- Footer --></footer>
</body>
</html>
```

**Key Points:**
- Template inheritance
- Common navigation and footer
- Block system for content

#### 2. JavaScript Structure

Each tool has its own JavaScript file with similar structure:

```javascript
document.addEventListener('DOMContentLoaded', function() {
    // Get DOM elements
    const form = document.getElementById('form');
    
    // Event listeners
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Show loading
        // Collect form data
        // Make API call
        // Update UI with results
    });
});
```

**Key Points:**
- Event-driven architecture
- Async/await for API calls
- DOM manipulation for updates
- Error handling

## Adding New Features

### Adding a New Tool

1. **Create Backend Logic** (`app.py`)

```python
def new_tool_logic(parameters):
    """Your new tool logic"""
    # Implementation
    return results

@app.route('/api/new-tool', methods=['POST'])
def api_new_tool():
    data = request.json
    # Validate
    # Process
    # Return results
    return jsonify(results)

@app.route('/new-tool')
def new_tool_page():
    return render_template('new_tool.html')
```

2. **Create Template** (`templates/new_tool.html`)

```html
{% extends "base.html" %}

{% block title %}New Tool{% endblock %}

{% block content %}
<!-- Your UI here -->
<script src="{{ url_for('static', filename='js/new_tool.js') }}"></script>
{% endblock %}
```

3. **Create JavaScript** (`static/js/new_tool.js`)

```javascript
document.addEventListener('DOMContentLoaded', function() {
    // Your logic here
});
```

4. **Update Navigation** (`templates/base.html`)

```html
<li><a href="{{ url_for('new_tool_page') }}">New Tool</a></li>
```

### Adding a New API Endpoint

```python
@app.route('/api/new-endpoint', methods=['POST'])
def api_new_endpoint():
    """New endpoint description"""
    data = request.json
    
    # Validate input
    if not data.get('required_param'):
        return jsonify({'error': 'Missing parameter'}), 400
    
    # Process
    try:
        result = process_data(data)
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

### Modifying Existing Features

#### Example: Adding Word Length Filter to Word Finder

1. **Update API endpoint:**

```python
@app.route('/api/word-finder', methods=['POST'])
def api_word_finder():
    data = request.json
    letters = data.get('letters', '').lower()
    min_length = data.get('min_length', 1)  # NEW
    max_length = data.get('max_length', 20)  # NEW
    
    found_words = find_words_from_letters(letters)
    
    # Filter by length - NEW
    results = []
    for length in sorted(found_words.keys(), reverse=True):
        if min_length <= length <= max_length:
            results.append({
                'length': length,
                'words': sorted(found_words[length]),
                'count': len(found_words[length])
            })
    
    return jsonify({'results': results, 'total_count': total_count})
```

2. **Update HTML form:**

```html
<div class="form-group">
    <label for="minLength">Minimum Length:</label>
    <input type="number" id="minLength" name="minLength" min="1" value="1">
</div>
```

3. **Update JavaScript:**

```javascript
const minLength = document.getElementById('minLength').value;
// Add to request body
body: JSON.stringify({
    letters: letters,
    min_length: parseInt(minLength)
})
```

## Testing

### Manual Testing

Test each tool thoroughly:

1. **Find Words**
   - Empty input
   - Invalid length
   - Pattern matching
   - Large permutation sets
   - Edge cases (1 letter, 15 letters)

2. **Word Finder**
   - Empty input
   - Single letter
   - Duplicate letters
   - No matches
   - Long input

3. **Wordle Solver**
   - Reset functionality
   - Each feedback color
   - Multiple constraints
   - No remaining words
   - Single word solution

### Unit Testing

Create `tests.py`:

```python
import unittest
from app import find_words_with_pattern, find_words_from_letters, WordleSolver

class TestFindWords(unittest.TestCase):
    def test_basic_search(self):
        words, checked = find_words_with_pattern(['a', 'b', 'c'], 2)
        self.assertGreater(len(words), 0)
    
    def test_pattern_matching(self):
        from app import match_pattern
        self.assertTrue(match_pattern('cat', 'c_t'))
        self.assertFalse(match_pattern('cat', 'c_p'))

class TestWordFinder(unittest.TestCase):
    def test_find_words(self):
        results = find_words_from_letters('esdat')
        self.assertGreater(len(results), 0)

class TestWordleSolver(unittest.TestCase):
    def test_solver_init(self):
        solver = WordleSolver()
        self.assertEqual(len(solver.remaining_words), len([w for w in WORD_LIST if len(w) == 5]))
    
    def test_constraints(self):
        solver = WordleSolver()
        solver.update_constraints({'0': 'a'}, {}, [])
        solver.filter_words()
        # All remaining words should start with 'a'
        for word in solver.remaining_words:
            self.assertEqual(word[0], 'a')

if __name__ == '__main__':
    unittest.main()
```

Run tests:
```bash
python tests.py
```

### Integration Testing

Test API endpoints:

```python
import requests

def test_find_words_api():
    response = requests.post('http://localhost:5000/api/find-words', json={
        'letters': 'abc',
        'length': 2
    })
    assert response.status_code == 200
    data = response.json()
    assert 'words' in data
    assert 'count' in data

# Add more tests...
```

## Deployment

### Production Configuration

1. **Disable Debug Mode:**

```python
if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
```

2. **Use Environment Variables:**

```python
import os

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key')
DEBUG = os.environ.get('FLASK_DEBUG', 'False') == 'True'
```

3. **Use Production Server:**

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker Deployment

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Create `requirements.txt`:
```
flask==2.3.0
gunicorn==21.2.0
```

Build and run:
```bash
docker build -t word-finder-tools .
docker run -p 5000:5000 word-finder-tools
```

### Heroku Deployment

1. Create `Procfile`:
```
web: gunicorn app:app
```

2. Create `runtime.txt`:
```
python-3.9.18
```

3. Deploy:
```bash
heroku create your-app-name
git push heroku main
```

## Contributing

### Code Style

Follow PEP 8 for Python:
```bash
pip install flake8
flake8 app.py
```

### Git Workflow

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Commit with descriptive message
5. Create pull request

### Commit Messages

Format:
```
[Type] Short description

Detailed explanation if needed

Fixes #issue_number
```

Types:
- `[Feature]` - New feature
- `[Fix]` - Bug fix
- `[Docs]` - Documentation
- `[Style]` - Code style changes
- `[Refactor]` - Code refactoring
- `[Test]` - Adding tests

## Performance Optimization

### Backend Optimizations

1. **Dictionary Caching:**
   - Load once at startup
   - Use set for O(1) lookups

2. **Limit Permutations:**
   - Max 10 million permutations
   - Early termination on max results

3. **Efficient Filtering:**
   - Filter in order of selectivity
   - Use set operations where possible

### Frontend Optimizations

1. **Debounce Input:**
```javascript
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}
```

2. **Virtual Scrolling:**
For large result sets, implement virtual scrolling

3. **Lazy Loading:**
Load results in chunks

## Troubleshooting

### Common Issues

1. **Dictionary not loading**
   - Check file path
   - Verify file encoding (UTF-8)
   - Check file permissions

2. **Slow performance**
   - Reduce permutation set size
   - Check dictionary size
   - Monitor memory usage

3. **Session conflicts**
   - Use unique session IDs
   - Consider Redis for session storage

### Debugging Tips

1. **Enable Flask Debug Toolbar:**
```python
from flask_debugtoolbar import DebugToolbarExtension
app.config['DEBUG_TB_ENABLED'] = True
toolbar = DebugToolbarExtension(app)
```

2. **Add Logging:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)
app.logger.debug('Debug message')
```

3. **Browser DevTools:**
   - Network tab for API calls
   - Console for JavaScript errors
   - Performance tab for bottlenecks

---

For more information, see [README.md](README.md) and [API.md](API.md).

