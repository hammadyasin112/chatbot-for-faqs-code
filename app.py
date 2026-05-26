from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from chatbot import FAQChatbot
from datetime import datetime
import os
import sys

# Print startup progress
print("[Server] Initializing Flask application...")

# Initialize Flask
app = Flask(__name__)
CORS(app)  # Enable Cross-Origin Resource Sharing

# Initialize FAQ Chatbot once at startup
try:
    chatbot = FAQChatbot(faq_file='faqs.json')
except Exception as e:
    print(f"[Fatal] Failed to initialize FAQ Chatbot on server start: {str(e)}")
    sys.exit(1)

@app.route('/')
def index():
    """
    Renders the main chat user interface page.
    Passes categories list and current statistics to the template.
    """
    print("[Server] GET / - Rendering index.html")
    try:
        categories = chatbot.get_all_categories()
        stats = chatbot.get_stats()
        return render_template('index.html', categories=categories, stats=stats)
    except Exception as e:
        print(f"[Error] Failed to render index page: {str(e)}")
        return "Internal Server Error", 500

@app.route('/chat', methods=['POST'])
def chat():
    """
    Handles user chat messages. Matches the user question to the closest FAQ entry.
    
    Accepts JSON body:
    {
        "message": "user question here"
    }

    Returns:
        JSON response with the matched FAQ details and response metadata.
    """
    print("[Server] POST /chat - Message matching requested")
    try:
        data = request.get_json(silent=True) or {}
        message = data.get("message", "").strip()
        
        if not message:
            print("[Server] POST /chat - Rejected: Empty message")
            return jsonify({"error": "Message is required"}), 400

        # Retrieve matched response from chatbot NLP engine
        response = chatbot.get_response(message)
        
        # Add additional metadata
        response["user_message"] = message
        response["timestamp"] = datetime.now().strftime("%H:%M")
        
        print(f"[Server] POST /chat - Result: matched={response['matched']}, confidence={response['confidence']}")
        return jsonify(response)
    except Exception as e:
        print(f"[Error] Exception occurred in POST /chat: {str(e)}")
        return jsonify({"error": "Internal server error during chat processing"}), 500

@app.route('/suggestions', methods=['GET'])
def suggestions():
    """
    Returns top matching suggestion questions for auto-suggestions as user types.
    Query parameter: ?q=user+partial+query
    """
    query = request.args.get('q', '').strip()
    print(f"[Server] GET /suggestions - Query: '{query}'")
    try:
        if not query:
            return jsonify({"suggestions": []})
            
        suggested_list = chatbot.get_suggestions(query, n=3)
        return jsonify({"suggestions": suggested_list})
    except Exception as e:
        print(f"[Error] Exception in GET /suggestions: {str(e)}")
        return jsonify({"error": "Internal server error during suggestion generation"}), 500

@app.route('/categories', methods=['GET'])
def categories():
    """
    Returns a list of all unique FAQ categories.
    """
    print("[Server] GET /categories - Category list requested")
    try:
        cats = chatbot.get_all_categories()
        return jsonify({"categories": cats})
    except Exception as e:
        print(f"[Error] Exception in GET /categories: {str(e)}")
        return jsonify({"error": "Internal server error retrieving categories"}), 500

@app.route('/faqs/<category>', methods=['GET'])
def faqs_by_category(category):
    """
    Returns all FAQ entries belonging to a specific category.
    """
    print(f"[Server] GET /faqs/{category} - Filtering FAQs by category")
    try:
        matched_faqs = chatbot.get_faqs_by_category(category)
        return jsonify({
            "category": category,
            "faqs": matched_faqs
        })
    except Exception as e:
        print(f"[Error] Exception in GET /faqs/{category}: {str(e)}")
        return jsonify({"error": f"Internal server error retrieving FAQs for category {category}"}), 500

@app.route('/stats', methods=['GET'])
def stats():
    """
    Returns global statistics of the FAQ database.
    """
    print("[Server] GET /stats - Fetching chatbot database statistics")
    try:
        db_stats = chatbot.get_stats()
        return jsonify(db_stats)
    except Exception as e:
        print(f"[Error] Exception in GET /stats: {str(e)}")
        return jsonify({"error": "Internal server error fetching stats"}), 500

@app.route('/health', methods=['GET'])
def health():
    """
    Returns the server health and load status.
    """
    print("[Server] GET /health - Health check pinged")
    try:
        return jsonify({
            "status": "ok",
            "faqs_loaded": len(chatbot.faqs)
        })
    except Exception as e:
        print(f"[Error] Exception in GET /health: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    """
    Custom 404 Route Not Found JSON error handler.
    """
    print(f"[Server] 404 Error: {request.path} not found")
    return jsonify({"error": "Route not found"}), 404

@app.errorhandler(500)
def internal_server_error(error):
    """
    Custom 500 Internal Server JSON error handler.
    """
    print(f"[Server] 500 Error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    # Start the Flask web application
    print("[Server] Starting Flask development server on http://0.0.0.0:5000...")
    app.run(debug=True, host='0.0.0.0', port=5000)
