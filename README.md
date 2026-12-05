# Curiosities Smart Tool

Curiosities is an open-source, library-first reference collection smart tool. It retains originals and selected video excerpts, preserves scoped meaning and provenance, retrieves across project collections, and uses Amplifier Agent to search its selected library and curate caller-supplied references. External web/image/video discovery belongs to the calling agent. An optional browser gallery returns selections and feedback to the calling agent.

The initial implementation is available locally. Windows integration tests cover retention, media excerpts, gallery actions, retries, scope and export/import. Platform support and live model/provider combinations require the evidence recorded in [the work record](docs/WORK-RECORD.md).

Collects, annotates and connects creative references, preserving what makes them useful across projects.

The [website source and preview instructions](site/README.md) use the Amplifier Smart Tools shared theme. The site and three logo directions are ready for review; GitHub Pages publication awaits a repository visibility or hosting decision.

This is a [Smart Tool](https://github.com/microsoft/amplifier-smart-tools) which is a library with a thin CLI over it and model-backed capabilities sit behind an interface so many providers can be used.
We support [GitHub Copilot SDK](https://github.com/github/copilot-sdk), [Amplifier Agent](https://github.com/microsoft/amplifier-agent), the [OpenAI Codex SDK](https://github.com/openai/codex/tree/main/sdk/python), and the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python).

Amplifier Agent is the default runtime, with no silent fallback. The generated default model remains `openai/gpt-6.2-sol`; live model access has not been qualified. Other adapters remain explicit options. Reasoning effort defaults to `low`; higher effort requires an explicit `--reasoning-effort medium|high|xhigh|max` override, or `reasoning_effort` in Python.

## Try it

```bash
# Save a reference. Use a JSON file instead of stdin on shells that need it.
echo '{"source":{"location":"reference.png"},"collection":"composition"}' | curiosities collect -
echo '{"action":"retrieve"}' | curiosities manage -
echo '{"action":"present"}' | curiosities manage -
# Use the returned id/version:
curiosities gallery SELECTION_ID SELECTION_VERSION
```

Pass `--library PATH` to choose a library. Otherwise Curiosities uses the operating system's user-data location, or CURIOSITIES_LIBRARY. Reference banks and credentials are not stored in the source repository.

For model-backed library retrieval and curation, configure an Amplifier model provider. `--model provider/model` is explicit; the runtime never silently falls back. The optional `amplifier-copilot` extra installs Amplifier's Copilot model-provider integration. This still uses Amplifier Agent, not the separate Copilot runtime adapter.

```bash
echo '{"intent":"What do we have that evokes warm light?"}' > request.json
curiosities discover request.json --model github-copilot/gpt-6.2-sol
```

Curiosities searches only the selected library. The caller searches the web using its own tools and supplies identified files/URLs through `seeds` or richer source/preview records through `candidates`. An empty library returns a gap rather than searching externally. Acquisition adapters retrieve specified works; they are not search providers. Inspect the result's coverage and warnings: a thumbnail is not full video inspection. Gallery actions are queued for the caller; a Save button does not autonomously download.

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
uv tool install "curiosities[amplifier-agent] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities"
# Check the install; needs no credentials
curiosities manifest
```

To use it as a library:

```bash
uv add "curiosities[amplifier-agent] @ git+https://github.com/robotdad/amplifier-smart-tool-curiosities"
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
