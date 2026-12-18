#!/usr/bin/env python3
"""List every video on a YouTube channel or playlist into videos.json.

Downloads nothing. Safe to rerun: existing entries keep their keep/reason
fields. A video that was not there on an earlier scan is marked "new": true,
and stays marked until it gets a keep decision (keep: true or false).

It records the channel name (and the playlist title, for a playlist) in
videos.json, so nothing else has to ask YouTube for it.

Usage:
  list_channel.py "<channel link, @handle or playlist link>" "<folder>"
                  [--name-folder] [--no-shorts] [--no-streams]

--name-folder  treat <folder> as the parent and scan into
               <folder>/<playlist title or channel name>/. Use it on a first
               scan, when the name is not known yet. The folder used is printed.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

from _common import fmt_time, load_index, save_index, ytdlp


def normalize(source):
    s = source.strip()
    if s.startswith("@"):
        s = "https://www.youtube.com/" + s
    if not s.startswith("http"):
        s = "https://" + s
    return s.rstrip("/")


def targets(url, shorts, streams):
    if "list=" in url or "/playlist" in url or "watch?v=" in url:
        return [("video", url)]
    base = re.sub(r"/(videos|shorts|streams|featured|playlists)$", "", url)
    out = [("video", base + "/videos")]
    if shorts:
        out.append(("short", base + "/shorts"))
    if streams:
        out.append(("live", base + "/streams"))
    return out


def slug(name):
    """A folder-safe version of a channel or playlist name."""
    out = re.sub(r"[^\w]+", "-", name, flags=re.UNICODE).strip("-_")
    return out[:60].rstrip("-_") or "source"


def is_playlist(url):
    return "list=" in url or "/playlist" in url


def entry_date(e):
    if e.get("upload_date"):
        d = e["upload_date"]
        return f"{d[:4]}-{d[4:6]}-{d[6:8]}"
    if e.get("timestamp"):
        return datetime.datetime.fromtimestamp(
            e["timestamp"], datetime.timezone.utc
        ).strftime("%Y-%m-%d")
    return ""


def list_tab(url):
    cmd = ytdlp() + [
        "--flat-playlist", "--dump-json", "--ignore-errors",
        "--extractor-args", "youtubetab:approximate_date",
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    entries = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return entries, proc.stderr.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source")
    ap.add_argument("folder")
    ap.add_argument("--name-folder", action="store_true")
    ap.add_argument("--no-shorts", action="store_true")
    ap.add_argument("--no-streams", action="store_true")
    args = ap.parse_args()

    url = normalize(args.source)
    tabs = []
    for kind, tab in targets(url, not args.no_shorts, not args.no_streams):
        entries, err = list_tab(tab)
        tabs.append((kind, entries, err))

    # The names come back with the listing itself.
    channel = playlist_title = ""
    for _, entries, _ in tabs:
        for e in entries:
            channel = channel or e.get("playlist_channel") or e.get("playlist_uploader") \
                or e.get("channel") or e.get("uploader") or ""
            if is_playlist(url):
                playlist_title = playlist_title or e.get("playlist_title") or ""
        if channel:
            break
    name = playlist_title or channel
    folder = args.folder
    if args.name_folder:
        folder = os.path.join(args.folder, slug(name) if name else "source")

    index = load_index(folder)
    first_run = not index["videos"]
    by_id = {v["id"]: v for v in index["videos"]}
    index["source"] = url
    index["source_kind"] = "playlist" if is_playlist(url) else "channel"
    if channel:
        index["channel"] = channel
    if playlist_title:
        index["playlist_title"] = playlist_title
    today = datetime.date.today().isoformat()
    index["last_scan"] = today

    # "new" means: found on a later scan and not yet decided on.
    for v in index["videos"]:
        if "keep" in v:
            v.pop("new", None)

    found, added = 0, 0
    for kind, entries, err in tabs:
        if not entries:
            last = err.splitlines()[-1] if err else "no videos listed"
            print(f"  {kind:5}  nothing found ({last})", file=sys.stderr)
            continue
        for e in entries:
            vid = e.get("id")
            if not vid:
                continue
            found += 1
            dur = e.get("duration") or 0
            fresh = {
                "id": vid,
                "title": e.get("title") or "",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "kind": kind,
                "duration_s": int(dur),
                "length": fmt_time(dur) if dur else "",
                "date": entry_date(e),
                "date_approx": True,
                "description": (e.get("description") or "")[:300],
            }
            if e.get("channel"):
                fresh["channel"] = e["channel"]
            if vid in by_id:
                old = by_id[vid]
                for key in ("title", "description"):
                    if fresh[key]:
                        old[key] = fresh[key]
                if old.get("date_approx", True):
                    for key in ("date", "duration_s", "length"):
                        if fresh[key]:
                            old[key] = fresh[key]
            else:
                fresh["first_seen"] = today
                if not first_run:
                    fresh["new"] = True
                    added += 1
                by_id[vid] = fresh
        print(f"  {kind:5}  {len(entries)} listed")

    index["videos"] = sorted(
        by_id.values(), key=lambda v: v.get("date") or "", reverse=True
    )
    save_index(folder, index)
    if name:
        print(f"Name: {name}" + (f" (channel: {channel})" if playlist_title and channel else ""))
    print(f"Folder: {folder}")
    print(f"{len(index['videos'])} videos in videos.json ({found} seen this run).")
    if not first_run:
        waiting = sum(1 for v in index["videos"] if v.get("new"))
        print(f"{added} new this scan. {waiting} new videos waiting for a keep decision.")
    if found == 0:
        sys.exit("Nothing was listed. Check the link, or update yt-dlp: "
                 'pip install -U "yt-dlp[default,curl-cffi]"')


if __name__ == "__main__":
    main()
