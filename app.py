import os, json, requests
from flask import Flask, render_template, request, redirect, url_for, session
from functools import wraps
from datetime import datetime

# ===== CONFIG =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "static"),
    template_folder=os.path.join(BASE_DIR, "templates")
)
app.secret_key = "keluhan-rs-rahasia"

TOKEN = "8505899037:AAFqxmThnmrnucm8JOnJYXyqVYKbhjQkI_A"
CHAT_IDS = [
    6825360639,
    7818183215
]


FILE_USER = os.path.join(BASE_DIR, "users.json")
FILE_DATA = os.path.join(BASE_DIR, "pekerjaan.json")

# ===== TELEGRAM =====
def kirim_telegram(pesan):
    for chat_id in CHAT_IDS:
        try:
            requests.post(
                f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                data={
                    "chat_id": chat_id,
                    "text": pesan,
                    "parse_mode": "Markdown"
                },
                timeout=5
            )
        except:
            pass

# ===== JSON HELPER =====
def load_json(file):
    if os.path.exists(file):
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ===== LOGIN REQUIRED =====
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("login"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# ===== LOGIN =====
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]

        users = load_json(FILE_USER)
        for user in users:
            if (
                user["username"] == username and
                user["password"] == password and
                user["role"] == role
            ):
                session["login"] = True
                session["username"] = username
                session["role"] = role
                return redirect(url_for("index"))

        return render_template("login.html", error="Username / Password / Role salah")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect(url_for("login"))

# ===== DASHBOARD =====
@app.route("/")
@login_required
def index():
    data = load_json(FILE_DATA)

    # Tambahkan tanggal default untuk data lama
    for d in data:
        if "tanggal" not in d:
            d["tanggal"] = "-"

    total = len(data)
    selesai_count = len([k for k in data if k.get("selesai")])
    belum_count = total - selesai_count

    return render_template(
        "index.html",
        pekerjaan=data,
        role=session["role"],
        total_keluhan=total,
        selesai_keluhan=selesai_count,
        belum_keluhan=belum_count
    )

# ===== TAMBAH KELUHAN =====
@app.route("/tambah", methods=["POST"])
@login_required
def tambah():
    data = load_json(FILE_DATA)
    pengirim = session.get("username", "Unknown")

    keluhan_baru = {
    "tempat_kejadian": request.form["tempat_kejadian"],
    "nama": request.form["nama"],
    "tanggal": request.form["tanggal"],
    "deadline": request.form["deadline"],
    "prioritas": request.form["prioritas"],
    "pengirim": session.get("username","-"),
    "selesai": False
}


    data.insert(0, keluhan_baru)   # ✅ PALING ATAS
    save_json(FILE_DATA, data)

    pesan = (
    "🆕 *KELUHAN BARU MASUK*\n\n"
    f"👤 Pengirim: *{pengirim}*\n"
    f"📍 Tempat Kejadian: {keluhan_baru['tempat_kejadian']}\n"
    f"📝 Keluhan: {keluhan_baru['nama']}\n"
    f"📆 Tanggal: {keluhan_baru['tanggal']}\n"
    f"⏰ Deadline: {keluhan_baru['deadline']}\n"
    f"⚠️ Prioritas: {keluhan_baru['prioritas']}"
)

    kirim_telegram(pesan)

    return redirect(url_for("index"))


# ===== SELESAI =====
@app.route("/selesai/<int:i>")
@login_required
def selesai(i):
    data = load_json(FILE_DATA)

    if i < len(data):
        # ✅ DEFINISIKAN USER SELESAI
        user_selesai = session.get("username", "-")

        data[i]["selesai"] = True
        save_json(FILE_DATA, data)

        keluhan = data[i]

        pesan = (
            "✅ *KELUHAN SELESAI*\n\n"
            f"👤 *Diselesaikan oleh:* {user_selesai}\n"
            f"📍 *Tempat Kejadian:* {keluhan.get('tempat_kejadian','-')}\n"
            f"📝 Keluhan:\n{keluhan.get('nama','-')}\n\n"
            f"📆 Tanggal: {keluhan.get('tanggal','-')}\n"
            f"⏰ Deadline: {keluhan.get('deadline','-')}\n"
            f"⚠️ Prioritas: {keluhan.get('prioritas','-')}"
        )

        kirim_telegram(pesan)

    return redirect(url_for("index"))

# ===== HAPUS =====
@app.route("/hapus/<int:i>")
@login_required
def hapus(i):
    data = load_json(FILE_DATA)

    if i < len(data):
        keluhan = data.pop(i)
        save_json(FILE_DATA, data)

        

    return redirect(url_for("index"))

# ===== USERS (ADMIN) =====
@app.route("/users")
@login_required
def users():
    if session.get("role") != "admin":
        return redirect(url_for("index"))

    return render_template("users.html", users=load_json(FILE_USER))

# ===== RUN =====
if __name__ == "__main__":
    app.run()