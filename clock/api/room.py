"""Serve the room with the right sky and clock for the current moment in Noida.

Images in a GitHub README cannot run scripts, so both are chosen here on each visit.
"""

import json
import re
import urllib.request
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler

REPO = "https://raw.githubusercontent.com/HalcyonVector/HalcyonVector/main"
NOIDA_OFFSET = timedelta(hours=5, minutes=30)


def read(path):
    """Fetch one text file from the repo."""
    with urllib.request.urlopen(f"{REPO}/{path}", timeout=8) as response:
        return response.read().decode()


def choose_sky(seconds, schedule):
    """Name of the sky for a time given in seconds since midnight."""
    return [name for start, name in schedule if start * 3600 <= seconds][-1]


def set_clock(svg, seconds):
    """Start the clock hands at the given time."""
    return re.sub(r"--now: \d+", f"--now: {seconds}", svg)


class handler(BaseHTTPRequestHandler):  # noqa: N801 (Vercel looks for this exact name)
    def do_GET(self):  # noqa: N802
        local = datetime.now(UTC) + NOIDA_OFFSET
        seconds = local.hour * 3600 + local.minute * 60 + local.second
        sky = choose_sky(seconds, json.loads(read("data/sky.json")))
        body = set_clock(read(f"assets/scene-{sky}.svg"), seconds).encode()
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-store, max-age=0, must-revalidate")
        self.end_headers()
        self.wfile.write(body)
