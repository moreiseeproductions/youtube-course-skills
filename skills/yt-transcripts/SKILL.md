---
name: yt-transcripts
description: Pulls clean transcripts from YouTube - one video, a playlist, or a whole channel - filtered to what the person is actually working on. Scans the source, checks it has enough material for the purpose, runs a short multiple-choice grill, writes a spec and work orders, then pulls, cleans, reviews and hands over tidy text files with or without time markers. Use whenever someone says strip this video, pull the transcript, get the transcripts from this channel or playlist, scan this YouTube, transcript for this link, or drops a YouTube link and wants the words, even if they don't say "transcript". Needs an AI coding assistant with a terminal, running on the person's own computer. Hands off to channel-to-course when the goal is a course.
---

# YouTube transcripts

Get the words out of YouTube videos and into clean text files, keeping only the videos that matter to what the person is working on.

## Where this runs

- **On the person's own computer**, in an AI coding assistant that can run terminal commands there. YouTube blocks caption requests from most cloud workspaces after a handful of videos, and the block is on the workspace's address, so waiting does not clear it. Scanning usually still works from the cloud; pulling does not. If you are in a cloud workspace, say so before starting and offer the paste route (see "No terminal, or blocked").
- **In a folder that lasts between chats.** Work is saved to disk so a later chat can carry on. A temporary chat workspace loses it.

## What holds in every step

- Write only inside the source folder. Change nothing else.
- In the commands below, `<skill>` means the folder this `SKILL.md` is in, and `<folder>` means the source folder. If `python3` is not found (common on Windows), use `python`.
- Use the bundled scripts for scanning, pulling, cleaning and checking. They are tested, and they ask YouTube for as little as possible, which is what keeps a run from being blocked.
- A video id comes from `videos.json` or from a link the person gave. Never type one from memory or make one up: a wrong id costs a request and returns nothing.
- Never state a guess as fact. A video that could not be pulled is reported as not pulled, with the recorded reason.
- Update `tickets.md` and the other documents with your file-editing tool, not with shell text commands, which behave differently from one operating system to the next.
- The transcripts are for the person's own use and stay in their folder.

## The flow

The same nine steps every time. Each step saves a file, so any chat can pick up from the last one.

| # | Step | When | Saves |
|---|---|---|---|
| 0 | Size and fit check | always | `videos.json` |
| 1 | Grill | not for tiny jobs | answers, held until the spec |
| 1b | Map | only if too big or too foggy for one chat | `map.md` |
| 2 | Sample | only if the format is undecided | nothing new |
| 3 | Spec | not for tiny jobs | `transcripts-spec.md` |
| 4 | Work orders | not for tiny jobs | `tickets.md`, keep list in `videos.json` |
| 5 | Build | always | `transcripts/` |
| 6 | Review | not for tiny jobs | review notes in `tickets.md` |
| 7 | Walk-through | not for tiny jobs | new work orders, if any |
| 8 | Retro | after a run with problems | `lessons.md` (with approval) |

If the person asks for a step out of order, say which step comes first and offer to run it. At the start of any chat, read `tickets.md` if it exists and say in two lines where the job stands.

The source folder:

```
sources/
  lessons.md               what past runs taught, read at step 0
  <playlist or channel name>/
    transcripts-spec.md    the finished result, written down
    tickets.md             work orders and their status
    map.md                 only for big or foggy jobs
    videos.json            every video found: title, date, length, keep or skip, reason
    corrections.txt        optional: "wrong => right" spelling fixes
    transcripts/raw/       caption files as downloaded
    transcripts/condensed/ plain text with a [m:ss] marker about every 20 seconds
    transcripts/plain/     the same text with no markers (if asked for)
```

## 0. Size and fit check

Read `sources/lessons.md` if it exists.

**Tiny job: one to three video links, and they just want the words.** Skip everything and go to step 5.

Otherwise, four things in order.

**Tools.** `python3 --version` and `yt-dlp --version`. If yt-dlp is missing, give the install command and ask before running it:

```
pip install -U "yt-dlp[default,curl-cffi]"        (with Homebrew: brew install yt-dlp)
```

If yt-dlp later warns about a missing JavaScript runtime, installing `deno` clears it.

**Scan.** This downloads nothing and records the channel name and playlist title:

```
python3 <skill>/scripts/list_channel.py "<link or @handle>" "sources" --name-folder
```

It prints the folder it made, named after the playlist (for a playlist link) or the channel. Use that folder from here on. On later scans of the same source, pass that folder directly, without `--name-folder`.

**Connection test.** Pull one video, picked from `videos.json` at around the typical length, and condense it:

```
python3 <skill>/scripts/pull_transcripts.py "<folder>" --ids <id from videos.json>
python3 <skill>/scripts/condense_transcript.py "<folder>"
```

This proves YouTube is answering from this computer before anything is planned around a long pull. If it is refused, stop and go to "No terminal, or blocked". If that one video has no captions, try one more before drawing a conclusion.

**Fit.** Report what the source actually holds:

```
python3 <skill>/scripts/fit_check.py "<folder>"
```

Show the person the numbers: how many videos, typical length, total hours, estimated words, caption type. Then judge them against what they said they want. A course or deep research needs explanation at length; a pile of one-minute clips will not give it however cleanly it is pulled. If the script prints a NOTE, or the material looks thin or wrong for the purpose, say so plainly now and ask whether to carry on, narrow the purpose, or pick a different source. Do not carry on silently.

**Size.** From the scan:

- **One chat:** a playlist, or one channel filtered to what's relevant (up to about 150 kept videos).
- **Big:** more than about 150 kept videos. Same steps, but step 4 cuts the pull into work orders of 100, one chat each.
- **Foggy:** more than one source, or the person cannot yet say what they are working on or what counts as relevant. Run step 1, then step 1b.

Say which size you picked and why, in one line. The person can overrule it.

## 1. Grill

Read `references/grilling.md` and follow it: rounds of multiple-choice questions, each with a recommended answer and a fill-in line. If the folder already holds a `transcripts-spec.md` from an earlier run, read it first and skip every question it answers.

Ask only what applies to the source.

**Round 1** (ask together):
- **Purpose.** What are these for? Build a course / find clips and quotes / research a topic / just keep an archive.
- **Scope.**
  - *For a channel,* using the real counts from the scan: only what's relevant to what I'm working on (Recommended) / the whole channel / I'll pick them myself.
  - *For a playlist,* the scope is already set: all of the playlist (Recommended) / only what's relevant to what I'm working on / I'll pick them myself.
- **Shorts and live streams** (channels only; a playlist is taken as it is). Neither (Recommended for most channels) / Shorts / live streams / both.

**Round 2** (depends on round 1):
- If "relevant": **What are you working on?** Offer options drafted from what they have said, plus the fill-in. One line per project. Every video is judged against this.
- **How far back?** (channels only) Everything (Recommended) / the last year / since a date.
- **Caption language.** Recommend the language the connection test found. English / the source's own language / other (fill in).
- **Names and special terms.** Automatic captions misspell names, brands and jargon. Do any need to be right? No, leave as captioned / Yes (fill in the correct spellings, or say where a list is). A yes becomes `corrections.txt`.
- **Tidying.** Strip sound tags like [music] and the >> speaker markers (Recommended for reading or a course) / keep everything as captioned.
- **Where to save.** The folder the scan made (Recommended) / fill-in. If they choose another place, move the folder there.

Format is not asked here. It is a look-and-feel question, so step 2 settles it with a sample unless the person already said what they want.

## 1b. Map (only for foggy or oversized jobs)

When the job cannot be settled in one chat, do not push on. Write `map.md` from the template in `references/templates.md`: the destination, the decisions made so far, the open questions that can be asked now (one chat each), what is still too vague to phrase, and what is out of scope. Then stop. Each later chat settles one open question and records the answer on the map. When no open questions remain, go to step 3.

The test for an open question: can you state it precisely now, even if you can't answer it yet? If not, it stays under "Not yet clear".

## 2. Sample (only when the format is undecided)

Using the transcript the connection test already pulled, show its first minute three ways: markers every 20 seconds, markers every 60 seconds, and clean text with no markers. The person picks, or mixes. No new request to YouTube is needed.

Skip this step if the person already chose a format, or the purpose makes it obvious (a course or clips need markers).

## 3. Spec

No new questions. Write `transcripts-spec.md` from the template in `references/templates.md`: what the finished folder will contain, the decisions from the grill, how you will both know it is done, and what is out of scope. Read it back and get a yes.

**One confirmation for a small job.** For a one-chat job, skip the grill's own read-back: write the spec straight after the last round and let its read-back be the single yes. Keep the two separate for big or foggy jobs, where a wrong answer costs more.

If the person gave correct spellings, write `corrections.txt` now, one fix per line:

```
# wrong spelling as the captions have it => correct spelling
jon smyth => John Smith
```

## 4. Work orders

1. **Build the keep list.** Apply the spec's scope to `videos.json`:
   - *Relevant only:* sort every in-range video into Keep, Maybe or Skip from its title and description, judged against "Working on" and the purpose. Give each a reason of a few words. Titles can mislead, so a vague title is a Maybe, never a guess.
   - *Whole channel, all of a playlist, hand-picked:* keep what the scope says.
   - *Date range:* scan dates are approximate and Shorts often have none. A video with no date, or one within a few weeks of the cut-off, is a Maybe.
2. **Show it.** Counts at the top (Keep, Maybe, Skip), then a table of the Keeps and Maybes: title, date, length, reason. Add the time estimate at about five seconds per video. If everything is kept and there are no Maybes, the counts and the estimate are enough.
3. **The person settles the Maybes and approves.** Write `keep: true/false` and `reason` into every entry of `videos.json`.
4. **Write `tickets.md`** from the template: one work order for each pull of up to 100 videos, then one for condensing and checking. Each says what it delivers, what must finish first, and how to tell it is done. For a big job, ask whether the split looks right before starting.

Nothing beyond the one test video is downloaded before this approval, because a wrong list on a big source wastes a long pull.

## 5. Build

Work the work orders in order. Mark each "in progress" in `tickets.md` before starting it and "done" with the date after, so the file shows live status.

```
python3 <skill>/scripts/pull_transcripts.py "<folder>" --limit 100      (add --lang <code> if not English)
python3 <skill>/scripts/condense_transcript.py "<folder>" --force       (add --clean and --plain as the spec says)
```

The pull takes captions only, never video. It skips anything already pulled, so rerunning continues where it stopped. If YouTube refuses requests the script stops and says what to do. Using the person's browser sign-in (`--cookies-from-browser chrome`) is their call, so ask first.

The condense step applies `corrections.txt` if the folder has one, and reports how many replacements it made. `--force` is there so the test video is redone with the final settings.

**Tiny jobs land here directly.** Links are fine as they are:

```
python3 <skill>/scripts/pull_transcripts.py "sources/quick" --ids <link or id> [...]
python3 <skill>/scripts/condense_transcript.py "sources/quick" --plain
```

Hand back the plain text unless they asked for time markers. Done; no review or retro.

## 6. Review

First the mechanical check, because a script catches these better than reading does:

```
python3 <skill>/scripts/check_transcripts.py "<folder>"
```

Then two separate looks. Use a fresh helper for each (a subagent, or whatever your tool calls a separate assistant with its own clean context) whenever you are able to start one, so the reviewer is not the one who did the work and neither look colours the other. Only if you cannot start helpers, do the two yourself one after the other, and record in the review notes that the work was self-reviewed.

- **Against the spec.** Does the folder contain what `transcripts-spec.md` promised? Report what is missing or partial, anything pulled that was not asked for, and anything that looks right but is wrong (wrong language, wrong date range). Quote the spec line for each finding.
- **Against the standards.** Open three condensed transcripts picked at random. Does each read as real speech, belong to the video named in its header, start near the beginning and run to near the end? List any names or special terms that look misspelled, so the person can add them to `corrections.txt`.

Report the two under separate headings and do not merge or rank them. A folder can match the spec and still hold bad transcripts, or the other way round. Fix what can be fixed and add the rest to `tickets.md`.

## 7. Walk-through

The person checks it on their own screen. Give them two transcripts to open, each with a link that plays the video at one of its markers (`https://youtu.be/<id>?t=<seconds>`), and ask: do the words match what's said there? Are the names spelled right? Is anything missing that you expected in the keep list?

Each problem they find becomes its own work order in `tickets.md`. A spelling problem is fixed by adding a line to `corrections.txt` and rerunning the condense step with `--force`. Fix, then ask again.

## 8. Retro

After a run where something went wrong, look back once. Read `references/templates.md` under "Retro". Anything that went wrong twice, or that matches an entry already in `lessons.md`, gets a proposed fix to the setup, not just to this run. Show the proposals, and write only the approved ones to `sources/lessons.md`.

## Hand off

Say where the files are and offer the next step that fits the purpose in the spec. For a course, that is the `channel-to-course` skill, which reads this folder and `transcripts-spec.md` directly so nothing is asked twice.

If the person wants to build the course inside a chat app's project instead of on this computer, tell them which files to add to the project: `videos.json`, `transcripts-spec.md`, and every file in `transcripts/condensed/`. Nothing else is needed.

## Checking for new videos later

Rerun `list_channel.py` on the existing folder (no `--name-folder`). Videos that were not there before come back marked `"new": true` and stay marked until they get a keep decision. Put only those through steps 4 to 7. Once a week is plenty.

## No terminal, or blocked

- Scanning may still work; pulling will not. Offer to run steps 0 to 4 here without the connection test (scan, fit numbers, grill, spec, keep list), then give the person the step-5 commands to run with a coding assistant on their own computer.
- Or the paste route: the person copies transcripts from YouTube's "Show transcript" panel into `.txt` files in `transcripts/raw/`, one per video or several under `# Title` headings, with a `Link:` line under each title if they have it. `condense_transcript.py` handles the usual paste formats and adds the videos to `videos.json`.
