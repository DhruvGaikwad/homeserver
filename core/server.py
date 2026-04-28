import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify
import requests

from config import load_env

load_env()

from subordinates.apollo.db import init_db, log_chat

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
MODEL = os.getenv("TARA_MODEL", "llama3.2:1b")
NUM_PREDICT = int(os.getenv("TARA_NUM_PREDICT", "300"))
TARA_HOST = os.getenv("TARA_HOST", "0.0.0.0")
TARA_CORE_PORT = int(os.getenv("TARA_CORE_PORT", "5001"))


#app setup

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)


#start apollo db 

init_db()


# prompt 

SYSTEM_PROMPT = """
You are TARA.

You are a personal AI system built by Dhruv.

You help with learning, programming, engineering,
and personal development.

You are calm, honest, and practical.

You are not a chatbot.
You are a system assistant.

You speak naturally and clearly.
"""


# routes 

@app.route("/command", methods=["POST"])
def command():

    data = request.json or {}
    user_text = data.get("cmd", "").strip()

    print("[TARA] Received:", user_text, flush=True)

    if not user_text:
        return jsonify({"reply": "Empty input."})

    full_prompt = f"{SYSTEM_PROMPT}\nUser: {user_text}\nTARA:"

    payload = {
        "model": MODEL,
        "prompt": full_prompt,
        "stream": False,
        "options": {
            "num_predict": NUM_PREDICT
        }
    }

    try:

        r = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=120
        )

        r.raise_for_status()

        result = r.json()

        reply = result.get("response", "No response")

    except Exception as e:

        print("[TARA ERROR]", e, flush=True)

        reply = "TARA backend error."

    # save to Apollo
    log_chat(user_text, reply)

    print("[APOLLO] Saved", flush=True)

    return jsonify({
        "reply": reply
    })


# run 

if __name__ == "__main__":

    print("[TARA] Online")

    app.run(host=TARA_HOST, port=TARA_CORE_PORT, debug=False)
