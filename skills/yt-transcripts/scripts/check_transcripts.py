#!/usr/bin/env python3
"""Check the pulled transcripts against the plan in videos.json.

For every video marked keep: true it confirms a condensed transcript exists
and has text, and warns when one looks cut short or oddly thin. Videos with
no captions are listed with the recorded reason.

Usage:
  check_transcripts.py "<folder>"
Exits 1 if a kept video that should have a transcript has none on disk.
"""
import argparse
import os
import re
import sys

from _common import load_index, parse_time

MARKER = re.compile(r"^\[((?:\d+:)?\d{1,2}:\d{2})\]", re.M)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    args = ap.parse_args()

    index = load_index(args.folder)
    kept = [v for v in index["videos"] if v.get("keep") is True]
    if not kept:
        sys.exit("No videos marked keep: true in videos.json")
    cdir = os.path.join(args.folder, "transcripts", "condensed")

    errors, warnings, missing, waiting, ok, words = [], [], [], [], 0, 0
    for v in kept:
        name = v.get("title") or v["id"]
        status = v.get("transcript")
        if status == "none":
            missing.append(f"{name} ({v.get('transcript_note', 'no captions')})")
            continue
        path = os.path.join(cdir, v["id"] + ".txt")
        if not os.path.exists(path):
            if status == "ok":
                errors.append(f"{name}: pulled but not condensed. Run condense_transcript.py")
            else:
                waiting.append(name)
            continue
        with open(path, encoding="utf-8") as f:
            head, _, body = f.read().partition("\n---\n")
        count = len(body.split())
        if count == 0:
            errors.append(f"{name}: transcript is empty")
            continue
        ok += 1
        words += count
        marks = [parse_time(m) for m in MARKER.findall(body)]
        dur = v.get("duration_s") or 0
        if marks and dur:
            if marks[0] > 90:
                warnings.append(f"{name}: first words at {marks[0]}s. Check the opening.")
            if dur > 120 and marks[-1] < dur * 0.7:
                warnings.append(f"{name}: text stops at {marks[-1]}s of {dur}s. "
                                "Captions may be cut short.")
            per_min = count / (dur / 60)
            if per_min < 25:
                warnings.append(f"{name}: only {per_min:.0f} words a minute. "
                                "Mostly music or silence?")
        lines = [ln.split("] ", 1)[-1] for ln in body.splitlines() if ln.strip()]
        repeats = sum(1 for a, b in zip(lines, lines[1:]) if a == b)
        if repeats:
            warnings.append(f"{name}: {repeats} repeated lines. Rerun condense with --force.")

    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:  ", e)
    print(f"\nPlanned {len(kept)}. Ready {ok}. No captions {len(missing)}. "
          f"Not pulled yet {len(waiting)}. Total words {words:,}.")
    for line in missing:
        print(f"  no captions: {line}")
    for name in waiting[:20]:
        print(f"  not pulled yet: {name}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
