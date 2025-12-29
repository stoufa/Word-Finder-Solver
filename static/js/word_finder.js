// Word Finder JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('wordFinderForm');
    const loading = document.getElementById('loading');
    const error = document.getElementById('error');
    const results = document.getElementById('results');
    const wordsByLength = document.getElementById('wordsByLength');
    const totalCount = document.getElementById('totalCount');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const letters = document.getElementById('letters').value.trim();

        if (!letters) {
            error.textContent = 'Please enter some letters';
            error.classList.remove('hidden');
            return;
        }

        // Hide previous results
        error.classList.add('hidden');
        results.classList.add('hidden');
        loading.classList.remove('hidden');

        try {
            const response = await fetch('/api/word-finder', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    letters: letters
                })
            });

            const data = await response.json();

            loading.classList.add('hidden');

            if (!response.ok) {
                error.textContent = data.error || 'An error occurred';
                error.classList.remove('hidden');
                return;
            }

            // Display results
            totalCount.textContent = `${data.total_count} total word${data.total_count !== 1 ? 's' : ''}`;

            if (data.total_count === 0) {
                wordsByLength.innerHTML = '<p style="color: var(--secondary);">No words found with those letters.</p>';
            } else {
                wordsByLength.innerHTML = data.results
                    .map(group => `
                        <div class="length-group" data-length="${group.length}">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                                <h3 style="margin: 0;">${group.length} Letter Words (<span class="filtered-count">${group.count}</span>/${group.count})</h3>
                                <div style="display: flex; gap: 0.5rem; align-items: center;">
                                    <input type="text" 
                                           class="pattern-filter form-input" 
                                           placeholder="Pattern: __e" 
                                           data-length="${group.length}"
                                           style="width: 150px; padding: 0.5rem; font-size: 0.9rem;">
                                    <button class="btn btn-secondary clear-pattern" data-length="${group.length}" style="padding: 0.5rem 1rem; font-size: 0.9rem;">Clear</button>
                                </div>
                            </div>
                            <div class="word-grid" data-original-words='${JSON.stringify(group.words)}' data-total-count="${group.count}">
                                ${group.words.map(word => `<div class="word-item">${word}</div>`).join('')}
                            </div>
                        </div>
                    `)
                    .join('');

                // Add real-time event listeners for pattern filters
                document.querySelectorAll('.pattern-filter').forEach(input => {
                    input.addEventListener('input', function() {
                        const length = this.dataset.length;
                        const pattern = this.value.trim().toLowerCase();
                        const wordGrid = this.closest('.length-group').querySelector('.word-grid');
                        const filteredCountSpan = this.closest('.length-group').querySelector('.filtered-count');
                        const originalWords = JSON.parse(wordGrid.dataset.originalWords);
                        const totalCount = parseInt(wordGrid.dataset.totalCount);

                        if (!pattern) {
                            wordGrid.innerHTML = originalWords.map(word => `<div class="word-item">${word}</div>`).join('');
                            filteredCountSpan.textContent = totalCount;
                            return;
                        }

                        // Match pattern (underscore as wildcard)
                        const regex = new RegExp('^' + pattern.replace(/_/g, '.') + '$', 'i');
                        const filteredWords = originalWords.filter(word => regex.test(word));

                        if (filteredWords.length === 0) {
                            wordGrid.innerHTML = '<p style="color: var(--text-secondary); grid-column: 1/-1;">No words match this pattern.</p>';
                            filteredCountSpan.textContent = '0';
                        } else {
                            wordGrid.innerHTML = filteredWords.map(word => `<div class="word-item">${word}</div>`).join('');
                            filteredCountSpan.textContent = filteredWords.length;
                        }
                    });
                });

                // Add event listeners for clear buttons
                document.querySelectorAll('.clear-pattern').forEach(btn => {
                    btn.addEventListener('click', function() {
                        const length = this.dataset.length;
                        const patternInput = document.querySelector(`.pattern-filter[data-length="${length}"]`);
                        const wordGrid = this.closest('.length-group').querySelector('.word-grid');
                        const filteredCountSpan = this.closest('.length-group').querySelector('.filtered-count');
                        const originalWords = JSON.parse(wordGrid.dataset.originalWords);
                        const totalCount = parseInt(wordGrid.dataset.totalCount);

                        patternInput.value = '';
                        wordGrid.innerHTML = originalWords.map(word => `<div class="word-item">${word}</div>`).join('');
                        filteredCountSpan.textContent = totalCount;
                    });
                });
            }

            results.classList.remove('hidden');

        } catch (err) {
            loading.classList.add('hidden');
            error.textContent = 'Failed to connect to server: ' + err.message;
            error.classList.remove('hidden');
        }
    });
});

