// State Management
let messageHistory = [];
let isTyping = false;
let suggestionDebounceTimer = null;

// DOM Elements
const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const typingIndicator = document.getElementById('typing-indicator');
const suggestionsTray = document.getElementById('suggestions-tray');
const clearChatBtn = document.getElementById('clear-chat-btn');
const statsTotalFaqs = document.getElementById('stats-total-faqs');
const statsTotalCategories = document.getElementById('stats-total-categories');
const welcomeCard = document.getElementById('welcome-card');
const sidebarSearch = document.getElementById('sidebar-search');

// SVG markup for bot avatar
const botAvatarSVG = `
<svg viewBox="0 0 24 24" fill="url(#bot-grad-bubble)" xmlns="http://www.w3.org/2000/svg">
    <path d="M12 2C6.48 2 2 6.48 2 12C2 17.52 6.48 22 12 22C17.52 22 22 17.52 22 12C22 6.48 17.52 2 12 2ZM12 4C14.21 4 16 5.79 16 8C16 10.21 14.21 12 12 12C9.79 12 8 10.21 8 8C8 5.79 9.79 4 12 4ZM12 20C9.33 20 7.02 18.66 5.66 16.64C5.69 14.53 9.9 13.4 12 13.4C14.09 13.4 18.3 14.53 18.34 16.64C16.98 18.66 14.67 20 12 20Z"/>
</svg>
`;

// SVG copy icon markup
const copyIconSVG = `
<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
    <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
    <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
</svg>
`;

/**
 * Scroll the chat viewport smoothly to the bottom.
 */
function scrollToBottom() {
    chatMessages.scrollTo({
        top: chatMessages.scrollHeight,
        behavior: 'smooth'
    });
}

/**
 * Format hours and minutes to HH:MM.
 */
function getCurrentTime() {
    const now = new Date();
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    return `${hours}:${minutes}`;
}

/**
 * Shows the typing indicator at the bottom of the feed.
 */
function showTypingIndicator() {
    isTyping = true;
    chatMessages.appendChild(typingIndicator);
    typingIndicator.style.display = 'flex';
    scrollToBottom();
}

/**
 * Hides the typing indicator.
 */
function hideTypingIndicator() {
    isTyping = false;
    typingIndicator.style.display = 'none';
}

/**
 * Appends a message bubble to the chat container.
 * 
 * @param {string|object} content - The message content. If bot, it's a response object.
 * @param {string} sender - 'user' or 'bot'
 */
function appendMessage(content, sender) {
    // Hide welcome card once a chat starts
    if (welcomeCard && welcomeCard.style.display !== 'none') {
        welcomeCard.style.display = 'none';
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'bubble';

    const textDiv = document.createElement('div');
    textDiv.className = 'message-text';

    const metaDiv = document.createElement('div');
    metaDiv.className = 'meta-info';

    const timestampSpan = document.createElement('span');
    timestampSpan.className = 'timestamp';

    if (sender === 'user') {
        textDiv.textContent = content;
        timestampSpan.textContent = getCurrentTime();
        metaDiv.appendChild(timestampSpan);
        bubbleDiv.appendChild(textDiv);
        bubbleDiv.appendChild(metaDiv);
    } else {
        // Create bot avatar element
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'bot-avatar-bubble';
        avatarDiv.innerHTML = botAvatarSVG;
        messageDiv.appendChild(avatarDiv);

        const responseObj = typeof content === 'string' 
            ? { answer: content, matched: false, confidence: 0 } 
            : content;

        textDiv.textContent = responseObj.answer;
        timestampSpan.textContent = responseObj.timestamp || getCurrentTime();
        metaDiv.appendChild(timestampSpan);

        bubbleDiv.appendChild(textDiv);

        // Add badges based on matching status
        if (responseObj.matched) {
            const badge = document.createElement('div');
            badge.className = 'confidence-tag';
            badge.innerHTML = `
                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="margin-right:3px;">
                    <polyline points="20 6 9 17 4 12"></polyline>
                </svg>
                ${responseObj.category} • ${(responseObj.confidence * 100).toFixed(0)}% match
            `;
            bubbleDiv.appendChild(badge);
        } else if (responseObj.confidence !== undefined && responseObj.question === null && typeof content !== 'string') {
            const badge = document.createElement('div');
            badge.className = 'confidence-tag no-match';
            badge.innerHTML = `
                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="margin-right:3px;">
                    <line x1="18" y1="6" x2="6" y2="18"></line>
                    <line x1="6" y1="6" x2="18" y2="18"></line>
                </svg>
                No match found
            `;
            bubbleDiv.appendChild(badge);
        }

        bubbleDiv.appendChild(metaDiv);

        // Add copy-to-clipboard button
        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-btn';
        copyBtn.innerHTML = copyIconSVG;
        copyBtn.setAttribute('title', 'Copy answer');
        copyBtn.addEventListener('click', () => {
            navigator.clipboard.writeText(responseObj.answer).then(() => {
                copyBtn.classList.add('copied');
                copyBtn.innerHTML = `
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                        <polyline points="20 6 9 17 4 12"></polyline>
                    </svg>
                `;
                setTimeout(() => {
                    copyBtn.classList.remove('copied');
                    copyBtn.innerHTML = copyIconSVG;
                }, 2000);
            });
        });
        messageDiv.appendChild(copyBtn);
    }

    messageDiv.appendChild(bubbleDiv);
    chatMessages.appendChild(messageDiv);
    
    // Save history
    messageHistory.push({ sender, content });
    
    scrollToBottom();
}

/**
 * Sends the user input to the Flask chat server.
 */
async function sendMessage() {
    const text = userInput.value.trim();
    if (!text || isTyping) return;

    // Append user query bubble
    appendMessage(text, 'user');
    userInput.value = '';
    
    // Reset tray suggestions
    suggestionsTray.style.display = 'none';
    suggestionsTray.innerHTML = '';
    
    showTypingIndicator();

    try {
        const response = await fetch('/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: text })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        hideTypingIndicator();
        appendMessage(data, 'bot');
    } catch (error) {
        console.error('Error sending message:', error);
        hideTypingIndicator();
        appendMessage({
            answer: "⚠️ Sorry, I'm having trouble connecting to the server. Please check your connection and try again.",
            matched: false,
            confidence: 0,
            question: null
        }, 'bot');
    }
}

/**
 * Sets the value of the user input and focuses it.
 * 
 * @param {string} text - The query text.
 */
function setInputValue(text) {
    userInput.value = text;
    userInput.focus();
    fetchAutoSuggestions(text);
}

/**
 * Handles clicking a suggested question. Sets the value and triggers auto-send.
 * 
 * @param {string} question - The full question.
 */
function handleSuggestionClick(question) {
    setInputValue(question);
    setTimeout(() => {
        sendMessage();
    }, 300);
}

/**
 * Fetches suggestions dynamically as user types and renders them above the input.
 * 
 * @param {string} value - The input field value.
 */
async function fetchAutoSuggestions(value) {
    const val = value.trim();
    if (!val) {
        suggestionsTray.style.display = 'none';
        suggestionsTray.innerHTML = '';
        return;
    }

    try {
        const response = await fetch(`/suggestions?q=${encodeURIComponent(val)}`);
        if (response.ok) {
            const data = await response.json();
            const suggestions = data.suggestions || [];
            
            if (suggestions.length > 0) {
                suggestionsTray.innerHTML = '';
                suggestions.forEach(item => {
                    const pill = document.createElement('button');
                    pill.className = 'suggestion-pill';
                    pill.textContent = item.question;
                    pill.addEventListener('click', () => handleSuggestionClick(item.question));
                    suggestionsTray.appendChild(pill);
                });
                suggestionsTray.style.display = 'flex';
            } else {
                suggestionsTray.style.display = 'none';
                suggestionsTray.innerHTML = '';
            }
        }
    } catch (err) {
        console.error('Failed to fetch suggestions:', err);
    }
}

/**
 * Clears the chat container, resets chat history, and shows welcome card.
 */
function clearChat() {
    chatMessages.innerHTML = '';
    messageHistory = [];

    // Show welcome card again
    if (welcomeCard) {
        welcomeCard.style.display = 'block';
    }
    
    // Add welcome message back
    const welcomeTime = getCurrentTime();
    const welcomeDiv = document.createElement('div');
    welcomeDiv.className = 'message bot';
    welcomeDiv.innerHTML = `
        <div class="bot-avatar-bubble">${botAvatarSVG}</div>
        <div class="bubble">
            <div class="message-text">👋 Hi! I'm FAQ Bot. I can answer questions about accounts, billing, technical issues, security, APIs, collaboration, customization, and our features. What would you like to know?</div>
            <div class="meta-info">
                <span class="timestamp">${welcomeTime}</span>
            </div>
        </div>
    `;
    chatMessages.appendChild(welcomeDiv);
    
    // Add hidden typing indicator back
    chatMessages.appendChild(typingIndicator);
    typingIndicator.style.display = 'none';

    // Clear trays
    suggestionsTray.style.display = 'none';
    suggestionsTray.innerHTML = '';
    
    userInput.value = '';
    userInput.focus();
}

/**
 * Updates stats and category counts in the sidebar dynamically from API.
 */
async function updateStats() {
    try {
        const response = await fetch('/stats');
        if (response.ok) {
            const data = await response.json();
            if (statsTotalFaqs) statsTotalFaqs.textContent = data.total_faqs || '0';
            if (statsTotalCategories) statsTotalCategories.textContent = data.categories ? data.categories.length : '0';
            
            // Sync category badges dynamically
            if (data.faqs_per_category) {
                document.querySelectorAll('.category-btn').forEach(btn => {
                    const catName = btn.getAttribute('data-category');
                    const countSpan = btn.querySelector('.category-count');
                    if (countSpan && data.faqs_per_category[catName] !== undefined) {
                        countSpan.textContent = data.faqs_per_category[catName];
                    }
                });
            }
        }
    } catch (err) {
        console.error('Failed to load stats:', err);
    }
}

// Initial setup on page load
document.addEventListener('DOMContentLoaded', () => {
    // Set timestamp for initial welcome message
    const welcomeTimestamp = document.getElementById('welcome-timestamp');
    if (welcomeTimestamp) {
        welcomeTimestamp.textContent = getCurrentTime();
    }

    userInput.focus();

    // Event Listeners
    sendBtn.addEventListener('click', sendMessage);

    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        } else if (e.key === 'Escape') {
            userInput.value = '';
            suggestionsTray.style.display = 'none';
            suggestionsTray.innerHTML = '';
        }
    });

    // Keystroke auto-suggestions (Debounced)
    userInput.addEventListener('input', (e) => {
        clearTimeout(suggestionDebounceTimer);
        const value = e.target.value;
        suggestionDebounceTimer = setTimeout(() => {
            fetchAutoSuggestions(value);
        }, 400);
    });

    clearChatBtn.addEventListener('click', clearChat);

    // Bind category button clicks
    document.querySelectorAll('.category-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const category = btn.getAttribute('data-category');
            setInputValue(`Tell me about ${category}`);
        });
    });

    // Real-time Sidebar Category Search filter
    if (sidebarSearch) {
        sidebarSearch.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();
            document.querySelectorAll('.category-btn').forEach(btn => {
                const catName = btn.getAttribute('data-category').toLowerCase();
                if (catName.includes(query)) {
                    btn.style.display = 'flex';
                } else {
                    btn.style.display = 'none';
                }
            });
        });
    }

    // Load fresh stats from server
    updateStats();
});
