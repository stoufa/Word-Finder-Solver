// Wordle Solver JavaScript
let currentGuess = '';
let currentFeedback = ['gray', 'gray', 'gray', 'gray', 'gray'];
let guesses = [];

document.addEventListener('DOMContentLoaded', function() {
    const guessInput = document.getElementById('guessInput');
    const letterBoxes = document.getElementById('letterBoxes');
    const submitBtn = document.getElementById('submitGuess');
    const resetBtn = document.getElementById('resetSolver');
    const applyExcludeBtn = document.getElementById('applyExclude');
    const excludeLettersInput = document.getElementById('excludeLetters');
    const loading = document.getElementById('loading');
    const suggestions = document.getElementById('suggestions');
    const bestGuess = document.getElementById('bestGuess');

    // Initialize
    resetSolver();

    // Input handling
    guessInput.addEventListener('input', function(e) {
        let value = e.target.value.toLowerCase().replace(/[^a-z]/g, '');
        if (value.length > 5) value = value.substring(0, 5);
        e.target.value = value;
        currentGuess = value;
        updateLetterBoxes();
    });

    guessInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && currentGuess.length === 5) {
            submitGuess();
        }
    });

    submitBtn.addEventListener('click', submitGuess);
    resetBtn.addEventListener('click', resetSolver);
    applyExcludeBtn.addEventListener('click', applyExclusions);

    function updateLetterBoxes() {
        letterBoxes.innerHTML = '';
        for (let i = 0; i < 5; i++) {
            const box = document.createElement('div');
            box.className = `letter-box ${currentFeedback[i]}`;
            box.textContent = currentGuess[i] || '';
            box.dataset.index = i;

            if (currentGuess[i]) {
                box.addEventListener('click', function() {
                    cycleFeedback(i);
                });
            }

            letterBoxes.appendChild(box);
        }
    }

    function cycleFeedback(index) {
        const states = ['gray', 'yellow', 'green'];
        const current = currentFeedback[index];
        const nextIndex = (states.indexOf(current) + 1) % 3;
        currentFeedback[index] = states[nextIndex];
        updateLetterBoxes();
    }

    async function submitGuess() {
        if (currentGuess.length !== 5) {
            alert('Please enter a 5-letter word');
            return;
        }

        loading.classList.remove('hidden');
        suggestions.innerHTML = '';
        bestGuess.classList.add('hidden');

        try {
            const response = await fetch('/api/wordle/submit-guess', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: sessionId,
                    guess: currentGuess,
                    feedback: currentFeedback
                })
            });

            const data = await response.json();

            loading.classList.add('hidden');

            if (!response.ok) {
                alert(data.error || 'An error occurred');
                return;
            }

            // Add to history
            addToHistory(currentGuess, currentFeedback);

            // Update display
            updateResults(data);

            // Reset for next guess
            currentGuess = '';
            currentFeedback = ['gray', 'gray', 'gray', 'gray', 'gray'];
            guessInput.value = '';
            updateLetterBoxes();

            // Check if solved
            if (data.solved) {
                alert('🎉 Congratulations! You found the word!');
            }

        } catch (err) {
            loading.classList.add('hidden');
            alert('Failed to connect to server: ' + err.message);
        }
    }

    async function resetSolver() {
        currentGuess = '';
        currentFeedback = ['gray', 'gray', 'gray', 'gray', 'gray'];
        guesses = [];
        currentConstraints = { green: {}, yellow: {}, gray: [] };
        guessInput.value = '';
        excludeLettersInput.value = '';
        updateLetterBoxes();

        document.getElementById('guessHistory').innerHTML = '';
        document.getElementById('greenLetters').textContent = 'None';
        document.getElementById('yellowLetters').textContent = 'None';
        document.getElementById('grayLetters').textContent = 'None';

        // Reset openers (remove strikethrough)
        document.querySelectorAll('.opener-btn').forEach(btn => {
            btn.style.textDecoration = 'none';
            btn.style.opacity = '1';
        });

        loading.classList.remove('hidden');
        suggestions.innerHTML = '';
        bestGuess.classList.add('hidden');

        try {
            const response = await fetch('/api/wordle/reset', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: sessionId
                })
            });

            const data = await response.json();

            loading.classList.add('hidden');

            if (!response.ok) {
                alert(data.error || 'An error occurred');
                return;
            }

            updateResults(data);

        } catch (err) {
            loading.classList.add('hidden');
            alert('Failed to connect to server: ' + err.message);
        }
    }

    async function applyExclusions() {
        const excludeLetters = excludeLettersInput.value.toLowerCase().replace(/[^a-z]/g, '');

        if (!excludeLetters) {
            alert('Please enter letters to exclude');
            return;
        }

        loading.classList.remove('hidden');
        suggestions.innerHTML = '';
        bestGuess.classList.add('hidden');

        try {
            const response = await fetch('/api/wordle/update', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: sessionId,
                    green: {},
                    yellow: {},
                    gray: excludeLetters.split('')
                })
            });

            const data = await response.json();

            loading.classList.add('hidden');

            if (!response.ok) {
                alert(data.error || 'An error occurred');
                return;
            }

            updateResults(data);

        } catch (err) {
            loading.classList.add('hidden');
            alert('Failed to connect to server: ' + err.message);
        }
    }

    function updateResults(data) {
        // Update remaining count
        document.getElementById('remainingCount').textContent =
            `${data.remaining_count} possible word${data.remaining_count !== 1 ? 's' : ''}`;

        // Update suggestions
        if (data.suggestions && data.suggestions.length > 0) {
            suggestions.innerHTML = data.suggestions
                .map(word => {
                    const unique = new Set(word).size;
                    return `<div class="suggestion-word" onclick="useWord('${word}')">${word}<span class="unique-count">(${unique})</span></div>`;
                })
                .join('');
        } else {
            suggestions.innerHTML = '<p style="color: var(--secondary);">No words match the constraints</p>';
        }

        // Update best guess
        if (data.best_guess && data.remaining_count > 1) {
            bestGuess.querySelector('.best-guess-word').textContent = data.best_guess;
            bestGuess.classList.remove('hidden');
        } else {
            bestGuess.classList.add('hidden');
        }

        // Update constraints display
        if (data.constraints) {
            const green = Object.entries(data.constraints.green || {})
                .map(([pos, letter]) => `${letter} at position ${parseInt(pos) + 1}`)
                .join(', ') || 'None';

            const yellow = Object.entries(data.constraints.yellow || {})
                .map(([letter, positions]) => `${letter} (not at ${positions.map(p => p + 1).join(', ')})`)
                .join(', ') || 'None';

            const gray = (data.constraints.gray || []).join(', ') || 'None';

            document.getElementById('greenLetters').textContent = green;
            document.getElementById('yellowLetters').textContent = yellow;
            document.getElementById('grayLetters').textContent = gray;
        }
    }

    function addToHistory(word, feedback) {
        const historyContainer = document.getElementById('guessHistory');
        const historyItem = document.createElement('div');
        historyItem.className = 'guess-history-item';
        historyItem.style.marginBottom = '1rem';

        // Create word display
        const wordDisplay = document.createElement('div');
        wordDisplay.style.display = 'flex';
        wordDisplay.style.gap = '0.25rem';
        wordDisplay.style.marginBottom = '0.5rem';

        for (let i = 0; i < 5; i++) {
            const letter = document.createElement('div');
            letter.className = `guess-history-letter ${feedback[i]}`;
            letter.textContent = word[i];
            wordDisplay.appendChild(letter);
        }

        // Create constraints summary
        const constraintsSummary = document.createElement('div');
        constraintsSummary.style.fontSize = '0.85rem';
        constraintsSummary.style.color = 'var(--text-secondary)';
        constraintsSummary.style.paddingLeft = '0.5rem';

        const greenLetters = [];
        const yellowLetters = [];
        const grayLetters = [];

        for (let i = 0; i < 5; i++) {
            if (feedback[i] === 'green') {
                greenLetters.push(`${word[i].toUpperCase()}@${i+1}`);
            } else if (feedback[i] === 'yellow') {
                yellowLetters.push(`${word[i].toUpperCase()}`);
            } else {
                grayLetters.push(word[i].toUpperCase());
            }
        }

        const parts = [];
        if (greenLetters.length > 0) {
            parts.push(`🟩 ${greenLetters.join(', ')}`);
        }
        if (yellowLetters.length > 0) {
            parts.push(`🟨 ${yellowLetters.join(', ')}`);
        }
        if (grayLetters.length > 0) {
            parts.push(`⬜ ${grayLetters.join(', ')}`);
        }

        constraintsSummary.textContent = parts.join(' | ') || 'No constraints';

        historyItem.appendChild(wordDisplay);
        historyItem.appendChild(constraintsSummary);
        historyContainer.appendChild(historyItem);
    }

    function updateConstraintsFromFeedback(word, feedback) {
        // Update currentConstraints based on the feedback
        for (let i = 0; i < 5; i++) {
            const letter = word[i].toLowerCase();

            if (feedback[i] === 'green') {
                currentConstraints.green[i] = letter;
            } else if (feedback[i] === 'yellow') {
                if (!currentConstraints.yellow[letter]) {
                    currentConstraints.yellow[letter] = [];
                }
                if (!currentConstraints.yellow[letter].includes(i)) {
                    currentConstraints.yellow[letter].push(i);
                }
            } else if (feedback[i] === 'gray') {
                if (!currentConstraints.gray.includes(letter)) {
                    currentConstraints.gray.push(letter);
                }
            }
        }
    }

    function isWordValid(word) {
        // Check if word matches current constraints
        word = word.toLowerCase();

        // Check green constraints (must have letter at exact position)
        for (let pos in currentConstraints.green) {
            if (word[pos] !== currentConstraints.green[pos]) {
                return false;
            }
        }

        // Check yellow constraints (must contain letter but not at specified positions)
        for (let letter in currentConstraints.yellow) {
            if (!word.includes(letter)) {
                return false;
            }
            const badPositions = currentConstraints.yellow[letter];
            for (let pos of badPositions) {
                if (word[pos] === letter) {
                    return false;
                }
            }
        }

        // Check gray constraints (must not contain these letters)
        for (let letter of currentConstraints.gray) {
            if (word.includes(letter)) {
                return false;
            }
        }

        return true;
    }

    function updateOpeners() {
        // Cross out openers that don't match current constraints
        document.querySelectorAll('.opener-btn').forEach(btn => {
            const word = btn.textContent.trim().toLowerCase();
            if (!isWordValid(word)) {
                btn.style.textDecoration = 'line-through';
                btn.style.opacity = '0.5';
            } else {
                btn.style.textDecoration = 'none';
                btn.style.opacity = '1';
            }
        });
    }

    // Make these functions global for onclick handlers
    window.useOpener = function(word) {
        guessInput.value = word;
        currentGuess = word;
        currentFeedback = ['gray', 'gray', 'gray', 'gray', 'gray'];
        updateLetterBoxes();
    };

    window.useWord = function(word) {
        guessInput.value = word;
        currentGuess = word;
        currentFeedback = ['gray', 'gray', 'gray', 'gray', 'gray'];
        updateLetterBoxes();
        guessInput.focus();
    };
});

