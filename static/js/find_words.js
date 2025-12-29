// Find Words JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('findWordsForm');
    const loading = document.getElementById('loading');
    const error = document.getElementById('error');
    const results = document.getElementById('results');
    const wordList = document.getElementById('wordList');
    const wordCount = document.getElementById('wordCount');
    const checkedCount = document.getElementById('checkedCount');
    const resetBtn = document.getElementById('resetForm');

    // Reset button handler
    resetBtn.addEventListener('click', function() {
        form.reset();
        error.classList.add('hidden');
        results.classList.add('hidden');
    });

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const letters = document.getElementById('letters').value.trim();
        const exclude = document.getElementById('exclude').value.trim();
        const length = document.getElementById('length').value.trim();
        const pattern = document.getElementById('pattern').value.trim();

        // Hide previous results
        error.classList.add('hidden');
        results.classList.add('hidden');
        loading.classList.remove('hidden');

        try {
            const response = await fetch('/api/find-words', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    letters: letters,
                    exclude: exclude,
                    length: length ? parseInt(length) : 0,
                    pattern: pattern
                })
            });

            const data = await response.json();

            loading.classList.add('hidden');

            // Check if this is an error response with suggestions (too many combinations)
            if (data.error && data.suggestions) {
                // Display letter suggestions for Hangman with best character highlighted
                const bestChar = data.suggestions[0];
                error.innerHTML = `
                    <div style="margin-bottom: 1rem;">
                        <strong>ℹ️ ${data.error}</strong>
                    </div>
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 8px; margin-bottom: 1rem; text-align: center;">
                        <h3 style="color: white; margin-bottom: 0.5rem; font-size: 1.2rem;">🎯 Best Next Character for Hangman:</h3>
                        <div style="font-size: 4rem; font-weight: bold; color: white; letter-spacing: 0.2rem;">${bestChar.letter}</div>
                        <p style="color: rgba(255,255,255,0.9); font-size: 1.1rem; margin-top: 0.5rem;">Appears in ${bestChar.percentage}% of matching words</p>
                    </div>
                    <div style="background: var(--bg-tertiary); padding: 1.5rem; border-radius: 8px; border: 1px solid var(--border-color);">
                        <h3 style="color: var(--primary); margin-bottom: 1rem;">💡 Alternative Suggestions (if ${bestChar.letter} doesn't work):</h3>
                        <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 0.5rem;">
                            ${data.suggestions.slice(1).map((s, i) => `
                                <div style="background: var(--card-bg); padding: 0.75rem; border-radius: 6px; border: 1px solid var(--border-color); display: flex; justify-content: space-between; align-items: center;">
                                    <span style="font-size: 1.3rem; font-weight: bold; color: var(--primary);">${i + 2}. ${s.letter}</span>
                                    <span style="color: var(--text-secondary); font-size: 0.85rem;">${s.percentage}%</span>
                                </div>
                            `).join('')}
                        </div>
                        <p style="margin-top: 1rem; color: var(--text-secondary); font-size: 0.9rem;">
                            💡 Tip: Try <strong>${bestChar.letter}</strong> first. If wrong, update exclusions and pattern, then check again for updated suggestions.
                        </p>
                    </div>
                `;
                error.classList.remove('hidden');
                return;
            }

            if (!response.ok) {
                error.textContent = data.error || 'An error occurred';
                error.classList.remove('hidden');
                return;
            }

            // Display results
            wordCount.textContent = `${data.count} word${data.count !== 1 ? 's' : ''}`;
            checkedCount.textContent = `${data.total_checked.toLocaleString()} checked`;

            // Show best next character suggestion FIRST (if available)
            let wordListContent = '';
            if (data.suggestions && data.suggestions.length > 0) {
                const bestChar = data.suggestions[0];
                wordListContent = `
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 8px; margin-bottom: 1.5rem; text-align: center; width: 100%; display: block;">
                        <h3 style="color: white; margin-bottom: 0.5rem; font-size: 1.2rem;">🎯 Best Next Character for Hangman:</h3>
                        <div style="font-size: 3.5rem; font-weight: bold; color: white; letter-spacing: 0.2rem;">${bestChar.letter}</div>
                        <p style="color: rgba(255,255,255,0.9); font-size: 1.1rem; margin-top: 0.5rem;">Appears in ${bestChar.percentage}% of matching words</p>
                    </div>
                    <div style="background: var(--bg-tertiary); padding: 1rem; border-radius: 8px; margin-bottom: 1.5rem; border: 1px solid var(--border-color); width: 100%; display: block;">
                        <h4 style="color: var(--primary); margin-bottom: 0.75rem; font-size: 0.95rem;">💡 Alternative Suggestions:</h4>
                        <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); gap: 0.5rem;">
                            ${data.suggestions.slice(1, 6).map((s, i) => `
                                <div style="background: var(--card-bg); padding: 0.5rem; border-radius: 6px; border: 1px solid var(--border-color); text-align: center;">
                                    <span style="font-size: 1.1rem; font-weight: bold; color: var(--primary);">${s.letter}</span>
                                    <div style="color: var(--text-secondary); font-size: 0.75rem;">${s.percentage}%</div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                `;
            }

            // Then show the word list in a separate container
            if (data.words.length === 0) {
                wordListContent += '<p style="color: var(--secondary);">No words found matching your criteria.</p>';
            } else {
                // Wrap word list in a container to prevent grid mixing
                wordListContent += '<div class="word-grid">';
                wordListContent += data.words
                    .map(word => `<div class="word-item">${word}</div>`)
                    .join('');
                wordListContent += '</div>';
            }

            wordList.innerHTML = wordListContent;

            results.classList.remove('hidden');

        } catch (err) {
            loading.classList.add('hidden');
            error.textContent = 'Failed to connect to server: ' + err.message;
            error.classList.remove('hidden');
        }
    });

    // Auto-update length from pattern
    document.getElementById('pattern').addEventListener('input', function(e) {
        const pattern = e.target.value.trim();
        if (pattern) {
            document.getElementById('length').value = pattern.length;
        }
    });
});

