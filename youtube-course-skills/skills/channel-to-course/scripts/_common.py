"""Shared helpers. Standard library only.

An identical copy of this file ships in each skill that uses it, because a
skill has to work when installed alone. Change one, change the other.
"""
import json
import os
import re
import shutil
import sys

ID_IN_LINK = re.compile(r"(?:[?&]v=|youtu\.be/|/shorts/|/live/|/embed/)([A-Za-z0-9_-]{11})")


def ytdlp():
    """Return the command that runs yt-dlp, or exit with install help."""
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        import yt_dlp  # noqa: F401
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        sys.exit(
            "yt-dlp is not installed.\n"
            'Install it with:  pip install -U "yt-dlp[default,curl-cffi]"\n'
            "(on a Mac with Homebrew:  brew install yt-dlp)"
        )


def video_id(text):
    """Accept a bare video id or any YouTube link and return the id."""
    text = text.strip()
    m = ID_IN_LINK.search(text)
    return m.group(1) if m else text


def index_path(folder):
    return os.path.join(folder, "videos.json")


def load_index(folder):
    path = index_path(folder)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"source": "", "videos": []}


def save_index(folder, index):
    os.makedirs(folder, exist_ok=True)
    with open(index_path(folder), "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)


def fmt_time(seconds):
    s = int(round(seconds))
    h, rem = divmod(s, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def parse_time(text):
    """'1:02:03' or '2:03' -> seconds."""
    total = 0
    for part in text.strip().split(":"):
        total = total * 60 + int(part)
    return total
