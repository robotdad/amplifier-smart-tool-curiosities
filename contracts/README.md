# Agreements and decisions

Status: all three contracts approved by the user on 2026-12-05; accepted additions are folded in; remaining engineering choices are listed in each contract. Written 2026-12-04 following [Converge's agent guide](https://github.com/microsoft/amplifier-converge/blob/9c785283c6ef16782ad7847e3ef3ddc8ac7e6462/guides/agent-guide.md).

The [vision](../docs/00-vision.md) owns purpose. Each promise has one home below. The [library reference](../docs/01-library.md) describes existing interfaces; these contracts describe intended behavior and do not introduce callable APIs.

- [Discovery and review](discovery-and-review-contract.md): finding, refining, selecting and presenting references.
- [Collection and meaning](collection-and-meaning-contract.md): retention, provenance, dimensions and learning.
- [Execution and handoff](execution-and-handoff-contract.md): bounded autonomy, context, artifacts and recovery.
- [Walkthrough and verification](../docs/03-walkthrough.md): examples that exercise those promises together.

## Settled direction

The user approved the vision on 2026-12-05 and directed that contracts follow Converge's repository convention: root-level `contracts/` with `*-contract.md` filenames. Collection and meaning is approved as of 2026-12-05, with its Left open choices unresolved. Discovery and review is also approved as of 2026-12-05, with its Left open choices unresolved. Execution and handoff is also approved as of 2026-12-05, with its Left open choices unresolved.

The user chose Curiosities, a separate repository and Smart Tool Creator initialization, Converge before domain implementation, and Amplifier Agent as the runtime. Discussed user journeys include caller-owned external discovery, saving selected results, finding evocative material already held and browsing with feedback. Current implementation evidence and limitations are recorded in the [work record](../docs/WORK-RECORD.md).

## Accepted additions on 2026-12-05

The user accepted the portable general-purpose proposals and requested they be folded into the contracts before reviewing implementation. Their promises now have these authoritative homes:

- Collection and meaning: original/excerpt/page retention, portable configurable libraries, scoped access, configurable expiry, explicit removal and export/import.
- Discovery and review: the complete initial journey with images, documents/pages and video excerpts, optional gallery/headless presentation and replaceable acquisition adapters.
- Execution and handoff: configurable budgets and precedence, separate library-retrieval/acquisition limits, runtime configuration and portable typed interfaces.

The 30-day temporary-state default is accepted as an initial default subject to evaluation. Numeric execution/transfer/storage defaults, acquisition-adapter selection, exact schemas and mechanisms remain engineering choices within the contracts. Approval of the proposals does not authorize implementation or live spending.

Next: reconcile the implementation with the clarified boundary in the [implementation plan](../docs/04-implementation-plan.md). The existing review Page is https://chatgpt.com/space/page_dace0b2cd4f4819182452047e570bded.

## External search boundary clarified on 2026-12-05

The user explained that "search" meant Curiosities searching its own library, with the caller searching externally. The earlier query/source/discovery wording was ambiguous. [Discovery and review](discovery-and-review-contract.md) now explicitly owns this boundary: Curiosities performs library search and acquires identified references; the caller owns web/image/video discovery. This supersedes the earlier bundled-search-connector direction. Acquisition adapters remain in scope.

The vision, execution contract and walkthrough/plan are aligned. The implemented Commons search path has not yet been removed; that is a recorded implementation mismatch, not evidence of authority for Curiosities to own external search.

## Agreement and change process

The user owns creative outcomes and changes to these product promises. The implementing agent owns delivery within accepted scope. Record accepted decisions here with date and source; keep proposals and unresolved choices labeled. A change to a promise updates its authoritative contract, affected assignments and verification scenarios. Routine reversible implementation choices within that scope do not require repeated permission.

Before building, identify the first bounded assignment, its owner, applicable agreements, expected evidence and limits in the work record. Completion requires evidence against the delivered revision and the intended journey, not just scaffold tests or an exported gallery. A handoff must name who continues the work; creating an artifact alone does not transfer ownership.
