import json
import os
import re
import string
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Print progress
print("[System] Downloading NLTK requirements...")

# NLTK Downloads at top of file, outside functions
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
nltk.download('punkt_tab', quiet=True)

print("[System] NLTK requirements downloaded successfully.")

class FAQChatbot:
    """
    A Natural Language Processing (NLP) matching engine for FAQ retrieval.
    Uses TF-IDF Vectorization and Cosine Similarity to find the most relevant FAQ.
    """

    def __init__(self, faq_file='faqs.json'):
        """
        Initializes the FAQ Chatbot by loading FAQ data, setting up NLTK tools,
        and building the TF-IDF search index.

        Args:
            faq_file (str): The filename of the JSON file containing the FAQs.
        """
        print(f"[Chatbot] Initializing FAQ Chatbot from file: {faq_file}")
        
        # Cross-platform file path resolution
        self.faq_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), faq_file)
        
        try:
            with open(self.faq_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.faqs = data.get("faqs", [])
        except Exception as e:
            print(f"[Error] Failed to load FAQ file '{self.faq_file_path}': {str(e)}")
            self.faqs = []

        # Initialize NLTK Lemmatizer and Stopwords
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))

        # Extract data lists
        self.questions = [faq.get("question", "") for faq in self.faqs]
        self.answers = [faq.get("answer", "") for faq in self.faqs]
        self.categories = [faq.get("category", "") for faq in self.faqs]

        # Initialize TF-IDF Vectorizer
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=5000)
        
        # Build search index
        self._build_index()
        
        print(f"[Chatbot] FAQ Chatbot loaded with {len(self.faqs)} FAQs.")

    def preprocess_text(self, text):
        """
        Cleans and tokenizes text input. Converts to lowercase, removes punctuation,
        filters out stopwords, and lemmatizes individual tokens.

        Args:
            text (str): Raw input text.

        Returns:
            str: Cleaned, preprocessed text.
        """
        if not text:
            return ""
            
        try:
            # Convert text to lowercase
            text = text.lower()
            
            # Remove punctuation using translate and string.punctuation
            text = text.translate(str.maketrans('', '', string.punctuation))
            
            # Remove extra whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Tokenize using word_tokenize
            tokens = word_tokenize(text)
            
            # Remove stopwords and lemmatize
            cleaned_tokens = [
                self.lemmatizer.lemmatize(token) 
                for token in tokens 
                if token not in self.stop_words
            ]
            
            # Join tokens back into string
            return " ".join(cleaned_tokens)
        except Exception as e:
            print(f"[Error] Text preprocessing failed: {str(e)}")
            return text

    def _build_index(self):
        """
        Preprocesses all FAQ questions, fits the TF-IDF vectorizer on them,
        and builds the TF-IDF matrix for matching.
        """
        print("[Chatbot] Building search index...")
        try:
            if not self.questions:
                self.processed_questions = []
                self.tfidf_matrix = None
                print("[Warning] No questions found to build search index.")
                return

            self.processed_questions = [self.preprocess_text(q) for q in self.questions]
            self.tfidf_matrix = self.vectorizer.fit_transform(self.processed_questions)
            print("[Chatbot] Search index built successfully.")
        except Exception as e:
            print(f"[Error] Failed to build search index: {str(e)}")
            self.tfidf_matrix = None

    def get_response(self, user_input, threshold=0.15):
        """
        Processes a user question and returns the best matching FAQ answer
        if the similarity score is above the defined threshold.

        Args:
            user_input (str): The raw question typed by the user.
            threshold (float): Minimum cosine similarity score required for a match.

        Returns:
            dict: Matched FAQ response details or a default fallback response.
        """
        fallback_response = {
            "answer": "I'm sorry, I couldn't find a good answer to your question. Could you rephrase it or try asking about account, billing, technical issues, or our features? You can also contact our support team directly.",
            "question": None,
            "category": None,
            "confidence": 0.0,
            "matched": False
        }

        # If user_input is empty or only whitespace
        if not user_input or not user_input.strip():
            return fallback_response

        try:
            if self.tfidf_matrix is None or len(self.questions) == 0:
                return fallback_response

            # Preprocess user input
            processed_input = self.preprocess_text(user_input)
            
            # Transform preprocessed input using TF-IDF vectorizer
            input_vector = self.vectorizer.transform([processed_input])
            
            # Compute cosine similarity between user input and questions
            similarity_scores = cosine_similarity(input_vector, self.tfidf_matrix).flatten()
            
            # Find the best match
            best_idx = np.argmax(similarity_scores)
            best_score = similarity_scores[best_idx]
            
            # Check threshold
            if best_score >= threshold:
                return {
                    "answer": self.answers[best_idx],
                    "question": self.questions[best_idx],
                    "category": self.categories[best_idx],
                    "confidence": round(float(best_score), 3),
                    "matched": True
                }
            
            return fallback_response
        except Exception as e:
            print(f"[Error] Matching response failed: {str(e)}")
            return fallback_response

    def get_suggestions(self, user_input, n=3):
        """
        Retrieves the top n matching FAQ suggestions that meet a minimum confidence score.

        Args:
            user_input (str): Raw input query.
            n (int): Maximum number of suggestions to return.

        Returns:
            list: List of dictionaries containing matched suggestions details.
        """
        suggestions = []
        if not user_input or not user_input.strip() or self.tfidf_matrix is None or len(self.questions) == 0:
            return suggestions

        try:
            processed_input = self.preprocess_text(user_input)
            input_vector = self.vectorizer.transform([processed_input])
            similarity_scores = cosine_similarity(input_vector, self.tfidf_matrix).flatten()
            
            # Get top indexes sorted by score descending
            top_indices = np.argsort(similarity_scores)[::-1]
            
            for idx in top_indices:
                score = similarity_scores[idx]
                # Only include suggestions with score >= 0.05
                if score >= 0.05:
                    suggestions.append({
                        "question": self.questions[idx],
                        "answer": self.answers[idx],
                        "category": self.categories[idx],
                        "confidence": round(float(score), 3)
                    })
                    if len(suggestions) >= n:
                        break
        except Exception as e:
            print(f"[Error] Getting suggestions failed: {str(e)}")
            
        return suggestions

    def get_all_categories(self):
        """
        Returns a sorted list of unique categories available in the FAQ dataset.

        Returns:
            list: Sorted unique category names.
        """
        try:
            unique_categories = list(set(self.categories))
            return sorted(unique_categories)
        except Exception as e:
            print(f"[Error] Failed to get categories: {str(e)}")
            return []

    def get_faqs_by_category(self, category):
        """
        Filters and retrieves FAQs matching the specified category (case-insensitive).

        Args:
            category (str): Category name to filter by.

        Returns:
            list: FAQ entries belonging to the category.
        """
        if not category:
            return []
        try:
            matched_faqs = []
            category_lower = category.lower()
            for faq in self.faqs:
                if faq.get("category", "").lower() == category_lower:
                    matched_faqs.append(faq)
            return matched_faqs
        except Exception as e:
            print(f"[Error] Failed to filter FAQs by category: {str(e)}")
            return []

    def get_stats(self):
        """
        Computes general statistics about the FAQ dataset, including the total number
        of FAQs, unique categories, and count of FAQs per category.

        Returns:
            dict: Database statistics.
        """
        try:
            faqs_per_category = {}
            for cat in self.categories:
                if cat:
                    faqs_per_category[cat] = faqs_per_category.get(cat, 0) + 1
            
            return {
                "total_faqs": len(self.faqs),
                "categories": self.get_all_categories(),
                "faqs_per_category": faqs_per_category
            }
        except Exception as e:
            print(f"[Error] Failed to calculate stats: {str(e)}")
            return {
                "total_faqs": 0,
                "categories": [],
                "faqs_per_category": {}
            }

if __name__ == '__main__':
    # Standalone terminal mode loop
    print("====================================================")
    print("FAQ Bot Terminal Mode — type 'quit' or 'exit' to exit")
    print("====================================================")
    
    bot = FAQChatbot(faq_file='faqs.json')
    
    while True:
        try:
            user_msg = input("\nYou: ")
            if user_msg.strip().lower() in ['quit', 'exit']:
                print("Exiting FAQ Bot. Goodbye!")
                break
                
            response = bot.get_response(user_msg)
            if response["matched"]:
                print(f"Bot: {response['answer']}")
                print(f"[Confidence: {response['confidence']} | Category: {response['category']}]")
            else:
                print(f"Bot: {response['answer']}")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting FAQ Bot. Goodbye!")
            break
        except Exception as err:
            print(f"[Error] An unexpected loop error occurred: {str(err)}")
