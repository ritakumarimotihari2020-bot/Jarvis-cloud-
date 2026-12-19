import os
import secrets
from pathlib import Path
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, send_from_directory, session, url_for
from werkzeug.utils import secure_filename

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("JARVIS_SECRET_KEY", "")
app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_MB", "100")) * 1024 * 1024
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

USERNAME = os.getenv("JARVIS_USERNAME", "owner")
PASSWORD = os.getenv("JARVIS_PASSWORD", "")
DATA_DIR = Path(os.path.expanduser(os.getenv("JARVIS_DATA_DIR", "~/JARVIS-CLOUD-DATA"))).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
if len(app.config["SECRET_KEY"]) < 32 or len(PASSWORD) < 16:
    raise RuntimeError("Set JARVIS_SECRET_KEY (32+ chars) and JARVIS_PASSWORD (16+ chars) in .env")

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def safe_file(name):
    clean = secure_filename(name)
    if not clean or clean != name or name.startswith("."):
        abort(400, "Invalid filename")
    target = (DATA_DIR / clean).resolve()
    if target.parent != DATA_DIR:
        abort(400, "Invalid path")
    return target

@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"
    return response

@app.get("/")
def home():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    items = [{"name": p.name, "size": p.stat().st_size} for p in sorted(DATA_DIR.iterdir(), key=lambda x: x.name.lower()) if p.is_file() and not p.is_symlink()]
    return render_template("dashboard.html", items=items, total=len(items), csrf=session.setdefault("csrf", secrets.token_urlsafe(24)))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("username", ""), USERNAME) or not secrets.compare_digest(request.form.get("password", ""), PASSWORD):
            flash("Login details did not match.", "error")
            return render_template("login.html"), 401
        session.clear()
        session["logged_in"] = True
        session["csrf"] = secrets.token_urlsafe(24)
        return redirect(url_for("home"))
    return render_template("login.html")

def verify_csrf():
    if not secrets.compare_digest(request.form.get("csrf", ""), session.get("csrf", "")):
        abort(403, "Invalid request token")

@app.post("/logout")
@login_required
def logout():
    verify_csrf()
    session.clear()
    return redirect(url_for("login"))

@app.post("/upload")
@login_required
def upload():
    verify_csrf()
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename:
        flash("Choose a file first.", "error")
        return redirect(url_for("home"))
    name = secure_filename(uploaded.filename)
    if not name:
        flash("That filename is not supported.", "error")
        return redirect(url_for("home"))
    target = safe_file(name)
    if target.exists():
        flash("A file with that name already exists. Rename it before uploading.", "error")
        return redirect(url_for("home"))
    uploaded.save(target)
    flash("Upload complete.", "success")
    return redirect(url_for("home"))

@app.get("/download/<path:name>")
@login_required
def download(name):
    target = safe_file(name)
    if not target.is_file() or target.is_symlink():
        abort(404)
    return send_from_directory(DATA_DIR, target.name, as_attachment=True)

@app.post("/delete/<path:name>")
@login_required
def delete(name):
    verify_csrf()
    target = safe_file(name)
    if target.is_file() and not target.is_symlink():
        target.unlink()
        flash("File deleted.", "success")
        return redirect(url_for("home"))
    abort(404)

@app.errorhandler(413)
def too_large(_error):
    flash("File is larger than the configured upload limit.", "error")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host=os.getenv("JARVIS_HOST", "127.0.0.1"), port=int(os.getenv("JARVIS_PORT", "8080")), debug=False)
