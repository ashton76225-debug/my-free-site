from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import ollama

app = Flask(__name__)
CORS(app)

# ---------- DB ----------
def init_db():
    conn = sqlite3.connect("lumo.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id TEXT,
        role TEXT,
        message TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

def save_message(chat_id, role, message):
    conn = sqlite3.connect("lumo.db")
    c = conn.cursor()
    c.execute("INSERT INTO messages (chat_id, role, message) VALUES (?, ?, ?)",
              (chat_id, role, message))
    conn.commit()
    conn.close()

def load_chat(chat_id):
    conn = sqlite3.connect("lumo.db")
    c = conn.cursor()
    c.execute("SELECT role, message FROM messages WHERE chat_id=?",
              (chat_id,))
    rows = c.fetchall()
    conn.close()
    return rows

SYSTEM = "You are Lumo AI, a helpful coding assistant."


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "")
    chat_id = data.get("chat_id", "default")

    save_message(chat_id, "user", user_message)

    history = load_chat(chat_id)

    prompt = SYSTEM + "\n\nConversation:\n"
    for role, msg in history[-20:]:
        prompt += f"{role}: {msg}\n"

    response = ollama.chat(
        model="llama3",
        messages=[{"role": "user", "content": prompt}]
    )

    reply = response["message"]["content"]

    save_message(chat_id, "ai", reply)

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(port=5000, debug=True)