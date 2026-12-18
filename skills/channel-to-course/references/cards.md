# Cards

One card per video. One document per batch, saved as `cards/batch-<N>-<theme>.md`. The layout is identical in every batch, because the checker script reads it and the playbook and course cite cards by number.

Before writing, read:
- `course-spec.md` for the Applies-to list, the Solves list, the field and the current truth
- `glossary.md` for the agreed terms
- `cards-index.md` for the cards already made (one line each; it does not exist before batch 1). Open an earlier batch document only when one specific card needs a closer look.

## Card layout

Cards are numbered batch.card: 4.2 is batch 4, card 2. Keep the heading and the bold labels exactly as written.

```
## Card 4.2: <video title>
**Video ID:** <id>
**Date:** <YYYY-MM-DD>
**Link:** <link, or "none">
**Length:** <m:ss, or "unknown">
**Status:** Current | Partly outdated | Outdated. <what changed, including renames: old name -> new name>
**Outside check:** <only if the course uses outside sources; see below>
**The idea:** <three sentences at most>
**What to do:** <one to three things the learner can do>
**Who does it:** Me (how I ask) | The AI or tool (a rule or skill it follows) | One-time setup
**Rule candidates:** <up to three one-line rules, or "None">
**Skill candidate:** <a skill to make, or an existing one this would improve, in one line, or "None">
**Could become:** Rule | Skill | Template | Checklist | Project setup step | Nothing
**Applies to:** <from the learner's project list>
**Solves:** <from the learner's problem list>
**Beyond <field>:** <how the idea carries to the learner's other work, one line, or "No">
**Worth watching:** Yes, <start> to <end> | No
**Overlaps with:** <other card numbers that say the same thing, earlier batches included, or "None">
```

Copy Video ID, Date, Link and Length from the header of the condensed transcript. Every field needs a value; write "None" or "No" when there is nothing to say, because the checker treats an empty field as missing. Judge Status against the current truth in `course-spec.md`. "Who does it" adapts to the subject: for a course that is not about AI tools it may simply be "Me" or "One-time setup".

**Outside check** appears only when `course-spec.md` sets "Outside sources" to something other than "None". Read `outside-sources.md` for what to check and how to cite. The idea, What to do and Rule candidates always come from the video alone.

## Variants

- **Long videos (over 40 minutes):** "The idea" becomes "**The ideas:**", a list of up to eight separate points, each one or two sentences with its timestamp. Rule candidates may go up to six.
- **Shorts:** the heading is `## Card 4.7 (Short): <title>`. Fields: Video ID, Date, Link, Length, The idea, What to do (one action), Applies to, Solves. Nothing else.

## Timestamps

Video times go in two fields only: **Worth watching**, and **The ideas** on long videos. Keep them out of every other field. The checker treats any time in those two fields as a claim about the video and rejects it unless it is one of the `[m:ss]` markers in that video's condensed transcript (or the video's length, as an end time). That is what stops invented timestamps.

Pick the marker on the line where the passage begins, so a clip link opens at the right moment. A link that opens at a time is `https://youtu.be/<id>?t=<seconds>`.

If the transcript's header says "Markers: none" (a pasted transcript with no times), cite no times: write "Worth watching: Yes (no times available)" or "No".

## Writing rules

- Own words. No long quotes.
- Fix obvious caption misspellings (names, product names) and list the fixes at the top of the batch document.
- Explain every technical term in a few words the first time it appears, and use the term the glossary settled on.
- Rule and skill candidates only when they are real. "None" is better than a padded one.
- Anything not checked is "not verified". Anything not opened is "not read".
- Before proposing a change to an existing skill or tool, read it and check its name against what is actually installed.
- If captions mix up speakers, say "one guest" instead of guessing who.
- Every step is something the learner can do themselves. Where a step needs technical skill, write what to ask the AI to do.

## How each batch document ends

After the last card, six sections, each under its own `##` heading (the checker uses these headings to tell where the cards stop, and copies everything from the first one onward into `synthesis-input.md`):

```
## The five most useful takeaways
## Rule candidates
## Skill candidates
## Build list
## Contradictions
## Glossary
```

- Rule candidates and Skill candidates: one merged, deduplicated list each, every item citing its card ("card 4.2").
- Build list: templates, checklists and setup steps worth making.
- Contradictions: any place the source contradicts itself, with the reading this document settles on.
- Glossary: plain-words meanings for this batch's terms. Add new ones to `glossary.md` too.

## Check before showing the learner

Run `scripts/check_cards.py "<course folder>"`. Fix every error it prints. Warnings are judgement calls: read them and decide.
