#!/usr/bin/env python3
"""Pull captions (no video) for the kept videos in videos.json.

Skips videos already pulled, so it is safe to rerun. Fills in each video's
exact date, length and title, and records why a video has no captions.

Usage:
  pull_transcripts.py "<folder>"                   every video with keep: true
  pull_transcripts.py "<folder>" --ids A B         just these (ids or full links)
Options:
  --lang en                        caption language to ask for first
  --fallback "<list>"              asked for only if the first is missing
                                   (default: <lang>-orig, plus en-US,en-GB for en)
  --limit 100                      stop after this many new pulls (one work order)
  --pause 2                        seconds to wait between videos
  --cookies-from-browser chrome    use the person's browser sign-in (ask first)
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time

from _common import fmt_time, load_index, save_index, video_id, ytdlp

BLOCK_SIGNS = ("Sign in to confirm", "HTTP Error 429", "Too Many Requests")
BLOCKED_HELP = (
    "Stopped early because YouTube refused requests. Videos already pulled are "
    "skipped on a rerun.\n"
    "- On your own computer: wait 15 to 30 minutes and rerun.\n"
    "- In a cloud workspace: the block is usually on the workspace's address, so "
    "waiting will not help. Run this on your own computer, or paste transcripts in."
)


def has_captions(raw, vid):
    return bool(glob.glob(os.path.join(raw, glob.escape(vid) + ".*.vtt")))


def why_none(proc, lang, info):
    """Say why there is no transcript, using the track list YouTube sent."""
    if info is not None:
        manual = sorted(info.get("subtitles") or {})
        auto = bool(info.get("automatic_captions"))
        if not manual and not auto:
            return "this video has no captions at all"
        have = []
        if manual:
            have.append("manual: " + ", ".join(manual[:6]))
        if auto:
            have.append("automatic, spoken language: " + (info.get("language") or "unknown"))
        return f"captions exist, but not in '{lang}' ({'; '.join(have)})"
    errors = [ln for ln in proc.stderr.splitlines() if ln.startswith("ERROR")]
    if errors:
        return errors[-1].replace("ERROR: ", "")[:200]
    return "no captions found"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--ids", nargs="*")
    # Exact codes on purpose. A pattern like "en.*" also matches YouTube's
    # auto-translated tracks (en-fr, en-ja, ...), which multiplies the requests
    # per video and gets the run rate-limited within a few videos.
    ap.add_argument("--lang", default="en")
    ap.add_argument("--fallback")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--pause", type=float, default=2.0)
    ap.add_argument("--cookies-from-browser")
    args = ap.parse_args()
    if args.fallback is None:
        args.fallback = f"{args.lang}-orig" + (",en-US,en-GB" if args.lang == "en" else "")

    index = load_index(args.folder)
    by_id = {v["id"]: v for v in index["videos"]}
    if args.ids:
        ids = [video_id(x) for x in args.ids]
        for vid in ids:
            if vid not in by_id:
                by_id[vid] = {"id": vid, "title": "", "keep": True,
                              "url": f"https://www.youtube.com/watch?v={vid}"}
                index["videos"].append(by_id[vid])
    else:
        ids = [v["id"] for v in index["videos"] if v.get("keep") is True]
    if not ids:
        sys.exit("No videos to pull. Mark videos keep: true in videos.json, or pass --ids.")

    raw = os.path.join(args.folder, "transcripts", "raw")
    os.makedirs(raw, exist_ok=True)
    base = ytdlp() + [
        "--skip-download", "--write-subs", "--write-auto-subs",
        "--sub-format", "vtt", "--write-info-json", "--no-playlist",
        "-o", os.path.join(raw, "%(id)s.%(ext)s"),
    ]
    if args.cookies_from_browser:
        base += ["--cookies-from-browser", args.cookies_from_browser]

    pulled, skipped, missing, blocked, left = 0, 0, [], False, 0
    for n, vid in enumerate(ids, 1):
        entry = by_id[vid]
        if has_captions(raw, vid):
            entry["transcript"] = "ok"
            entry.pop("transcript_note", None)
            skipped += 1
            continue
        if args.limit and pulled + len(missing) >= args.limit:
            left += 1
            continue
        url = f"https://www.youtube.com/watch?v={vid}"
        proc = subprocess.run(base + ["--sub-langs", args.lang, url],
                              capture_output=True, text=True)
        is_blocked = any(sign in proc.stderr for sign in BLOCK_SIGNS)
        if not has_captions(raw, vid) and args.fallback and not is_blocked:
            proc = subprocess.run(base + ["--sub-langs", args.fallback, url],
                                  capture_output=True, text=True)
            is_blocked = any(sign in proc.stderr for sign in BLOCK_SIGNS)

        info_path = os.path.join(raw, vid + ".info.json")
        info = None
        if os.path.exists(info_path):
            try:
                with open(info_path, encoding="utf-8") as f:
                    info = json.load(f)
                if info.get("title"):
                    entry["title"] = info["title"]
                if info.get("upload_date"):
                    d = info["upload_date"]
                    entry["date"] = f"{d[:4]}-{d[4:6]}-{d[6:8]}"
                    entry["date_approx"] = False
                if info.get("duration"):
                    entry["duration_s"] = int(info["duration"])
                    entry["length"] = fmt_time(info["duration"])
                if info.get("language"):
                    entry["language"] = info["language"]
                if info.get("channel"):
                    entry["channel"] = info["channel"]
                    index.setdefault("channel", info["channel"])
                manual = info.get("subtitles") or {}
                wanted = [args.lang] + [x for x in args.fallback.split(",") if x]
                entry["captions"] = ("manual" if any(k in manual for k in wanted)
                                     else "auto")
            except (json.JSONDecodeError, OSError):
                pass
            os.remove(info_path)

        name = entry.get("title") or vid
        if has_captions(raw, vid):
            entry["transcript"] = "ok"
            entry.pop("transcript_note", None)
            pulled += 1
            print(f"[{n}/{len(ids)}] ok    {name}")
        elif is_blocked:
            blocked = True
            print(f"[{n}/{len(ids)}] YouTube is refusing requests. Stopping here.",
                  file=sys.stderr)
            break
        else:
            entry["transcript"] = "none"
            entry.pop("captions", None)
            entry["transcript_note"] = why_none(proc, args.lang, info)
            missing.append(f"{name} ({entry['transcript_note']})")
            print(f"[{n}/{len(ids)}] none  {name}")
        save_index(args.folder, index)
        time.sleep(args.pause)

    save_index(args.folder, index)
    print(f"\nPulled {pulled}, already had {skipped}, no captions {len(missing)}.")
    for line in missing:
        print(f"  no captions: {line}")
    if left:
        print(f"{left} left for the next run (--limit {args.limit}).")
    if blocked:
        sys.exit(BLOCKED_HELP)


if __name__ == "__main__":
    main()
