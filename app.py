from flask import Flask, render_template, request, redirect, session, jsonify
import pickle
import mysql.connector
from deep_translator import GoogleTranslator
import re

app = Flask(__name__)
app.secret_key = "secret123"

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="roott",  
    database="cyberbullying_db"
)
cursor = db.cursor(dictionary=True)

model = pickle.load(open("model/model.pkl", "rb"))
vectorizer = pickle.load(open("model/vectorizer.pkl", "rb"))

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    return text.strip()

def translate_text(text):
    try:
        return GoogleTranslator(source='auto', target='en').translate(text).lower()
    except:
        return text.lower()

def predict_comment(text):
    text = translate_text(text)
    text = clean_text(text)
    vector = vectorizer.transform([text])
    prob = model.predict_proba(vector)[0][1]
    return "Cyberbullying Detected" if prob > 0.75 else "Not Cyberbullying"


@app.route('/')
def home():
    return render_template("login.html")

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        age = request.form['age']
        gender = request.form['gender']

        cursor.execute(
            "INSERT INTO users (username,email,password,age,gender) VALUES (%s,%s,%s,%s,%s)",
            (username,email,password,age,gender)
        )
        db.commit()
        return redirect('/')

    return render_template("register.html")

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()

    if user:
        session['user_id'] = user['id']
        return redirect('/predictpage')

    return render_template("login.html", error="Invalid Login")

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/predictpage')
def predictpage():
    user_id = session.get('user_id')

    cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()

    if user['is_suspended']:
        return render_template("result.html", suspended=True, user=user)

    return render_template("predict.html")

@app.route('/predict', methods=['POST'])
def predict():
    user_id = session.get('user_id')

    cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()

    if user['is_suspended']:
        return render_template("result.html", suspended=True, user=user)

    text = request.form.get("text")
    result = predict_comment(text)

    suspended = False

    if result == "Cyberbullying Detected":
        new_count = user['toxic_count'] + 1

        cursor.execute("UPDATE users SET toxic_count=%s WHERE id=%s", (new_count, user_id))

        if new_count >=3:
            cursor.execute("UPDATE users SET is_suspended=1 WHERE id=%s", (user_id,))
            db.commit()

            cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
            user = cursor.fetchone()

            return render_template("result.html", suspended=True, user=user)

    db.commit()

    return render_template("result.html", result=result, user=user, suspended=False)

@app.route('/predict_live', methods=['POST'])
def predict_live():
    data = request.get_json()
    text = data.get("text")

    text = clean_text(translate_text(text))
    vector = vectorizer.transform([text])
    prob = model.predict_proba(vector)[0][1]

    if prob > 0.75:
        return jsonify({"warning": "⚠️ Warning: Harmful message"})
    return jsonify({"warning": ""})

if __name__ == "__main__":
    app.run(debug=True)