---
name: channel-to-course
description: Turns a folder of transcripts (from the yt-transcripts skill, or pasted in) into a personal course shaped around the learner's own projects. Runs a size check, a multiple-choice grill, a sample lesson, a written spec and work orders, then makes one lesson card per video, builds a one-page playbook, optionally checks claims against outside sources with links, reviews the result, teaches the course by conversation, and on request turns the approved rules into project instructions. Works in a folder on the learner's computer or inside a chat app's project. Use whenever someone says build a course from this channel or these transcripts, learn everything from this creator, turn these videos into lessons, make the cards, build the playbook, start lesson N, apply the rules, set me up, or where am I in the course, even if they don't say "course". If they have a channel link but no transcripts yet, run yt-transcripts first.
---

# Channel to course

Turn one creator's transcripts into a course the learner can take, built around the learner's own projects.

## Where this runs

The course is built over several chats, and each one reads what the last one saved. So it needs a place where files last between chats. Two kinds of place work:

- **A folder on the learner's computer,** with an AI coding assistant that can read and write files and run commands there. Best for large sources.
- **A project in a chat app** (a workspace that keeps its files from one chat to the next). The learner puts the transcripts in the project, and every chat in it can carry the course forward. See "Running inside a project" below.

In a single chat with only a temporary workspace and no project, a later chat cannot see earlier files, so only a tiny job (step 0) fits, and its files must be downloaded before the chat ends. Say this up front if that is where you are.

## Running inside a project

The steps are the same. Only where the files live changes: the project's files are the course folder.

**At the start of every chat,** copy the project's files into a working folder in the layout the scripts expect:

```
python3 <skill>/scripts/project_sync.py unpack "<where this chat can read the project's files>" "work"
```

It sorts transcripts, cards and course documents into place and lists anything it could not place. Use `work` as the course folder for every command in this chat. If the project's files are not readable as files on disk, ask the learner to attach them to the chat, and unpack from there.

**What the learner puts in the project first:** `videos.json`, `transcripts-spec.md` if there is one, and the transcript files (the contents of `transcripts/condensed/` from the `yt-transcripts` skill, or pasted transcripts as `.txt` files).

**At the end of every work order,** gather what changed and save it back:

```
python3 <skill>/scripts/project_sync.py pack "work" "work/to-save"
```

Save each file in `work/to-save` to the project, replacing any file of the same name. If your assistant can write to the project's files, do that. If it cannot, hand the files to the learner and ask them to add them to the project before the next chat, and say plainly that the course will not carry over until they do. A course that was built but not saved back is lost when the chat ends.

**Limits to say out loud:**
- A project holds a limited amount. If the transcripts do not fit, the course belongs in a folder on the learner's computer.
- One work order per chat, as always. Start each chat by unpacking, then read `tickets.md`.
- Step 9, Apply, offers the instructions block as text for the learner to paste into the project's own instructions.

## What holds in every step

- **Everything is a proposal until the learner applies it.** Write only inside the course folder (and `lessons.md` beside it, with approval). Rules, skills, templates and setup steps the course suggests are listed for the learner to approve. The one place anything else is written is step 9, Apply, and only after the learner has seen the exact text and said yes. The learner has to be able to trust that running this skill changes nothing they did not agree to.
- In the commands below, `<skill>` means the folder this `SKILL.md` is in, and `<folder>` means the course folder. If `python3` is not found (common on Windows), use `python`.
- **Never state a guess as fact.** Label what you did not check "not verified" and what you did not open "not read". A course built on a wrong claim teaches the wrong thing with confidence.
- **Plain words.** Explain each technical term in a few words the first time it appears. Short by default.
- **One document, one name.** Save each document once under its fixed name and update it in place. Duplicate copies are how a learner ends up studying the stale one.
- **Own words.** Cards and lessons paraphrase. No long quotes. The course is for the learner's own study.
- **Outside claims need a source.** Anything that does not come from the transcripts carries a link the learner can open, logged in `sources.md`, and is kept visibly apart from what the creator said. See `references/outside-sources.md`.

## The flow

The same nine steps as the sister skill `yt-transcripts`, plus an optional tenth, Apply. Each step saves a file, so any chat can pick up from the last one.

| # | Step | When | Saves |
|---|---|---|---|
| 0 | Size check | always | |
| 1 | Grill | not for tiny jobs | answers, held until the spec; `glossary.md` |
| 1b | Map | only if too big or too foggy for one chat | `map.md` |
| 2 | Sample lesson | only if the look and feel is undecided | `prototype/` |
| 3 | Spec | not for tiny jobs | `course-spec.md` |
| 4 | Work orders | not for tiny jobs | `tickets.md`, batch numbers in `videos.json` |
| 5 | Build | always | `cards/`, playbook, rules, build list, outline |
| 6 | Review | always (tiny jobs: the script check only) | review notes in `tickets.md` |
| 7 | Walk-through | not for tiny jobs | new work orders, if any |
| 8 | Retro | after the walk-through | `lessons.md` (with approval) |
| 9 | Apply | only when the learner asks, or accepts the offer | `setup/`, and the instructions file they choose |
| | Taking the course | from then on | "Where I am" in the outline |

| The learner says | Go to |
|---|---|
| "build a course from..." | step 0 |
| "make the cards", "build the playbook", "build the course" | the next open work order in `tickets.md` (step 5) |
| "apply the rules", "set me up", "put this in my project" | step 9 |
| "start lesson N", "where am I", "quiz me" | Taking the course |

If the learner asks for a step out of order, say which step comes first and offer to run it. At the start of any chat, read `tickets.md` and say in two lines where the course stands.

The course folder is the folder the transcripts are in:

```
sources/
  lessons.md              what past runs taught, read at step 0
  <channel name>/
    transcripts-spec.md, videos.json, transcripts/condensed/   from yt-transcripts
    course-spec.md        the finished course, written down; holds the learner's profile
    tickets.md            work orders and their status
    map.md                only for big or foggy jobs
    glossary.md           terms, settled as they come up
    prototype/            the sample lesson versions (throwaway)
    cards/                one document per batch: batch-1-<theme>.md
    cards-index.md        generated: one line per card
    synthesis-input.md    generated: the index plus each batch's ending sections
    playbook.md
    rules-to-approve.md
    build-list.md
    course-outline.md     starts with the "Where I am" block
    course.html           generated from the outline, only if a course page was chosen
    mistake-log.md
    sources.md            outside sources, numbered, each with a link and the date checked
    setup/                the applied instructions block and its record (step 9)
```

## 0. Size check

Read `sources/lessons.md` if it exists. Find the transcripts, since that is a fact you can look up:

- **A folder with `transcripts/condensed/` exists:** use it.
- **A channel link but no transcripts:** run the `yt-transcripts` skill first. If it is not installed, say so and offer the paste route.
- **Pasted or attached transcripts:** save them as `.txt` or `.md` files in `transcripts/raw/` (one video per file, or several under `# Title` headings with a `Link:` line under each title if known) and run `python3 <skill>/scripts/condense_transcript.py "<folder>"`. It handles the common paste formats, adds each video to `videos.json`, and exits with an error if a file produced no text. Text with no times is kept and marked "Markers: none"; cards from it cannot cite clip times. If names or special terms are misspelled, list fixes in a `corrections.txt` in the folder, one per line as `wrong => right`, and rerun with `--force`.

Read the condensed files from here on, never the raw ones. They are a fraction of the size.

Then sort the job, using the word counts in `videos.json`:

- **Tiny: one to three transcripts.** Skip to step 5. Make the cards in one document, run the check, and offer one conversation lesson on the main idea. No spec, playbook or tracks.
- **One chat: one batch's worth** (up to about 30,000 words). Run every step in this chat.
- **Big: several batches.** Same steps, but each work order in step 5 gets its own chat.
- **Foggy: the learner cannot yet say what they want to be able to do, or the material comes from several sources that disagree.** Run step 1, then step 1b.

Say which size you picked and why, in one line. The learner can overrule it.

## 1. Grill

Read `references/grilling.md` for how to ask (rounds of multiple-choice questions, each with a recommended answer and a fill-in line) and `references/questions.md` for what to ask.

This is a grill with documents. Before round 1, read what already exists and skip every question it answers: `transcripts-spec.md`, an earlier `course-spec.md`, the learner's mistake log if they have one, and the titles and dates in `videos.json`.

While grilling, keep `glossary.md`. The moment you and the learner agree what a term means, or notice the source uses two names for one thing, write it down: the term, a few plain words, and any older name it replaced. The cards and lessons use these terms and no others.

## 1b. Map (only for foggy or oversized jobs)

When the course cannot be settled in one chat, do not push on. Write `map.md` from the template in `references/templates.md`: the destination, decisions so far, the open questions that can be stated now (one chat each), what is still too vague to phrase, and what is out of scope. Then stop. Each later chat settles one open question and records the answer. When none remain, go to step 3.

## 2. Sample lesson (only when the look and feel is undecided)

How a card and a lesson should feel is hard to answer in words and easy to answer by looking. Pick one representative transcript and make three rough versions of the same card plus a short lesson from it, each in a clearly different style (for example: picture first, worked example first, shortest possible). Save them in `prototype/` and show them side by side. The learner picks one or mixes them, and the choice goes into the spec under "Lesson style".

These are throwaway. Do not polish them, and do not reuse them as real cards. Skip this step if the grill already made the style clear.

## 3. Spec

No new questions. Write `course-spec.md` from the template in `references/templates.md`: the finished course from the learner's side, their profile (the grill's answers), how you will both know it is done, and what is out of scope. Read it back and get a yes. Every later step reads this file and never asks again.

## 4. Work orders

Group the videos into themed batches. Themes come from the material (for example: the overall system, planning, daily habits, full walkthroughs, interviews, tips, Shorts). Size each batch so one fresh chat can do it well: about 30,000 transcript words, at most four videos longer than 40 minutes, and Shorts in batches of 20 to 30. Adjust if cards come out thin.

Write `tickets.md` from the template: one work order per batch, then synthesis, then the outline. Each says what it delivers, what must finish first, and how to tell it is done. Batches run in order, each blocked by the one before, because every batch cross-references the cards already made.

Show the list and ask: does the split look right, too coarse or too fine, anything to merge or split? Change it until the learner approves. Then write each video's `batch` number into `videos.json`.

## 5. Build

Take the first work order in `tickets.md` that is not blocked, do it, run its check, mark it done. One work order per chat for a big job.

To build the whole list in one go, give each work order to its own fresh helper (a subagent, or whatever your tool calls a separate assistant with its own clean context), **one at a time, in order**, never in parallel: each batch needs the index of the cards before it. Pass pointers, not content: the path to this skill's references, `course-spec.md`, `glossary.md`, `cards-index.md`, and the batch's transcripts.

- **Outside sources:** if the spec's "Outside sources" is anything but "None", read `references/outside-sources.md` before the first work order. It says what to check, what counts as a good source, and where outside findings go.
- **Card batches:** read `references/cards.md`. For earlier cards, read `cards-index.md` (one line each), and open an earlier batch document only when a specific card needs a closer look. Reading every earlier document in full is what makes late batches worse.
- **Synthesis:** read `references/synthesis.md`. Work from `synthesis-input.md`, which holds the index and every batch's ending sections.
- **Outline:** read `references/course.md`. It covers grouping lessons into modules, laying them across the weeks if the learner set a pace, and building `course.html` with the bundled script if they chose a course page.

After every work order, run the check and fix every error before marking it done:

```
python3 <skill>/scripts/check_cards.py "<folder>"
```

It also rewrites `cards-index.md` and `synthesis-input.md`, so they are always current.

## 6. Review

After the last build work order. The script has already covered what a script can check. Now two separate looks, each by a fresh helper whenever you are able to start one, so neither colours the other. Only if you cannot start helpers, do them yourself one after the other, and record in the review notes that the work was self-reviewed. Each look reports in under 400 words.

- **Against the spec.** Does the course deliver what `course-spec.md` promised? Report what is missing or partial (a goal with no lesson, a Solves item no card addresses), anything built that was not asked for, and anything that looks done but is wrong. Quote the spec line for each finding.
- **Against the standards.** Do the cards and documents follow `references/cards.md` and `references/synthesis.md`? Own words, terms explained and matching the glossary, guesses labelled, contradictions settled, lessons leading with the source's example. If outside sources were used: open a sample of them and confirm each is a sound source that really supports the claim it is cited for, and that nothing found outside is presented as the creator's view.

Report the two under separate headings in `tickets.md` and do not merge or rank them. A course can follow every rule and teach the wrong thing, or the other way round. Fix what can be fixed now and turn the rest into work orders.

## 7. Walk-through

The learner tries it themselves. Ask them to read two cards of their choice and take lesson A1. Then ask: did the cards sound like the videos? Was the lesson the right size and pace? Anything missing that you expected?

Each problem becomes its own work order in `tickets.md`. Fix, then ask again.

## 8. Retro

Look back once the walk-through is clean. Read `references/templates.md` under "Retro". Anything that went wrong twice, or that matches an entry already in `lessons.md`, gets a proposed fix to the setup, not just to this course. Show the proposals and write only the approved ones to `sources/lessons.md`.

## 9. Apply (optional)

The course sorts every rule into an "AI rule" (the assistant should follow it) or a "me rule" (the learner's habit). Until this step, the AI rules sit in a document and nothing enforces them. Apply turns the ones the learner approves into a block of project instructions, plus a short guide to which installed skill to use when.

Run it when the learner asks, or offer it once after the walk-through. Read `references/apply.md` and follow it. In short: the learner ticks the rules they approve, you show the exact text, they choose where it goes, and nothing is written until they say yes. An existing instructions file only ever gets the block added between marker lines; the rest of it is never touched. Skills are suggested, never run or edited.

## Taking the course

Follow `references/course.md`: one lesson at a time, by conversation, seven steps per lesson. Every session opens by reading the "Where I am" block back and closes by updating it. Keeping the course current as the source publishes is covered there too.
