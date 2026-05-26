# Running FAQ Chatbot via Terminal

To run the application, you must use the Python 3.11 virtual environment (**`venv311`**) created in this directory. This avoids compilation issues with Python 3.14.3.

Here are the terminal commands for running the standalone command-line interface or the web application.

---

## Option 1: Standalone Terminal Chatbot Loop
This allows you to converse with the FAQ Bot directly inside your shell.

### In PowerShell:
```powershell
.\venv311\Scripts\python chatbot.py
```

### In Command Prompt (cmd):
```cmd
venv311\Scripts\python chatbot.py
```

*   **To Exit**: Type `quit` or `exit` and press Enter to return to your normal terminal prompt.

---

## Option 2: Flask Web Server Mode
This launches the backend API and serves the chat UI.

### In PowerShell:
```powershell
.\venv311\Scripts\python app.py
```

### In Command Prompt (cmd):
```cmd
venv311\Scripts\python app.py
```

*   **Open the Chatbot UI**: Open your web browser and go to:
    **[http://127.0.0.1:5000](http://127.0.0.1:5000)**
*   **To Shutdown Server**: Press `Ctrl + C` inside your terminal window to stop the server process.

---

## Option 3: Add More FAQs Interactively (Terminal Tool)
We created a custom command-line utility `add_faq.py` to let you quickly insert new questions, answers, and categories directly into the `faqs.json` database.

### In PowerShell:
```powershell
.\venv311\Scripts\python add_faq.py
```

### In Command Prompt (cmd):
```cmd
venv311\Scripts\python add_faq.py
```

*   **How it works**: The script prompts you for the category, question, and answer. It automatically calculates the next ID number, appends it to `faqs.json`, saves the file, and asks if you want to add another.
*   **Update**: Restart the Flask server (`app.py`) or CLI chatbot loop (`chatbot.py`) after adding new FAQs to rebuild the TF-IDF search index.

