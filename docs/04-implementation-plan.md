# Curiosities implementation plan

Status: implementation authorized by the user on 2026-12-05. The initial library/CLI, retention, bounded Amplifier discovery, optional gallery and lifecycle paths are implemented. The stages below retain their design intent; delivery evidence and remaining limitations are in WORK-RECORD.md. This is an initial release candidate, not proof of every provider, format or platform.

Current implementation gap: the bundled Commons external-search path and related public parameters still implement the earlier interpretation. They must be removed or relocated to the calling harness, with regressions proving that library search never initiates external discovery. This revision changes agreements and planning only.

## Boundaries of the parts

The calling harness owns conversation, project direction, creative decisions and external search. Curiosities owns selected-library search and the inspection, annotation and curation of library works and caller-supplied candidates. Deterministic library operations own identities, persistence, scope, selections and receipts. Acquisition adapters retrieve identified sources; external search integrations belong to the caller; media adapters produce supported previews, excerpts and inspection evidence. Amplifier Agent reasons through the existing Intelligence interface. The optional gallery presents library results and returns scoped actions to the caller.

Keep these parts in the Curiosities repository initially. Internal reusable modules are shared library code, not separate services or repositories. Extract a separate library only when a real independent consumer and maintenance boundary justify it. Preserve the scaffold rule: domain capabilities live under capabilities/<name>/, lib.py is the public facade, and core remains limited to manifest/skill infrastructure.

## 1. Define interfaces and qualify uncertain dependencies

Write typed conceptual requests/results for discover, inspect, save, retrieve, annotate, present and manage-library operations, with capability boundaries reviewed against the smart-tool spec before adding commands. These are candidate operations, not seven preordained model-backed tools. Identify which are deterministic and which need Amplifier reasoning. Keep natural-language discovery and feedback distinct from exact deterministic mutations.

Define work, asset, excerpt, annotation, collection, project use, working set and run identities. A selection refers to an item plus its presented selection version. A save receipt describes actual retained artifacts, missing pieces and source/version links. Define retry identity and configuration precedence before effects can occur.

Define the candidate handoff from caller search tools: identified source URLs/files, provenance, preview locations and relevant intent. Evaluate acquisition adapters against access, credentials, source links, previews, cancellation and cost visibility. Evaluate video excerpt/page snapshot dependencies and supported formats. Qualify Amplifier Agent's tool access and cancellation: current scaffold full-access execution does not enforce the contract. Design constrained tool/workspace access and observable budget accounting before live discovery. SDK installation alone is not qualification.

**Evidence:** a dependency/capability matrix, example requests/results for success and partial failure, and a bounded evaluation proposal with limits and stop criteria. No connector purchase or live paid run is implied. Implementation language, database/index and exact schemas are engineering choices once their consequences are understood.

## 2. Connect the first small complete path

Implement a minimal deterministic vertical path using a supplied local image: acquire unchanged bytes, establish source identity, create a preview, show an addressable selection, save it with a receipt, add scoped project-use notes and retrieve it from a new caller session. Use the typed library through its thin CLI wrapper to verify both surfaces. Prototype storage with a local transactional metadata store and content-addressed files; treat SQLite plus ordinary files as a candidate mechanism, not a product promise.

Introduce the configurable library root, temporary/retained separation and one personal-library default here. Keep equivalent content separate from assertions that two source works are identical. Commit metadata/file transitions so interruption can be reconciled. Library operations must work without model credentials.

**Evidence:** original checksum preservation, exact receipt-to-file correspondence, retrieval after restart, retry without duplicate effects, two independent project uses and no implicit search of another library. This is a development milestone, not completion of the agreed first slice.

## 3. Complete retention and inspection across the initial media

Extend the same path to supplied URLs, documents/pages, whole videos and selected video excerpts. Retain whole originals by default. For an excerpt retain its bytes, source identity and time/page/region anchors; full-parent retention is requested separately. Page snapshots report embedded-asset coverage. Declare supported formats and inspection capabilities explicitly.

Implement partial receipts, cancellation, bounded acquisition and recovery before broad acquisition. Reports distinguish originals, excerpts, snapshots, previews and metadata. Inspection records what was examined; video frame sampling or captions are not a whole-video viewing claim. Separate discovery limits from download limits.

**Evidence:** an image, a document/page, a whole video and a selected excerpt complete the same save/retrieve path. Exercise unavailable downloads, inaccessible embedded assets, interrupted writes, large transfers and unsupported formats. No unavailable original is silently represented as successfully retained.

## 4. Add bounded smart discovery and retrieval

Use Amplifier Agent for semantic library queries, inspection of supplied candidates, annotation, comparison and scoped refinement. Remove external search planning, bundled search connectors and external-search configuration from Curiosities; the caller uses its own search capabilities and supplies identified references. Preserve source acquisition and existing saved references. It cannot directly bypass persistence or budget controls. Library retrieval or supplied candidates create a working set; saving is a separate exact action with declared persistence authority.

Start retrieval with deterministic metadata/text filters plus model-assisted relevance over bounded candidates; evaluate whether semantic indexing is needed to satisfy evocative cross-media retrieval. Do not commit to an embedding service before measuring the gap. Carry inspection coverage and evidence into the returned curated packet; keep the broader bank queryable.

A request passes outcome, selected library/scope, seeds, relevant project decisions and budgets. The return passes run/request version, status, selected IDs/reasons, previews, evidence, coverage, receipts and remaining uncertainty. Resume by durable identities rather than requiring the original Amplifier session.

**Evidence:** find -> show -> save selected items -> refine -> retrieve in another project, with varied inspected results. Include empty results, expired or stale selections, inaccessible sources, scoped preferences, cancellation, retries and unenforceable cost caps. Measure relevance with human review separately from contract tests. Calibrate numeric defaults through bounded experiments, recording unknown cost rather than inventing it.

## 5. Add the optional browser gallery

Present the same working sets and retained references through an on-demand gallery. Selection, comment and question actions carry stable identities, selection version and project scope back to the caller. The caller continues the creative conversation. Preserve a fully usable headless path and avoid a separate gallery database.

Choose the transport after inspecting how intended callers launch the gallery and receive actions. Local browser serving may be one adapter; a desktop host or always-running service must not become a library prerequisite.

**Evidence:** review and act on the same set through a headless caller and browser. Reorder results before submitting older feedback, reconnect to the set and verify that exact selections remain resolvable. Inspect actual media rendering and action delivery, not just server responses.

## 6. Finish library lifecycle, portability and delivery

Complete export/import with declared media inclusion, relationship preservation and collision behavior. Add explicit removal and recoverable deletion, configurable temporary expiry and ordinary-use cleanup. The initial temporary expiry default is 30 days of inactivity, subject to evidence; retained originals and meaningful history never expire as working-set debris.

Verify operating-system data locations and explicit roots, library isolation, migration/recovery and path handling on each supported platform. Document dependencies and format coverage. Publish capability skills/help and actual library/CLI interfaces together. Keep user libraries, credentials and generated previews out of product Git. Publication remains a separate authorized action.

**Evidence:** move an exported library between roots and verify records, relationships and declared asset coverage; remove collection membership without deleting originals; interrupt deletion/cleanup and reconcile safely. Run Smart Tool conformance and checks against the delivered revision. Record platform-specific evidence and qualify untested claims.

## How to review the sequence

First review the division of responsibility and the order above. Then define the first bounded implementation assignment with its owner, scope, dependencies, limits and completion evidence. The first assignment should settle the small set of interfaces and uncertain dependencies needed for the first complete local path, rather than attempt the whole architecture at once.

All six stages together fulfill the initial scope; an early storage path alone is not the finished smart tool. Useful scoped feedback and evidence-backed technique suggestions belong in the first slice. Automated global preference promotion, model training, a team-hosting service and production-media generation are outside it.
