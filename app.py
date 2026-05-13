from flask import Flask, render_template, request, redirect, session, jsonify
from werkzeug.utils import secure_filename
import os
import sqlite3
from ml.model import predict_performance

app = Flask(__name__)
app.secret_key = "srclassessecretkey"
# UPLOAD FOLDER

UPLOAD_FOLDER = 'static/uploads'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# DATABASE CONNECTION

def connect_db():
    conn = sqlite3.connect("database/database.db")
    conn.row_factory = sqlite3.Row
    return conn

# CREATE TABLE

def create_table():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT,
            email TEXT,
            phone TEXT,
            student_class TEXT,
            message TEXT
        )
    """)

        # RESULTS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            student_class TEXT,
            percentage TEXT,
            image_url TEXT
        )
    """)

        # FEEDBACK TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            rating TEXT,
            message TEXT
        )
    """)

    conn.commit()
    conn.close()

# HOME PAGE

@app.route('/')
def home():

    conn = connect_db()
    cursor = conn.cursor()

    # FETCH RESULTS

    cursor.execute("SELECT * FROM results")
    results = cursor.fetchall()

    # FETCH FEEDBACK

    cursor.execute("SELECT * FROM feedback ORDER BY id DESC LIMIT 3")
    feedbacks = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        results=results,
        feedbacks=feedbacks
    )

# ABOUT PAGE

@app.route('/about')
def about():
    return render_template("about.html")

# COURSES PAGE

@app.route('/courses')
def courses():
    return render_template("courses.html")

# CONTACT PAGE

@app.route('/contact')
def contact():
    return render_template("contact.html")

# REGISTRATION PAGE

@app.route('/registration', methods=['GET', 'POST'])
def registration():

    if request.method == 'POST':

        full_name = request.form['full_name']
        email = request.form['email']
        phone = request.form['phone']
        student_class = request.form['student_class']
        message = request.form['message']

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students
            (full_name, email, phone, student_class, message)

            VALUES (?, ?, ?, ?, ?)
        """, (full_name, email, phone, student_class, message))

        conn.commit()
        conn.close()

        return """
        <h1 style='color:green; text-align:center; margin-top:50px;'>
        Registration Successful!
        </h1>
        """

    return render_template("registration.html")

# FEEDBACK PAGE

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():

    if request.method == 'POST':

        student_name = request.form['student_name']
        rating = request.form['rating']
        message = request.form['message']

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO feedback
            (student_name, rating, message)

            VALUES (?, ?, ?)
        """, (student_name, rating, message))

        conn.commit()
        conn.close()

        return redirect('/feedback')

    return render_template("feedback.html")

# ADMIN PANEL

@app.route('/admin')
def admin():

    # CHECK LOGIN

    if 'admin' not in session:
        return redirect('/login')

    conn = connect_db()
    cursor = conn.cursor()

    # FETCH STUDENTS

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    # TOTAL STUDENTS

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # TOTAL FEEDBACKS

    cursor.execute("SELECT COUNT(*) FROM feedback")
    total_feedbacks = cursor.fetchone()[0]

    # FETCH RESULTS

    cursor.execute("SELECT * FROM results")

    results = cursor.fetchall()

    # TOTAL RESULTS

    cursor.execute("SELECT COUNT(*) FROM results")
    total_results = cursor.fetchone()[0]

    conn.close()

    return render_template(

        "admin.html",

        students=students,

        results=results,

        total_students=total_students,

        total_feedbacks=total_feedbacks,

        total_results=total_results
    )

# ADMIN FEEDBACK PAGE

@app.route('/admin-feedback')
def admin_feedback():

    if 'admin' not in session:
        return redirect('/login')

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM feedback")

    feedbacks = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_feedback.html",
        feedbacks=feedbacks
    )

# DELETE FEEDBACK

@app.route('/delete-feedback/<int:id>')
def delete_feedback(id):

    if 'admin' not in session:
        return redirect('/login')

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM feedback WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/admin-feedback')

# LOGOUT

@app.route('/logout')
def logout():

    session.pop('admin', None)

    return redirect('/login')

# DELETE STUDENT

@app.route('/delete/<int:id>')
def delete_student(id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect('/admin')

# ADMIN LOGIN

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # ADMIN CREDENTIALS

        if username == "admin" and password == "srclasses123":

            session['admin'] = True

            return redirect('/admin')

        else:
            return """
            <h1 style='color:red; text-align:center; margin-top:50px;'>
            Invalid Username or Password
            </h1>
            """

    return render_template("login.html")

# ADD RESULTS

@app.route('/add-result', methods=['GET', 'POST'])
def add_result():

    # CHECK ADMIN LOGIN

    if 'admin' not in session:
        return redirect('/login')

    if request.method == 'POST':

        student_name = request.form['student_name']
        student_class = request.form['student_class']
        percentage = request.form['percentage']
        image = request.files['image']

        filename = secure_filename(image.filename)

        image_path = os.path.join(
            app.config['UPLOAD_FOLDER'],
            filename
            )
        image.save(image_path)

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO results
            (student_name, student_class, percentage, image_url)

            VALUES (?, ?, ?, ?)
        """, (student_name, student_class, percentage, filename))

        conn.commit()
        conn.close()

        return redirect('/admin')

    return render_template("add_result.html")

# DELETE RESULT

@app.route('/delete-result/<int:id>')
def delete_result(id):

    if 'admin' not in session:
        return redirect('/login')

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM results WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/admin')

# AI CHATBOT

@app.route('/chatbot', methods=['POST'])
def chatbot():

    user_message = request.json['message'].lower()

    # RESPONSES

    if "fee" in user_message:
        reply = "Fees depend on class and subjects. Please contact S R Classes for detailed fee structure."

    elif "class" in user_message:
        reply = "We provide coaching from Classes 5th to 12th."

    elif "timing" in user_message:
        reply = "Our coaching timings are from 8 AM to 8 PM."

    elif "contact" in user_message:
        reply = "You can contact us at +91 8602627585."

    elif "location" in user_message:
        reply = "S R Classes is located at Rajendra Nagar main road, Near Digambar Jain Mandir, Indore (MP)."

    elif "admission" in user_message:
        reply = "Admissions are currently open. Please register through the registration page."

    elif "subject" in user_message:
        reply = "We teach Science, Mathematics, English, Social Science, Commerce and more."

    else:
        reply = "Sorry, I could not understand your question. Please contact S R Classes directly."

    return jsonify({
        "reply": reply
    })


# ML PREDICTION

@app.route('/prediction', methods=['GET', 'POST'])
def prediction():

    result = None

    if request.method == 'POST':

        attendance = int(request.form['attendance'])

        study_hours = int(request.form['study_hours'])

        marks = int(request.form['marks'])

        result = predict_performance(
            attendance,
            study_hours,
            marks
        )

    return render_template(
        "prediction.html",
        result=result
    )

# MAIN

if __name__ == '__main__':

    create_table()

    app.run(debug=True)