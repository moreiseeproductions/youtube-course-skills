# Templates

## course-spec.md (step 3)

Describe the finished course from the learner's side. This file is also the learner's profile: later steps read "Applies to", "Solves" and "How I learn" from here.

```
# Course spec: <course name>

## Result
<Two or three sentences: what the learner will be able to do, and what they will have in the folder.>

## Source
<name and link, or "pasted transcripts">. <N> videos, <N> words. Newest: <date>.
Field: <the source's subject, in two or three words>
Current truth: <date or version that counts as current, or "does not go out of date">

## Goal
<What the learner should be able to do after the course.>

## Applies to
- <project>: <one line>

## Solves
- <problem>

## How I learn
- <style choices>
- Analogy worlds: <list>
- Lesson style: <the choice from the sample lesson, if one was made>

## Pace
<No schedule / <N> weeks at <N> sessions a week / by <date> at <N> sessions a week>

## Course form
- Lessons by conversation
- <quizzes and flashcards / a practice project per lesson / a course page, if chosen>

## Outside sources
<None / Fact-check only / Fact-check and fill gaps / not available>

## Mistake log
<path, or "started by this course: mistake-log.md">

## Done when
- [ ] Every planned video has a card, and check_cards.py reports no errors
- [ ] The playbook fits on one page and every claim cites its cards
- [ ] Every outside claim cites a source logged in sources.md (if outside sources are used)
- [ ] Both reviews are done and their findings are fixed or ticketed
- [ ] The learner has read two cards and taken lesson A1
- [ ] <anything specific to this learner>

## Out of scope
- <what this course will not cover or do>
```

## tickets.md (step 4)

One work order per piece that fits a single fresh chat and can be checked on its own.

```
# Work orders: <course name>

## 01: Cards, batch 1: <theme>
**Delivers:** cards/batch-1-<theme>.md with one card per video and its ending sections.
**Videos:** <N>, <total words> words
**Blocked by:** None (can start now)
**Status:** ready / in progress / done <date>
- [ ] One card per planned video
- [ ] check_cards.py reports no errors

## 02: Cards, batch 2: <theme>
**Blocked by:** 01
...

## 0N: Synthesis
**Delivers:** playbook.md, rules-to-approve.md, build-list.md
**Blocked by:** every card batch
- [ ] Contradictions settled and stated at the top of the playbook
- [ ] check_cards.py reports no errors

## 0N+1: Course outline
**Delivers:** course-outline.md
**Blocked by:** Synthesis
- [ ] One Track A lesson per core idea, each with a Best clip that cites its card
- [ ] Lessons grouped into modules, with weeks if the spec sets a pace
- [ ] course.html built, if the spec's course form includes a course page
- [ ] check_cards.py reports no errors

## 0N+2: Apply (optional, only if the learner wants it)
**Delivers:** the approved AI rules as a block of project instructions, in the place the learner chose.
**Blocked by:** the walk-through
- [ ] The learner saw the exact text and said yes before anything was written
- [ ] setup/applied.md records what was written and where

## Review notes
### Against the spec
### Against the standards

## From the walk-through
<each problem the learner found, as its own work order>
```

## map.md (step 1b)

```
# Map: <name of the effort>

## Destination
<What reaching the end looks like: usually "a course spec we both agree on". One or two lines.>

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

One open question per chat. Settle it by grilling, by reading the transcripts, or by a sample (step 2). Record the answer under "Decisions so far", tick it, and move anything that has become clear from "Not yet clear" into "Open questions". The test for an open question: can you state it precisely now, even if you can't answer it yet?

## Retro (step 8)

Look for these, in this order, and propose a fix for each one found:

- **A check that would have caught it.** If a mistake was mechanical (a wrong timestamp style, a missing field, a miscount), the fix is a check, not a reminder. Say what the check would test.
- **A question the grill should have asked.** If the spec was wrong because something was never asked, propose the question.
- **A rule for the reviewer.** If the review missed something that took judgement to see, propose the rule the standards review should apply next time.
- **Something slow or wasteful.** A batch that was too large, a document read in full when its summary would do.
- **A rule that did nothing.** A line in `lessons.md` that did not change what happened. Propose removing it.

Write approved lessons to `sources/lessons.md`, one line each, dated, phrased as what to do next time:

```
- <date>: Interviews over an hour produce thin cards at four per batch. Cap long interviews at two per batch.
```

Keep the file short. A long lessons file stops being read.
