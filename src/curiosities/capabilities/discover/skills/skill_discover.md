# Search the library and curate supplied references

Model-backed. CLI: `curiosities discover REQUEST --library PATH --model provider/model --agent-provider amplifier-agent --reasoning-effort low`. REQUEST is a JSON file or `-` for stdin. Library: `await lib.discover(DiscoverRequest(...), library, intelligence=..., agent_provider=..., model=..., reasoning_effort=...)`.

Curiosities queries only the selected reference library and caller-supplied candidate set. The caller owns external web/image/video search. Curiosities has no external-search provider, connector parameter or search-provider entry point.

Request intent is natural language. Optional project, collection, seeds (identified Source records), candidates (Candidate records with original source, optional preview_url and provenance), limits and request_id. Refine using previous_selection, previous_version and feedback in the same project. No automatic original retention: save exact selected items with collect. An empty selected library/set returns a gap before model inference or source acquisition.

Example: `{"intent":"Compare the composition of these references","candidates":[{"id":"caller-1","source":{"location":"https://example.org/original.jpg","context":{"source_page":"https://example.org/work"}},"preview_url":"https://example.org/preview.jpg"}]}`. The supplied original stays the retention target; inspecting its preview does not replace it.

Amplifier Agent is the default runtime. It receives no built-in tools, skills, MCP servers or smart-tool injection; Python performs permitted library operations and acquisition. Injected Intelligence must honor tool_policy=none. Other shipped adapters are not qualified for this capability.

Limits: seconds=120, candidates=12, inspections=6, attempts=3 (library query variants), max_bytes=512MiB for acquisition; inspection downloads are capped at 8MiB. Per-call fields override library configuration. Acquisition of supplied sources has its own limits; collect does not reuse discovery's time budget. Hard cost_usd caps fail before inference because the SDK cannot enforce them. Unmeasured cost remains unknown.

Return DiscoveryResult with request/run status, immutable selection id/version, exact candidate IDs, source/preview evidence, reasons, suggested dimensions, coverage and warnings. Metadata-only interpretations are labeled. A frame does not establish video motion. Empty results are exhausted and tell the caller to supply references; failures preserve checkpoints. Cancellation drains model runs. A bounded background inspection may finish after cancellation but cannot mutate the library.

A changed request needs a new ID. Terminal requests return their checkpoint. Existing saved sources and provenance remain valid; obsolete connector fields are rejected rather than silently running external searches. Show the result or start the optional gallery, then collect exact selected items separately.

Reasoning defaults to low. Higher effort requires an explicit reasoning_effort or --reasoning-effort override (medium/high/xhigh/max, subject to model support). No automatic escalation. Passing None in Python omits the provider setting.
