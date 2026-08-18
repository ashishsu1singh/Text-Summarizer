/**
 * TextSummarizer — Client-side Controller & NLP Interface
 * --------------------------------------------------------
 * Handles user interactions, real-time counters, API requests to the Flask backend,
 * clipboard copy, text-to-speech, and responsive dashboard updates.
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const inputText = document.getElementById('input-text');
    const charCountBadge = document.getElementById('char-count-badge');
    const wordCountBadge = document.getElementById('word-count-badge');
    const summarizeBtn = document.getElementById('summarize-btn');
    const summarizeBtnText = document.getElementById('summarize-btn-text');
    const btnSpinner = document.getElementById('btn-spinner');
    const clearBtn = document.getElementById('clear-btn');
    const loadSampleBtn = document.getElementById('load-sample-btn');

    const summaryPlaceholder = document.getElementById('summary-placeholder');
    const summaryLoading = document.getElementById('summary-loading');
    const summaryResultContainer = document.getElementById('summary-result-container');
    const summaryTextEl = document.getElementById('summary-text');
    const summaryWordsBadge = document.getElementById('summary-words-badge');
    const summarySentencesBadge = document.getElementById('summary-sentences-badge');
    const summaryFooter = document.getElementById('summary-footer');

    const copyBtn = document.getElementById('copy-btn');
    const copyBtnText = document.getElementById('copy-btn-text');
    const downloadBtn = document.getElementById('download-btn');
    const speakBtn = document.getElementById('speak-btn');
    const speakBtnText = document.getElementById('speak-btn-text');

    const statsDashboard = document.getElementById('stats-dashboard');
    const statOrigWords = document.getElementById('stat-orig-words');
    const statOrigTime = document.getElementById('stat-orig-time');
    const statSummWords = document.getElementById('stat-summ-words');
    const statSummTime = document.getElementById('stat-summ-time');
    const statCompression = document.getElementById('stat-compression');
    const statWordsSaved = document.getElementById('stat-words-saved');
    const statSentences = document.getElementById('stat-sentences');
    const statSentencePct = document.getElementById('stat-sentence-pct');

    const keywordsContainer = document.getElementById('keywords-container');
    const keywordsList = document.getElementById('keywords-list');

    const howItWorksBtn = document.getElementById('how-it-works-btn');
    const pipelineModal = document.getElementById('pipeline-modal');
    const closeModalBtn = document.getElementById('close-modal-btn');
    const toastContainer = document.getElementById('toast-container');

    // Speech state
    let isSpeaking = false;
    let currentSummary = '';

    // Sample Articles for Testing & Demonstrations
    const sampleArticles = [
        `Artificial intelligence is transforming education by enabling personalized learning paths tailored to individual students' needs. Machine learning algorithms analyze learning habits, performance metrics, and knowledge gaps to recommend targeted instructional material. Natural Language Processing (NLP) is widely used in educational software to grade essays, summarize complex textbooks, and provide real-time language tutoring. Intelligent tutoring systems adapt their pedagogical approach based on how quickly a student grasps new concepts. Furthermore, AI-driven analytics help teachers identify struggling students early, allowing for timely human interventions. As technology continues to evolve, the integration of AI in modern classrooms promises to make quality education more accessible, scalable, and engaging across the globe.`,

        `Renewable energy sources such as solar, wind, and hydroelectric power are critical components in the global fight against climate change. Traditional fossil fuels release vast quantities of greenhouse gases that trap heat in the atmosphere, accelerating global warming and extreme weather phenomena. By transitioning to clean energy alternatives, countries can substantially decrease carbon emissions and improve urban air quality. The cost of manufacturing photovoltaic solar panels and wind turbines has plummeted significantly over the past decade, making green power economically competitive with coal and natural gas. In addition, innovative grid-scale battery storage solutions solve the intermittency issues of solar and wind energy. Investing in renewable infrastructure not only preserves biodiversity but also creates millions of sustainable jobs in engineering, installation, and research.`,

        `Space exploration has historically driven some of humankind's greatest technological breakthroughs. The Apollo moon landings demonstrated human ingenuity and catalyzed modern computing, telecommunications, and materials science. Today, private aerospace companies and international space agencies are collaborating on ambitious missions to establish permanent lunar bases under the Artemis program. Exploring Mars remains the next monumental frontier, with robotic rovers currently collecting rock samples to search for ancient biosignatures. In-situ resource utilization, such as extracting oxygen and water ice from Martian soil, will be essential for sustaining future human astronauts on long-duration interplanetary expeditions. Beyond our solar system, next-generation space telescopes like James Webb continue to peer into deep cosmic time, uncovering distant exoplanets and unraveling the fundamental mysteries of our universe.`
    ];
    let sampleIndex = 0;

    // -------------------------------------------------------------
    // Utility Functions
    // -------------------------------------------------------------

    function countWords(str) {
        if (!str || !str.trim()) return 0;
        const matches = str.trim().match(/\b[\w'-]+\b/g);
        return matches ? matches.length : 0;
    }

    function updateInputCounters() {
        const text = inputText.value;
        const charCount = text.length;
        const wordCount = countWords(text);

        charCountBadge.textContent = `${charCount.toLocaleString()} chars`;
        wordCountBadge.textContent = `${wordCount.toLocaleString()} words`;
    }

    function showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;

        let iconSvg = '';
        if (type === 'error') {
            iconSvg = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`;
        } else if (type === 'success') {
            iconSvg = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>`;
        } else {
            iconSvg = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>`;
        }

        toast.innerHTML = `${iconSvg}<span>${message}</span>`;
        toastContainer.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(10px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 4000);
    }

    function getSelectedLength() {
        const selected = document.querySelector('input[name="summary-length"]:checked');
        return selected ? selected.value : 'medium';
    }

    // -------------------------------------------------------------
    // Summarization Request Handler
    // -------------------------------------------------------------

    async function handleSummarize() {
        const text = inputText.value.trim();
        const wordCount = countWords(text);

        // Validation
        if (!text) {
            showToast('Please enter or paste some text to summarize.', 'error');
            inputText.focus();
            return;
        }

        if (wordCount < 15) {
            showToast('Please enter at least 2 to 3 sentences (minimum 15 words) for a meaningful summary.', 'error');
            return;
        }

        const length = getSelectedLength();

        // UI Loading State
        summarizeBtn.disabled = true;
        btnSpinner.style.display = 'inline-block';
        summarizeBtnText.textContent = 'Generating...';

        summaryPlaceholder.style.display = 'none';
        summaryResultContainer.style.display = 'none';
        summaryFooter.style.display = 'none';
        summaryLoading.style.display = 'flex';

        // Stop any running speech
        if (window.speechSynthesis) {
            window.speechSynthesis.cancel();
            isSpeaking = false;
            speakBtnText.textContent = 'Listen';
        }

        try {
            const response = await fetch('/summarize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    length: length,
                }),
            });

            const data = await response.json();

            if (!response.ok || data.status === 'error') {
                throw new Error(data.message || 'Summarization failed. Please try again.');
            }

            // Populate Output Card
            currentSummary = data.summary;
            summaryTextEl.textContent = data.summary;
            summaryWordsBadge.textContent = `${data.summary_words.toLocaleString()} words`;
            summarySentencesBadge.textContent = `${data.summary_sentences} sentences`;

            // Render Keywords Tags
            keywordsList.innerHTML = '';
            if (data.top_keywords && data.top_keywords.length > 0) {
                data.top_keywords.forEach(item => {
                    const tag = document.createElement('span');
                    tag.className = 'keyword-tag';
                    tag.textContent = `${item.word} (${item.count})`;
                    keywordsList.appendChild(tag);
                });
                keywordsContainer.style.display = 'flex';
            } else {
                keywordsContainer.style.display = 'none';
            }

            // Update Analytics Dashboard
            statOrigWords.textContent = data.original_words.toLocaleString();
            statOrigTime.textContent = `~${data.original_reading_time} read`;

            statSummWords.textContent = data.summary_words.toLocaleString();
            statSummTime.textContent = `~${data.summary_reading_time} read`;

            statCompression.textContent = `${data.compression_ratio}%`;
            statWordsSaved.textContent = `${data.words_saved.toLocaleString()} words saved`;

            statSentences.textContent = `${data.original_sentences} → ${data.summary_sentences}`;
            const sentencePct = Math.round((data.summary_sentences / (data.original_sentences || 1)) * 100);
            statSentencePct.textContent = `${sentencePct}% sentences retained`;

            // Reveal results
            summaryLoading.style.display = 'none';
            summaryResultContainer.style.display = 'flex';
            summaryFooter.style.display = 'block';
            statsDashboard.style.display = 'block';

            showToast('Summary generated successfully!', 'success');

        } catch (error) {
            summaryLoading.style.display = 'none';
            summaryPlaceholder.style.display = 'flex';
            showToast(error.message || 'Could not generate summary.', 'error');
        } finally {
            summarizeBtn.disabled = false;
            btnSpinner.style.display = 'none';
            summarizeBtnText.textContent = 'Summarize Text';
        }
    }

    // -------------------------------------------------------------
    // Additional Features (Copy, Download, Speech, Clear, Sample)
    // -------------------------------------------------------------

    // Copy to Clipboard
    copyBtn.addEventListener('click', async () => {
        if (!currentSummary) return;

        try {
            await navigator.clipboard.writeText(currentSummary);
            const originalText = copyBtnText.textContent;
            copyBtnText.textContent = 'Copied!';
            copyBtn.classList.add('btn-copied');
            showToast('Summary copied to clipboard!', 'success');

            setTimeout(() => {
                copyBtnText.textContent = originalText;
                copyBtn.classList.remove('btn-copied');
            }, 2000);
        } catch (err) {
            // Fallback for older browsers
            const tempArea = document.createElement('textarea');
            tempArea.value = currentSummary;
            document.body.appendChild(tempArea);
            tempArea.select();
            document.execCommand('copy');
            document.body.removeChild(tempArea);
            showToast('Summary copied to clipboard!', 'success');
        }
    });

    // Download as TXT
    downloadBtn.addEventListener('click', () => {
        if (!currentSummary) return;

        const blob = new Blob([currentSummary], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'text_summary.txt';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showToast('Summary downloaded as text_summary.txt', 'success');
    });

    // Text to Speech
    speakBtn.addEventListener('click', () => {
        if (!('speechSynthesis' in window)) {
            showToast('Text-to-speech is not supported in this browser.', 'error');
            return;
        }

        if (!currentSummary) return;

        if (isSpeaking) {
            window.speechSynthesis.cancel();
            isSpeaking = false;
            speakBtnText.textContent = 'Listen';
        } else {
            const utterance = new SpeechSynthesisUtterance(currentSummary);
            utterance.rate = 1.0;
            utterance.pitch = 1.0;

            utterance.onend = () => {
                isSpeaking = false;
                speakBtnText.textContent = 'Listen';
            };

            utterance.onerror = () => {
                isSpeaking = false;
                speakBtnText.textContent = 'Listen';
            };

            window.speechSynthesis.speak(utterance);
            isSpeaking = true;
            speakBtnText.textContent = 'Stop';
        }
    });

    // Load Sample Article
    loadSampleBtn.addEventListener('click', () => {
        inputText.value = sampleArticles[sampleIndex];
        sampleIndex = (sampleIndex + 1) % sampleArticles.length;
        updateInputCounters();
        showToast('Sample article loaded.', 'info');
    });

    // Clear Workspace
    clearBtn.addEventListener('click', () => {
        inputText.value = '';
        currentSummary = '';
        updateInputCounters();

        summaryResultContainer.style.display = 'none';
        summaryFooter.style.display = 'none';
        summaryLoading.style.display = 'none';
        summaryPlaceholder.style.display = 'flex';
        statsDashboard.style.display = 'none';

        summaryWordsBadge.textContent = '0 words';
        summarySentencesBadge.textContent = '0 sentences';

        if (window.speechSynthesis) {
            window.speechSynthesis.cancel();
            isSpeaking = false;
            speakBtnText.textContent = 'Listen';
        }

        showToast('Workspace cleared.', 'info');
    });

    // Modal Events
    howItWorksBtn.addEventListener('click', () => {
        pipelineModal.style.display = 'flex';
    });

    closeModalBtn.addEventListener('click', () => {
        pipelineModal.style.display = 'none';
    });

    pipelineModal.addEventListener('click', (e) => {
        if (e.target === pipelineModal) {
            pipelineModal.style.display = 'none';
        }
    });

    // Event Listeners
    inputText.addEventListener('input', updateInputCounters);
    summarizeBtn.addEventListener('click', handleSummarize);

    // Initial count update
    updateInputCounters();
});
