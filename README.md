# TARA Home Server

TARA is a personal home server for local file storage and local AI chat.

It is designed for a private PC on your own network. Do not port-forward it or expose it directly to the internet.

## Parts

- `core/` - TARA Core, the Flask API that talks to Ollama.
- `subordinates/minerva/` - Minerva, the browser UI for login, chat, upload, download, and delete.
- `subordinates/apollo/` - Apollo, the SQLite chat log helper.
- `data/` - local database folder, ignored by git except for `.gitkeep`.
- `files_storage/` - local uploaded files folder, ignored by git except for `.gitkeep`.

Uploads are saved into device folders inside `files_storage/`. The upload page supports selecting multiple files at once.

## Fresh Clone Setup

### Linux, macOS, or Git Bash

```bash
git clone <your-repo-url>
cd HOME_SERVER_WITH_LOCAL_AI
./setup.sh
./start.sh
```

### Windows PowerShell

```powershell
git clone <your-repo-url>
cd HOME_SERVER_WITH_LOCAL_AI
.\setup.ps1
.\start.ps1
```

If PowerShell blocks scripts, run this once in the project folder:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Required On The Server PC

- Python 3
- Git
- Ollama installed and available on PATH

The startup script will pull `llama3.2:1b` the first time if the model is missing.

## First Login

On first setup, `.env` is copied from `.env.example`.

Open `.env` and change:

```env
MINERVA_USERNAME=admin
MINERVA_PASSWORD=change-this-password
MINERVA_SECRET_KEY=change-this-long-random-secret
```

Then open:

```text
http://localhost:5000
```

If you want to access it from another device on the same LAN, use the server PC's local IP:

```text
http://SERVER_LOCAL_IP:5000
```

## Privacy Notes

- Uploaded files stay in `files_storage/`.
- Chat logs stay in `data/apollo.db`.
- `.env`, uploaded files, logs, virtual environments, Python caches, and local databases are ignored by git.
- Keep this behind your home router/firewall. Do not expose ports `5000`, `5001`, or `11434` to the public internet.
