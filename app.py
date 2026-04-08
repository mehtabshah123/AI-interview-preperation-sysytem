from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_session import Session
import os
from dotenv import load_dotenv
import bcrypt
import psycopg2
import psycopg2.extras
from db import get_db_connection, init_db

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'defaultsecret')
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id", (name, email, hashed))
                    user_id = cur.fetchone()[0]
                conn.commit()
                session['user_id'] = user_id
                session['user_name'] = name
                return redirect(url_for('dashboard'))
            except Exception as e:
                return render_template('register.html', error="Email already exists or error occurred.")
            finally:
                conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT id, name, password_hash FROM users WHERE email = %s", (email,))
                    user = cur.fetchone()
                    if user and bcrypt.checkpw(password.encode('utf-8'), str(user[2]).encode('utf-8')):
                        session['user_id'] = user[0]
                        session['user_name'] = user[1]
                        return redirect(url_for('dashboard'))
                    else:
                        return render_template('login.html', error="Invalid email or password.")
            finally:
                conn.close()
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    results = []
    if conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("""
                SELECT r.id, ro.role_name, l.level_name, r.overall_score, r.status, r.created_at 
                FROM results r
                JOIN roles ro ON r.role_id = ro.id
                JOIN levels l ON r.level_id = l.id
                WHERE r.user_id = %s ORDER BY r.created_at DESC
            """, (session['user_id'],))
            results = cur.fetchall()
        conn.close()
            
    return render_template('dashboard.html', user_name=session.get('user_name'), results=results)

@app.route('/setup_interview', methods=['GET', 'POST'])
def setup_interview():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    auto_mode = request.args.get('auto')
    
    # Auto-start specifically for the Practice buttons
    if auto_mode and request.method == 'GET':
        if conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT id FROM roles LIMIT 1")
                    role_id = cur.fetchone()[0]
                    cur.execute("SELECT id FROM levels LIMIT 1")
                    level_id = cur.fetchone()[0]
                    cur.execute("""
                        INSERT INTO results (user_id, role_id, level_id, mode, status)
                        VALUES (%s, %s, %s, %s, 'In Progress') RETURNING id
                    """, (session['user_id'], role_id, level_id, auto_mode))
                    result_id = cur.fetchone()[0]
                conn.commit()
                return redirect(url_for('interview', result_id=result_id))
            finally:
                conn.close()

    if request.method == 'POST':
        role_id = request.form.get('role_id')
        level_id = request.form.get('level_id')
        mode = request.form.get('mode', 'Full')
        
        if conn:
            try:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO results (user_id, role_id, level_id, mode, status)
                        VALUES (%s, %s, %s, %s, 'In Progress') RETURNING id
                    """, (session['user_id'], role_id, level_id, mode))
                    result_id = cur.fetchone()[0]
                conn.commit()
                return redirect(url_for('interview', result_id=result_id))
            finally:
                conn.close()
                
    roles, levels = [], []
    if conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM roles")
            roles = cur.fetchall()
            cur.execute("SELECT * FROM levels")
            levels = cur.fetchall()
        conn.close()
        
    return render_template('setup_interview.html', roles=roles, levels=levels)

@app.route('/interview/<int:result_id>')
def interview(result_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    q_round = 'Unknown'
    if conn:
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("SELECT question_id FROM answers WHERE result_id = %s", (result_id,))
                answered_ids = [row['question_id'] for row in cur.fetchall()]
                
                cur.execute("SELECT role_id, level_id, mode FROM results WHERE id = %s", (result_id,))
                result = cur.fetchone()
                
                if result:
                    mode_val = result['mode']
                    query = "SELECT * FROM questions WHERE role_id = %s AND level_id = %s"
                    params = [result['role_id'], result['level_id']]
                    
                    if mode_val != 'Full':
                        query += " AND round_type = %s"
                        params.append(mode_val)
                        
                    if answered_ids:
                        query += " AND id != ALL(%s)"
                        params.append(answered_ids)
                        
                    cur.execute(query, tuple(params))
                    unanswered = cur.fetchall()
                    
                    if unanswered:
                        import random
                        random.shuffle(unanswered)
                        if mode_val == 'Full':
                            order = {'Aptitude': 1, 'Tech': 2, 'Technical': 2, 'Coding': 3, 'HR': 4}
                            unanswered.sort(key=lambda x: order.get(x['round_type'], 99))
                        q_round = unanswered[0]['round_type']
        finally:
            conn.close()
            
    if q_round == 'Aptitude':
        return render_template('aptitude.html', result_id=result_id)
    elif q_round in ['Coding', 'Technical', 'Tech']:
        return render_template('technical.html', result_id=result_id)
        
    return render_template('interview.html', result_id=result_id)

@app.route('/api/question/<int:result_id>')
def api_question(result_id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    conn = get_db_connection()
    if not conn:
        return jsonify({"error": "Database error"}), 500
        
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            # Check answered questions for this result
            cur.execute("""
                SELECT question_id FROM answers WHERE result_id = %s
            """, (result_id,))
            answered_ids = [row['question_id'] for row in cur.fetchall()]
            
            # Fetch result details
            cur.execute("SELECT role_id, level_id, mode FROM results WHERE id = %s", (result_id,))
            result = cur.fetchone()
            
            if not result:
                return jsonify({"error": "Interview not found"}), 404
                
            mode_val = result['mode']
            
            # Get unanswered questions based on mode
            query = "SELECT * FROM questions WHERE role_id = %s AND level_id = %s"
            params = [result['role_id'], result['level_id']]
            
            if mode_val != 'Full':
                query += " AND round_type = %s"
                params.append(mode_val)
                
            if answered_ids:
                query += " AND id != ALL(%s)"
                params.append(answered_ids)
                
            cur.execute(query, tuple(params))
            unanswered = cur.fetchall()
            
            if not unanswered:
                # No more questions, mark complete
                cur.execute("UPDATE results SET status = 'Completed' WHERE id = %s", (result_id,))
                conn.commit()
                return jsonify({"status": "completed", "message": "Interview Finished!"})
                
            import random
            random.shuffle(unanswered)
            # If Full mode, enforce order: Aptitude -> Technical -> Coding -> HR
            if mode_val == 'Full':
                order = {'Aptitude': 1, 'Tech': 2, 'Technical': 2, 'Coding': 3, 'HR': 4}
                unanswered.sort(key=lambda x: order.get(x['round_type'], 99))
                
            question = unanswered[0]
                
            return jsonify({
                "status": "success",
                "question": {
                    "id": question['id'],
                    "text": question['question_text'],
                    "round": question['round_type'],
                    "options": question.get('options')
                }
            })
    finally:
        conn.close()

@app.route('/api/answer/<int:result_id>', methods=['POST'])
def api_answer(result_id):
    if 'user_id' not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    data = request.json
    question_id = data.get('question_id')
    user_answer = data.get('answer', '')
    code_answer = data.get('code_answer', '')
    
    
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                # Fetch question details
                cur.execute("SELECT round_type, correct_answer FROM questions WHERE id = %s", (question_id,))
                q_data = cur.fetchone()
                
                round_type = q_data['round_type'] if q_data else ''
                correct_answer = q_data['correct_answer'] if q_data else None
                
                is_correct = None
                
                # Analyze based on round type
                if round_type == 'Aptitude':
                    # Exact match for MCQ
                    is_correct = (user_answer.strip().lower() == correct_answer.strip().lower()) if correct_answer else False
                    confidence = 100
                    communication = 100
                    technical = 100 if is_correct else 0
                    feedback = "Correct answer!" if is_correct else f"Incorrect. The correct answer was: {correct_answer}."
                elif round_type in ['Coding', 'Technical', 'Tech']:
                    confidence = 100
                    communication = 100
                    try:
                        # Validate and execute code dynamically
                        local_vars = {}
                        exec(code_answer, {}, local_vars)
                        is_correct = True
                        technical = 100
                        feedback = "Code executed cleanly. Logic appears sound."
                    except Exception as e:
                        is_correct = False
                        technical = 20
                        feedback = f"Error during code execution: {str(e)}"
                else:
                    # Legacy basic text analysis
                    word_count = len(user_answer.split())
                    confidence = int(min(100.0, (word_count / 30.0) * 100.0)) if word_count > 0 else 0
                    communication = int(min(100.0, (word_count / 20.0) * 100.0)) if word_count > 0 else 0
                    technical = 75 if word_count > 10 else 40
                    feedback = "Good response." if word_count >= 20 else "Try to provide more details and give examples."

                cur.execute("""
                    INSERT INTO answers (user_id, question_id, result_id, user_answer, code_answer, is_correct, confidence_score, communication_score, technical_score, feedback)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (session['user_id'], question_id, result_id, user_answer, code_answer, is_correct, confidence, communication, technical, feedback))
            conn.commit()
            return jsonify({"status": "success", "feedback": feedback})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
        finally:
            conn.close()
            
    return jsonify({"error": "Database error"}), 500

@app.route('/feedback/<int:result_id>')
def feedback(result_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute("SELECT * FROM results WHERE id = %s", (result_id,))
                result = cur.fetchone()
                
                cur.execute("""
                    SELECT a.*, q.question_text, q.round_type 
                    FROM answers a 
                    JOIN questions q ON a.question_id = q.id 
                    WHERE a.result_id = %s
                """, (result_id,))
                answers = cur.fetchall()
                
                return render_template('feedback.html', result=result, answers=answers)
        finally:
            conn.close()
    
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Ensure templates and static directories exist for starting
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/images', exist_ok=True)
    
    app.run(debug=True, port=5000)
