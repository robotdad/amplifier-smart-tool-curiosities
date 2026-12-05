# Library Reference

The reference capabilities below implement the [approved contracts](../contracts/README.md). Provider and platform qualification limits are recorded in [the work record](WORK-RECORD.md).

Every capability of Curiosities is reachable from `curiosities.lib`.
All other surfaces, including the CLI, are thin wrappers over the library and add no capability of their own.

A failure the library can name raises `CuriositiesError` from `curiosities.schemas`, with a stable `code` to branch on, a `message`, and a `remedy`.

## Reference capabilities

Public request/record types live in `curiosities.library.models`. Import capability functions from `curiosities.lib`.

```python
from pathlib import Path
from curiosities import lib
from curiosities.library.models import SaveRequest, Source, ManageRequest

root = Path("my-library")
receipt = lib.collect(SaveRequest(source=Source(location="reference.png")), root)
references = lib.manage(ManageRequest(action="retrieve"), root)
```

- `collect(SaveRequest, library=None) -> Receipt`: originals, selected time excerpts, scoped notes and exact durable receipts. Repeating a request ID is idempotent; different payloads conflict. New save requests preserve changed local-source revisions. Acquisition limits are separate from discovery.
- `manage(ManageRequest, library=None) -> dict`: info/configure, retrieve/get/present, annotate/feedback, actions/acknowledge, collection removal, recoverable delete/restore, cleanup and ZIP export/import. See `curiosities manage --help` for request fields and action behavior.
- `await discover(DiscoverRequest, library=None, intelligence=None, agent_provider=None, model=None, reasoning_effort="low") -> DiscoveryResult`: semantic search of the selected library, limited inspection and curation of library works and caller-supplied references. No automatic original retention. Resumable runs and exact selection versions survive interruption; empty or metadata-only results are qualified, not treated as completed visual review.
- `gallery(GalleryRequest, library=None) -> Gallery`: explicit on-demand loopback server. Read `.url`; call `.close()` when finished.
- `record_action(payload, library=None) -> dict`: same exact select/save/comment/ask actions as the gallery, usable without a browser. The caller reads pending actions with manage, applies its interpretation/effects, then acknowledges them.

The default library follows OS user-data conventions; CURIOSITIES_LIBRARY or an explicit root overrides it. Each library has its own identity and no implicit access to another. Per-call Limits fields override library fields, which override installation defaults. Temporary-state expiry defaults to 30 days. Cleanup expires selection records and preserves meaningful feedback and stored bytes; permanent media purge is not implemented.

The caller owns external web/image/video search. `DiscoverRequest` accepts `seeds` (identified Source records) and `candidates` (Candidate records with source, optional preview_url and provenance). `previous_selection`/`previous_version` can identify a previously supplied working set for refinement. Library-only retrieval does not acquire new sources; an empty library/set returns an exhausted result with a gap for the caller, without model inference.

Acquisition connectors register under `curiosities.acquisition_connectors` and implement `fetch(source, destination, limits)`. They retrieve specified references and necessary resources; they do not discover additional works. Direct URLs retain the returned representation: a hosting page is not the hosted video.

The former `DiscoverRequest.connector`, Python `connector=` argument, Commons implementation and search-connector entry points are removed. Callers must search externally and supply candidates instead. Existing library files need no migration: saved originals, annotations, receipts, selections and historical connector provenance remain readable and unchanged.

Images, PDFs/text/HTML, whole videos and time excerpts have explicit acquisition/inspection coverage. Video thumbnails inspect one frame; PDF text extraction covers at most 20 pages. Web-page embedded media not acquired is reported as missing. Other file types retain originals but do not claim content inspection. FFmpeg/FFprobe on PATH are required for video operations. Hard dollar caps are rejected before inference because the SDK cannot enforce them; reported cost remains unknown when unmeasured.

## Intelligence

Model-backed capabilities run through the `Intelligence` protocol in `curiosities.intelligence.interface`:

```python
class Intelligence(Protocol):
    implementation: str
    steering: Steering  # "mid-turn", "queued", or "restart"

    def preflight(self) -> None: ...
    async def start(self, request: AgentRequest) -> AgentRun: ...


class AgentRun(Protocol):
    session_id: str | None

    def events(self) -> AsyncIterator[AgentEvent]: ...
    async def steer(self, message: str) -> None: ...
    async def cancel(self) -> None: ...
    async def result(self) -> AgentResult: ...
```

`preflight` raises `CuriositiesError` naming what to configure when the implementation cannot run.
`start` starts one agent and returns an `AgentRun` to stream its events, steer it, cancel it, or await its result. The request, event, and result models are in `curiosities.intelligence.schemas`.
Generic scaffold adapters default to full access and no approval prompts. Curiosities discovery uses Amplifier Agent with tool_policy="none": no built-in tools, skills or MCP servers; only structured submission is available. Other shipped runtime adapters are not qualified for discovery. Without a workspace it works in a new temporary folder, removed when the run ends.
Setting `AgentRequest.resume` to an earlier `AgentResult.session_id` continues that session instead of starting a fresh one, so the agent keeps what it learned.

A model-backed library function is `async def`: it awaits `result()` and cancels the run if it is interrupted.

`resolve_intelligence(agent_provider)` returns a shipped implementation, one per agent provider, each installed through the extra of the same name:

- `copilot`: `CopilotIntelligence`, built on the [GitHub Copilot SDK](https://github.com/github/copilot-sdk) and signed in through the GitHub CLI.
- `amplifier-agent`: `AmplifierAgentIntelligence`, built on [Amplifier Agent](https://github.com/microsoft/amplifier-agent). The model is `<provider>/<model>`.
- `codex`: `CodexIntelligence`, built on the [OpenAI Codex SDK](https://github.com/openai/codex/tree/main/sdk/python) and run with the user's Codex sign-in and `~/.codex/config.toml`.
- `claude`: `ClaudeIntelligence`, built on the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) and run with the credentials Claude Code resolves, as [its docs](https://code.claude.com/docs/en/agent-sdk/quickstart) describe.

Without an agent provider named, Amplifier Agent is used, with no silent fallback. A selected provider that is not installed raises `CuriositiesError` with the command that installs it.
`select_intelligence(intelligence, agent_provider, model, DEFAULT_INTELLIGENCE_MODELS)` is what a capability calls: an injected `intelligence` wins, and `model` falls back to the agent provider's entry in `DEFAULT_INTELLIGENCE_MODELS`.
Another implementation is a module satisfying the protocol and a branch in that factory.

## Intelligence models

The models the model-backed capabilities support for the installed agent providers, with their reasoning efforts, and the default. The list is `INTELLIGENCE_MODELS` in `curiosities.schemas`, so it needs no sign-in.

```python
def list_intelligence_models() -> IntelligenceModels
```

## Manifest

The tool's `SMART_TOOL.md` as structured data: the frontmatter as fields, the Markdown below it as `Manifest.body`.

```python
def load_manifest() -> Manifest
```

## Skill

What an agent reads once it has decided to drive the tool: the manifest body and the capability list, wrapped so the reader knows where the tool's files are.
Naming a capability returns that capability's own skill instead: the same wrapper, a heading carrying the capability's name, whether it is deterministic or model-backed, and the Markdown in the `skills/` folder beside its code, which covers how to call it and what it returns.
The CLI's `--help` prints exactly this, the tool's at the root and the capability's on a command.
Raises `CuriositiesError` when the name is not a capability, naming the ones that are.

```python
def skill(capability: str | None = None) -> str
```

The capabilities the skill lists, one entry each, driven by the same table the CLI is built from:

```python
class Capability(NamedTuple):
    name: str
    summary: str
    model_backed: bool
    skill: str
    resources: tuple[str, ...] = ()
```

- `name` and `summary`: the command's name and its line in the tool's capability list.
- `model_backed`: whether it runs through the `Intelligence` interface, which decides the kind shown in both skills.
- `skill`: the capability's skill body, a Markdown file relative to the installed package root, written without frontmatter, title, or kind line because the renderer supplies them.
- `resources`: the files that body refers to, relative to the installed package root, listed under `<skill_resources>` in the capability's skill. The block is omitted when there are none.

## Version

The installed package's version, from its metadata. The CLI's `--version` prints it.

```python
def version() -> str
```

## Adding a capability

A capability's code goes in `curiosities/capabilities/<name>/`, with its prompts and templates, and its own skill at `skills/skill_<capability>.md` in that folder, named on its row in `core/skill.py` `CAPABILITIES`, and `lib.py` gets a facade function that imports it and is the only caller of it.
Each capability of the library gets a section here: what it does and when to reach for it, the signature `lib.py` exposes, what each argument means, and what it returns or raises.
Model-backed capabilities say so, and take `agent_provider`, `model`, `reasoning_effort`, and `intelligence`. `model` defaults to the agent provider's entry in `DEFAULT_INTELLIGENCE_MODELS` and `reasoning_effort` to `DEFAULT_INTELLIGENCE_REASONING_EFFORT`, both from `curiosities.schemas`.

Reasoning effort defaults to `low`. Callers can explicitly pass `reasoning_effort="medium"`, `"high"`, `"xhigh"` or `"max"` when the selected model supports it. Curiosities does not automatically raise effort. Passing `None` to the library continues to omit the setting for models that require that behavior.
