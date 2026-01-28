import os, json, requests
from datetime import datetime, date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.join(BASE_DIR, "pekerjaan.json")

TOKEN = "8505899037:AAFqxmThnmrnucm8JOnJYXyqVYKbhjQkI_A"
CHAT_IDS = [
    6825360639,
    7818183215
]

# ===== TELEGRAM =====
def kirim_telegram(pesan):
    for chat_id in CHAT_IDS:
        try:
            requests.post(
                f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                data={
                    "chat_id": chat_id,
                    "text": pesan,
                    "parse_mode": "HTML"
                },
                timeout=5
            )
        except Exception as e:
            print("Gagal kirim ke", chat_id, e)

def load_data():
    if os.path.exists(FILE_DATA):
        with open(FILE_DATA, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(FILE_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def cek_deadline():
    data = load_data()
    hari_ini = date.today()
    update = False

    for d in data:
        if d.get("selesai"):
            continue

        if "notif_h1" not in d:
            d["notif_h1"] = False

        try:
            deadline = datetime.strptime(d["deadline"], "%Y-%m-%d").date()
            selisih = (deadline - hari_ini).days

            if selisih == 1 and not d["notif_h1"]:
                pesan = (
                    "<b>⏰ REMINDER DEADLINE H-1</b>\n\n"
                    f"📝 Keluhan: {d.get('nama','-')}\n"
                    f"📍 Tempat: {d.get('tempat_kejadian','-')}\n"
                    f"👤 Pengirim: {d.get('pengirim','-')}\n"
                    f"📅 Deadline: {d.get('deadline','-')}\n"
                    f"⚠️ Prioritas: {d.get('prioritas','-')}"
                )

                kirim_telegram(pesan)
                d["notif_h1"] = True
                update = True

        except Exception as e:
            print("Error data:", d, e)

    if update:
        save_data(data)

if __name__ == "__main__":
    cek_deadline()
