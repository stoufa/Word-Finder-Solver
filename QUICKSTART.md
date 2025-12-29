# Quick Start Guide

Get the Word Finder Tools web application up and running in minutes!

## 🚀 Quick Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install flask
```

### Step 2: Verify Dictionary File

Make sure `words.txt` exists in the project directory. If not, you can:
- Use the existing dictionary file
- Download from [dwyl/english-words](https://github.com/dwyl/english-words)
- Create your own (one word per line)

### Step 3: Run the Application

```bash
python app.py
```

### Step 4: Open in Browser

Navigate to:
```
http://localhost:5000
```

That's it! 🎉

## 📱 Using the Tools

### Find Words
1. Go to "Find Words" tab
2. Enter letters (e.g., "abcde")
3. Set word length (e.g., 5)
4. Optional: Add pattern (e.g., "a__e")
5. Click "Find Words"

### Word Finder
1. Go to "Word Finder" tab
2. Enter your letters (e.g., "programming")
3. Click "Find Words"
4. See results grouped by length!

### Wordle Solver
1. Go to "Wordle Solver" tab
2. Enter a 5-letter word or use a suggested opener
3. Click each letter to set its color:
   - Gray (⬜) = not in word
   - Yellow (🟨) = in word, wrong spot
   - Green (🟩) = correct spot
4. Click "Submit Guess"
5. Get smart suggestions!
6. Repeat until solved!

## 🎯 Best Opening Words for Wordle

Try these highly effective opening words:
- **salet** - Best statistically
- **slate** - Common choice
- **trace** - Good vowel coverage
- **crane** - Balanced letters
- **raise** - Popular choice

## 🔧 Troubleshooting

### Port Already in Use

If port 5000 is busy:

```python
# Edit app.py, change the last line to:
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

### Dictionary Not Found

Error: "Word file 'words.txt' not found"

Solution: Make sure `words.txt` is in the same folder as `app.py`

### No Words Found

- Check your constraints aren't too restrictive
- Verify dictionary is loaded (check console output)
- Try simpler search first

## 💡 Tips & Tricks

### Find Words
- Use fewer letters for faster results
- Patterns speed up searches (e.g., "t__s")
- Exclude common letters you don't want

### Word Finder
- Great for Scrabble and Words with Friends
- Include all your tiles (duplicates allowed)
- Results show longest words first

### Wordle Solver
- Always start with high-value opener
- Pay attention to unique letter counts
- Use recommended guess for best results
- Green letters narrow down fast!

## 🌐 Accessing from Other Devices

To access from phone/tablet on same network:

1. Find your computer's IP address:
   - Windows: `ipconfig`
   - Mac/Linux: `ifconfig` or `ip addr`

2. Note the IP (e.g., 192.168.1.100)

3. On your device, open browser and go to:
   ```
   http://192.168.1.100:5000
   ```

## 📚 Learn More

- [README.md](README.md) - Full documentation
- [API.md](API.md) - API reference
- [DEVELOPMENT.md](DEVELOPMENT.md) - Developer guide

## 🎮 Example Workflows

### Scrabble Helper
1. Open "Word Finder"
2. Enter your 7 tiles: "rstlnea"
3. Find all possible words
4. Use longest/highest-scoring word!

### Wordle Solving
1. Open "Wordle Solver"
2. Start with "slate"
3. Mark colors based on game feedback
4. Submit guess
5. Use recommended next word
6. Usually solve in 3-4 tries!

### Crossword Puzzle
1. Open "Find Words"
2. Enter known letters in pattern: "c_t"
3. Set constraints
4. Find matching words!

## 🚀 Advanced Usage

### Custom Dictionary

Replace `words.txt` with your own word list:
- One word per line
- Lowercase preferred
- UTF-8 encoding

### API Access

All tools have REST APIs:

```bash
# Find Words
curl -X POST http://localhost:5000/api/find-words \
  -H "Content-Type: application/json" \
  -d '{"letters":"abc","length":2}'

# Word Finder
curl -X POST http://localhost:5000/api/word-finder \
  -H "Content-Type: application/json" \
  -d '{"letters":"esdat"}'

# Wordle Solver
curl -X POST http://localhost:5000/api/wordle/reset \
  -H "Content-Type: application/json" \
  -d '{"session_id":"test"}'
```

## ❓ Need Help?

- Check [README.md](README.md) for detailed documentation
- See [API.md](API.md) for API details
- Read [DEVELOPMENT.md](DEVELOPMENT.md) for development info

---

**Enjoy solving word puzzles! 🎉**

