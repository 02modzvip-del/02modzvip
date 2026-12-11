from flask import Flask, request, jsonify
import os
import sqlite3

app = Flask(__name__)
DB = "licenses.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS licenses (
                license_key TEXT PRIMARY KEY,
                hwid TEXT,
                active INTEGER DEFAULT 1
            )
        """)

@app.route("/")
def home():
    return "02 MODZ SERVER ONLINE"

@app.route("/api/license/validate", methods=["POST"])
def validate():
    data = request.get_json(silent=True) or {}
    key = str(data.get("key", "")).strip()
    hwid = str(data.get("hwid", "")).strip()

    if not key or not hwid:
        return jsonify(valid=False, code="missing_data")

    with sqlite3.connect(DB) as con:
        row = con.execute(
            "SELECT hwid, active FROM licenses WHERE license_key=?",
            (key,)
        ).fetchone()

        if row is None or row[1] != 1:
            return jsonify(valid=False, code="invalid_key")

        if row[0] and row[0] != hwid:
            return jsonify(valid=False, code="device_limit")

        if not row[0]:
            con.execute(
                "UPDATE licenses SET hwid=? WHERE license_key=?",
                (hwid, key)
            )

    return jsonify(valid=True, code="active")

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
