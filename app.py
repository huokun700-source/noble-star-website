from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deployment")
DB_PATH = os.path.join(os.path.dirname(__file__), "noble_star.db")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "noble123")  # Change before publishing!

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL UNIQUE, fee TEXT NOT NULL, duration TEXT NOT NULL,
            description TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, role TEXT NOT NULL, level TEXT NOT NULL,
            bio TEXT NOT NULL, photo TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL, weekdays TEXT NOT NULL, weekend TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, phone TEXT NOT NULL, email TEXT,
            level TEXT NOT NULL, message TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        if conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0] == 0:
            courses = [
                ("HSK 1","80,000 MMK","3 months","Basic Chinese, daily conversation and simple characters."),
                ("HSK 2","90,000 MMK","3 months","Daily communication, basic grammar and vocabulary."),
                ("HSK 3","100,000 MMK","3 months","Intermediate Chinese, listening, speaking and reading."),
                ("HSK 4","120,000 MMK","3 months","Advanced grammar, business Chinese and writing."),
                ("HSK 5","140,000 MMK","3 months","Academic Chinese, complex expressions and discussion."),
                ("HSK 6","160,000 MMK","3 months","Master Chinese, professional skills and fluent communication.")
            ]
            conn.executemany("INSERT INTO courses(level,fee,duration,description) VALUES(?,?,?,?)", courses)
        if conn.execute("SELECT COUNT(*) FROM schedules").fetchone()[0] == 0:
            rows = [
                ("HSK 1","Monday – Friday · 9:00 AM – 11:00 AM","Saturday – Sunday · 1:00 PM – 3:00 PM"),
                ("HSK 2","Monday – Friday · 3:00 PM – 5:00 PM","Saturday – Sunday · 1:00 PM – 3:00 PM"),
                ("HSK 3","Monday – Friday · 9:00 AM – 11:00 AM","Saturday – Sunday · 1:00 PM – 3:00 PM"),
                ("HSK 4","Monday – Friday · 3:00 PM – 5:00 PM","Saturday – Sunday · 1:00 PM – 3:00 PM"),
                ("HSK 5","Monday – Friday · 9:00 AM – 11:00 AM","Saturday – Sunday · 1:00 PM – 3:00 PM"),
                ("HSK 6","Monday – Friday · 3:00 PM – 5:00 PM","Saturday – Sunday · 1:00 PM – 3:00 PM")
            ]
            conn.executemany("INSERT INTO schedules(level,weekdays,weekend) VALUES(?,?,?)", rows)
        if conn.execute("SELECT COUNT(*) FROM teachers").fetchone()[0] == 0:
            teachers = [
                ("Li Mei","HSK Expert","HSK 1–2","Focuses on clear foundations and confident beginner communication.","https://images.unsplash.com/photo-1551836022-d5d88e9218df?w=700"),
                ("Zhang Wei","Chinese Teacher","HSK 3–4","Guides students through grammar, reading and practical Chinese.","https://images.unsplash.com/photo-1560250097-0b93528c311a?w=700"),
                ("Wang Yu","Conversation Specialist","HSK 5–6","Builds fluency, discussion skills and advanced expression.","https://images.unsplash.com/photo-1580489944761-15a19d654956?w=700")
            ]
            conn.executemany("INSERT INTO teachers(name,role,level,bio,photo) VALUES(?,?,?,?,?)", teachers)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    with db() as conn:
        courses = conn.execute("SELECT * FROM courses ORDER BY id").fetchall()
    return render_template("index.html", courses=courses, page="home")

@app.route("/courses")
def courses():
    with db() as conn:
        courses = conn.execute("SELECT * FROM courses ORDER BY id").fetchall()
        schedules = conn.execute("SELECT * FROM schedules ORDER BY id").fetchall()
    return render_template("courses.html", courses=courses, schedules=schedules, page="courses")

@app.route("/teachers")
def teachers():
    with db() as conn:
        teachers = conn.execute("SELECT * FROM teachers ORDER BY id").fetchall()
    return render_template("teachers.html", teachers=teachers, page="teachers")

@app.route("/enroll", methods=["GET", "POST"])
def enroll():
    with db() as conn:
        courses = conn.execute("SELECT level FROM courses ORDER BY id").fetchall()
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()
            email = request.form.get("email", "").strip()
            level = request.form.get("level", "").strip()
            message = request.form.get("message", "").strip()
            valid_levels = [c["level"] for c in courses]
            if not name or not phone or level not in valid_levels:
                flash("Please enter your name, phone number and a valid HSK level.", "error")
            else:
                conn.execute("INSERT INTO enrollments(name,phone,email,level,message) VALUES(?,?,?,?,?)",
                             (name, phone, email, level, message))
                flash("Your enrollment request has been submitted. We will contact you soon!", "success")
                return redirect(url_for("enroll"))
    return render_template("enroll.html", courses=courses, page="enroll")

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USERNAME and request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Incorrect username or password.", "error")
    return render_template("admin_login.html", page="admin")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    with db() as conn:
        courses = conn.execute("SELECT * FROM courses ORDER BY id").fetchall()
        schedules = conn.execute("SELECT * FROM schedules ORDER BY id").fetchall()
        teachers = conn.execute("SELECT * FROM teachers ORDER BY id").fetchall()
        enrollments = conn.execute("SELECT * FROM enrollments ORDER BY created_at DESC").fetchall()
    return render_template("admin.html", courses=courses, schedules=schedules,
                           teachers=teachers, enrollments=enrollments, page="admin")

@app.route("/admin/course/<int:item_id>", methods=["POST"])
@admin_required
def update_course(item_id):
    with db() as conn:
        conn.execute("UPDATE courses SET fee=?, duration=?, description=? WHERE id=?",
                     (request.form.get("fee",""), request.form.get("duration",""),
                      request.form.get("description",""), item_id))
    flash("Course updated.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/schedule/<int:item_id>", methods=["POST"])
@admin_required
def update_schedule(item_id):
    with db() as conn:
        conn.execute("UPDATE schedules SET weekdays=?, weekend=? WHERE id=?",
                     (request.form.get("weekdays",""), request.form.get("weekend",""), item_id))
    flash("Schedule updated.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/teacher/add", methods=["POST"])
@admin_required
def add_teacher():
    with db() as conn:
        conn.execute("INSERT INTO teachers(name,role,level,bio,photo) VALUES(?,?,?,?,?)",
                     tuple(request.form.get(k,"").strip() for k in ["name","role","level","bio","photo"]))
    flash("Teacher added.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/teacher/<int:item_id>/delete", methods=["POST"])
@admin_required
def delete_teacher(item_id):
    with db() as conn:
        conn.execute("DELETE FROM teachers WHERE id=?", (item_id,))
    flash("Teacher deleted.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/enrollment/<int:item_id>/delete", methods=["POST"])
@admin_required
def delete_enrollment(item_id):
    with db() as conn:
        conn.execute("DELETE FROM enrollments WHERE id=?", (item_id,))
    flash("Enrollment removed.", "success")
    return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
else:
    init_db()
