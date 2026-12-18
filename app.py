import os
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-secret")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "civicfix"),
        port=int(os.getenv("DB_PORT", "3306"))
    )

def query_db(sql, params=(), one=False, commit=False):
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        if commit:
            conn.commit()
            return cur.lastrowid
        result = cur.fetchone() if one else cur.fetchall()
        return result
    finally:
        cur.close()
        conn.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def save_image(file):
    if not file or not file.filename:
        return None
    if not allowed_file(file.filename):
        raise ValueError("Only PNG, JPG, JPEG and WEBP images are allowed.")
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    safe = secure_filename(file.filename)
    unique = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{safe}"
    file.save(os.path.join(app.config["UPLOAD_FOLDER"], unique))
    return unique

@app.context_processor
def inject_user():
    return {"current_user": session.get("name"), "current_role": session.get("role")}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
            return render_template("register.html")
        try:
            query_db(
                "INSERT INTO users (name,email,password_hash,role) VALUES (%s,%s,%s,'citizen')",
                (name, email, generate_password_hash(password)), commit=True
            )
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("login"))
        except Error as exc:
            if getattr(exc, "errno", None) == 1062:
                flash("An account with this email already exists.", "danger")
            else:
                app.logger.exception("Registration failed")
                flash("Could not create account. Check the database connection.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = query_db("SELECT * FROM users WHERE email=%s", (email,), one=True)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))
    complaints = query_db(
        "SELECT c.*, cat.name AS category_name FROM complaints c "
        "LEFT JOIN categories cat ON c.category_id=cat.id WHERE c.user_id=%s "
        "ORDER BY c.created_at DESC", (session["user_id"],)
    )
    return render_template("dashboard.html", complaints=complaints)

@app.route("/complaints/new", methods=["GET", "POST"])
@login_required
def create_complaint():
    if session.get("role") != "citizen":
        abort(403)
    categories = query_db("SELECT * FROM categories ORDER BY name")
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category_id = request.form.get("category_id", type=int)
        location = request.form.get("location", "").strip()
        if not title or not description or not category_id or not location:
            flash("Please complete all required fields.", "danger")
            return render_template("complaint_form.html", categories=categories)
        try:
            image_name = save_image(request.files.get("image"))
            complaint_id = query_db(
                "INSERT INTO complaints (user_id,title,description,category_id,location,image) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (session["user_id"], title, description, category_id, location, image_name),
                commit=True
            )
            query_db(
                "INSERT INTO status_history (complaint_id,changed_by,old_status,new_status,note) "
                "VALUES (%s,%s,NULL,'Pending','Complaint submitted')",
                (complaint_id, session["user_id"]), commit=True
            )
            flash(f"Complaint #{complaint_id} submitted successfully.", "success")
            return redirect(url_for("dashboard"))
        except ValueError as exc:
            flash(str(exc), "danger")
    return render_template("complaint_form.html", categories=categories)

@app.route("/complaints/<int:complaint_id>")
@login_required
def complaint_detail(complaint_id):
    complaint = query_db(
        "SELECT c.*, cat.name AS category_name, u.name AS citizen_name "
        "FROM complaints c LEFT JOIN categories cat ON c.category_id=cat.id "
        "JOIN users u ON c.user_id=u.id WHERE c.id=%s", (complaint_id,), one=True
    )
    if not complaint:
        abort(404)
    if session.get("role") != "admin" and complaint["user_id"] != session["user_id"]:
        abort(403)
    history = query_db(
        "SELECT h.*, u.name AS actor_name FROM status_history h "
        "LEFT JOIN users u ON h.changed_by=u.id WHERE h.complaint_id=%s "
        "ORDER BY h.created_at DESC", (complaint_id,)
    )
    return render_template("complaint_detail.html", complaint=complaint, history=history)

@app.route("/complaints/<int:complaint_id>/edit", methods=["GET", "POST"])
@login_required
def edit_complaint(complaint_id):
    complaint = query_db("SELECT * FROM complaints WHERE id=%s", (complaint_id,), one=True)
    if not complaint:
        abort(404)
    is_admin = session.get("role") == "admin"
    if not is_admin and (complaint["user_id"] != session["user_id"] or complaint["status"] != "Pending"):
        abort(403)
    categories = query_db("SELECT * FROM categories ORDER BY name")
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category_id = request.form.get("category_id", type=int)
        location = request.form.get("location", "").strip()
        if not title or not description or not category_id or not location:
            flash("Please complete all required fields.", "danger")
        else:
            try:
                image_name = save_image(request.files.get("image")) or complaint["image"]
                query_db(
                    "UPDATE complaints SET title=%s,description=%s,category_id=%s,location=%s,image=%s "
                    "WHERE id=%s",
                    (title, description, category_id, location, image_name, complaint_id), commit=True
                )
                flash("Complaint updated.", "success")
                return redirect(url_for("complaint_detail", complaint_id=complaint_id))
            except ValueError as exc:
                flash(str(exc), "danger")
    return render_template("complaint_form.html", categories=categories, complaint=complaint)

@app.route("/complaints/<int:complaint_id>/delete", methods=["POST"])
@login_required
def delete_complaint(complaint_id):
    complaint = query_db("SELECT * FROM complaints WHERE id=%s", (complaint_id,), one=True)
    if not complaint:
        abort(404)
    is_admin = session.get("role") == "admin"
    if not is_admin and (complaint["user_id"] != session["user_id"] or complaint["status"] != "Pending"):
        abort(403)
    query_db("DELETE FROM complaints WHERE id=%s", (complaint_id,), commit=True)
    flash("Complaint deleted.", "success")
    return redirect(url_for("admin_dashboard" if is_admin else "dashboard"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    status = request.args.get("status", "").strip()
    search = request.args.get("q", "").strip()
    sql = (
        "SELECT c.*, cat.name AS category_name, u.name AS citizen_name "
        "FROM complaints c LEFT JOIN categories cat ON c.category_id=cat.id "
        "JOIN users u ON c.user_id=u.id WHERE 1=1"
    )
    params = []
    if status in {"Pending", "In Progress", "Resolved", "Rejected"}:
        sql += " AND c.status=%s"
        params.append(status)
    if search:
        sql += " AND (c.title LIKE %s OR c.location LIKE %s OR u.name LIKE %s)"
        params.extend([f"%{search}%"] * 3)
    sql += " ORDER BY c.created_at DESC"
    complaints = query_db(sql, tuple(params))
    stats = query_db(
        "SELECT COUNT(*) AS total, "
        "SUM(status='Pending') AS pending, "
        "SUM(status='In Progress') AS in_progress, "
        "SUM(status='Resolved') AS resolved FROM complaints", one=True
    )
    return render_template("admin.html", complaints=complaints, stats=stats, selected_status=status, search=search)

@app.route("/admin/complaints/<int:complaint_id>/status", methods=["POST"])
@admin_required
def update_status(complaint_id):
    new_status = request.form.get("status")
    note = request.form.get("note", "").strip()
    allowed = {"Pending", "In Progress", "Resolved", "Rejected"}
    complaint = query_db("SELECT status FROM complaints WHERE id=%s", (complaint_id,), one=True)
    if not complaint:
        abort(404)
    if new_status not in allowed:
        flash("Invalid status.", "danger")
        return redirect(url_for("admin_dashboard"))
    query_db("UPDATE complaints SET status=%s WHERE id=%s", (new_status, complaint_id), commit=True)
    query_db(
        "INSERT INTO status_history (complaint_id,changed_by,old_status,new_status,note) "
        "VALUES (%s,%s,%s,%s,%s)",
        (complaint_id, session["user_id"], complaint["status"], new_status, note or None), commit=True
    )
    flash(f"Complaint #{complaint_id} status updated.", "success")
    return redirect(url_for("complaint_detail", complaint_id=complaint_id))

@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="The page or complaint could not be found."), 404

if __name__ == "__main__":
    app.run(debug=True)
