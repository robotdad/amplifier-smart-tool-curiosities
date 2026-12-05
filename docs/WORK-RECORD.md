# Work record

## 2026-12-04 - Initial repository

User selected Curiosities and authorized a repository under robotdad, Smart Tool Creator init, then collaborative work on the contracts. Created a private GitHub repository and initialized with Smart Tool Creator 0.6.1, the companion skill and all four generated provider adapters. No MCP App or domain capabilities added.

Next: develop docs/00-vision.md and the project contracts using Amplifier Converge. The generated vision is a starting template, not an accepted agreement. Discussion includes finding references, selecting and saving results, natural-language retrieval, scoped annotations, cross-project use and an optional gallery. Those behaviors are not implemented.

Scaffold verification on Windows/Python 3.13.11: 134 tests passed, one skipped; lock, lint, formatting and type checks passed; deterministic conformance passed all 17 checks. Default long temporary paths caused one Claude adapter test to fail. A short test root resolved it without changing generated code. Run pytest with a fresh short --basetemp directory whose parent exists. Set PYTHONUTF8=1 for the conformance runner to avoid Windows subprocess decoding errors. No live provider calls were tested. Conformance does not establish reference-collection functionality.

## 2026-12-04 - Draft vision, contracts and runtime choice

Assignment: draft Curiosities agreements from the conversation using Converge, identify remaining decisions and use Amplifier Agent. Owner: this repository's drafting agent; the user owns acceptance of product promises. Scope excludes domain implementation, additional reference gathering and live model runs.

Replaced the vision template and added contracts for discovery/review, collection/meaning and execution/handoff, plus an reference workflow acceptance walkthrough and decision record. Documents distinguish settled choices, proposed promises, unresolved policies and actual scaffold behavior. Converge guide reviewed at 9c785283c6ef16782ad7847e3ef3ddc8ac7e6462. Used the Smart Tool Creator skill and existing generated scaffold conventions; no model-backed creator capability was invoked.

Changed omitted-provider resolution from first-installed (Copilot first) to explicit Amplifier Agent, including default model selection for injected Intelligence. Explicit alternatives remain supported; missing Amplifier raises an install remedy instead of falling back. The generated model default remains openai/gpt-6.2-sol with high reasoning; that is configuration, not evidence of live availability or a user-selected model. Runtime source/spend enforcement remains a gap before domain execution.

Verification on this working-tree revision relative to ce1e097: 132 tests passed, one skipped, using short temporary root curiosities-contract-tests. Provider tests cover default selection, explicit override and missing-Amplifier no-fallback behavior. The lower count replaces four parametrized auto-selection cases with two policy cases. Formatter normalized one test; all lock, lint, format and type checks then passed. Deterministic Smart Tool conformance passed 17/17. No live provider inference, credential verification, domain evaluation or cross-platform check performed. These results establish scaffold behavior only.

Next owner/action: discuss the decision record with the user, starting with retention guarantees and library scope; record accepted choices, then define a bounded first implementation assignment. Drafts remain local and have not been pushed. Reference capabilities remain unimplemented.

## 2026-12-05 - Vision approved and contract layout corrected

The user approved the vision and requested Converge's repository convention. Checked the reviewed Converge source: contracts live at repository root with *-contract.md filenames. Moved Curiosities contracts accordingly and updated navigation. Recorded vision approval without treating the separate contracts or implementation as approved. Kept the scaffold's authoritative docs/00-vision.md path, as specified in AGENTS.md. No product behavior changed.

## 2026-12-05 - Contracts restated in Converge structure

Revised all three draft contracts to identify their audience and promise, show an example, give numbered commitments with descriptive titles, and end with Check and Left open. Removed invented C/D clause labels. Preserved unresolved saving policies rather than adopting the assistant's earlier conversational proposals. Vision remains approved; contracts remain drafts. Moved current runtime enforcement/evidence detail out of the execution contract's normative structure; the prior work record still records that gap. No implementation changes or live runs.

## 2026-12-05 - Generic project examples

At the user's request, replaced recurring named-project references and its specific scene examples throughout the Curiosities vision, contracts, walkthrough, README and work record with generic project language. The approved vision's direction is unchanged; this is an explicitly requested wording revision. No implementation changes.

## 2026-12-05 - Collection and meaning approved

The user approved the current Collection and meaning contract and requested the next contract for review. Recorded acceptance without resolving its explicitly open retention, location/access and removal/expiry choices. Discovery and review is next; implementation remains outside the current assignment.

## 2026-12-05 - Discovery and review approved

The user approved Discovery and review and requested the next contract. Recorded acceptance with its explicitly open source connectors, media coverage and review surface still unresolved. Execution and handoff is next for review. No implementation changes.

## 2026-12-05 - Execution and handoff approved

The user approved Execution and handoff. All three drafted contracts are now approved; explicitly open decisions remain unresolved. The user requested canvas presentation for further contract review. No fourth contract exists in the current set. No implementation changes.

## 2026-12-05 - Save default agreed and recommendations supplied

The user selected original retention by default, including whole videos; selected excerpts retain source context; download failures report exactly what was saved. Updated the collection contract and decision record. Updated the existing review Page with the agreed policy and proposed defaults for remaining choices. Proposals remain unapproved. No implementation or live discovery performed.

## 2026-12-05 - Portable general-purpose proposals

Revised the review Page and repository proposals for the open-source tool rather than this local installation. Removed the machine-specific library location and fixed local discovery budgets. Proposed OS-conventional configurable storage, explicit library scope, pluggable connectors, configurable limits, headless callers and optional gallery, portable records and configurable cleanup. Consolidated conflicting recommendation lists into one current proposal set. Save retention remains agreed; other proposals remain for review. No implementation changes.

## 2026-12-05 - Accepted additions and implementation planning

The user accepted the revised general-purpose proposals, requested incorporation in the contracts and an implementation-plan walkthrough before building. Updated each contract with the accepted promises, removed superseded open choices and consolidated the index into pointers to authoritative agreements. Drafted docs/04-implementation-plan.md with component boundaries, incremental integrated outcomes, dependency/runtime qualification and completion evidence. The plan remains proposed; no domain implementation, live provider runs or new reference acquisition performed.

Verification for this documentation revision: relative links and git diff --check passed; lock, lint, format and type checks passed. Pytest returned 131 passed, one skipped and one failed in the existing Claude skills-plugin directory rename test (WinError 5). A second run with a shorter temporary root reproduced it. No code changed; the failure remains unresolved and is not a domain-quality result. Plan review Page: https://chatgpt.com/space/page_1e81cfae433881918cde1856e2264f2c.

## 2026-12-05 - Initial Curiosities implementation

Authority: user said "go ahead and build it" after approving vision, contracts and portable proposals. Implemented in this product repository; example library and public reference media are outside product Git under projects/curiosities/first-build. No changes to other runtime/model repositories or remote machines.

Delivered public library functions and thin CLI capabilities: collect, manage, discover and gallery, plus headless record_action. SQLite metadata and content-addressed immutable files use configurable OS-conventional storage and portable file locking. Records separate works, assets/revisions, excerpts, collections and attributed/scoped annotations. Saves return durable exact receipts; request identities reconcile repeated mutations. Local changed sources preserve revisions; explicit refresh supports remote revisions. Whole videos and MP4 time excerpts use FFmpeg/FFprobe; images, HTML snapshots, text and PDF text have explicit inspection coverage. Missing acquisition yields partial receipts. Scope does not imply access to another library.

Discovery uses Amplifier Agent through Intelligence, with no built-in tools, skills, MCP servers or smart-tool injection. Python owns connector access, bounded inspection and persistence. Added public Commons search, injectable/entry-point search and acquisition connectors, bounded curation and suggested dimensions with provenance, checkpoints, active-run leases and cancellation. Per-call fields override library limits. A dollar cap is rejected before inference because a hard cap cannot be enforced. Cost is reported unknown where unmeasured. Discovery never implicitly retains originals.

The optional loopback gallery shows exact working sets and queues select/save/comment/ask actions for the caller. Headless callers use the same data/actions. Export/import includes source relationships, annotations, receipts, selections and preview media with hash validation and conflict detection. Records-only imports explicitly qualify absent media. Cleanup runs explicitly and periodically during ordinary library use, expiring temporary selection records while preserving meaningful feedback and all stored bytes. Deletion is recoverable; no permanent media purge. Automatic approval review rejected the proposed permanent deletion of unreferenced media as a risk to recoverable user material; removed that proposed action rather than seeking broader deletion authority.

Verification on Windows/Python 3.13: 148 tests passed, one skipped; lock/lint/format/type checks passed. Tests cover exact originals/checksums, repeated and concurrent saves, changed revisions, partial retry, whole video/excerpts, HTML/PDF, scoped annotations, export/import/corruption, cleanup/recoverable deletion, gallery HTTP actions, model cancellation, run leases/resumption, and CLI/help parity. Fixed a reproduced transient Windows directory-rename failure in the existing Claude skill plugin publisher with a bounded retry and regression check. Deterministic conformance passed all 17 checks through Smart Tool Creator 0.6.1. Wheel build/content checks confirmed gallery HTML, prompt, capability skills and direct dependency references are packaged.

Live evidence: Commons query returned valid sources. Amplifier's cached ChatGPT subscription token was expired; no token was copied or credential store changed. Installed the optional Amplifier Copilot provider in this isolated environment and verified its model listing. The first live query was too narrow and exhausted without candidates; broadened query guidance. Live visual curation initially degraded to metadata because the provider drops historical images after submit-tool continuation. A minimal tool-free vision probe confirmed pixel transport. Image curation now uses a tool-free turn with locally validated JSON; text planning uses structured submission. Evidence_used reporting prevents metadata-only judgments from becoming completed visual review. live-discovery-4.json shows two visually grounded references curated through amplifier-agent 0.31.0, github-copilot/gpt-6.2-sol. Both exact selections were saved as original images with complete receipts in save-receipts.json. Earlier partial/failed results were preserved. No billed dollar amount was available; only bounded subscription calls were used.

Browser verification in Edge: both real previews rendered, source links and rights appeared, and a comment reached the durable action queue. Removed raw attribution markup from presentation and improved gallery layout. This establishes the initial caller/library/browser connection; relevance and usefulness still require real user reactions.

Limits: Windows exercised; Linux/macOS execution remains unverified. Video inspection uses a first frame, not motion understanding. PDF inspection extracts text from up to 20 pages, not full visual layout. Embedded page assets not acquired are listed missing. Direct hosting-page URLs retain HTML, not hosted streams; installed acquisition connectors can extend this. No preconfigured team service, permanent purge, model training or production generation. Numeric resource defaults are provisional and configurable; broader relevance/scale and provider evaluation remain follow-up work. The live gallery is a temporary local demo, not a startup service.

Final verification: 149 passed, one skipped; all prek checks passed; final Smart Tool Creator conformance 17/17. The rebuilt wheel installed in an isolated environment without provider extras, rendered every capability skill and completed a deterministic original save. A fresh-library external Commons discovery without seeds completed with three visually inspected/curated candidates (external-result.json). Source/test/dependency fingerprint: 9c03c579be500fc77ce7e5a35c1491f3f890bee81c7310f99517046878061b27. The Edge gallery was rechecked after presentation fixes and left open as a temporary local demo.

Final deadline/idempotency review included provider preflight in the bounded run and rechecks terminal requests under the mutation lock. Reverified: 149 passed, one skipped; all prek checks passed. Final source/test/dependency fingerprint: 287e08addf89ae5f2a050252e3bf9abf3dfddd424838bd8b9bc5da12486fbfcb.

## 2026-12-05 - Low reasoning effort by default

User requested low as the default with higher effort available only by explicit override. Changed the shared default to low and made the CLI use that shared constant. Updated README, library/CLI documentation and discovery skill. Added regressions that inspect model requests for default low and explicit medium/high/xhigh/max through both the library and CLI, plus the low-level AgentRequest default. Existing historical high-effort entries above describe prior revisions. No automatic escalation or provider/model change was added.

Verification for the low-default revision: 160 tests passed, one skipped; lock, lint, formatting and type checks passed. Updated the existing Copilot adapter test to expect low when effort is omitted. No live model calls were needed for this change.

## 2026-12-05 - Clarified search ownership

The user reasonably understood the contract's search/query/discovery language to concern Curiosities' library, with external search owned by the caller. The assistant had introduced the broader interpretation without surfacing it explicitly. At the user's request, revised the contracts to make library search, caller-owned external discovery and acquisition of identified references distinct. Aligned vision, decision index, walkthrough and implementation plan. Earlier external-search-connector direction is superseded; historical implementation evidence above remains historical.

Implementation follow-up: remove external search planning and bundled external-search interfaces from Curiosities, preserve library retrieval and supplied-source acquisition, and verify no external search calls occur from a library query. Acquisition may retrieve the identified work and its required resources, but may not hunt for additional works. No runtime code or stored references changed in this documentation revision.

Verification for this documentation-only clarification: local links and diff checks passed; prek lock/lint/format/type checks passed; 160 existing tests passed, one skipped. Those tests do not verify the new no-external-search boundary; implementation changes and corresponding regressions remain pending.

## 2026-12-05 - Assignment: reconcile search ownership

Owner: implementing agent in this repository. Outcome owner: user. Authority: user explicitly requested removal of external search, retention of library search and supplied-source acquisition, preservation of saved references, and application of Converge. Applicable agreements: Discovery and review commitments 1/2/8, Collection and meaning retention/provenance, and Execution and handoff recovery/verification. Scope includes library/CLI request surfaces, prompts, acquisition interfaces, tests and current documentation. No reference deletion, schema migration, new search connector or external discovery run is authorized or needed.

Expected result: Curiosities has no external search implementation or injection/entry-point surface; empty-library queries return a gap to the caller; identified supplied URLs/files still support inspection and original retention. Saved files, metadata and annotations remain unchanged. Preserve historical source/connector provenance as data. Capture a read-only fingerprint of the existing personal library before and after; test a legacy-format saved-reference fixture and exact supplied-URL acquisition. Verify refusal of obsolete external-search configuration, no search/network activity for library-only queries, scope isolation, low-effort defaults, provider/CLI contracts, conformance and packaging.

Documentation: current promises belong in contracts, the route forward in the plan, and changes/evidence here. Remove the revision banner at the top of the plan and date-by-date clarification text from contract openings; preserve the rationale in this work record. Existing gallery helpers serve earlier working sets only, with no active search workers. Continue independently within this bounded assignment.

### Outcome: search ownership reconciliation

Delivered: removed CommonsConnector, SearchConnector, connector_by_name and the external-search entry-point surface. Removed DiscoverRequest.connector and the Python connector argument; obsolete JSON is rejected. Semantic query planning is library-only. Added explicit Candidate handoff alongside existing Source seeds, preserving source vs preview identity and provenance. Refinement can reuse an identified prior working set. Empty library/set returns a caller-actionable gap without inference or acquisition. Supplied source acquisition and its replaceable adapters remain. No stored-schema migration or reference rewrite occurred.

Updated capability skill, manifest router, library/CLI docs and README examples together. Contracts state current promises with agreement history linked here. Replaced the plan's revision banner and historical build sequence with the current route and acceptance boundaries. Current responsibility guidance in the existing review Pages was aligned; their repository links identify the authoritative documents. The change record belongs here, not at the top of the plan or inside a contract's opening promise.

Verification: 164 tests passed, one skipped on Windows/Python 3.13. New integrated cases prove no acquisition/search from library-only requests, empty-library behavior without credentials, obsolete configuration rejection, legacy source provenance, exact supplied-preview inspection followed by original-URL saving, and export/import followed by offline library reuse. Lock/lint/format/type and local documentation checks passed. Smart Tool Creator conformance passed 17/17. The rebuilt wheel contains acquisition interfaces and no external-search implementation; isolated installation without model extras completed empty-library reporting and supplied-file retention.

Live check through Amplifier Agent, github-copilot/gpt-6.2-sol at default low effort: library-only lighting query returned the saved Petra reference 0d79c9fefe456e9a42c642e2cb7f5752375251f37aed8242e7d4257406fec4c6. Read-only before/after snapshots prove identical saved-reference records, all 10 annotations, receipts and both object hashes, including the original. Evidence lives outside product Git under projects/curiosities/maintenance/library-boundary. No external search run was performed for this assignment. Historical references/results remain intact; previous read-only gallery processes are not active search workers.

Assignment complete. Caller integrations must now supply externally discovered candidates; they cannot inject a search provider into Curiosities. Broader relevance, provider and non-Windows qualification remain existing follow-up work, not established by these checks.

## 2026-12-05 - Website and identity exploration assignment

Owner: Codex, with the user owning identity selection and repository visibility. Authority: user requested a GitHub Pages site using the available Smart Tools template and several logos to review. Scope: a static tool page, installation and use guidance consistent with current contracts, three editable vector identity directions, build/deployment setup, and review previews. Use the canonical Smart Tools theme v0.3.0 at 98e98035320b69f8f25c2808e238ab7ff4ca6dff. Preserve the shared shell and distinguish illustrated examples from actual tool output. No personal reference media or library data enters the website or product Git.

Expected evidence: generated page and identity review rendered at desktop and mobile widths; local asset/link and copy/menu checks; repository-required checks; Pages deployment if supported by the private repository's plan. A public site is requested, but changing repository visibility is not inferred from that request. Prepare the full reviewable result before bringing any visibility decision to the user. No runtime or library changes are required.

### Outcome: website and identity preview

Prepared a one-page product site with the unchanged canonical v0.3.0 theme, original reference-card illustration, copyable installation and use prompts, ownership boundaries consistent with the contracts, and current qualification limits. A small wrapper registers the local product and provisional cabinet mark; product CSS fixes dark-band contrast without forking the shared renderer. Three editable SVG logo directions (cabinet, curious eye, field notes) have a responsive identity review. These remain proposals; none is user-approved. No personal reference image, collection data or credential was copied into the site. Existing tool installation and saved library are unaffected.

Verification on Windows/Edge: 1440px desktop and 390px phone renders, loaded images, real product SVG geometry, local asset links, clipboard install prompt, mobile menu open/close, and no horizontal overflow or browser errors. Screenshots and the browser-check receipt are under projects/curiosities/site-review outside product Git. Visual review caught and fixed an SVG namespace issue and dark-band text contrast. The generated site includes llms.txt, local fonts and their licenses. Full regression: 164 passed, one skipped. Shared theme source is preserved byte-for-byte; it is excluded from product formatting/type checks rather than reformatted as product code.

GitHub Pages create request returned HTTP 422: "Your current plan does not support GitHub Pages for this repository." The repository remains private and Pages is not live. Website workflow is prepared to build review artifacts and deploy main or an explicitly requested branch once Pages is available. Installation links intentionally name feat/reference-library because main still holds the scaffold. Codex owns the prepared branch and handoff; the user owns identity selection and any repository visibility change needed for publication. Do not call the intended github.io address a deployed result.

Delivered revision 6495c21 on codex/curiosities-site. Draft review: https://github.com/robotdad/amplifier-smart-tool-curiosities/pull/1, targeting feat/reference-library. Both GitHub-hosted Website builds passed for that revision (runs 47580557443 and 47580560183); artifact upload succeeded and deployment was correctly skipped. Local preview is http://127.0.0.1:8786/ with logo review at /identity/. Publishing and identity selection remain for the user; this assignment has not changed repository visibility or merged the draft.

## 2026-12-05 - Approved cabinet identity and public site publication

Authority: user explicitly approved making the repository public and publishing the site, selected A for now, and requested centering the upper-left and lower-right motifs. Owner: Codex for delivery. Center the motifs in the 20 by 22 unit compartments and align the remaining dot and dash to the same compartment centers. Preserve B/C as review alternatives and prior identity evidence. Merge the checked implementation and site into main so installation links resolve to the working tool; do not expose the separate personal library. Verify the corrected SVG, main-branch installation links, repository visibility, Pages deployment and live assets. Existing approved contracts continue unchanged.

Delivered: centered upper-left arch at (22, 21) and lower-right house at (42, 43), with dot and dash aligned to their compartment centers. Selected A is reflected in site/review documentation, SVG originals, the favicon and page mark. Corrected revision 5832538 passed the existing browser and repository checks; regression remained 164 passed, one skipped. Published through PR #1, merged at 9363b903de97be242606da81439d0a630c1e04b1. Repository visibility is public by explicit user approval, and GitHub Pages uses the Website workflow. Homepage: https://robotdad.github.io/amplifier-smart-tool-curiosities/.

Live verification: HTTPS page, llms.txt, favicon and cabinet SVG returned 200; the live cabinet asset hash matches the corrected local SVG. Installation skill and library documentation on main are readable anonymously. Edge rendered the public site at desktop and phone widths with loaded images, visible SVG geometry, working mobile menu, no horizontal overflow and no browser errors. Screenshots and live-verification.json are outside product Git under projects/curiosities/site-review. Deployment run: https://github.com/robotdad/amplifier-smart-tool-curiosities/actions/runs/47581071332. Existing installed runtime and personal reference library were not changed. Publication assignment is complete; future identity refinement remains user-directed.
