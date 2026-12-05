# Curiosities Smart Tool

Status: initial Smart Tool Creator scaffold. Reference search, collection, annotation and gallery capabilities are not implemented. The next work is to develop the vision and contracts using [Amplifier Converge](https://github.com/microsoft/amplifier-converge/blob/main/guides/agent-guide.md), before implementing domain capabilities.

Collects, annotates and connects creative references, preserving what makes them useful across projects.

This is a [Smart Tool](https://github.com/microsoft/amplifier-smart-tools) which is a library with a thin CLI over it and model-backed capabilities sit behind an interface so many providers can be used.
We support [GitHub Copilot SDK](https://github.com/github/copilot-sdk), [Amplifier Agent](https://github.com/microsoft/amplifier-agent), the [OpenAI Codex SDK](https://github.com/openai/codex/tree/main/sdk/python), and the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python).

## Installation

Prerequisites:
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- For the model-backed capabilities, one of:
  - `copilot` agent provider: [GitHub CLI](https://cli.github.com/) signed in to an account with a [GitHub Copilot subscription](https://github.com/github/copilot-cli#prerequisites).
  - `amplifier-agent` agent provider: the model provider's credentials, for instance `OPENAI_API_KEY` for the default `openai/...` models. See [providers](https://github.com/microsoft/amplifier-agent/blob/main/docs/providers.md).
  - `codex` agent provider: the [Codex CLI](https://github.com/openai/codex) signed in with ChatGPT or an API key. See [authentication](https://developers.openai.com/codex/auth).
  - `claude` agent provider: `ANTHROPIC_API_KEY`, or any of its other supported modes of [authentication](https://code.claude.com/docs/en/agent-sdk/quickstart).
- (Optional) Install the Smart Tools skill so your agent knows about Smart Tools: `npx skills add microsoft/amplifier-smart-tools`

To get started:

```bash
# Install the Agent Skill so your agent knows about it.
npx skills add robotdad/amplifier-smart-tool-curiosities
# Install the tool, choosing the provider(s) you want
uv tool install "curiosities[all | copilot | amplifier-agent | codex | claude] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities"
# Check the install; needs no credentials
curiosities manifest
```

To use it as a library:

```bash
uv add "curiosities[all] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities"
```

To update:

```bash
npx skills update curiosities   # add -g for global installs
uv tool upgrade curiosities
```

To uninstall:

```bash
npx skills remove curiosities   # add -g for global installs
uv tool uninstall curiosities
```

## Interface

```bash
# Print the tool's manifest as JSON
curiosities manifest

# Print the models the model-backed capabilities can run on, as JSON
curiosities list-intelligence-models
```

See the [CLI reference](docs/02-cli.md) for every flag and the [library reference](docs/01-library.md) for the Python surface.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to set up your development environment.
