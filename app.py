import os, sqlite3, secrets
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-launch")
DB_PATH = os.environ.get("DATABASE_PATH", "store.db")
UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "static/uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
ALLOWED = {"png", "jpg", "jpeg", "webp", "gif"}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name_az TEXT NOT NULL, name_ru TEXT NOT NULL,
            category TEXT NOT NULL, price REAL NOT NULL DEFAULT 0,
            stock INTEGER NOT NULL DEFAULT 0, image TEXT DEFAULT '',
            description_az TEXT DEFAULT '', description_ru TEXT DEFAULT ''
        )""")

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    with db() as c:
        products = c.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    return render_template("index.html", products=products, telegram=os.environ.get("TELEGRAM_USERNAME", "lumiaaccessoy"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        expected = os.environ.get("ADMIN_PASSWORD", "ChangeMe123!")
        # Supports a plain env password for easy initial deployment; change it immediately.
        if secrets.compare_digest(password, expected):
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Şifrə yanlışdır / Неверный пароль")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/admin")
@admin_required
def admin():
    with db() as c:
        products = c.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    return render_template("admin.html", products=products)

@app.route("/product", methods=["POST"])
@admin_required
def add_product():
    f = request.files.get("image")
    image_path = ""
    if f and f.filename:
        filename = secure_filename(f.filename)
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in ALLOWED:
            flash("Şəkil formatı uyğun deyil / Неподдерживаемый формат изображения")
            return redirect(url_for("admin"))
        filename = secrets.token_hex(8) + "_" + filename
        f.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        image_path = "/" + app.config["UPLOAD_FOLDER"].replace("\\", "/") + "/" + filename
    data = request.form
    with db() as c:
        c.execute("""INSERT INTO products
        (name_az,name_ru,category,price,stock,image,description_az,description_ru)
        VALUES (?,?,?,?,?,?,?,?)""",
        (data.get("name_az","").strip(), data.get("name_ru","").strip(),
         data.get("category","watches"), float(data.get("price") or 0),
         int(data.get("stock") or 0), image_path,
         data.get("description_az",""), data.get("description_ru","")))
    flash("Məhsul əlavə edildi / Товар добавлен")
    return redirect(url_for("admin"))

@app.route("/product/<int:pid>/update", methods=["POST"])
@admin_required
def update_product(pid):
    d = request.form
    with db() as c:
        c.execute("""UPDATE products SET name_az=?, name_ru=?, category=?, price=?, stock=?,
        description_az=?, description_ru=? WHERE id=?""",
        (d.get("name_az",""), d.get("name_ru",""), d.get("category","watches"),
         float(d.get("price") or 0), int(d.get("stock") or 0),
         d.get("description_az",""), d.get("description_ru",""), pid))
    flash("Məhsul yeniləndi / Товар обновлён")
    return redirect(url_for("admin"))

@app.route("/product/<int:pid>/delete", methods=["POST"])
@admin_required
def delete_product(pid):
    with db() as c:
        c.execute("DELETE FROM products WHERE id=?", (pid,))
    flash("Məhsul silindi / Товар удалён")
    return redirect(url_for("admin"))

@app.route("/health")
def health():
    return jsonify(status="ok")

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
