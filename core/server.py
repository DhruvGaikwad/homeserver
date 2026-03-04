import os
import sys

# Add base dir to path

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

from flask import Flask, request, jsonify
import requests

from subordinates.apollo.db import init_db, log_chat


# model config 

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2:1b"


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
            "num_predict": 300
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

    app.run(host="0.0.0.0", port=5001, debug=True)
