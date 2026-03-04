from flask import Flask, render_template, request, redirect, session, send_from_directory
import os
import requests




BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))


# makes sure that file storage exists and is always in the same place 

UPLOAD_FOLDER = os.path.join(BASE_DIR, "files_storage")

TARA_URL = "http://127.0.0.1:5001/command"


# app setup 
app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

app.secret_key = "4011070401107" # prevents tampering with the session cookie  
app.config["SESSION_COOKIE_SAMESITE"] = "Lax" # not really needed but just in case to avoid CSRF issues (attacks from external sites)
app.config["SESSION_COOKIE_SECURE"] = False #sends only on http do NOT set to true if not https setup 
app.config["SESSION_COOKIE_HTTPONLY"] = True # prevents malicious js scripts from messing with the cookies 


# handles storage and creates upload folder if it doesnt exist 

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = None


#login creds 

USERNAME = "ADD YOUR USERNAME HERE"
PASSWORD = "ADD YOUR PASSWORD HERE"


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user = request.form["username"]
        pwd = request.form["password"]

        if user == USERNAME and pwd == PASSWORD:
            session["user"] = user
            return redirect("/")

        return "Invalid login"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


def auth_required():
    return "user" in session


# dashboard 

@app.route("/", methods=["GET"])
def dashboard():

    if not auth_required():
        return redirect("/login")

    files = os.listdir(UPLOAD_FOLDER)

    return render_template(
        "minerva.html",
        files=files,
        reply=None,
        user_msg=None
    )


#chat 

@app.route("/chat", methods=["POST"])
def chat():

    if not auth_required():
        return redirect("/login")

    user_msg = request.form.get("message")

    if not user_msg:
        return redirect("/")

    try:

        r = requests.post(
            TARA_URL,
            json={"cmd": user_msg},
            timeout=120
        )

        data = r.json()

        reply = data.get("reply", "No response")

    except Exception:
        reply = "TARA server offline."

    files = os.listdir(UPLOAD_FOLDER)

    return render_template(
        "minerva.html",
        files=files,
        reply=reply,
        user_msg=user_msg
    )


#upload 

from werkzeug.utils import secure_filename


@app.route("/upload", methods=["POST"])
def upload():

    if not auth_required():
        return redirect("/login")

    file = request.files.get("file")

    if not file:
        return redirect("/")

    filename = secure_filename(file.filename)

    path = os.path.join(UPLOAD_FOLDER, filename)

    with open(path, "wb") as f:

        while True:

            chunk = file.stream.read(1024 * 1024)

            if not chunk:
                break

            f.write(chunk)

    return redirect("/")


#download (kinda confusing but got it done ig )

@app.route("/download/<name>")
def download(name):

    if not auth_required():
        return redirect("/login")

    return send_from_directory(UPLOAD_FOLDER, name, as_attachment=True)


#delete

@app.route("/delete/<name>")
def delete(name):

    if not auth_required():
        return redirect("/login")

    path = os.path.join(UPLOAD_FOLDER, name)

    if os.path.exists(path):
        os.remove(path)

    return redirect("/")


#start

if __name__ == "__main__":

    print("[MINERVA] Online")

    app.run(host="0.0.0.0", port=5000)
