from __future__ import annotations

import json
import mimetypes
import os
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, urlparse


ROOT = Path(__file__).resolve().parent
MEMORY_DIR = ROOT / "assets" / "memories"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov", ".m4v", ".ogg"}


class KemoSurveyHandler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/memories":
            self.send_memory_json()
            return
        super().do_GET()

    def send_memory_json(self) -> None:
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        memories = []

        for path in sorted(MEMORY_DIR.iterdir(), key=lambda item: item.name.lower()):
            if not path.is_file():
                continue

            extension = path.suffix.lower()
            if extension in IMAGE_EXTENSIONS:
                media_type = "image"
            elif extension in VIDEO_EXTENSIONS:
                media_type = "video"
            else:
                continue

            memories.append(
                {
                    "type": media_type,
                    "src": f"/assets/memories/{quote(path.name)}",
                    "title": make_title(path.stem),
                    "mime": mimetypes.guess_type(path.name)[0] or "",
                }
            )

        payload = json.dumps(memories).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: object) -> None:
        print(f"[kemo-survey] {self.address_string()} - {format % args}")


def make_title(name: str) -> str:
    title = re.sub(r"[-_]+", " ", name).strip()
    return title.title() if title else "Memory"


def serve(start_port: int = 8000) -> None:
    os.chdir(ROOT)
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)

    for port in range(start_port, start_port + 40):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), KemoSurveyHandler)
        except OSError:
            continue

        print(f"Kemo survey is running at http://127.0.0.1:{port}", flush=True)
        print("Add photos or videos to assets/memories, then refresh the museum page.", flush=True)
        server.serve_forever()

    raise SystemExit(f"No available port found from {start_port} to {start_port + 39}.")


if __name__ == "__main__":
    requested_port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    serve(requested_port)
