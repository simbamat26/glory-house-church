from flask import Flask, render_template, redirect, url_for, flash, session, request
from flask import Flask, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired, Optional, Email
from datetime import datetime
from flask import session
from functools import wraps
import sqlite3
import flask

# --- Create Flask app ---
app = Flask(__name__)
app.secret_key = "supersecretkey"  # Replace with a strong secret in production
# --- Admin credentials (change these) ---
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "password123"

# --- Context processor for datetime (available in ALL templates) ---
@app.context_processor
def inject_now():
    return {'datetime': datetime}

# --- Prayer Request Form ---
class PrayerForm(FlaskForm):
    name = StringField("Name", validators=[Optional()])
    email = StringField("Email", validators=[Optional(), Email()])
    category = SelectField(
        "Category",
        choices=["General", "Healing", "Family", "Guidance"],
        validators=[Optional()]
    )
    request = TextAreaField("Prayer Request", validators=[DataRequired()])
    submit = SubmitField("Submit Prayer Request")

# ---------------- ROUTES ----------------

# Home
@app.route("/")
def home():
    return render_template("index.html")

# About
@app.route("/about")
def about():
    return render_template("about.html")

# Contact
@app.route("/contact")
def contact():
    return render_template("contact.html")

# Sermons
@app.route("/sermons")
def sermons():
    return render_template("sermons.html")
#login
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Admin login required.", "error")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated_function

# Dashboard
#@app.route("/dashboard")
#def dashboard():
 #   return render_template("dashboard.html")
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM prayers ORDER BY timestamp DESC")
    prayers = c.fetchall()
    conn.close()
    return render_template("dashboard.html", prayers=prayers)

# Prayer Requests
@app.route("/prayer", methods=["GET", "POST"])
def prayer_request():
    form = PrayerForm()

    if form.validate_on_submit():
        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        CREATE TABLE IF NOT EXISTS prayers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            category TEXT,
            request TEXT,
            timestamp TEXT
        )
        """)

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        c.execute(
            "INSERT INTO prayers (name, email, category, request, timestamp) VALUES (?, ?, ?, ?, ?)",
            (form.name.data, form.email.data, form.category.data, form.request.data, timestamp)
        )

        conn.commit()
        conn.close()

        flash("Your prayer request has been submitted. Thank you!", "success")
        return redirect(url_for("prayer_request"))

    return render_template("prayer.html", form=form)


# --- Run the app ---
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials.", "error")

    return render_template("admin_login.html")

if __name__ == "__main__":
    app.run(debug=True)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_logged_in"):
        return redirect(url_for("dashboard"))

    if flask.request.method == "POST":
        username = flask.request.form.get("username")
        password = flask.request.form.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials.", "error")

    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    flash("Logged out.", "success")
    return redirect(url_for("home"))
if __name__ == "__main__":
    app.run()
