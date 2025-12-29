# API Documentation

Complete API reference for the Word Finder Tools web application.

## Base URL

When running locally:
```
http://localhost:5000
```

## Authentication

No authentication required for current version.

## Content Type

All API requests and responses use JSON:
```
Content-Type: application/json
```

---

## Find Words API

Generate all possible words from given letters with optional pattern matching.

### Endpoint

```
POST /api/find-words
```

### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| letters | string | No | Letters to use for word generation. Default: full alphabet |
| exclude | string | No | Letters to exclude from the alphabet |
| length | integer | Conditional | Word length (required unless pattern is provided) |
| pattern | string | No | Pattern with underscores as wildcards (e.g., "t__s") |

### Request Example

```json
{
  "letters": "abcdefgh",
  "exclude": "",
  "length": 5,
  "pattern": ""
}
```

With pattern:
```json
{
  "letters": "abcdefgh",
  "length": 0,
  "pattern": "c_t"
}
```

### Response Success (200 OK)

```json
{
  "words": ["abed", "ached", "bead", "beach", ...],
  "count": 142,
  "total_checked": 6720
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| words | array[string] | List of valid words found |
| count | integer | Number of words found |
| total_checked | integer | Total permutations checked |

### Response Error (400 Bad Request)

```json
{
  "error": "Please provide letters and length",
  "expected": 0
}
```

or

```json
{
  "error": "Too many combinations to check (39,916,800). Please narrow down your search.",
  "expected": 39916800
}
```

### Validation Rules

- Length must be between 1 and 15
- Maximum 10 million permutations allowed
- Maximum 1000 results returned
- Pattern length must match specified length

### Example Usage

**JavaScript (Fetch API):**
```javascript
const response = await fetch('/api/find-words', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        letters: 'abcde',
        length: 4,
        pattern: ''
    })
});

const data = await response.json();
console.log(data.words);
```

**Python:**
```python
import requests

response = requests.post('http://localhost:5000/api/find-words', json={
    'letters': 'abcde',
    'length': 4
})

data = response.json()
print(data['words'])
```

**cURL:**
```bash
curl -X POST http://localhost:5000/api/find-words \
  -H "Content-Type: application/json" \
  -d '{"letters":"abcde","length":4}'
```

---

## Word Finder API

Find all words that can be made from a pool of letters.

### Endpoint

```
POST /api/word-finder
```

### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| letters | string | Yes | Pool of available letters (duplicates allowed) |

### Request Example

```json
{
  "letters": "programming"
}
```

### Response Success (200 OK)

```json
{
  "results": [
    {
      "length": 7,
      "words": ["program"],
      "count": 1
    },
    {
      "length": 5,
      "words": ["groan", "grain", "roam"],
      "count": 3
    },
    {
      "length": 4,
      "words": ["grip", "grim", "ramp", "roam"],
      "count": 4
    }
  ],
  "total_count": 8
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| results | array[object] | Array of word groups by length |
| results[].length | integer | Word length for this group |
| results[].words | array[string] | Words of this length |
| results[].count | integer | Number of words in this group |
| total_count | integer | Total words found across all lengths |

### Response Error (400 Bad Request)

```json
{
  "error": "Please provide letters"
}
```

### Validation Rules

- Letters parameter cannot be empty
- Handles duplicate letters correctly
- Results sorted by length (longest first)

### Example Usage

**JavaScript (Fetch API):**
```javascript
const response = await fetch('/api/word-finder', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        letters: 'esdat'
    })
});

const data = await response.json();
data.results.forEach(group => {
    console.log(`${group.length} letters: ${group.words.join(', ')}`);
});
```

**Python:**
```python
import requests

response = requests.post('http://localhost:5000/api/word-finder', json={
    'letters': 'esdat'
})

data = response.json()
for group in data['results']:
    print(f"{group['length']} letters: {', '.join(group['words'])}")
```

**cURL:**
```bash
curl -X POST http://localhost:5000/api/word-finder \
  -H "Content-Type: application/json" \
  -d '{"letters":"esdat"}'
```

---

## Wordle Solver API

Solve Wordle puzzles with constraint-based filtering.

### Reset Endpoint

Initialize or reset the Wordle solver session.

#### Endpoint

```
POST /api/wordle/reset
```

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| session_id | string | No | Session identifier (default: "default") |

#### Request Example

```json
{
  "session_id": "session_12345"
}
```

#### Response Success (200 OK)

```json
{
  "message": "Reset successful",
  "remaining_count": 5757,
  "suggestions": ["salet", "slate", "trace", "crane", ...]
}
```

---

### Update Constraints Endpoint

Update constraints and get filtered suggestions.

#### Endpoint

```
POST /api/wordle/update
```

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| session_id | string | No | Session identifier |
| green | object | No | Green letters: {position: letter} |
| yellow | object | No | Yellow letters: {letter: [positions]} |
| gray | array | No | Gray letters: [letters] |

#### Request Example

```json
{
  "session_id": "session_12345",
  "green": {
    "2": "a",
    "4": "e"
  },
  "yellow": {
    "r": ["0", "3"],
    "t": ["1"]
  },
  "gray": ["s", "l", "n"]
}
```

#### Response Success (200 OK)

```json
{
  "remaining_count": 12,
  "suggestions": ["trace", "crate", "grate", ...],
  "best_guess": "trace",
  "constraints": {
    "green": {"2": "a", "4": "e"},
    "yellow": {"r": [0, 3], "t": [1]},
    "gray": ["s", "l", "n"]
  }
}
```

---

### Submit Guess Endpoint

Submit a guess with visual feedback.

#### Endpoint

```
POST /api/wordle/submit-guess
```

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| session_id | string | No | Session identifier |
| guess | string | Yes | 5-letter word guess |
| feedback | array | Yes | Array of 5 feedback colors: "gray", "yellow", or "green" |

#### Request Example

```json
{
  "session_id": "session_12345",
  "guess": "slate",
  "feedback": ["gray", "yellow", "green", "gray", "yellow"]
}
```

#### Response Success (200 OK)

```json
{
  "remaining_count": 42,
  "suggestions": ["crane", "trace", "crate", ...],
  "best_guess": "crane",
  "solved": false
}
```

When solved:
```json
{
  "remaining_count": 1,
  "suggestions": ["grape"],
  "best_guess": "grape",
  "solved": true
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| remaining_count | integer | Number of possible words remaining |
| suggestions | array[string] | List of suggested words (up to 50) |
| best_guess | string | Recommended next guess |
| solved | boolean | True if only one word remains |

#### Response Error (400 Bad Request)

```json
{
  "error": "Invalid guess or feedback"
}
```

#### Validation Rules

- Guess must be exactly 5 letters
- Feedback array must have exactly 5 elements
- Each feedback element must be "gray", "yellow", or "green"
- Session is maintained server-side

### Feedback Color Meanings

| Color | Description | Constraint |
|-------|-------------|------------|
| gray | Letter not in word | Excluded from all remaining words |
| yellow | Letter in word, wrong position | Must appear in word but not at this position |
| green | Letter in correct position | Must appear at this exact position |

### Example Usage

**JavaScript (Full Wordle Solving Flow):**
```javascript
// Initialize session
const sessionId = 'session_' + Date.now();

// Reset solver
let response = await fetch('/api/wordle/reset', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({session_id: sessionId})
});
let data = await response.json();
console.log(`Starting with ${data.remaining_count} possible words`);

// Submit first guess
response = await fetch('/api/wordle/submit-guess', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        session_id: sessionId,
        guess: 'slate',
        feedback: ['gray', 'yellow', 'green', 'gray', 'yellow']
    })
});
data = await response.json();
console.log(`Now ${data.remaining_count} words remain`);
console.log(`Best next guess: ${data.best_guess}`);
```

**Python (Automated Solver):**
```python
import requests

session_id = 'session_123'
base_url = 'http://localhost:5000'

# Reset
response = requests.post(f'{base_url}/api/wordle/reset', 
    json={'session_id': session_id})
print(f"Starting words: {response.json()['remaining_count']}")

# Submit guess
response = requests.post(f'{base_url}/api/wordle/submit-guess', json={
    'session_id': session_id,
    'guess': 'slate',
    'feedback': ['gray', 'yellow', 'green', 'gray', 'yellow']
})

data = response.json()
print(f"Remaining: {data['remaining_count']}")
print(f"Best guess: {data['best_guess']}")
print(f"Solved: {data['solved']}")
```

---

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
Invalid input parameters or constraints.

```json
{
  "error": "Error description"
}
```

### 500 Internal Server Error
Server-side error.

```json
{
  "error": "Internal server error"
}
```

---

## Rate Limiting

Currently, no rate limiting is implemented. For production use, consider implementing rate limiting to prevent abuse.

---

## Session Management

- Wordle solver sessions are stored in-memory on the server
- Sessions are identified by `session_id`
- Sessions persist until server restart
- Multiple users can have separate sessions simultaneously
- For production, consider using Redis or database storage

---

## Best Practices

1. **Error Handling**: Always check response status before parsing JSON
2. **Session IDs**: Use unique session IDs for Wordle solver (e.g., timestamp-based)
3. **Validation**: Validate input on client-side before sending to API
4. **Loading States**: Show loading indicators during API calls
5. **Timeout**: Implement request timeouts for better UX

---

## Example Integration

### React Component Example

```javascript
import { useState } from 'react';

function WordFinder() {
    const [letters, setLetters] = useState('');
    const [results, setResults] = useState(null);
    const [loading, setLoading] = useState(false);

    const findWords = async () => {
        setLoading(true);
        try {
            const response = await fetch('/api/word-finder', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({letters})
            });
            const data = await response.json();
            setResults(data);
        } catch (error) {
            console.error('Error:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <input 
                value={letters} 
                onChange={e => setLetters(e.target.value)}
                placeholder="Enter letters"
            />
            <button onClick={findWords} disabled={loading}>
                {loading ? 'Searching...' : 'Find Words'}
            </button>
            {results && (
                <div>
                    <p>Total: {results.total_count} words</p>
                    {results.results.map(group => (
                        <div key={group.length}>
                            <h3>{group.length} letters ({group.count})</h3>
                            <p>{group.words.join(', ')}</p>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
```

---

## Changelog

### Version 1.0.0 (2025-12-29)
- Initial API release
- Find Words endpoint
- Word Finder endpoint
- Wordle Solver endpoints (reset, update, submit-guess)

---

For more information, see the main [README.md](README.md) file.

