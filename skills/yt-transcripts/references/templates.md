# Templates

## transcripts-spec.md (step 3)

Describe the finished result from the person's side. No file paths beyond the folder, no commands: those go stale.

```
# Transcripts spec: <playlist or channel name>

## Result
<Two or three sentences: what will be in the folder when this is done, and what it is for.>

## What the source holds
<From fit_check.py: videos, typical length, total hours, estimated words, caption type. Any concern raised, and what the person decided about it.>

## Decisions
- Source: <playlist or channel name, and link>
- Purpose: 
- Scope: <relevant only / whole channel / playlist / hand-picked>
- Working on:
  - <project>: <one line>
- Shorts: yes/no. Live streams: yes/no.
- Date range: 
- Caption language: 
- Format: <markers every 20s / every 60s / clean text / both>
- Tidying: <strip sound tags and speaker markers / keep as captioned>
- Names and terms: <none / listed in corrections.txt>

## Done when
- [ ] Every kept video has a transcript, or is listed with the reason it has none
- [ ] The count pulled matches the approved keep list
- [ ] Two transcripts checked by the person against the video
- [ ] <anything specific to this job>

## Out of scope
- <what this job will not do>
```

## tickets.md (step 4)

One work order per chunk of work that can be finished and checked on its own.

```
# Work orders: <playlist or channel name>

## 01: Pull videos 1 to 100
**Delivers:** captions for the first 100 kept videos, saved and counted.
**Blocked by:** None (can start now)
**Status:** ready / in progress / done <date>   (set "in progress" before starting, "done" after)
- [ ] 100 pulled, or each miss recorded with its reason

## 02: Pull videos 101 to 180
**Blocked by:** 01
...

## 03: Condense and check
**Delivers:** clean text for every pulled video, and a passing check.
**Blocked by:** 01, 02
- [ ] check_transcripts.py reports no errors

## Review notes
Reviewed by: <separate helpers / self-reviewed, because helpers were not available>
<step 6 findings, under "Against the spec" and "Against the standards">

## From the walk-through
<each problem the person found, as its own work order>
```

A small job is two work orders: one pull, one condense-and-check.

## map.md (step 1b)

```
# Map: <name of the effort>

## Destination
<What reaching the end looks like: usually "a spec we both agree on". One or two lines.>

## Notes
<Standing preferences for this effort.>

## Decisions so far
- <question>: <one-line answer> (<date>)

## Open questions (one chat each)
- [ ] <a question that can be stated precisely now>  (blocked by: <another question>, or none)

## Not yet clear
<Things that are coming but can't be phrased as a sharp question yet.>

## Out of scope
- <ruled out of this effort, and why>
```

One open question per chat. Settle it by grilling, by looking something up, or by a quick sample. Record the answer under "Decisions so far", tick it, and move anything that has become clear from "Not yet clear" into "Open questions".

## Retro (step 8)

Look for these, in this order, and propose a fix for each one found:

- **A check that would have caught it.** If a mistake was mechanical (a count off, a file missing, a wrong language), the fix is a check, not a reminder. Say which check and where it would run.
- **A question the grill should have asked.** If the spec was wrong because something was never asked, propose the question.
- **Something slow or wasteful.** A step that took far longer than its worth, or a pull that had to be redone.
- **A rule that did nothing.** A line in `lessons.md` that did not change what happened. Propose removing it.

Write approved lessons to `sources/lessons.md`, one line each, dated, phrased as what to do next time:

```
- <date>: This channel's live streams have no captions. Leave live streams out of the scope question's recommended answer for it.
```

Keep the file short. A long lessons file stops being read.
