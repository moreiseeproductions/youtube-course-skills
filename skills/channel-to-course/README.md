# Channel to course

Turns a folder of transcripts into a personal course built around your own projects: one lesson card per video, a one-page playbook, and lessons grouped into modules and taken by conversation, at your own pace or on a schedule you set. It can also build a course page: one HTML file showing the outline and your progress. If you want, it checks the videos' claims against outside sources, each with a link you can open. On request it turns the rules you approve into instructions for your assistant.

This is an Agent Skill: a folder of instructions and scripts in the open `SKILL.md` format. It works with AI coding assistants that support that format and can run terminal commands and read and write files in a folder on your computer.

## What you need

- An AI coding assistant with a terminal, running on your own computer
- Python 3
- Transcripts: from the sister skill `yt-transcripts`, or pasted into text files
- A place where files last between chats: a folder on your computer, or a project in your assistant's app (add the transcripts to the project first)

## Install

Copy this whole folder (`channel-to-course/`, with `SKILL.md` at its top level) into the skills folder your assistant reads. Common locations at the time of writing:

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
Build a course from this folder.
```

Later chats: `Make the cards`, `Build the playbook`, `Start lesson 1`, `Where am I?`, `Apply the rules`.

## How it works

Every run follows the same steps: a size check, a multiple-choice interview, a written spec, small work orders, the build, a review, your own walk-through, and a look back at what to improve. Nothing outside the working folder is changed without your yes.

## Notes

- Tested with Claude Code. The format is shared across assistants, but how closely each one follows the steps can differ. If a step is skipped, tell the assistant to reread `SKILL.md`.
- The interview method is adapted from Matt Pocock's "grilling" skill.
