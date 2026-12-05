# Curiosities implementation plan

Curiosities retrieves from its selected library and inspects, annotates, curates and retains references supplied by calling agents. Calling agents own external web/image/video discovery. The [contracts](../contracts/README.md) define the promises; the [work record](WORK-RECORD.md) records assignments, changes and verification.

## Responsibilities and connections

- Calling harness: conversation, external search, creative decisions and source-candidate handoff.
- Curiosities library: identities, scope, immutable originals, selections, annotations, receipts and recovery.
- Model-backed capabilities: semantic library queries and curation of existing or supplied materials through Amplifier Agent, with low effort by default and explicit overrides.
- Acquisition adapters: retrieve an identified supplied/recorded work and necessary resources within access and limits.
- Gallery and CLI: adapters over the same library. Gallery actions return to the caller for interpretation and effects.

Keep these parts in the Curiosities repository initially. A separate shared-library repository needs a real independent consumer and maintenance boundary. Domain capabilities remain under capabilities/<name>/, lib.py is the public facade, and core holds manifest/skill infrastructure.

## Delivery sequence

1. **Constrain the request boundary.** Remove external-search implementations, provider injection and search-provider entry points. Requests accept intent, library/collection/project scope, identified seeds/candidates, feedback and limits. Reject obsolete external-search configuration explicitly. Preserve candidate identity, preview/source distinctions and original-source provenance.
2. **Connect retrieval and candidate handoff.** Generate semantic queries only for the selected library. If it is empty and no candidates are supplied, return the gap to the caller without inference or acquisition. Curate explicitly supplied sources or an identified prior selection through the same bounded flow. The caller searches externally when needed.
3. **Retain acquisition and preservation.** Keep direct file/URL acquisition and replaceable acquisition adapters. Preserve exact receipts, original/excerpt retention, library isolation, recoverable removal and export/import. Stored source metadata may contain historical provider names; retain these as provenance, not execution instructions. No saved-library migration or reference deletion is required by the search-boundary change.
4. **Align the calling surfaces.** Update library signatures, CLI/help, prompts, examples and capability skills together. Give callers an explicit handoff shape for original URLs, preview URLs, source context and stable candidate IDs. Keep the gallery usable for earlier saved selections.
5. **Verify the promised boundary.** Exercise library-only retrieval with acquisition/search unavailable; empty-library gap reporting; caller-supplied preview inspection followed by original retention; obsolete-field rejection; legacy provenance; and export/import followed by offline reuse. Compare saved-reference records, annotations, receipts and original hashes before and after. Run provider/CLI regressions, conformance and a provider-free wheel install against the delivered revision.

## Evidence and ownership

The implementing agent owns the bounded assignment through integration, verification and handoff. Record the checked revision, conditions, observations and limits in WORK-RECORD.md. Existing passing tests are not evidence of a newly changed promise; add checks that can detect its plausible violations.

Keep platform/provider/format coverage explicit. Follow-up engineering includes wider format and platform qualification, relevance/scale evaluation and numeric budget calibration. Future acquisition adapters remain bounded to identified works. External search integrations stay with calling harnesses.
