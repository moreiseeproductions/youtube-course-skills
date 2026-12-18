# The course

## The form

The learner chose the course form in the grill (see "Course form" in `course-spec.md`). Lessons by conversation are always included. Add quizzes and flashcards, a practice project per lesson, or a course page only if they picked them.

**The course page** is one HTML file, `course.html`, built by a script from the outline:

```
python3 <skill>/scripts/build_course_page.py "<course folder>"
```

It shows where the learner is, a progress bar, every module and lesson, the fixes table and the glossary, with Best clip links that open the video at the right moment. It is a view of `course-outline.md`, not a second copy of the course: do not write a page by hand, and do not put anything on it that is not in the outline. Rebuild it whenever the outline changes. It is a file on the learner's computer; nothing is published.

## Modules and pace

Group Track A's lessons into **modules** of three to five lessons that belong together, each with a short name. Modules exist whether or not there is a schedule.

If the spec sets a pace, one session is one lesson. Work out how many sessions the schedule holds and lay the lessons across the weeks, naming each module's week in its heading. If there are more lessons than sessions, say so and ask the learner to choose: a longer schedule, more sessions a week, or marking some lessons optional. Never drop or merge lessons silently to make a schedule fit. Track B is outside the schedule; it is taken when needed. If a sample lesson was made, follow the "Lesson style" recorded in the spec.

## Two tracks

**Track A. Core method (done first).**
- Lessons follow the playbook's order. Lesson A1 is the whole flow in one picture. Then one lesson per core idea. The last lesson is watching the source run the whole thing start to finish. The number of lessons follows the number of core ideas.
- Every example comes from the source material. The learner's projects come in only at the apply step.

**Track B. Fixes (taken by number, when the learner asks).**
- A reference table built from the learner's mistake log, one row per pattern. Columns: fix, log pattern, cards, best clip, which Track A lesson it builds on.
- A Track B lesson runs the same seven steps and opens with the picture and the source's example. The learner's log comes in at the apply step.

Lessons never open with the learner's mistakes. Leading with the source's example keeps a lesson about the idea, and the learner's own case lands better once the idea is clear.

## The mistake log

`mistake-log.md`, or the learner's own log if they keep one. After each apply step, if the learner got something wrong, add an entry:

```
## <date> · lesson <A3> · pattern: <pattern name>
What I said: "<the learner's own words>"
What was off: <one line>
Card: <the card that covers it>
```

A **pattern** is a named kind of mistake, two to four words. Start with the items in the spec's "Solves" list as the pattern names. If an entry fits none of them, give it a new name and reuse that name whenever the same kind of mistake comes back. A pattern earns a row in the Track B table once it has two entries; one slip is not a pattern.

## Every lesson runs the same seven steps

1. **Picture.** One diagram of the idea.
2. **The idea.** One or two sentences.
3. **How it works and why,** using the source's own example. If an outside check changed something this lesson relies on, add one line: "Outside the videos: ..." with its source number.
4. **Analogy.** One thing the learner can picture, from the analogy worlds in `course-spec.md`.
5. **Say it back.** The learner says it in their own words. Judge one thing first: did they get the main idea? Be honest and direct. "Close" or "not quite" are fine.
   - If yes: say so, name what they nailed, then give the steps and details as the next layer. Never "you missed" or "you were wrong" about details.
   - If no: reframe the main idea a different way and let them try again, with no added details.
   - Big picture first, details second.
6. **Best clip.** A link that opens at the start time, plus the stop time, or "skip the video".
7. **Apply.** Ask about one of the learner's projects (ask, never assume). The learner says how they'd use the idea there. Say honestly what they got right and wrong. If the build list names an installed skill that fits this idea, name it in one line as the tool for that job. Suggest it; do not run it.

## course-outline.md layout

```
# <Course name>

## Where I am
- Left off: <lesson, what they said back, how the apply step went>
- Next: <lesson>
- Done: <lesson ids finished, like A1, A2>
- Tabled: <list>
- Pace: <week N of N, on pace / behind by N sessions; or "no schedule">
- Last checked for new videos: <date>

## Track A

### Module 1 · Week 1: <module name>

#### A1. <name>
Picture: 
The idea: 
How it works and why: 
Analogy: 
Best clip: card <n.n>, <start> to <end>
Apply question: 
Cards: <n.n>, <n.n>

## Track B
| Fix | Log pattern | Cards | Best clip | Builds on |
|---|---|---|---|---|

## Glossary
```

Keep the headings as shown: modules at `###`, lessons at `####` starting with their id and a full stop (`#### A1. <name>`), and each lesson field on its own line as `Label: text`. The course page script reads these. Leave "· Week N" out of a module heading when there is no schedule.

Every "Best clip" line names its card and uses that card's transcript markers for its times, or reads "Best clip: skip the video". The checker rejects a Best clip with times and no card, and times that are not markers in that card's video.

An example of the grain:

> **A2. Agree first, build second.**
> Picture: a timeline where most of the bar is "interview" and only a thin slice is "build".
> The idea: most of the work is the interview. Questions continue until both sides mean the same thing. Say why you want it, not only what.
> The source's example: adding a feature, about 22 minutes of questions boiled down to eight bullet points, after which the build ran almost on its own.
> Analogy: a tailor taking every measurement before cutting the cloth. Cutting is fast. A wrong cut can't be undone.
> Best clip: card 4.2, 20:40 to 22:20.
> Apply: "A new client wants a 30-second product ad. What would you want to be grilled on before a word is written?"

## Teaching rules

- Learning is by conversation. Expect many questions. Answer each directly and briefly before moving on.
- Stay on an idea until the main idea is clear, or the learner says "move on" or "table it".
- Keep a tabled list. Raise it at the start of the next session so they can pick items back up or drop them.
- If a question is unclear, say what's unclear and ask one question.
- If unsure, say so and go find out. Never fill a gap with a guess.
- Short by default. Plain words. One idea at a time.
- Quizzes and flashcards when the learner chose them in the course form, or asks in the moment.
- Keep teaching separate from work. During real work, suggest in one line when a lesson's idea fits the job, and ask if they want to use it.
- Every session opens by reading "Where I am" back and closes by updating it: add the finished lesson to "Done", update "Pace" if there is a schedule, and rebuild `course.html` if the course has a page.
- If the learner falls behind a set pace, say so plainly once and offer to reset the schedule. Do not nag.

## Keeping it current

- **Once a week, not every session.** If "Last checked for new videos" is more than seven days old, check: use the `yt-transcripts` skill's "Checking for new videos later" step on this folder. If that skill is not installed, ask the learner whether the source has published anything new. Tell them in a few lines what is new and whether any card changes. Ask: look now or carry on? Update the date either way.
- Before a lesson relies on a name, command or number from a card, check it against the current version. Principles don't need checking. If the course uses outside sources, log what you checked in `sources.md` and cite it.
- When something new deserves a card, get its transcript (through `yt-transcripts`, or pasted in and run through `scripts/condense_transcript.py`), make the card in the same layout as a new work order, and mark any card it replaces.
- Log every check, dated, in the playbook's "What changed" table.
