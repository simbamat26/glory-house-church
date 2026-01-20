from flask import Flask, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired, Optional, Email
from datetime import datetime
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Replace with a strong secret

# --- Context processor for datetime ---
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

# --- Home Route ---
@app.route("/")
def home():
    return render_template("index.html")  # datetime is available via context processor

# --- Prayer Request Route ---
@app.route("/prayer", methods=["GET", "POST"])
def prayer_request():
    form = PrayerForm()

    if form.validate_on_submit():
        # Save to database
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        # Create table if not exists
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
if __name__ == "__main__":
    ap
