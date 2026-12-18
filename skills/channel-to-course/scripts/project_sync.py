#!/usr/bin/env python3
"""Move a course between a chat app's project files and a working folder.

A project in a chat app keeps files between chats, but often as one flat
list with no folders. The other scripts expect the course folder layout.
This script converts between the two.

  unpack  Copy the project's files into a working folder, putting each one
          where the course layout expects it. Run at the start of a chat.
  pack    Copy every course document out of the working folder into one flat
          folder, ready to be saved back to the project. Run at the end.

Usage:
  project_sync.py unpack "<folder holding the project's files>" "<working folder>"
  project_sync.py pack "<working folder>" "<folder to fill>"

Transcripts are not packed: they do not change, and they are already in the
project. Files this script cannot place are listed, never guessed at.
"""
import argparse
import os
import re
import shutil
import sys

ROOT_DOCS = {
    "videos.json", "transcripts-spec.md", "course-spec.md", "tickets.md", "map.md",
    "glossary.md", "playbook.md", "rules-to-approve.md", "build-list.md",
    "course-outline.md", "mistake-log.md", "sources.md", "corrections.txt",
    "cards-index.md", "synthesis-input.md", "course.html", "lessons.md",
}
SETUP_DOCS = {"instructions-block.md", "my-habits.md", "applied.md"}
BATCH = re.compile(r"^batch-\d+.*\.md$", re.I)
SKIP_DIRS = {"__pycache__", ".git", "to-save"}


def looks_condensed(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = f.read(600)
    except OSError:
        return False
    return "Video ID:" in head and "\n---" in head


def place(name, path):
    """-> relative destination inside the course folder, or None if unknown."""
    low = name.lower()
    if low in ROOT_DOCS:
        return low
    if low in SETUP_DOCS:
        return os.path.join("setup", low)
    if BATCH.match(low):
        return os.path.join("cards", name)
    if low.endswith((".vtt", ".srt")):
        return os.path.join("transcripts", "raw", name)
    if low.endswith(".txt") and looks_condensed(path):
        return os.path.join("transcripts", "condensed", name)
    return None


def unpack(src, dest):
    if not os.path.isdir(src):
        sys.exit(f"Not a folder: {src}")
    placed, unknown = {}, []
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if name.startswith("."):
                continue
            path = os.path.join(base, name)
            rel = place(name, path)
            if rel is None:
                unknown.append(os.path.relpath(path, src))
                continue
            target = os.path.join(dest, rel)
            if os.path.abspath(target) == os.path.abspath(path):
                continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(path, target)
            kind = rel.split(os.sep)[0] if os.sep in rel else "course documents"
            if rel.startswith(os.path.join("transcripts", "condensed")):
                kind = "condensed transcripts"
            elif rel.startswith(os.path.join("transcripts", "raw")):
                kind = "caption files"
            placed[kind] = placed.get(kind, 0) + 1
    for kind, n in sorted(placed.items()):
        print(f"{n:4}  {kind}")
    if not placed:
        print("Nothing recognised. Are the transcripts and videos.json in the project?")
    if unknown:
        print(f"\nNot placed ({len(unknown)}). If any are pasted transcripts, copy them "
              "into transcripts/raw/ and run condense_transcript.py:")
        for rel in unknown[:40]:
            print(f"  {rel}")


def pack(src, dest):
    if not os.path.isdir(src):
        sys.exit(f"Not a folder: {src}")
    os.makedirs(dest, exist_ok=True)
    names, clashes = {}, []
    wanted = []
    for name in sorted(os.listdir(src)):
        if name.lower() in ROOT_DOCS and os.path.isfile(os.path.join(src, name)):
            wanted.append(os.path.join(src, name))
    for sub in ("cards", "setup"):
        folder = os.path.join(src, sub)
        if os.path.isdir(folder):
            wanted += [os.path.join(folder, n) for n in sorted(os.listdir(folder))
                       if os.path.isfile(os.path.join(folder, n)) and not n.startswith(".")]
    for path in wanted:
        name = os.path.basename(path)
        if name in names:
            clashes.append(name)
            continue
        names[name] = path
        shutil.copy2(path, os.path.join(dest, name))
    print(f"{len(names)} files ready in {dest}:")
    for name in names:
        print(f"  {name}")
    if clashes:
        print("Skipped, same name used twice: " + ", ".join(clashes))
    print("\nSave each of these to the project, replacing any file of the same name.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("action", choices=["unpack", "pack"])
    ap.add_argument("source")
    ap.add_argument("dest")
    args = ap.parse_args()
    (unpack if args.action == "unpack" else pack)(args.source, args.dest)


if __name__ == "__main__":
    main()
