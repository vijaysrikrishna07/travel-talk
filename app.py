import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-this-in-prod'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

DB_NAME = "traveltalk.db"

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load environment variables
from dotenv import load_dotenv
try:
    load_dotenv(encoding='utf-8')
except UnicodeDecodeError:
    print("DEBUG: .env file seems to be UTF-16, retrying...")
    load_dotenv(encoding='utf-16')

# Gemini Configuration
import google.generativeai as genai
GENAI_API_KEY = os.environ.get('GEMINI_API_KEY')

if GENAI_API_KEY:
    # Print repr to see hidden chars/whitespace
    print(f"DEBUG: Loaded API Key (RAW): {repr(GENAI_API_KEY)}")
    genai.configure(api_key=GENAI_API_KEY)
    model = genai.GenerativeModel('gemini-flash-latest')
else:
    print("DEBUG: No API Key found in environment variables.")
    model = None

@app.route('/api/chat', methods=['POST'])
def chat():
    if not model:
        print("DEBUG: Chat request failed - model not configured.")
        return {'error': 'Chatbot not configured (missing API key)'}, 503
    
    data = request.json
    user_message = data.get('message')
    
    if not user_message:
        return {'error': 'No message provided'}, 400
        
    try:
        # Simple chat implementation
        context_prompt = f"You are a helpful travel assistant for TravelTalk. Answer this travel question concisely: {user_message}"
        
        response = model.generate_content(context_prompt)
        return {'response': response.text}
    except Exception as e:
        print(f"DEBUG: Gemini API Error: {e}")
        return {'error': str(e)}, 500

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_NAME)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.before_request
def load_logged_in_user():
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('q', '')
    if not query:
        return redirect(url_for('goa_discussion'))
    
    db = get_db()
    # Simple SQL search
    results = db.execute('''
        SELECT q.*, u.username, 
        (SELECT COUNT(*) FROM answers WHERE question_id = q.id) as answer_count 
        FROM questions q 
        JOIN users u ON q.user_id = u.id 
        WHERE q.title LIKE ? OR q.description LIKE ?
        ORDER BY q.created_at DESC
    ''', (f'%{query}%', f'%{query}%')).fetchall()
    
    return render_template('discussion.html', questions=results, search_query=query, title="Search Results")

@app.route('/discussion/<city_slug>')
def city_discussion(city_slug):
    db = get_db()
    questions = db.execute('''
        SELECT q.*, u.username, 
        (SELECT COUNT(*) FROM answers WHERE question_id = q.id) as answer_count 
        FROM questions q 
        JOIN users u ON q.user_id = u.id 
        WHERE q.city_slug = ?
        ORDER BY q.created_at DESC
    ''', (city_slug,)).fetchall()
    
    # Capitalize for display
    city_name = city_slug.title()
    return render_template('discussion.html', questions=questions, city_name=city_name)

@app.route('/goa')
def goa_discussion():
    return city_discussion('goa')

# --- Interaction Routes (Voting & Reporting) ---

@app.route('/like/answer/<int:answer_id>', methods=['POST'])
def like_answer(answer_id):
    if g.user is None:
        return {'error': 'Login required'}, 401
    
    db = get_db()
    try:
        db.execute('INSERT INTO answer_upvotes (user_id, answer_id) VALUES (?, ?)', (g.user['id'], answer_id))
        
        # Award reputation to author
        author = db.execute('SELECT user_id FROM answers WHERE id = ?', (answer_id,)).fetchone()
        if author:
            db.execute('UPDATE users SET reputation = reputation + 10 WHERE id = ?', (author['user_id'],))
        
        db.commit()
        
        # Get new count
        count = db.execute('SELECT COUNT(*) FROM answer_upvotes WHERE answer_id = ?', (answer_id,)).fetchone()[0]
        return {'success': True, 'count': count}
    except sqlite3.IntegrityError:
        return {'error': 'Already liked'}, 400

@app.route('/report/answer/<int:answer_id>', methods=['POST'])
def report_answer(answer_id):
    if g.user is None:
        return {'error': 'Login required'}, 401
    
    reason = request.form.get('reason', 'spam')
    db = get_db()
    db.execute('INSERT INTO reports (reporter_id, answer_id, reason) VALUES (?, ?, ?)', 
               (g.user['id'], answer_id, reason))
    
    # Check if > 5 reports, then hide
    report_count = db.execute('SELECT COUNT(*) FROM reports WHERE answer_id = ?', (answer_id,)).fetchone()[0]
    if report_count >= 5:
        db.execute('UPDATE answers SET is_reported = 1 WHERE id = ?', (answer_id,)).fetchone()
    
    db.commit()
    return {'success': True}

@app.route('/auth/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        error = None

        if not username:
            error = 'Username is required.'
        elif not email:
            error = 'Email is required.'
        elif not password:
            error = 'Password is required.'

        if error is None:
            try:
                db.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                           (username, email, generate_password_hash(password)))
                db.commit()
            except sqlite3.IntegrityError:
                error = f"User {username} or email {email} is already registered."
            else:
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('login'))

        flash(error, 'error')

    return render_template('register.html')

@app.route('/auth/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        error = None
        user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()

        if user is None:
            error = 'Incorrect email.'
        elif not check_password_hash(user['password_hash'], password):
            error = 'Incorrect password.'

        if error is None:
            session.clear()
            session['user_id'] = user['id']
            flash('Logged in successfully.', 'success')
            return redirect(url_for('index'))

        flash(error, 'error')

    return render_template('login.html')

@app.route('/auth/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/question/new', methods=('GET', 'POST'))
def create_question():
    if g.user is None:
        flash('You must be logged in to ask a question.', 'warning')
        return redirect(url_for('login'))

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        error = None

        if not title:
            error = 'Title is required.'

        if error is None:
            db = get_db()
            db.execute('INSERT INTO questions (user_id, title, description) VALUES (?, ?, ?)',
                       (g.user['id'], title, description))
            db.commit()
            flash('Question posted!', 'success')
            return redirect(url_for('goa_discussion'))
        
        flash(error, 'error')

    return render_template('create_question.html') # Reusing template might be better, but explicit is fine

@app.route('/question/<int:id>', methods=('GET', 'POST'))
def question_detail(id):
    db = get_db()
    question = db.execute('''
        SELECT q.*, u.username 
        FROM questions q 
        JOIN users u ON q.user_id = u.id 
        WHERE q.id = ?
    ''', (id,)).fetchone()

    if question is None:
        return "Question not found", 404

    if request.method == 'POST':
        if g.user is None:
            flash('You must be logged in to answer.', 'warning')
            return redirect(url_for('login'))
        
        content = request.form['content']
        image = request.files.get('image')
        image_path = None
        
        if not content:
            flash('Answer content is required.', 'error')
        else:
            if image and image.filename != '':
                filename = secure_filename(image.filename)
                # Unique filename to prevent overwrite could be good, but simple for now
                import time
                filename = f"{int(time.time())}_{filename}"
                image.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_path = filename

            db.execute('INSERT INTO answers (user_id, question_id, content, image_path) VALUES (?, ?, ?, ?)',
                       (g.user['id'], id, content, image_path))
            db.commit()
            flash('Answer posted!', 'success')
            return redirect(url_for('question_detail', id=id))

    answers = db.execute('''
        SELECT a.*, u.username, u.reputation, u.badges,
        (SELECT COUNT(*) FROM answer_upvotes WHERE answer_id = a.id) as upvotes,
        (SELECT 1 FROM answer_upvotes WHERE answer_id = a.id AND user_id = ?) as user_liked
        FROM answers a 
        JOIN users u ON a.user_id = u.id 
        WHERE a.question_id = ? AND a.is_reported = 0
        ORDER BY upvotes DESC, a.created_at DESC
    ''', (g.user['id'] if g.user else 0, id)).fetchall()

    return render_template('question_detail.html', question=question, answers=answers)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
