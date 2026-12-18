#!/usr/bin/env python3
"""Condense transcripts into plain text with [m:ss] markers.

Reads everything in transcripts/raw/ and writes transcripts/condensed/<id>.txt.

  .vtt / .srt   caption files. YouTube's auto captions repeat every line two
                or three times; the repeats are removed.
  .txt / .md    pasted transcripts. Times may be on their own line (0:04),
                at the start of a line (0:04 hello), bold (**0:04**), or in
                brackets ([00:00:04]). Text with no times at all is kept and
                marked "Markers: none". A file holding several videos, each
                under a heading (# Title, === Title ===, or "Title: ..."), is
                split into one transcript per video.

Videos that are not yet in videos.json (pasted ones) are added to it.

If the folder holds a corrections.txt, it is applied to every transcript.
One fix per line, "wrong => right"; lines starting with # are ignored:
    jon smyth => John Smith
Matching ignores capitals and only replaces whole words. After editing the
file, rerun with --force.

An identical copy of this file ships in each skill that uses it. Change one,
change the other.

Usage:
  condense_transcript.py "<folder>" [--every 20] [--plain] [--clean] [--no-split] [--force]

--plain     also write transcripts/plain/<id>.txt with no time markers
--clean     strip sound tags inside lines ([music], [applause]) and the >>
            speaker-change markers. Capital letters are left as they are.
--no-split  treat every pasted file as one video, whatever headings it has
Exits 1 if any file produced no usable text.
"""
import argparse
import glob
import html
import os
import re
import sys

from _common import fmt_time, load_index, parse_time, save_index, video_id

TIME = r"(?:\d{1,2}:)?\d{1,2}:\d{2}"
CUE = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,]\d{1,3}\s*-->")
TAG = re.compile(r"<[^>]+>")
NOISE = re.compile(r"^\s*(\[[^\]]*\]\s*)+$")          # [Music], [Applause]
LEAD_TIME = re.compile(
    r"^\s*[\*_\[\(\s]*(" + TIME + r")(?:[.,]\d+)?[\]\)\*_]*\s*(?:(?:-->|[-–—|:])\s*)?(.*)$")
HEADING = re.compile(
    r"^\s*(?:#{1,3}\s+(.+?)\s*#*|={3,}\s*(.+?)\s*={3,}|(?:Title|Video)\s*:\s*(.+?))\s*$",
    re.I)
META = re.compile(r"^\s*\**(Link|URL|Date|Length|Duration)\**\s*:\**\s*(.+?)\s*$", re.I)
BARE_URL = re.compile(r"^\s*<?(https?://\S+?)>?\s*$")
LANG_SUFFIX = re.compile(r"\.[A-Za-z]{2,3}(-[A-Za-z0-9]+)*$")
YT_FILE = re.compile(r"^[A-Za-z0-9_-]{11}\.[A-Za-z]{2,3}(-[A-Za-z0-9]+)*\.vtt$")  # yt-dlp's naming
UNTIMED_WORDS = 120
INLINE_TAG = re.compile(r"\[[^\]\[]{1,30}\]")
SPEAKER_MARK = re.compile(r"(?:^|\s)>>+\s*")
CLEAN = False


def clean(line):
    line = html.unescape(TAG.sub("", line)).replace("\u200b", "")
    if CLEAN:
        line = SPEAKER_MARK.sub(" ", INLINE_TAG.sub(" ", line))
    return re.sub(r"\s+", " ", line).strip()


def load_corrections(folder):
    """corrections.txt -> [(compiled pattern, replacement)]."""
    path = os.path.join(folder, "corrections.txt")
    fixes = []
    if not os.path.exists(path):
        return fixes
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln.startswith("#") or "=>" not in ln:
                continue
            wrong, right = (part.strip() for part in ln.split("=>", 1))
            if wrong:
                fixes.append((re.compile(r"(?<!\w)" + re.escape(wrong) + r"(?!\w)", re.I),
                              right))
    return fixes


def apply_corrections(text, fixes):
    count = 0
    for pattern, right in fixes:
        text, n = pattern.subn(lambda _m, r=right: r, text)
        count += n
    return text, count


def parse_cues(text, srt=False):
    """VTT or SRT -> [(seconds, line)], with rolling repeats removed.

    A cue runs until the next timing line. Blank lines do not end it, because
    YouTube's auto captions put a blank-looking line inside each cue.
    """
    pieces, last, start = [], None, None
    for raw in text.splitlines():
        m = CUE.match(raw.strip())
        if m:
            h, mnt, sec = m.groups()
            start = int(h or 0) * 3600 + int(mnt) * 60 + int(sec)
            continue
        if start is None:
            continue
        line = clean(raw)
        if not line or NOISE.match(line) or line == last:
            continue
        if srt and line.isdigit():      # cue counter before the next timing line
            continue
        pieces.append((start, line))
        last = line
    return pieces


def parse_pasted(lines):
    """Pasted text -> ([(seconds or None, line)], has_times)."""
    pieces, start, has_times = [], None, False
    for raw in lines:
        m = LEAD_TIME.match(raw)
        if m:
            start, has_times = parse_time(m.group(1)), True
            rest = m.group(2)
            again = LEAD_TIME.match(rest)           # "0:04 - 0:10 hello"
            if again:
                rest = again.group(2)
            line = clean(rest.strip("*_ "))
        else:
            line = clean(raw)
            if not line:
                # keep paragraph breaks for text with no times
                pieces.append((start, ""))
                continue
        if line and not NOISE.match(line):
            pieces.append((start, line))
    if has_times:
        pieces = [(t if t is not None else 0, ln) for t, ln in pieces if ln]
    return pieces, has_times


def paragraphs(pieces, every):
    out, para_start, words = [], None, []
    for t, line in pieces:
        if para_start is None or t - para_start >= every:
            if words:
                out.append((para_start, " ".join(words)))
            para_start, words = t, []
        words.append(line)
    if words:
        out.append((para_start, " ".join(words)))
    return out


def untimed_paragraphs(pieces):
    """Group untimed lines into paragraphs: blank lines break, long runs wrap."""
    out, words = [], []
    for _, line in pieces:
        if not line:
            if words:
                out.append((None, " ".join(words)))
                words = []
            continue
        words.extend(line.split())
        while len(words) >= UNTIMED_WORDS * 2:
            out.append((None, " ".join(words[:UNTIMED_WORDS])))
            words = words[UNTIMED_WORDS:]
    if words:
        out.append((None, " ".join(words)))
    return out


def split_sections(text, allow_split):
    """Pasted file -> [(title or None, [lines])]."""
    lines = text.splitlines()
    heads = [(i, next(g for g in HEADING.match(ln).groups() if g))
             for i, ln in enumerate(lines) if HEADING.match(ln)]
    if len(heads) >= 2 and allow_split:
        sections = []
        for n, (i, title) in enumerate(heads):
            end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
            sections.append((title, lines[i + 1:end]))
        return sections
    if heads:
        first_text = next((i for i, ln in enumerate(lines) if ln.strip()), 0)
        i, title = heads[0]
        if i == first_text:
            return [(title, lines[i + 1:])]
    return [(None, lines)]


def take_meta(lines):
    """Pull Link/Date/Length lines out of the top of a section."""
    meta, body, seen_text = {}, [], 0
    for ln in lines:
        if seen_text < 6:
            m = META.match(ln)
            u = BARE_URL.match(ln)
            if m:
                key = m.group(1).lower()
                key = {"url": "link", "duration": "length"}.get(key, key)
                meta[key] = m.group(2).strip("<>* ")
                continue
            if u:
                meta.setdefault("link", u.group(1))
                continue
            if ln.strip():
                seen_text += 1
        body.append(ln)
    return meta, body


def raw_id(path):
    name = os.path.basename(path)
    stem, ext = os.path.splitext(name)
    if ext in (".vtt", ".srt"):
        stem = LANG_SUFFIX.sub("", stem)
    return stem


def caption_sources(raw):
    """One caption file per id, preferring the plain English track."""
    chosen = {}
    for path in sorted(glob.glob(os.path.join(raw, "*"))):
        if not path.endswith((".vtt", ".srt")):
            continue
        vid = raw_id(path)
        rank = 0 if path.endswith((vid + ".en.vtt", vid + ".vtt", vid + ".srt")) else 1
        if vid not in chosen or rank < chosen[vid][0]:
            chosen[vid] = (rank, path)
    return {vid: p for vid, (_, p) in chosen.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--every", type=int, default=20,
                    help="seconds between markers (default 20)")
    ap.add_argument("--plain", action="store_true",
                    help="also write a copy with no time markers")
    ap.add_argument("--clean", action="store_true",
                    help="strip [sound tags] and >> speaker markers")
    ap.add_argument("--no-split", action="store_true")
    ap.add_argument("--force", action="store_true", help="redo existing files")
    args = ap.parse_args()

    global CLEAN
    CLEAN = args.clean
    fixes = load_corrections(args.folder)
    raw = os.path.join(args.folder, "transcripts", "raw")
    out_dir = os.path.join(args.folder, "transcripts", "condensed")
    plain_dir = os.path.join(args.folder, "transcripts", "plain")
    os.makedirs(out_dir, exist_ok=True)
    if args.plain:
        os.makedirs(plain_dir, exist_ok=True)
    index = load_index(args.folder)
    by_id = {v["id"]: v for v in index["videos"]}

    # jobs: (id, title, meta, pieces, has_times, is_caption_file)
    jobs, empty = [], []
    for vid, path in caption_sources(raw).items():
        with open(path, encoding="utf-8", errors="replace") as f:
            pieces = parse_cues(f.read(), path.endswith(".srt"))
        jobs.append((vid, None, {}, pieces, True, True, path))
    for path in sorted(glob.glob(os.path.join(raw, "*"))):
        if not path.endswith((".txt", ".md")):
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            sections = split_sections(f.read(), not args.no_split)
        stem = raw_id(path)
        if len(sections) > 1:
            print(f"Split {os.path.basename(path)} into {len(sections)} videos:")
        for n, (title, lines) in enumerate(sections, 1):
            meta, body = take_meta(lines)
            pieces, has_times = parse_pasted(body)
            vid = stem if len(sections) == 1 else f"{stem}-{n:02d}"
            if meta.get("link") and video_id(meta["link"]) != meta["link"]:
                vid = video_id(meta["link"])
            if len(sections) > 1:
                print(f"  {vid}: {title}")
            jobs.append((vid, title, meta, pieces, has_times, False, path))
    if not jobs:
        sys.exit(f"No transcript files in {raw}")

    done, fixed = 0, 0
    for vid, title, meta, pieces, has_times, is_caption, path in jobs:
        dest = os.path.join(out_dir, vid + ".txt")
        plain_dest = os.path.join(plain_dir, vid + ".txt")
        need_plain = args.plain and not os.path.exists(plain_dest)
        if os.path.exists(dest) and not args.force and not need_plain:
            continue
        paras = paragraphs(pieces, args.every) if has_times else untimed_paragraphs(pieces)
        if not any(p.strip() for _, p in paras):
            empty.append(f"{os.path.basename(path)} ({vid})")
            continue
        if fixes:
            corrected = []
            for t, p in paras:
                p, n = apply_corrections(p, fixes)
                fixed += n
                corrected.append((t, p))
            paras = corrected

        entry = by_id.get(vid)
        if entry is None:
            entry = {"id": vid, "title": title or vid, "keep": True, "source": "pasted"}
            by_id[vid] = entry
            index["videos"].append(entry)
        if title and not entry.get("title"):
            entry["title"] = title
        if meta.get("link") and not entry.get("url"):
            entry["url"] = meta["link"]
        if meta.get("date") and not entry.get("date"):
            entry["date"] = meta["date"]
        if meta.get("length") and not entry.get("duration_s"):
            m = re.search(TIME, meta["length"])
            if m:
                entry["duration_s"] = parse_time(m.group(0))
                entry["length"] = fmt_time(entry["duration_s"])
        if (is_caption and not entry.get("url") and YT_FILE.search(os.path.basename(path))):
            entry["url"] = f"https://www.youtube.com/watch?v={vid}"

        if entry.get("duration_s"):
            length = fmt_time(entry["duration_s"])
        elif has_times:
            length = fmt_time(paras[-1][0]) + " (approx, from the last marker)"
        else:
            length = "unknown"
        words = sum(len(p.split()) for _, p in paras)
        header = [
            f"Title: {entry.get('title', '')}",
            f"Video ID: {vid}",
            f"Link: {entry.get('url') or 'none'}",
            f"Date: {entry.get('date', '')}",
            f"Length: {length}",
            f"Markers: {'yes' if has_times else 'none'}",
            f"Words: {words}",
            "---",
        ]
        body = [f"[{fmt_time(t)}] {p}" if has_times else p for t, p in paras]
        with open(dest, "w", encoding="utf-8") as f:
            f.write("\n".join(header + body) + "\n")
        if args.plain:
            with open(plain_dest, "w", encoding="utf-8") as f:
                f.write((entry.get("title") or vid) + "\n\n"
                        + "\n\n".join(p for _, p in paras) + "\n")
        entry["words"] = words
        entry["condensed"] = True
        entry["markers"] = has_times
        if not is_caption:
            entry.setdefault("transcript", "ok")
        done += 1

    save_index(args.folder, index)
    print(f"Condensed {done} transcripts into {out_dir}")
    if fixes:
        print(f"corrections.txt: {len(fixes)} fixes listed, {fixed} replacements made.")
    if empty:
        for name in empty:
            print(f"ERROR: no usable text in {name}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
