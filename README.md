# Kemo Seleka Sweet Survey

A local interactive quiz website with a Python server and a memory museum.

## Run it

```powershell
.\run.ps1
```

Open the URL printed in the terminal, usually:

```text
http://127.0.0.1:8000
```

If Python is already installed on your PATH, this also works:

```powershell
python server.py
```

## Add real memories

Put photos or videos in:

```text
assets/memories
```

Supported examples: `.jpg`, `.png`, `.webp`, `.mp4`, `.webm`, `.mov`.
Refresh the museum page and the server will show them automatically.

## WhatsApp replies

After the final answer is submitted, the site opens WhatsApp with all replies filled in for `+267 76580694`.
The sender still needs to tap Send in WhatsApp.
