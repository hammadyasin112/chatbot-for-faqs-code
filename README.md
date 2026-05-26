# FAQ-Bot — NLP-Powered FAQ Chatbot System

A production-ready, lightweight, and high-performance FAQ Chatbot built using Python, Flask, NLTK, and scikit-learn. It processes user inquiries in real-time, calculates cosine similarities against a structured dataset, and returns matches through a clean, modern dark-themed web user interface.

This bot is fully self-contained. It runs **100% locally and free**, requiring no API keys, no monthly fees, and no external AI models.

---

## 1. What This Project Does

*   **Offline NLP Matching Engine**: Preprocesses queries using Natural Language Toolkit (NLTK) and evaluates intent using Term Frequency-Inverse Document Frequency (TF-IDF) + Cosine Similarity.
*   **Dynamic Auto-Suggestions**: Debounces keyboard strokes in the search bar and suggests questions in real-time based on similarity.
*   **Fully Functional Web UI**: Features a premium dark theme dashboard including a sidebar displaying total FAQs, category filters, interactive quick chips, and clear-chat triggers.
*   **Standalone Terminal Loop**: Can be executed directly in command-line mode for instant testing without starting a web server.
*   **Category Filtering & API Routing**: Provides rich HTTP endpoints for categories, specific category FAQs, server health checks, and dashboard metrics.

---

## 2. How It Works

Here is a step-by-step breakdown of how the NLP matching works behind the scenes:

```mermaid
graph TD
    A[Start: Load faqs.json] --> B[Clean Questions: Lowercase, remove punctuation]
    B --> C[Tokenize & Lemmatize: Extract base words & filter stopwords]
    C --> D[Fit TF-IDF: Create numerical matrix representing all FAQs]
    E[User enters question] --> F[Clean & Preprocess user question]
    F --> G[Vectorize user question using fitted TF-IDF model]
    D --> H[Calculate Cosine Similarity between user query and all questions]
    G --> H
    H --> I{Max Similarity >= Threshold?}
    I -- Yes --> J[Return matched FAQ and confidence score]
    I -- No --> K[Return fallback suggestion message]
```

1.  **Dataset Load**: At startup, `faqs.json` is loaded. It contains 40+ structured entries with unique IDs, categories, questions, and answers.
2.  **Preprocessing**: NLTK removes noise from the questions. It tokenizes, removes English stopwords (like *the, is, are*), and lemmatizes words to their dictionary forms (e.g., *resetting* and *resets* become *reset*).
3.  **TF-IDF Vectorization**: Scikit-learn's `TfidfVectorizer` converts preprocessed questions into sparse matrices of numerical vectors, weighting words based on their uniqueness across the dataset.
4.  **Cosine Similarity Match**: The user query goes through the same preprocessing and vectorization. Cosine similarity calculates the angular distance between the query vector and all FAQ vectors, yielding a score between `0.0` (no relation) and `1.0` (perfect match).
5.  **Threshold Filtering**: If the highest score exceeds the threshold (default: `0.15`), the chatbot returns the answer, category, and match confidence. Otherwise, a polite fallback message is returned.

---

## 3. Installation & Run Instructions

Ensure Python 3.10+ is installed on your computer.

### Step 1: Clone or copy files
Ensure the following files are inside your workspace directory:
```
d:/code alpha chatbot/
├── app.py
├── chatbot.py
├── faqs.json
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── chat.js
```

### Step 2: Initialize Virtual Environment
Open your terminal (PowerShell on Windows, or Bash on macOS/Linux) in the project directory:

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
Install all required libraries inside the virtual environment:
```bash
pip install -r requirements.txt
```
*(This automatically downloads and registers flask, nltk, scikit-learn, numpy, and gunicorn)*

### Step 4: Run CLI Test (Optional)
Run `chatbot.py` standalone to confirm the NLP engine, NLTK library setup, and datasets are matching correctly:
```bash
python chatbot.py
```
*   Type questions like `reset password` or `cancel my plan` to verify matching.
*   Type `quit` or `exit` to close the CLI loop.

### Step 5: Start the Web Server
Launch the Flask development server:
```bash
python app.py
```
The console will log startup status:
```
[Server] Initializing Flask application...
[System] Downloading NLTK requirements...
[System] NLTK requirements downloaded successfully.
[Chatbot] Initializing FAQ Chatbot from file: faqs.json
[Chatbot] Search index built successfully.
[Chatbot] FAQ Chatbot loaded with 40 FAQs.
[Server] Starting Flask development server on http://0.0.0.0:5000...
```

Open your browser and navigate to **`http://localhost:5000`** to chat with the bot.

---

## 4. How to Customize

### Add/Edit FAQs
Open `faqs.json` and append new items to the `faqs` array following the structure:
```json
{
  "id": 41,
  "question": "How do I upgrade my storage limits?",
  "answer": "To upgrade your storage, go to Settings > Billing and click 'Add-ons'. You can buy an extra 100 GB for $5/month without changing your base plan.",
  "category": "Features"
}
```
The chatbot automatically loads new questions and updates the search index upon server restart.

### Adjust Similarity Threshold
In `chatbot.py`, look at `get_response(self, user_input, threshold=0.15)`.
*   **Increase threshold** (e.g. `0.30`) if the bot is matching irrelevant questions. This forces it to trigger fallback responses unless the match is very close.
*   **Decrease threshold** (e.g. `0.10`) if the bot is too strict and frequently fails to answer related questions.

### Change the Company/Topic
You can easily repurpose the bot for a bank, hospital, or school by swapping out `faqs.json` with a database of topics specific to that domain, and modifying the bot titles in `templates/index.html`.

---

## 5. API Endpoints Reference

### 1. `POST /chat`
Submits a user query and retrieves matching FAQ responses.
*   **Request Body**:
    ```json
    { "message": "how can I change my email?" }
    ```
*   **Response Body (200 OK)**:
    ```json
    {
      "answer": "To change your email address, log in and navigate to Settings > Account > Profile. Enter your new email address...",
      "category": "Account",
      "confidence": 0.812,
      "matched": true,
      "question": "How do I change my registered email address?",
      "user_message": "how can I change my email?",
      "timestamp": "12:34"
    }
    ```

### 2. `GET /suggestions?q=<query>`
Retrieves up to 3 questions from the index matching the typed phrase (similarity >= 0.05).
*   **Response**:
    ```json
    {
      "suggestions": [
        { "question": "How do I reset my password?", "category": "Account", "confidence": 0.23 }
      ]
    }
    ```

### 3. `GET /categories`
Returns a sorted array of all unique categories.
*   **Response**: `{"categories": ["Account", "Billing", "Features", "General", "Support", "Technical"]}`

### 4. `GET /faqs/<category>`
Fetches all questions and answers within a specific category.

### 5. `GET /stats`
Retrieves database statistics: `{ "total_faqs": 40, "categories": [...], "faqs_per_category": { ... } }`

### 6. `GET /health`
Validates application health: `{"status": "ok", "faqs_loaded": 40}`

---

## 6. How to Sell This Project

This project forms a production-grade template that you can sell to clients as a micro-SaaS or standalone integration:

*   **Target Clientele**:
    *   **E-commerce Stores**: Automate customer queries on shipping rates, return windows, and payment options.
    *   **Local Universities / Colleges**: Provide instant student guides on admissions, registrar hours, and library codes.
    *   **Local Banks**: Answer general banking hours, loan requirements, and credit card fee questions.
*   **Valuation & Pricing**:
    *   **Basic Integration**: Rs 20,000 – Rs 35,000 for simple installation and faqs setup.
    *   **Premium Deliverable**: Rs 50,000 – Rs 80,000. Add custom CMS dashboards, analytics dashboards (for logging unmatched customer questions), and integrations.
*   **Key Upsell Features**:
    1.  *Database backend*: Migrate `faqs.json` to SQLite or PostgreSQL so admins can update questions via a web GUI.
    2.  *Channel Integration*: Connect the Flask endpoint to a Twilio API for WhatsApp, SMS, or Telegram chat integration.
    3.  *Analytics Dashboard*: Log unmatched questions (`matched: false`) to help the client understand what customers are asking that is missing from the database.
