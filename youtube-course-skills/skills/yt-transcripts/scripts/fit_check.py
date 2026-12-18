#!/usr/bin/env python3
"""Report whether a channel or playlist has enough material for the purpose.

Reads videos.json (from list_channel.py). If one or more transcripts have
already been pulled and condensed (the connection test does this), it uses
their real words-per-minute and caption type; otherwise it assumes 150 words
a minute and says so.

Counts the kept videos if a keep list exists, else every video of the kinds
asked for.

Usage:
  fit_check.py "<folder>" [--kinds video,short,live]
"""
import argparse
import statistics
import sys

from _common import fmt_time, load_index

ASSUMED_WPM = 150


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--kinds", default="video,short,live")
    args = ap.parse_args()

    index = load_index(args.folder)
    videos = index.get("videos", [])
    if not videos:
        sys.exit("videos.json is empty. Run list_channel.py first.")
    kinds = set(args.kinds.split(","))
    decided = any(v.get("keep") is True for v in videos) and all("keep" in v for v in videos)
    if decided:
        pool = [v for v in videos if v.get("keep") is True]
        basis = "kept videos"
    else:
        pool = [v for v in videos if v.get("kind", "video") in kinds]
        basis = "all listed videos (" + ", ".join(sorted(kinds)) + ")"
    if not pool:
        sys.exit("No videos to measure.")

    lengths = [v["duration_s"] for v in pool if v.get("duration_s")]
    total_s = sum(lengths)
    by_kind = {}
    for v in pool:
        by_kind[v.get("kind", "video")] = by_kind.get(v.get("kind", "video"), 0) + 1

    samples = [v for v in videos
               if v.get("condensed") and v.get("words") and v.get("duration_s")]
    if samples:
        wpm = sum(v["words"] for v in samples) / (sum(v["duration_s"] for v in samples) / 60)
        wpm_note = f"measured on {len(samples)} pulled video(s)"
    else:
        wpm, wpm_note = ASSUMED_WPM, "assumed; no transcript pulled yet"
    est_words = int(wpm * total_s / 60)
    types = sorted({v["captions"] for v in videos if v.get("captions")})
    none = sum(1 for v in videos if v.get("transcript") == "none")

    name = index.get("playlist_title") or index.get("channel") or index.get("source", "")
    print(f"Source: {name}")
    print(f"Measured: {basis}")
    print("Videos: " + str(len(pool)) + " ("
          + ", ".join(f"{n} {k}" for k, n in sorted(by_kind.items())) + ")")
    if lengths:
        print(f"Typical length: {fmt_time(statistics.median(lengths))} "
              f"(shortest {fmt_time(min(lengths))}, longest {fmt_time(max(lengths))})")
        print(f"Total running time: {total_s / 3600:.1f} hours")
    missing_len = len(pool) - len(lengths)
    if missing_len:
        print(f"Length unknown for {missing_len} videos (not counted in the totals).")
    print(f"Words per minute: {wpm:.0f} ({wpm_note})")
    print(f"Estimated total words: about {est_words:,}")
    if lengths:
        print(f"Estimated words per video: about {int(wpm * statistics.median(lengths) / 60):,}")
    print("Captions: " + (", ".join(types) if types else "not known yet"))
    if none:
        print(f"Videos already found to have no captions: {none}")

    flags = []
    if lengths and statistics.median(lengths) < 120:
        flags.append("Most videos are under two minutes. Expect clips and highlights, "
                     "not explanations.")
    if est_words < 10000:
        flags.append(f"About {est_words:,} words in total. That is roughly "
                     f"{max(1, est_words // 250)} pages: thin for a course or deep research.")
    if samples and wpm < 60:
        flags.append("Very few words per minute in the sample. The videos may be mostly "
                     "music, gameplay or silence.")
    if types == ["auto"]:
        flags.append("Captions are automatic. Expect names and special terms to be "
                     "misspelled; a corrections.txt fixes the ones that matter.")
    for f in flags:
        print("NOTE:", f)
    if not flags:
        print("No concerns from the numbers.")


if __name__ == "__main__":
    main()
