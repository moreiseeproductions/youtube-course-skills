# YouTube course skills

Two skills for AI coding assistants that turn a YouTube channel or playlist into a personal course.

```
YouTube channel or playlist
        │
        ▼
  yt-transcripts          a folder of clean transcripts
        │
        ▼
  channel-to-course       lesson cards → one-page playbook → course
        │
        ▼
  You take the lessons, one conversation at a time
```

| Skill | What it does |
|---|---|
| [`yt-transcripts`](skills/yt-transcripts) | Scans a channel or playlist, checks it has enough material for what you want, keeps only the videos relevant to your projects, and pulls clean transcripts with time markers. For one to three video links it just hands back the text. |
| [`channel-to-course`](skills/channel-to-course) | Turns transcripts into one lesson card per video, a one-page playbook, and lessons grouped into modules, taught by conversation at your own pace or on a schedule. Can check the videos' claims against outside sources with links, build a course page, and turn the rules you approve into instructions for your assistant. |

Each works on its own. Together, the first hands its folder to the second, and nothing is asked twice.

## How a run goes

Both skills follow the same steps: a size check, a multiple-choice interview with a fill-in line on every question, a written spec, small work orders, the build, a review, your own walk-through, and a look back at what to improve. Bundled scripts do the scanning, pulling, cleaning and checking, so timestamps and counts are verified, not guessed. Nothing outside the working folder is changed without your yes.

## What you need

- An AI coding assistant that supports the open `SKILL.md` skill format and can run terminal commands and edit files on your computer (for example Claude Code, OpenAI Codex CLI, Gemini CLI, GitHub Copilot, Cursor)
- Python 3
- [yt-dlp](https://github.com/yt-dlp/yt-dlp), for `yt-transcripts` (the skill gives the install command and asks before running it)

**Where each one runs.** `yt-transcripts` needs to run on your own computer, because YouTube usually blocks caption requests from cloud workspaces. `channel-to-course` does not touch YouTube, so it can run on your computer or inside a project in your assistant's app: add the transcripts to the project and build the course there.

## Install

**By hand.** Download this repository and copy one or both folders from `skills/` into the skills folder your assistant reads. Common locations at the time of writing:

| Assistant | For all your projects | For one project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex CLI | `~/.codex/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.github/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |

These paths change as tools update. If a skill does not show up, check your assistant's documentation for where it looks for skills.

**With the skills installer.** If you use the [`skills`](https://skills.sh) command-line tool, this may work (not yet verified for this repository):

```
npx skills@latest add moreiseeproductions/youtube-course-skills
```

**No skills support?** Put a skill's folder somewhere your assistant can reach and tell it to read `SKILL.md` and follow it.

## Start

```
Strip this playlist: <link>. I want a course out of it.
```

Then, in later chats:

```
Build a course from this folder.
Make the cards.
Build the playbook.
Start lesson 1.
Where am I?
```

Start small: one playlist of 10 to 15 videos is a good first run.

## Good to know

- **Tested with Claude Code.** The skill format is shared across assistants, but how closely each one follows the steps can differ. If a step is skipped, tell the assistant to reread `SKILL.md`. Reports from other assistants are welcome as issues.
- **Personal study.** The transcripts and the course are for your own learning. Cards and lessons are written in the assistant's own words, with links back to the videos. You are responsible for how you use what you pull, including YouTube's terms and the creator's rights.
- **Captions only.** No video or audio is downloaded. Videos with no captions are listed, with the reason.

## Credits

The interview method ("grilling") and the overall flow of grill, spec, work orders, build, review and retro are adapted from [Matt Pocock's skills](https://github.com/mattpocock/skills), rewritten for this purpose.

## License

MIT. See [LICENSE](LICENSE).
