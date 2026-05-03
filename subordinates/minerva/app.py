from flask import Flask, render_template, request, redirect, session, send_from_directory, abort
import os
import requests
import shutil
import sys
from werkzeug.utils import secure_filename


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
sys.path.insert(0, BASE_DIR)

from config import load_env, project_path


load_env()


# makes sure that file storage exists and is always in the same place

UPLOAD_FOLDER = project_path("UPLOAD_FOLDER", "files_storage")

TARA_URL = os.getenv("TARA_URL", "http://127.0.0.1:5001/command")
MINERVA_HOST = os.getenv("MINERVA_HOST", "0.0.0.0")
MINERVA_PORT = int(os.getenv("MINERVA_PORT", "5000"))


# app setup 
app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

app.secret_key = os.getenv("MINERVA_SECRET_KEY", "local-dev-change-this-secret")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax" # not really needed but just in case to avoid CSRF issues (attacks from external sites)
app.config["SESSION_COOKIE_SECURE"] = False #sends only on http do NOT set to true if not https setup 
app.config["SESSION_COOKIE_HTTPONLY"] = True # prevents malicious js scripts from messing with the cookies 


# handles storage and creates upload folder if it doesnt exist 

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = None


#login creds

USERNAME = os.getenv("MINERVA_USERNAME", "admin")
PASSWORD = os.getenv("MINERVA_PASSWORD", "change-this-password")
ROOT_DEVICE = "storage-root"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"}


def guess_device_name():
    remote_addr = request.remote_addr or "unknown-device"
    platform = request.user_agent.platform or "device"
    browser = request.user_agent.browser or "browser"

    return f"{platform}-{browser}-{remote_addr}"


def clean_device_name(value):
    cleaned = secure_filename(value or "")

    if cleaned:
        return cleaned

    return secure_filename(guess_device_name()) or "unknown-device"


def current_device_name():
    if "device_name" not in session:
        session["device_name"] = clean_device_name(guess_device_name())

    return session["device_name"]


def device_path(device_name):
    clean_name = clean_device_name(device_name)
    path = os.path.abspath(os.path.join(UPLOAD_FOLDER, clean_name))
    upload_root = os.path.abspath(UPLOAD_FOLDER)

    if path != upload_root and not path.startswith(upload_root + os.sep):
        return None

    return path


def storage_path_for_device(device):
    if device == ROOT_DEVICE:
        return UPLOAD_FOLDER

    return device_path(clean_device_name(device))


def is_preview_image(filename):
    _, extension = os.path.splitext(filename.lower())
    return extension in IMAGE_EXTENSIONS


def file_record(filename):
    return {
        "name": filename,
        "is_image": is_preview_image(filename)
    }


def format_bytes(size):
    size = float(size)

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"

        size /= 1024


def storage_status():
    usage = shutil.disk_usage(UPLOAD_FOLDER)
    used = usage.total - usage.free
    used_percent = round((used / usage.total) * 100, 1) if usage.total else 0

    return {
        "total": format_bytes(usage.total),
        "used": format_bytes(used),
        "free": format_bytes(usage.free),
        "used_percent": used_percent
    }


def storage_groups():
    groups = []
    root_files = []

    for item in sorted(os.listdir(UPLOAD_FOLDER)):
        item_path = os.path.join(UPLOAD_FOLDER, item)

        if os.path.isdir(item_path):
            filenames = sorted(
                filename
                for filename in os.listdir(item_path)
                if os.path.isfile(os.path.join(item_path, filename))
            )

            if filenames:
                groups.append({
                    "device": item,
                    "label": item.replace("_", " "),
                    "files": [file_record(filename) for filename in filenames]
                })

        elif os.path.isfile(item_path):
            root_files.append(item)

    if root_files:
        groups.insert(0, {
            "device": ROOT_DEVICE,
            "label": "Unsorted",
            "files": [file_record(filename) for filename in root_files]
        })

    return groups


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

    return render_template(
        "minerva.html",
        storage_groups=storage_groups(),
        storage=storage_status(),
        device_name=current_device_name(),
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

    return render_template(
        "minerva.html",
        storage_groups=storage_groups(),
        storage=storage_status(),
        device_name=current_device_name(),
        reply=reply,
        user_msg=user_msg
    )


@app.route("/upload", methods=["POST"])
def upload():

    if not auth_required():
        return redirect("/login")

    device_name = clean_device_name(request.form.get("device_name") or current_device_name())
    session["device_name"] = device_name

    upload_device_path = device_path(device_name)

    if not upload_device_path:
        return redirect("/")

    os.makedirs(upload_device_path, exist_ok=True)

    files = request.files.getlist("files") or request.files.getlist("file")

    if not files:
        return redirect("/")

    for file in files:

        if not file or not file.filename:
            continue

        filename = secure_filename(file.filename)

        if not filename:
            continue

        path = os.path.join(upload_device_path, filename)

        with open(path, "wb") as f:

            while True:

                chunk = file.stream.read(1024 * 1024)

                if not chunk:
                    break

                f.write(chunk)

    return redirect("/")


@app.route("/preview/<device>/<name>")
def preview(device, name):

    if not auth_required():
        return redirect("/login")

    filename = secure_filename(name)

    if not filename or not is_preview_image(filename):
        abort(404)

    folder = storage_path_for_device(device)

    if not folder:
        abort(404)

    return send_from_directory(folder, filename)


#download (kinda confusing but got it done ig )

@app.route("/download/<device>/<name>")
def download(device, name):

    if not auth_required():
        return redirect("/login")

    filename = secure_filename(name)

    if not filename:
        return redirect("/")

    path = storage_path_for_device(device)

    if not path:
        return redirect("/")

    return send_from_directory(path, filename, as_attachment=True)


#delete

@app.route("/delete/<device>/<name>")
def delete(device, name):

    if not auth_required():
        return redirect("/login")

    filename = secure_filename(name)

    if not filename:
        return redirect("/")

    folder = storage_path_for_device(device)

    if not folder:
        return redirect("/")

    path = os.path.join(folder, filename)

    if os.path.exists(path):
        os.remove(path)

    return redirect("/")


#start

if __name__ == "__main__":

    print("[MINERVA] Online")

    if PASSWORD == "change-this-password":
        print("[MINERVA WARNING] Change MINERVA_PASSWORD in .env before relying on this server.")

    app.run(host=MINERVA_HOST, port=MINERVA_PORT)
