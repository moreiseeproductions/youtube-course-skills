# Apply (step 9)

Turn the rules the learner approved into working setup: one block of instructions the learner's AI assistant follows, plus a short guide to which skill to use when. This is the only step that may write outside the course folder, and it does so only after the learner has seen the exact text and said yes.

Run it when the learner asks ("apply the rules", "set me up", "put this in my project"), or offer it once after the walk-through. If they decline, leave it; everything still works as proposals.

## 1. Collect the approvals

`rules-to-approve.md` lists each rule with a tick box and a number (R1, R2, ...). The learner ticks boxes in the file, or names numbers in chat and you tick them. Ask about any rule they skip only if it is one the playbook leans on.

Only ticked rules go further. A rule marked "not verified" is not applied until the flag is settled; say which ones are held back and why.

## 2. Draft the block

Write `setup/instructions-block.md` in the course folder:

```
<!-- course: <course name> | start -->
## From the <course name> course (applied <date>)

### Rules
- <an approved AI rule, one line, written as an instruction>

### Which skill, when
- <situation in the learner's words>: use <skill name>
<!-- course: <course name> | end -->
```

- **Rules:** approved "AI rules" only, current names only, one line each, phrased as what to do. Merge near-duplicates. Keep it to about fifteen lines: an instructions file is read at the start of every chat, and a long one crowds out everything else in it. If more were approved, show the list and ask which matter most.
- **Which skill, when:** taken from the "Use what I already have" part of `build-list.md`. Before listing a skill, check it is actually installed and that its name is exact. If you cannot check, label the line "not verified" and leave it out of the block. Skills the build list proposes to make or improve are not listed here; they do not exist yet.
- **"Me rules"** are the learner's habits, not the assistant's. Put them in `setup/my-habits.md` as a short checklist for the learner. They never go in the instructions block.

Show the learner the full text of the block.

## 3. Ask where it goes

One multiple-choice question:

- A. Add it to a project's instructions file on this computer (ask which project folder)
- B. I'll paste it myself into my assistant's instructions or custom-instructions box
- C. Just keep the file; I'll decide later (Recommended if unsure)

More than one is fine.

**For A, find the right file before proposing anything.** Different assistants read different instruction files, and writing to one the learner's tool ignores does nothing. Look in the project folder for a file the tool already reads: `AGENTS.md` (read by many coding assistants), `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, or a rules folder such as `.cursor/rules/`. Then:

- If exactly one exists, propose that one.
- If several exist, ask which the learner's assistant uses.
- If none exist, ask which assistant they use and what file it reads. If they do not know, recommend `AGENTS.md`, and say it should be checked against their tool's documentation.

## 4. Write it, carefully

- **A, the file does not exist:** show the file that would be created, get a yes, create it with the block as its content.
- **A, the file exists:** read it first. Show exactly what would be added and where. Add the block at the end, between its start and end marker lines, and change nothing else in the file. If a block with the same markers is already there, replace only what is between them. Get a yes before writing.
- **B:** give the block as text to copy. Instructions kept inside an app's settings cannot be edited from here; say so.
- **C:** nothing more to do.

Never rewrite, reorder or tidy the rest of someone's instructions file. The learner's other instructions are theirs, and a course has no business touching them.

## 5. Record it

Write `setup/applied.md`: the date, which rules (by number) were applied, and the full path of every file written. To undo, delete the lines between the two markers in that file; say this in the record so the learner can do it without help.

## Skills: suggest, never run or edit

This step lists which skill fits which situation. It does not run those skills, and it does not change them. A change to an existing skill stays a proposal in `build-list.md`, where its first step is always to read the skill and confirm what it already does.

## When the course is updated

If a later check for new videos changes or retires a rule, tell the learner which applied rule is affected and offer to redo this step. Do not change an applied block on your own.
