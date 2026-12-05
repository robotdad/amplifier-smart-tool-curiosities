# Discover and curate references

Model-backed. CLI: `curiosities discover REQUEST --library PATH --model provider/model --agent-provider amplifier-agent --reasoning-effort low`. Library: `await lib.discover(DiscoverRequest(...), library, intelligence=..., agent_provider=..., model=..., reasoning_effort=..., connector=...)`.

Request intent is natural language; optional project, collection, seeds (Source records), connector (library, commons or installed entry-point name), limits and request_id. Refine using previous_selection, previous_version and feedback in the same project. A changed request needs a new ID; repeating a terminal request returns its checkpoint.

Amplifier Agent is the default and the only qualified shipped runtime for this capability. It gets no built-in tools, skills or MCP servers; model reasoning produces structured proposals. All search, inspection, storage and budgets remain in deterministic code. Injected Intelligence implementations must honor tool_policy=none. Other shipped adapters remain available to other callers but are not silently used for discovery.

Commons is a public Wikimedia Commons file-search connector; network access is explicit. No account or key required; external service access can fail or be rate-limited. External candidates are inspected through available thumbnails or bounded acquisition; source content is untrusted. Installed connectors register a no-argument factory under the curiosities.search_connectors entry-point group. The replaceable SearchConnector protocol accepts query/count/timeout and returns Candidates. Library retrieval works without external search. Commons is for reference discovery, not general web search.

Limits: seconds=120, candidates=12, inspections=6, attempts=3, max_bytes=512MiB for acquisition (inspection downloads capped at 8MiB). These are provisional documented defaults. Per-call Limits override library configuration. Discovery does not save originals; collect has a separate acquisition budget. A cost_usd cap is rejected before inference because the SDK cannot guarantee pre-billing enforcement. Usage cost may be unknown. Images/PDFs/text/video frames have explicit inspection coverage; a thumbnail does not prove motion.

Return DiscoveryResult with status, request_id, immutable selection id/version, exact candidate IDs, sources, previews, reasons, inspection coverage, warnings and cost (unknown when unmeasured). Only an inspected, nonempty selection without acquisition failures can be complete. Empty results are exhausted; failures/limits preserve partial checkpoints. Cancellation drains model runs and checkpoints partial work. Background HTTP inspection can finish its bounded request after caller cancellation but performs no library mutation.

Then show the packet or start gallery. Collect exact selected items separately. Do not interpret saved material as production approval or promote project feedback globally.

Reasoning effort defaults to low in both the library and CLI. Higher effort requires an explicit override: reasoning_effort="medium"/"high"/"xhigh"/"max" in Python or --reasoning-effort with that value in the CLI, subject to model support. There is no automatic effort escalation. Passing None from Python omits the provider setting.
