from flask import Flask, render_template, request, session, redirect, url_for
import random
import json
import time

app = Flask(__name__)
app.secret_key = "bca_final_quiz_key_2026"

def load_questions():
    with open('questions.json', 'r') as f:
        return json.load(f)

@app.route("/", methods=["GET", "POST"])
def index():
    questions_data = load_questions()
    if request.method == "POST":
        session['user_name'] = request.form.get("username", "Student")
        session['topic'] = request.form.get("topic")
        
        # Reset and Initialize Session Data
        pool = questions_data.get(session['topic'], [])
        session['quiz_set'] = random.sample(pool, 10)
        session['score'] = 0
        session['current_q'] = 0
        session['user_answers'] = [] # New: Stores review history
        session['end_time'] = time.time() + 300 
        
        return redirect(url_for('quiz'))
    return render_template("index.html", topics=questions_data.keys())

@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    if 'quiz_set' not in session: return redirect(url_for('index'))
    if time.time() > session['end_time']: return redirect(url_for('result'))

    if request.method == "POST":
        user_ans = request.form.get("answer")
        correct_ans = request.form.get("correct_a")
        
        # New: Log this answer for the Review Section
        session['user_answers'].append({
            'q': session['quiz_set'][session['current_q']]['q'],
            'user_pick': user_ans,
            'correct_is': correct_ans,
            'is_correct': user_ans == correct_ans
        })

        if user_ans == correct_ans:
            session['score'] += 1
        
        session['current_q'] += 1
        
        if session['current_q'] >= 10:
            with open("leaderboard.txt", "a") as f:
                f.write(f"{session['user_name']},{session['score']}\n")
            return redirect(url_for('result'))

    question = session['quiz_set'][session['current_q']]
    return render_template("quiz.html", question=question, q_num=session['current_q']+1)

@app.route("/result")
def result():
    if 'score' not in session: return redirect(url_for('index'))
    
    score = session['score']
    if score >= 9: rank = "🏆 Cloud Architect (Excellent)"
    elif score >= 7: rank = "🛡️ Security Specialist (Good)"
    elif score >= 5: rank = "🔑 Associate (Average)"
    else: rank = "⚠️ Vulnerable (Needs Improvement)"
    
    return render_template("result.html", score=score, rank=rank, history=session['user_answers'])

@app.route("/leaderboard")
def leaderboard():
    scores = []
    try:
        with open("leaderboard.txt", "r") as f:
            for line in f:
                name, score = line.strip().split(",")
                scores.append({"name": name, "score": int(score)})
        scores = sorted(scores, key=lambda x: x['score'], reverse=True)[:5]
    except: scores = []
    return render_template("leaderboard.html", scores=scores)

if __name__ == "__main__":
    app.run(debug=True)