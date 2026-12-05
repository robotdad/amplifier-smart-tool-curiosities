# Agreements and decisions

The contracts below are the current approved agreements. They follow [Amplifier Converge](https://github.com/microsoft/amplifier-converge).

The [vision](../docs/00-vision.md) owns purpose. Each promise has one home below. The [library reference](../docs/01-library.md) describes existing interfaces; these contracts describe intended behavior and do not introduce callable APIs.

- [Discovery and review](discovery-and-review-contract.md): finding, refining, selecting and presenting references.
- [Collection and meaning](collection-and-meaning-contract.md): retention, provenance, dimensions and learning.
- [Execution and handoff](execution-and-handoff-contract.md): bounded autonomy, context, artifacts and recovery.
- [Walkthrough and verification](../docs/03-walkthrough.md): examples that exercise those promises together.

## Settled direction

The user approved the vision on 2026-12-05 and directed that contracts follow Converge's repository convention: root-level `contracts/` with `*-contract.md` filenames. Collection and meaning is approved as of 2026-12-05, with its Left open choices unresolved. Discovery and review is also approved as of 2026-12-05, with its Left open choices unresolved. Execution and handoff is also approved as of 2026-12-05, with its Left open choices unresolved.

The user chose Curiosities, a separate repository and Smart Tool Creator initialization, Converge before domain implementation, and Amplifier Agent as the runtime. Discussed user journeys include caller-owned external discovery, saving selected results, finding evocative material already held and browsing with feedback. Current implementation evidence and limitations are recorded in the [work record](../docs/WORK-RECORD.md).

## Current responsibility boundary

The caller owns external web/image/video discovery. Curiosities searches its selected library, inspects and curates caller-supplied candidates, and acquires identified references. [Discovery and review](discovery-and-review-contract.md) is the authoritative contract for this boundary; acquisition adapters remain in scope.

Current implementation responsibilities are mapped in the [implementation plan](../docs/04-implementation-plan.md). Decisions, changes, verification and remaining limitations are recorded in the [work record](../docs/WORK-RECORD.md).

## Agreement and change process

The user owns creative outcomes and changes to these product promises. The implementing agent owns delivery within accepted scope. Record accepted decisions here with date and source; keep proposals and unresolved choices labeled. A change to a promise updates its authoritative contract, affected assignments and verification scenarios. Routine reversible implementation choices within that scope do not require repeated permission.

Before building, identify the first bounded assignment, its owner, applicable agreements, expected evidence and limits in the work record. Completion requires evidence against the delivered revision and the intended journey, not just scaffold tests or an exported gallery. A handoff must name who continues the work; creating an artifact alone does not transfer ownership.
