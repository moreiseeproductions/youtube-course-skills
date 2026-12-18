#!/usr/bin/env python3
"""Check card documents and course documents against the transcripts.

Cards (cards/*.md):
  - every card has its required fields (a shorter list for Shorts)
  - its Video ID has a condensed transcript, and its Length matches
  - every time in a clip field (Worth watching, The ideas, Best clip) is a
    real [m:ss] marker in that video's transcript, or the video's length
  - "The idea" is three sentences or fewer (warning)
  - no card number is used twice
  - every planned video in a finished batch has a card
Course documents (playbook.md, rules-to-approve.md, build-list.md,
course-outline.md):
  - every card number cited exists: "card 4.2", "Cards: 4.2, 5.1", "(4.2, 5.1)"
  - every "Best clip" names a card, and its times are markers in that video
Outside sources (sources.md, if the course uses any):
  - every [S3]-style citation in the cards and course documents is logged
  - every logged source has a link and a "Checked:" date

Also writes two generated files, so later steps can read a short summary
instead of every card:
  cards-index.md       one line per card
  synthesis-input.md   the index plus each batch document's ending sections

Usage:
  check_cards.py "<course folder>"
Exits 1 if there are errors.
"""
import argparse
import glob
import os
import re
import sys

from _common import load_index, parse_time

NUM = r"\d{1,2}\.\d{1,2}"
LIST = NUM + r"(?:\s*(?:,|;|and|&|to|–|-)\s*" + NUM + r")*"
CARD_HEAD = re.compile(
    r"^#{2,4}\s*Card\s+(" + NUM + r")(\s*\(Short\))?\s*[:.\-–]?\s*(.*)$", re.M | re.I)
OTHER_HEAD = re.compile(r"^#{1,6}\s+(?!Card\s+\d)", re.M | re.I)
LABEL = re.compile(r"^\*\*([^*\n]+?):?\*\*:?[ \t]*", re.M)
STAMP = re.compile(r"(?<![\d:.])((?:\d{1,2}:)?\d{1,2}:\d{2})(?![\d:])(?!\s*(?:[ap]\.?m\b))", re.I)
MARKER = re.compile(r"^\[((?:\d+:)?\d{1,2}:\d{2})\]", re.M)
CITE_WORD = re.compile(r"\b[Cc]ards?\b\s*:?\s*(" + LIST + ")")
CITE_PAREN = re.compile(r"\(\s*(?:[Cc]ards?\s*:?\s*)?(" + LIST + r")\s*\)")
CITE_CELL = re.compile(r"\|\s*(" + LIST + r")\s*(?=\|)")
SOURCE_CITE = re.compile(r"\[S(\d+)\]")
SOURCE_HEAD = re.compile(r"^#{2,4}\s*S(\d+)\b.*$", re.M)
DOCS = ("playbook.md", "rules-to-approve.md", "build-list.md", "course-outline.md")
CLIP_FIELDS = ("worth watching", "the ideas", "best clip")
REQUIRED = ["Video ID", "Date", "Link", "Length", "Status", "What to do", "Who does it",
            "Rule candidates", "Skill candidate", "Could become", "Applies to",
            "Solves", "Beyond", "Worth watching", "Overlaps with"]
REQUIRED_SHORT = ["Video ID", "Date", "Link", "Length", "What to do", "Applies to", "Solves"]


def fields_of(body):
    """Card body -> {lowercased label: text up to the next label}."""
    out, hits = {}, list(LABEL.finditer(body))
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(body)
        out.setdefault(m.group(1).strip().lower(), body[m.end():end].strip())
    return out


def get(fields, name):
    name = name.lower()
    for label, text in fields.items():
        if label == name or label.startswith(name + " "):
            return text
    return None


class Transcripts:
    def __init__(self, folder):
        self.dir = os.path.join(folder, "transcripts", "condensed")
        self.cache = {}

    def load(self, vid):
        """-> (length seconds or None, exact?, set of marker seconds) or None."""
        if vid not in self.cache:
            path = os.path.join(self.dir, vid + ".txt")
            if not os.path.exists(path):
                self.cache[vid] = None
            else:
                with open(path, encoding="utf-8") as f:
                    head, _, body = f.read().partition("\n---\n")
                m = re.search(r"^Length:\s*(.+)$", head, re.M)
                length, exact = None, False
                if m:
                    t = STAMP.search(m.group(1))
                    if t:
                        length, exact = parse_time(t.group(1)), "approx" not in m.group(1)
                marks = {parse_time(a) for a in MARKER.findall(body)}
                self.cache[vid] = (length, exact, marks)
        return self.cache[vid]


def check_times(text, info, where, errors):
    length, exact, marks = info
    allowed = set(marks)
    if length is not None:
        allowed.add(length)
    for stamp in STAMP.findall(text):
        if not marks:
            errors.append(f"{where}: {stamp} cited, but this transcript has no time markers")
            continue
        t = parse_time(stamp)
        if t > max(allowed):
            errors.append(f"{where}: {stamp} is past the end of the video")
        elif t not in allowed:
            errors.append(f"{where}: {stamp} is not a marker in the transcript")


def first_sentence(text):
    text = " ".join(text.split())
    return re.split(r"(?<=[.!?])\s+", text)[0][:160] if text else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    args = ap.parse_args()

    errors, warnings = [], []
    cards = {}            # number -> dict(file, vid, title, idea)
    endings = []          # (file name, ending text)
    transcripts = Transcripts(args.folder)
    files = sorted(glob.glob(os.path.join(args.folder, "cards", "*.md")))
    if not files:
        sys.exit("No card documents in cards/")

    for path in files:
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        heads = list(CARD_HEAD.finditer(text))
        if not heads:
            warnings.append(f"{name}: no '## Card N.N' headings found")
            continue
        last_end = heads[-1].end()
        tail = OTHER_HEAD.search(text, last_end)
        if tail:
            endings.append((name, text[tail.start():].strip()))
        else:
            warnings.append(f"{name}: no ending sections after the last card "
                            "(takeaways, rule candidates, glossary). They must be headings.")

        for i, h in enumerate(heads):
            num, is_short, title = h.group(1), bool(h.group(2)), h.group(3).strip()
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            body = text[h.end():end]
            cut = OTHER_HEAD.search(body)
            if cut:
                body = body[:cut.start()]
            where = f"{name} card {num}"
            if num in cards:
                errors.append(f"{where}: number already used in {cards[num]['file']}")
                continue
            fields = fields_of(body)
            idea = get(fields, "The idea") or get(fields, "The ideas") or ""
            vid_text = get(fields, "Video ID") or ""
            vid = vid_text.split()[0].strip("`") if vid_text.split() else ""
            cards[num] = {"file": name, "vid": vid, "title": title,
                          "idea": first_sentence(idea)}

            needed = REQUIRED_SHORT if is_short else REQUIRED
            lost = [f for f in needed if not get(fields, f)]
            if not idea:
                lost.append("The idea")
            if lost:
                errors.append(f"{where}: missing or empty: {', '.join(lost)}")
            if not vid:
                continue
            info = transcripts.load(vid)
            if info is None:
                errors.append(f"{where}: no condensed transcript for {vid}")
                continue
            length, exact, marks = info

            card_len = get(fields, "Length")
            if card_len and length is not None and exact:
                m = STAMP.search(card_len)
                if not m or abs(parse_time(m.group(1)) - length) > 2:
                    errors.append(f"{where}: Length {card_len} does not match the transcript")
            for label, value in fields.items():
                if label in ("length", "date", "video id", "link"):
                    continue
                if label.startswith(CLIP_FIELDS):
                    check_times(value, info, where, errors)
                else:
                    allowed = marks | ({length} if length is not None else set())
                    for stamp in STAMP.findall(value):
                        if parse_time(stamp) not in allowed:
                            warnings.append(
                                f"{where}: {stamp} under '{label}' is not a transcript "
                                "marker. If it is a video time, fix it.")
            if get(fields, "The idea"):
                count = len([s for s in re.split(r"(?<=[.!?])\s+", get(fields, "The idea"))
                             if s.strip()])
                if count > 3:
                    warnings.append(f"{where}: The idea has {count} sentences (limit 3)")

    # every planned video in a finished batch has a card
    index = load_index(args.folder)
    carded = {c["vid"] for c in cards.values()}
    done_batches = set()
    for path in files:
        m = re.match(r"batch-(\d+)", os.path.basename(path))
        if m:
            done_batches.add(int(m.group(1)))
    waiting = 0
    for v in index.get("videos", []):
        if v.get("keep") is not True or v.get("transcript") == "none":
            continue
        if v["id"] in carded:
            continue
        batch = v.get("batch")
        if batch is not None and str(batch).isdigit() and int(batch) in done_batches:
            errors.append(f"batch {batch}: planned video has no card: "
                          f"{v.get('title') or v['id']}")
        elif v.get("condensed"):
            waiting += 1

    # course documents
    for doc in DOCS:
        path = os.path.join(args.folder, doc)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        for n, line in enumerate(lines, 1):
            cited, unsure = [], set()
            for pattern in (CITE_WORD, CITE_PAREN, CITE_CELL):
                for group in pattern.findall(line):
                    nums = re.findall(NUM, group)
                    # a lone "(2.5)" may be a version number, not a citation
                    if pattern is CITE_PAREN and len(nums) == 1:
                        unsure.add(nums[0])
                    cited += nums
            cited = list(dict.fromkeys(cited))
            sure = set()
            for pattern in (CITE_WORD, CITE_CELL):
                for group in pattern.findall(line):
                    sure.update(re.findall(NUM, group))
            for num in cited:
                if num in cards:
                    continue
                if num in unsure and num not in sure:
                    warnings.append(f"{doc} line {n}: ({num}) is not a card. If it is a "
                                    "version number, write it as v" + num)
                else:
                    errors.append(f"{doc} line {n}: cites card {num}, which does not exist")
            if re.search(r"best clip", line, re.I) and STAMP.search(line):
                real = [c for c in cited if c in cards]
                if not cited:
                    errors.append(f"{doc} line {n}: Best clip has times but no card number")
                elif len(real) == 1 and cards[real[0]]["vid"]:
                    info = transcripts.load(cards[real[0]]["vid"])
                    if info:
                        clip = line[re.search(r"best clip", line, re.I).end():]
                        check_times(clip, info, f"{doc} line {n} (card {real[0]})", errors)

    # outside sources
    logged, src_path = {}, os.path.join(args.folder, "sources.md")
    if os.path.exists(src_path):
        with open(src_path, encoding="utf-8") as f:
            stext = f.read()
        heads = list(SOURCE_HEAD.finditer(stext))
        for i, h in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(stext)
            body = stext[h.end():end]
            sid = "S" + h.group(1)
            if sid in logged:
                errors.append(f"sources.md: {sid} is listed twice")
            logged[sid] = body
            if not re.search(r"https?://\S+", body):
                errors.append(f"sources.md: {sid} has no link")
            if not re.search(r"Checked:\s*\d{4}-\d{2}-\d{2}", body):
                errors.append(f"sources.md: {sid} has no 'Checked: YYYY-MM-DD' date")
    used = set()
    cite_files = files + [os.path.join(args.folder, d) for d in DOCS]
    for path in cite_files:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                for num in SOURCE_CITE.findall(line):
                    sid = "S" + num
                    used.add(sid)
                    if sid not in logged:
                        errors.append(f"{os.path.basename(path)} line {n}: cites [{sid}], "
                                      "which is not in sources.md")
    for sid in sorted(set(logged) - used, key=lambda s: int(s[1:])):
        warnings.append(f"sources.md: {sid} is logged but nothing cites it")

    # generated summaries
    def order(num):
        a, b = num.split(".")
        return int(a), int(b)
    rows = ["# Cards index", "",
            "Generated by check_cards.py. Do not edit; rerun the script.", "",
            "| Card | Title | Video ID | The idea (first sentence) | File |",
            "|---|---|---|---|---|"]
    for num in sorted(cards, key=order):
        c = cards[num]
        cell = lambda s: s.replace("|", "/")
        rows.append(f"| {num} | {cell(c['title'])} | {c['vid']} | {cell(c['idea'])} "
                    f"| {c['file']} |")
    with open(os.path.join(args.folder, "cards-index.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(rows) + "\n")
    parts = ["\n".join(rows), ""]
    for name, ending in endings:
        parts += [f"\n---\n\n# Endings of {name}\n", ending]
    with open(os.path.join(args.folder, "synthesis-input.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")

    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:  ", e)
    print(f"\n{len(cards)} cards checked. {len(errors)} errors, {len(warnings)} warnings."
          + (f" {waiting} planned videos not carded yet." if waiting else ""))
    print("Wrote cards-index.md and synthesis-input.md")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
