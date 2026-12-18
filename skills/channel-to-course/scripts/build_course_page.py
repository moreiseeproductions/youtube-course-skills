#!/usr/bin/env python3
"""Build course.html from course-outline.md.

One self-contained HTML file (no internet needed, nothing is published) that
shows the course outline: where the learner is, a progress bar, each module
and lesson, the fixes table and the glossary. Lessons listed on the outline's
"Done:" line are ticked. "Best clip" lines become links that open the video
at the right moment, when the card's video has a link.

The outline is the single record of progress. This page is a view of it, so
rebuild it whenever the outline changes. Never edit course.html by hand.

Usage:
  build_course_page.py "<course folder>"
"""
import argparse
import html
import os
import re
import sys

from _common import load_index, parse_time, video_id

HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LESSON = re.compile(r"^([AB]\d+)[.:)]\s*(.*)$")
FIELD = re.compile(r"^\**([A-Z][A-Za-z' ]{2,30})\**:\**\s+(.+)$")
BULLET = re.compile(r"^\s*[-*]\s+(.*)$")
NUMBERED = re.compile(r"^\s*\d+[.)]\s+(.*)$")
TIME = re.compile(r"(?<![\d:.])((?:\d{1,2}:)?\d{1,2}:\d{2})(?![\d:])")
CARD = re.compile(r"\b[Cc]ard\s+(\d{1,2}\.\d{1,2})")
DONE = re.compile(r"^\s*[-*]?\s*\**Done\**\s*:\s*(.*)$", re.I)

CSS = """
:root{--bg:#fbfaf7;--fg:#1f2328;--muted:#667085;--line:#e4e2dc;--card:#fff;
--accent:#2f6f5e;--soft:#eaf3ef}
@media (prefers-color-scheme:dark){:root{--bg:#16181b;--fg:#e8e6e1;--muted:#9aa3ad;
--line:#2c3036;--card:#1d2024;--accent:#7cc4ae;--soft:#1f2b28}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:820px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.9rem;line-height:1.2;margin:0 0 4px}
h2{font-size:1.25rem;margin:40px 0 12px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:1.02rem;margin:26px 0 8px;color:var(--accent);letter-spacing:.01em}
h4,h5,h6{font-size:1rem;margin:18px 0 6px}
p{margin:8px 0}a{color:var(--accent)}
.sub{color:var(--muted);margin:0 0 20px}
.bar{height:10px;background:var(--line);border-radius:6px;overflow:hidden;margin:6px 0 4px}
.bar span{display:block;height:100%;background:var(--accent)}
.where{background:var(--soft);border-radius:10px;padding:14px 18px;margin:18px 0}
.where h2{border:0;margin:0 0 6px;padding:0;font-size:1.05rem}
.where ul{margin:0;padding-left:20px}
details{background:var(--card);border:1px solid var(--line);border-radius:10px;
margin:10px 0;padding:0 16px}
summary{cursor:pointer;padding:12px 0;font-weight:600;list-style:none;display:flex;
gap:10px;align-items:baseline}
summary::-webkit-details-marker{display:none}
.tick{flex:none;width:18px;height:18px;border:2px solid var(--muted);border-radius:50%;
display:inline-block;position:relative;top:3px}
.done .tick{background:var(--accent);border-color:var(--accent)}
.done .tick::after{content:"";position:absolute;left:4px;top:1px;width:4px;height:8px;
border:solid var(--bg);border-width:0 2px 2px 0;transform:rotate(45deg)}
.id{color:var(--muted);font-weight:500;flex:none}
.body{padding:0 0 14px;border-top:1px solid var(--line)}
.field{margin:10px 0}.label{display:block;font-size:.78rem;text-transform:uppercase;
letter-spacing:.06em;color:var(--muted)}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:.94rem}
th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}
th{background:var(--soft)}
.scroll{overflow-x:auto}
code{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:.92em}
footer{color:var(--muted);font-size:.85rem;margin-top:48px}
"""


def inline(text):
    """Escape, then apply a small safe subset of Markdown."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                 lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', out)
    out = re.sub(r'(?<![">])(https?://[^\s<)]+)',
                 lambda m: f'<a href="{html.escape(m.group(1))}">{m.group(1)}</a>', out)
    return out


def card_links(folder):
    """card number -> link to its video, from cards-index.md and videos.json."""
    links = {}
    path = os.path.join(folder, "cards-index.md")
    if not os.path.exists(path):
        return links
    urls = {v["id"]: v.get("url", "") for v in load_index(folder).get("videos", [])}
    with open(path, encoding="utf-8") as f:
        for line in f:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and re.fullmatch(r"\d{1,2}\.\d{1,2}", cells[0]):
                links[cells[0]] = urls.get(cells[2], "")
    return links


def clip_link(text, links):
    """Turn the first time on a Best clip line into a link at that moment."""
    card, t = CARD.search(text), TIME.search(text)
    rendered = inline(text)
    if not (card and t):
        return rendered
    url = links.get(card.group(1), "")
    if not url:
        return rendered
    vid = video_id(url)
    if vid != url:                                   # a YouTube link
        href = f"https://youtu.be/{vid}?t={parse_time(t.group(1))}"
        note = "opens at " + t.group(1)
    else:
        href, note = url, "open the video"
    return f'{rendered} <a href="{html.escape(href)}">({note})</a>'


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c or "-") for c in r)]
    if not cells:
        return ""
    out = ['<div class="scroll"><table><thead><tr>']
    out += [f"<th>{inline(c)}</th>" for c in cells[0]]
    out.append("</tr></thead><tbody>")
    for r in cells[1:]:
        out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def build(folder):
    path = os.path.join(folder, "course-outline.md")
    if not os.path.exists(path):
        sys.exit("No course-outline.md in this folder. Build the outline first.")
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    links = card_links(folder)

    done = set()
    for ln in lines:
        m = DONE.match(ln)
        if m:
            done.update(re.findall(r"\b[AB]\d+\b", m.group(1)))
    lesson_ids = [LESSON.match(HEAD.match(ln).group(2)).group(1) for ln in lines
                  if HEAD.match(ln) and LESSON.match(HEAD.match(ln).group(2))]
    total = len(lesson_ids)
    finished = sum(1 for i in lesson_ids if i in done)

    title, out, i = "Course", [], 0
    open_lesson = None        # heading level of the open <details>
    in_where = False
    listing = None            # "ul" or "ol"

    def close_list():
        nonlocal listing
        if listing:
            out.append(f"</{listing}>")
            listing = None

    def close_lesson():
        nonlocal open_lesson
        close_list()
        if open_lesson is not None:
            out.append("</div></details>")
            open_lesson = None

    def close_where():
        nonlocal in_where
        close_list()
        if in_where:
            out.append("</div>")
            in_where = False

    while i < len(lines):
        ln = lines[i]
        h = HEAD.match(ln)
        if h:
            level, text = len(h.group(1)), h.group(2)
            lesson = LESSON.match(text)
            if open_lesson is not None and (lesson or level <= open_lesson):
                close_lesson()
            if not lesson:
                close_lesson()
                close_where()
            close_list()
            if level == 1:
                title = text
            elif lesson:
                lid, name = lesson.groups()
                cls = ' class="done"' if lid in done else ""
                out.append(f"<details{cls}><summary><span class=\"tick\"></span>"
                           f"<span class=\"id\">{lid}</span><span>{inline(name)}</span>"
                           f"</summary><div class=\"body\">")
                open_lesson = level
            elif text.lower().startswith("where i am"):
                out.append(f'<div class="where"><h2>{inline(text)}</h2>')
                in_where = True
            else:
                tag = "h2" if level == 2 else "h3" if level == 3 else "h4"
                out.append(f"<{tag}>{inline(text)}</{tag}>")
            i += 1
            continue
        if ln.strip().startswith("|"):
            close_list()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
            continue
        if not ln.strip():
            close_list()
            i += 1
            continue
        b, n = BULLET.match(ln), NUMBERED.match(ln)
        field = FIELD.match(ln.strip()) if open_lesson is not None and not b else None
        if field:
            close_list()
            label, value = field.groups()
            body = clip_link(value, links) if label.lower().startswith("best clip") \
                else inline(value)
            out.append(f'<div class="field"><span class="label">{html.escape(label)}</span>'
                       f"{body}</div>")
        elif b or n:
            kind = "ul" if b else "ol"
            if listing != kind:
                close_list()
                out.append(f"<{kind}>")
                listing = kind
            out.append(f"<li>{inline((b or n).group(1))}</li>")
        else:
            close_list()
            out.append(f"<p>{inline(ln.strip())}</p>")
        i += 1
    close_lesson()
    close_where()

    pct = round(100 * finished / total) if total else 0
    page = (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body><main>"
        f"<h1>{inline(title)}</h1>"
        f"<p class=\"sub\">{finished} of {total} lessons done</p>"
        f"<div class=\"bar\"><span style=\"width:{pct}%\"></span></div>"
        + "\n".join(out)
        + "<footer>Built from course-outline.md. Lessons are taken by conversation; "
          "this page shows the plan and your progress.</footer></main></body></html>\n"
    )
    dest = os.path.join(folder, "course.html")
    with open(dest, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Wrote {dest}: {total} lessons, {finished} done.")
    if total == 0:
        print("warning: no lesson headings found. A lesson heading looks like "
              "'#### A1. <name>'.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    build(ap.parse_args().folder)


if __name__ == "__main__":
    main()
