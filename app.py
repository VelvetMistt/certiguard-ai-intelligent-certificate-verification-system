import os
import re
import json
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
from helpers import (
    allowed_file,
    analyze_certificate,
    analyze_metadata,
    parse_certificate_fields,
    generate_certificate_pdf,
)

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/certiguard")
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-before-deploy")
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

client = MongoClient(MONGO_URI)
db = client.certiguard


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if "user_id" not in session or session.get("role") not in roles:
                flash("Access denied.", "warning")
                return redirect(url_for("dashboard"))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


@app.context_processor
def inject_user():
    return {
        "current_user": session.get("user_name"),
        "current_role": session.get("role"),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")

        if not name or not email or not password or password != confirm:
            flash("Please fill all fields and confirm your password.", "danger")
            return render_template("register.html")

        if db.users.find_one({"email": email}):
            flash("Email already registered.", "warning")
            return redirect(url_for("login"))

        user_data = {
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
            "role": "user",
            "organization": None,
            "created_at": datetime.utcnow(),
        }
        db.users.insert_one(user_data)
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = db.users.find_one({"email": email})

        if user and check_password_hash(user["password"], password):
            session["user_id"] = str(user["_id"])
            session["user_name"] = user["name"]
            session["role"] = user["role"]
            session["organization"] = user.get("organization")
            flash(f"Welcome back, {user['name']}.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    role = session.get("role")
    user_id = session.get("user_id")

    total_certificates = db.certificates.count_documents({})
    verified = db.certificates.count_documents({"status": "Verified"})
    suspicious = db.certificates.count_documents({"status": "Suspicious"})
    pending = db.certificates.count_documents({"status": "Needs Manual Review"})
    recent = list(db.certificates.find().sort("uploaded_at", -1).limit(5))

    if role == "admin":
        organizations = db.organizations.count_documents({})
        return render_template(
            "dashboard.html",
            total_certificates=total_certificates,
            verified=verified,
            suspicious=suspicious,
            pending=pending,
            recent=recent,
            organizations=organizations,
        )

    if role == "organization":
        org = session.get("organization")
        issued = db.certificates.count_documents({"organization": org})
        return render_template(
            "dashboard.html",
            total_certificates=total_certificates,
            verified=verified,
            suspicious=suspicious,
            pending=pending,
            recent=recent,
            issued=issued,
        )

    return render_template(
        "dashboard.html",
        total_certificates=total_certificates,
        verified=verified,
        suspicious=suspicious,
        pending=pending,
        recent=recent,
    )


@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload_certificate():
    if request.method == "POST":
        candidate_name = request.form.get("candidate_name", "").strip()
        certificate_id = request.form.get("certificate_id", "").strip()
        course_name = request.form.get("course_name", "").strip()
        organization = request.form.get("organization", "").strip()
        date = request.form.get("date", "").strip()
        qr_data = request.form.get("qr_data", "").strip()
        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please attach a certificate file.", "danger")
            return redirect(request.url)

        if not allowed_file(file.filename):
            flash("Invalid file type. Allowed: PDF, JPG, PNG.", "danger")
            return redirect(request.url)

        filename = secure_filename(f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{file.filename}")
        file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(file_path)

        extracted = analyze_certificate(file_path)
        parsed = parse_certificate_fields(extracted.get("text", ""))
        metadata = analyze_metadata(file_path)

        cert_record = {
            "uploader_id": ObjectId(session["user_id"]),
            "uploader_name": session.get("user_name"),
            "role": session.get("role"),
            "organization": organization or session.get("organization"),
            "candidate_name": candidate_name or parsed.get("candidate_name"),
            "certificate_id": certificate_id or parsed.get("certificate_id"),
            "course_name": course_name or parsed.get("course_name"),
            "date": date or parsed.get("date"),
            "qr_data": qr_data or extracted.get("qr_data"),
            "file_name": filename,
            "file_type": file.content_type,
            "uploaded_at": datetime.utcnow(),
            "extracted_text": extracted.get("text"),
            "parsed_fields": parsed,
            "metadata": metadata,
            "qr_verified": extracted.get("qr_verified"),
            "ai_inspection": extracted.get("ai_inspection"),
            "risk_score": extracted.get("risk_score"),
            "status": extracted.get("status"),
        }
        db.certificates.insert_one(cert_record)
        flash("Certificate uploaded and analyzed successfully.", "success")
        return redirect(url_for("history"))

    return render_template("upload.html")


@app.route("/verify", methods=["GET", "POST"])
@login_required
def verify_certificate():
    result = None
    if request.method == "POST":
        certificate_id = request.form.get("certificate_id", "").strip()
        cert = db.certificates.find_one({"certificate_id": certificate_id})
        if cert:
            result = cert
        else:
            flash("Certificate not found in verification records.", "warning")
    return render_template("verify.html", result=result)


@app.route("/history")
@login_required
def history():
    user_id = session.get("user_id")
    role = session.get("role")
    query = {}
    if role == "user":
        query = {"uploader_id": ObjectId(user_id)}
    elif role == "organization":
        query = {"organization": session.get("organization")}
    certificates = list(db.certificates.find(query).sort("uploaded_at", -1))
    return render_template("history.html", certificates=certificates)


@app.route("/certificate/<certificate_id>")
@login_required
def certificate_detail(certificate_id):
    cert = db.certificates.find_one({"_id": ObjectId(certificate_id)})
    if not cert:
        flash("Certificate record not found.", "danger")
        return redirect(url_for("history"))
    return render_template("certificate.html", cert=cert)


@app.route("/download/<filename>")
@login_required
def download_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=True)


@app.route("/admin/organizations", methods=["GET", "POST"])
@login_required
@role_required("admin")
def manage_organizations():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        domain = request.form.get("domain", "").strip().lower()
        user_email = request.form.get("user_email", "").strip().lower()
        user_name = request.form.get("user_name", "").strip()
        password = request.form.get("password", "")

        if not name or not domain or not user_email or not user_name or not password:
            flash("All fields are required to add an organization.", "danger")
        else:
            org_id = db.organizations.insert_one({
                "name": name,
                "domain": domain,
                "created_at": datetime.utcnow(),
            }).inserted_id
            db.users.insert_one({
                "name": user_name,
                "email": user_email,
                "password": generate_password_hash(password),
                "role": "organization",
                "organization": name,
                "created_at": datetime.utcnow(),
            })
            flash("Organization and organization user created successfully.", "success")

    organizations = list(db.organizations.find().sort("created_at", -1))
    return render_template("admin_org.html", organizations=organizations)


@app.route("/suspicious")
@login_required
def suspicious_certificates():
    certificates = list(db.certificates.find({"status": "Suspicious"}).sort("uploaded_at", -1))
    return render_template("suspicious.html", certificates=certificates)


@app.route("/generate", methods=["GET", "POST"])
@login_required
@role_required("organization")
def generate_certificate():
    download_url = None
    if request.method == "POST":
        candidate_name = request.form.get("candidate_name", "").strip()
        certificate_id = request.form.get("certificate_id", "").strip()
        course_name = request.form.get("course_name", "").strip()
        date = request.form.get("date", "").strip()
        organization = session.get("organization")

        if not candidate_name or not certificate_id or not course_name or not date:
            flash("All fields are required to generate a certificate.", "danger")
        else:
            filename = generate_certificate_pdf(
                candidate_name=candidate_name,
                certificate_id=certificate_id,
                course_name=course_name,
                organization=organization,
                date=date,
                output_dir=app.config["UPLOAD_FOLDER"],
            )
            download_url = url_for("download_file", filename=filename)
            flash("Certificate generated successfully.", "success")

    return render_template("generate.html", download_url=download_url)


if __name__ == "__main__":
    app.run(debug=True)
