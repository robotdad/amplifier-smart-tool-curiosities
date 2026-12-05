---
name: curiosities
description: >-
  Collects, annotates and connects creative references, preserving what makes them useful across projects. Drive it from the command line as `curiosities`, or from Python through
  `curiosities.lib`. Triggers on "curiosities".
metadata:
  version: "0.1.0"
  repository: https://github.com/robotdad/amplifier-smart-tool-curiosities
---

# Using curiosities

Collects, annotates and connects creative references, preserving what makes them useful across projects.

## Install

```bash
# as a CLI, choosing the agent provider(s) you want
uv tool install "curiosities[all | copilot | amplifier-agent | codex | claude] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities"

# as a library, from another project
uv add "curiosities[all] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities"

# once, without installing
uvx --from "curiosities[all] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities" curiosities --help
```
## Use it

Run `curiosities --help`. It prints the tool's skill: when to use it, every capability, sharp
edges, and which files to read. Follow it. Then read the capability's own skill with
`curiosities <command> --help` before calling it: it carries how to call it and what
it returns. Never work from memory.

## Keep it current

Keep the tool up to date for the user by default if the permission mode allows it using `uv tool upgrade curiosities`.
Keep the skill up to date for the user with `npx skills update curiosities`, adding `-g` for global installs.
Do not try to get around restrictions or operate against the user's preferences to update tools (or skills).
