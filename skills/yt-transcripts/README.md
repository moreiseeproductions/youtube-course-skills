# YouTube transcripts

Pulls clean transcripts from YouTube: one video, a playlist, or a whole channel, filtered to what you are working on.

This is an Agent Skill: a folder of instructions and scripts in the open `SKILL.md` format. It works with AI coding assistants that support that format and can run terminal commands and read and write files in a folder on your computer.

## What you need

- An AI coding assistant with a terminal, running on your own computer
- Python 3
- yt-dlp (the skill gives the install command and asks before running it)
- A folder that stays put between chats, so the assistant can pick up where it left off

## Install

Copy this whole folder (`yt-transcripts/`, with `SKILL.md` at its top level) into the skills folder your assistant reads. Common locations at the time of writing:

| Assistant | For all your projects | For one project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex CLI | `~/.codex/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.github/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |

These paths change as tools update. If the skill does not show up, check your assistant's documentation for where it looks for skills. Some assistants also accept the packaged `.skill` file directly.

If your assistant has no skills support at all, you can still use this: put the folder somewhere the assistant can reach and tell it to read `SKILL.md` and follow it.

## Start

Say something like:

```
Strip this playlist: <link>. I want to <what the transcripts are for>.
```

For one to three videos, just give the links and ask for the transcript.

YouTube often blocks caption requests from cloud workspaces, so run this on your own computer. Its sister skill, `channel-to-course`, turns the resulting folder into a course, either on your computer or inside a project in your assistant's app.

## How it works

Every run follows the same steps: a size check, a multiple-choice interview, a written spec, small work orders, the build, a review, your own walk-through, and a look back at what to improve. Nothing outside the working folder is changed without your yes.

## Notes

- Tested with Claude Code. The format is shared across assistants, but how closely each one follows the steps can differ. If a step is skipped, tell the assistant to reread `SKILL.md`.
- The interview method is adapted from Matt Pocock's "grilling" skill.
