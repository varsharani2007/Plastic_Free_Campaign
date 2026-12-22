import csv
import io
import sqlite3
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)
DB_NAME = "campaign.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                location TEXT NOT NULL,
                registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    full_name = data.get("fullName", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    location = data.get("location", "").strip()

    if not all([full_name, email, phone, location]):
        return jsonify({"error": "All fields are required."}), 400

    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute(
                "INSERT INTO registrations (full_name, email, phone, location) VALUES (?, ?, ?, ?)",
                (full_name, email, phone, location),
            )
        return jsonify({"message": f"Thank you, {full_name}! Your registration is saved."}), 201
    except Exception:
        return jsonify({"error": "Database error occurred."}), 500

@app.route("/admin")
def admin_dashboard():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM registrations ORDER BY registered_at DESC").fetchall()
    return render_template("admin.html", registrations=rows)

@app.route("/download-csv")
def download_csv():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute("SELECT id, full_name, email, phone, location, registered_at FROM registrations").fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Full Name", "Email", "Phone", "Location", "Registered At"])
    writer.writerows(rows)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=campaign_registrations.csv"}
    )

if __name__ == "__main__":
    init_db()
    app.run(debug=True)