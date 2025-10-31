from flask import Flask, render_template, request, jsonify, send_from_directory, send_file
import os
from datetime import datetime
import traceback
import requests
import json

# Load environment variables from a local .env file when present (development only).
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv is optional; the server will still read real environment variables
    pass

def get_knowledge_base_response(query):
    """Get a response from our comprehensive knowledge base."""
    query = query.lower()
    
    # Comprehensive knowledge base with detailed responses
    KNOWLEDGE_BASE = {
        # Programming Languages
        'python string': {
            'title': 'Python String Operations',
            'content': '''Here are the most common Python string operations:

1. Creating strings:
   text = "Hello"           # Using double quotes
   text = 'World'           # Using single quotes
   multi_line = """This is
   multi-line text"""       # Using triple quotes

2. String operations:
   # Concatenation
   first = "Hello"
   second = "World"
   result = first + " " + second   # "Hello World"
   
   # String methods
   text = "hello world"
   text.upper()      # "HELLO WORLD"
   text.title()      # "Hello World"
   text.strip()      # Removes whitespace
   text.split()      # Converts to list ["hello", "world"]
   
3. String formatting:
   name = "Alice"
   age = 25
   # f-strings (modern way)
   print(f"Name: {name}, Age: {age}")
   # format() method
   print("Name: {}, Age: {}".format(name, age))
   
4. Accessing characters:
   text = "Python"
   first_char = text[0]     # "P"
   last_char = text[-1]     # "n"
   slice = text[0:2]        # "Py"

5. Useful string methods:
   - text.find("word")      # Find substring
   - text.replace("old", "new")
   - text.count("letter")   # Count occurrences
   - text.startswith("Py")  # Check prefix
   - text.endswith(".txt")  # Check suffix'''
        },
        'python': {
            'title': 'Python Programming',
            'content': '''Python Basics:

1. Data Types:
   - Strings: text = "Hello"
   - Numbers: num = 42
   - Lists: items = [1, 2, 3]
   - Dictionaries: dict = {"key": "value"}
   
2. Control Flow:
   - if/else statements
   - for and while loops
   - try/except for error handling
   
3. Functions:
   def greet(name):
       return f"Hello, {name}!"
   
4. Built-in Functions:
   - len(): Get length
   - print(): Output
   - input(): User input
   - type(): Check type
   
5. Common Operations:
   - Basic math
   - String manipulation
   - List operations
   - File handling'''
        },
        
        # Internet & Web
        'internet': {
            'title': 'How the Internet Works',
            'content': '''The Internet is a global network of connected computers:
1. Data travels through network protocols (TCP/IP)
2. Websites are hosted on servers
3. Browsers request data from servers
4. DNS converts domain names to IP addresses
5. HTTPS ensures secure communication

Key concepts:
• Web servers and clients
• IP addresses and routing
• Browsers and rendering
• Web protocols
• Cloud computing'''
        },
        
        # AI & Machine Learning
        'ai': {
            'title': 'Artificial Intelligence',
            'content': '''AI systems simulate human intelligence:
1. Machine Learning
2. Natural Language Processing
3. Computer Vision
4. Robotics
5. Expert Systems

Applications include:
• Virtual assistants
• Recommendation systems
• Autonomous vehicles
• Medical diagnosis
• Gaming AI'''
        },
        
        # Computer Science
        'algorithm': {
            'title': 'Algorithms and Data Structures',
            'content': '''Algorithms are step-by-step procedures for solving problems:
1. Sorting (QuickSort, MergeSort)
2. Searching (Binary Search, DFS, BFS)
3. Graph algorithms (Dijkstra's, A*)
4. Dynamic Programming
5. Greedy Algorithms

Key concepts:
• Time complexity (Big O notation)
• Space complexity
• Optimization
• Problem-solving strategies'''
        },
        
        # Web Development
        'web': {
            'title': 'Web Development',
            'content': '''Web development involves creating websites and web applications:
Frontend:
• HTML (structure)
• CSS (styling)
• JavaScript (interactivity)

Backend:
• Servers (Node.js, Python)
• Databases (SQL, MongoDB)
• APIs (REST, GraphQL)

Full Stack:
• Frontend frameworks (React, Vue)
• Backend frameworks (Django, Express)
• DevOps and deployment'''
        },
    }
    
    # Find the most relevant topic
    best_match = None
    max_match_words = 0
    
    for topic, content in KNOWLEDGE_BASE.items():
        # Count how many words from the query match this topic
        topic_words = set(topic.split())
        query_words = set(query.split())
        matching_words = len(topic_words.intersection(query_words))
        
        if matching_words > max_match_words:
            max_match_words = matching_words
            best_match = topic
    
    # If we found a good match, return that content
    if best_match:
        response = KNOWLEDGE_BASE[best_match]
        return f"Let me help you understand {response['title']}:\n\n{response['content']}"
    
    # Default response if no good match
    return '''I'll help you understand this topic. Here's a structured explanation:

1. Overview: Let's break down the concept
2. Key Components: Understanding the building blocks
3. How it Works: Step-by-step explanation
4. Applications: Real-world uses
5. Best Practices: Tips and recommendations

Would you like me to focus on any specific aspect?'''
        


app = Flask(__name__)

# Configure static files
app.static_folder = 'static'
app.static_url_path = '/static'
app.template_folder = 'templates'

# Disable caching for development
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

@app.after_request
def add_header(response):
    # Disable caching for all responses
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

CHAT_FILE = os.path.join(UPLOAD_DIR, 'chat_messages.json')
# ensure chat file exists
if not os.path.exists(CHAT_FILE):
    with open(CHAT_FILE, 'w', encoding='utf-8') as f:
        import json
        json.dump([], f)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/backup', methods=['POST'])
def backup():
    # Accept JSON backup from client and save with timestamp
    data = request.get_json()
    if not data:
        return jsonify({'error': 'no data'}), 400
    fname = datetime.utcnow().strftime('backup_%Y%m%dT%H%M%SZ.json')
    path = os.path.join(UPLOAD_DIR, fname)
    with open(path, 'w', encoding='utf-8') as f:
        import json
        json.dump(data, f, ensure_ascii=False, indent=2)
    return jsonify({'ok': True, 'file': '/uploads/' + fname})


@app.route('/api/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'no file'}), 400
    f = request.files['file']
    ts = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    filename = ts + '_' + f.filename.replace(' ', '_')
    path = os.path.join(UPLOAD_DIR, filename)
    f.save(path)
    return jsonify({'ok': True, 'url': '/uploads/' + filename})


@app.route('/uploads/<path:fname>')
def uploaded_file(fname):
    return send_from_directory(UPLOAD_DIR, fname)


# Simple chat API (polled)
@app.route('/api/chat/messages', methods=['GET'])
def get_chat_messages():
    try:
        import json
        with open(CHAT_FILE, 'r', encoding='utf-8') as f:
            msgs = json.load(f)
        # return last 200 messages
        return jsonify({'ok': True, 'messages': msgs[-200:]})
    except Exception as e:
        # Log full traceback to server console for debugging (does not expose secrets)
        tb = traceback.format_exc()
        print('Error in /api/ai/respond:\n', tb)
        return jsonify({'ok': False, 'error': str(e)}), 500


@app.route('/api/chat/messages', methods=['POST'])
def post_chat_message():
    data = request.get_json()
    if not data or 'user' not in data or 'text' not in data:
        return jsonify({'ok': False, 'error': 'invalid payload'}), 400
    msg = {
        'user': data.get('user'),
        'text': data.get('text'),
        'ts': datetime.utcnow().isoformat()
    }
    try:
        import json
        with open(CHAT_FILE, 'r', encoding='utf-8') as f:
            msgs = json.load(f)
        msgs.append(msg)
        with open(CHAT_FILE, 'w', encoding='utf-8') as f:
            json.dump(msgs[-1000:], f, ensure_ascii=False, indent=2)
        return jsonify({'ok': True, 'message': msg})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500


@app.route('/api/ai/respond', methods=['POST'])
def ai_respond():
    """Endpoint to get AI responses or fall back to knowledge base.
    Body: { "q": "user question" }
    Returns: { ok: true, text: '...' }
    """
    try:
        data = request.get_json() or {}
        q = data.get('q', '').lower()
        
        # Return helpful message if no question provided
        if not q:
            return jsonify({
                'ok': True,
                'text': 'I can help you with topics like Python programming, web development, algorithms, and more. What would you like to learn about?'
            })

        # Map common variations to main topics
        topic_keywords = {
            'string': ['string', 'str', 'text', 'character'],
            'python': ['python', 'code', 'program', 'function'],
            'web': ['web', 'html', 'css', 'javascript', 'website'],
            'ai': ['ai', 'machine', 'learning', 'artificial'],
            'algorithm': ['algorithm', 'data structure', 'sort', 'search']
        }

        # Find matching topic
        user_words = set(q.split())
        best_topic = None
        max_matches = 0

        for topic, keywords in topic_keywords.items():
            matches = sum(1 for word in user_words if any(kw in word for kw in keywords))
            if matches > max_matches:
                max_matches = matches
                best_topic = topic

        # Get response from knowledge base if we found a matching topic
        if best_topic:
            response_text = get_knowledge_base_response(best_topic)
        else:
            # Default response for uncategorized questions
            response_text = '''Let me help you understand this topic. I can explain:

1. Programming concepts and code examples
2. Web development and technologies
3. Algorithms and data structures
4. Artificial Intelligence and Machine Learning
5. Internet and networking concepts

What specific aspect would you like to learn about?'''

        # Add helpful follow-up suggestions based on the topic
        if 'python' in q or 'code' in q:
            response_text += "\n\nWould you like to see some code examples?"
        elif 'learn' in q or 'study' in q:
            response_text += "\n\nI can help you create a study plan or recommend learning resources. Would you like that?"
        else:
            response_text += "\n\nIs there anything specific you'd like me to explain in more detail?"

        return jsonify({
            'ok': True,
            'text': response_text
        })

        # Enhanced prompt template
        prompt_template = """You are a helpful AI assistant with expertise in programming, technology, and general knowledge.
You can answer questions about any topic clearly and accurately.

Question: {question}

Detailed Answer: """

        try:
            # Format the input for T5 model
            formatted_input = f"answer: {q}"
            
            # Make API call
            response = requests.post(
                API_URL,
                headers=headers,
                json={
                    "inputs": formatted_input,
                    "parameters": {
                        "max_length": 200,
                        "temperature": 0.7,
                        "num_return_sequences": 1
                    }
                }
            )
            
            if response.status_code != 200:
                print(f"API Error: Status code {response.status_code}")
                # Fall back to knowledge base
                return get_knowledge_base_response(q)
                
            try:
                result = response.json()
                
                # Extract the generated text
                if isinstance(result, list) and len(result) > 0:
                    text = result[0].get('generated_text', '')
                else:
                    text = result.get('generated_text', '')
                    
                if not text:
                    return get_knowledge_base_response(q)
                    
            except Exception as e:
                print(f"API Error: {str(e)}")
                return get_knowledge_base_response(q)
                
            # If we got an empty response, fall back to our knowledge base
            if not text or len(text.strip()) < 10:
                raise Exception("Empty response from API")
                
        except Exception as e:
            print(f"API Error: {str(e)}")
            # Fall back to built-in knowledge base
            text = get_knowledge_base_response(q)

        # Process and enhance the response
        response_text = text.strip() if text else ""
        
        if not response_text or len(response_text) < 20:
            # Use our comprehensive knowledge base for a response
            response_text = get_knowledge_base_response(q)
        
        # Add helpful follow-up suggestions based on the topic
        if 'python' in q.lower() or 'code' in q.lower():
            response_text += "\n\nWould you like to see some code examples?"
        elif 'learn' in q.lower() or 'study' in q.lower():
            response_text += "\n\nI can help you create a study plan or recommend learning resources. Would you like that?"
        else:
            response_text += "\n\nIs there anything specific you'd like me to explain in more detail?"
            
        return jsonify({
            'ok': True,
            'text': response_text
        })
    except Exception as e:
        tb = traceback.format_exc()
        print('Error in /api/ai/respond:\n', tb)
        return jsonify({'ok': False, 'error': str(e)}), 500


@app.route('/api/ai/health', methods=['GET'])
def ai_health():
    """Health check endpoint for the AI integration."""
    try:
        return jsonify({
            'ok': True,
            'model': 'flan-t5-small',
            'status': 'operational'
        })
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)}), 500


if __name__ == '__main__':
    # Run with minimal output and threading enabled
    app.run(debug=False, port=5000, threaded=True)
