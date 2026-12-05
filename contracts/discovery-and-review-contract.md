# Discovery and review

Status: approved by the user on 2026-12-05. Includes the additional proposals accepted by the user on 2026-12-05. Choices listed under Left open remain engineering decisions.

For people looking for references, calling agents and Curiosities. The promise: an ordinary creative request becomes a reviewable selection with enough source evidence and stable identity to support reactions and saving.

**Example:** "Find me landscape references" produces a varied selection the caller can show. "More like the second one, less formal" refers to the second item in that presented selection, even if later results are reordered.

## Commitments

1. **Start from ordinary intent.** Accept a natural-language intent with optional seeds, project context, scoped decisions, library/source scope and limits. A complete brief or taxonomy is not required to begin. Ask only when missing information changes authority or prevents a useful next action; otherwise state an interpretation and search within bounds.

2. **Own discovery within the assignment.** The smart tool owns query formulation, source selection within permission, inspection, deduplication and iterative discovery. The caller sets purpose and limits and may also supply already-found works. Library-only retrieval and direct import do not require external search.

3. **Make results inspectable.** Results expose stable item IDs, source locations, accessible previews or explicit preview failures, relevant excerpt anchors, why each item fits, important contrasts and what was actually inspected. Metadata-only hits are labeled. Never claim to have watched a whole clip from its thumbnail or read a workbook from its title. Empty or inaccessible results are not a successful visual review.

4. **Resolve feedback against what was shown.** "More like the second one, less formal" resolves against the exact presented selection version. Preserve the person's wording and distinguish it from the tool's interpretation. If the selection cannot be resolved, return the ambiguity rather than guessing after reordering results.

5. **Distinguish discovery from retention.** Search produces a working set. "Save these two" retains only resolved selections under the [collection and meaning contract](collection-and-meaning-contract.md). "Save all" refers to an identified result set, not every unseen search hit. Retrieval can cross permitted projects without importing their project-specific preferences.

6. **Keep presentation connected to the library.** The caller owns conversational presentation and creative judgment. Curiosities returns preview artifacts and item/action references suitable for chat or a thin gallery adapter. Browse, select, comment and ask actions carry exact item/selection identity and scope. A UI does not silently save, approve or delete a work. Provide an optional on-demand browser gallery for larger sets over the same library operations. Support headless callers without requiring a desktop app or an always-running service. The gallery does not own a separate collection or creative conversation.

7. **Deliver a complete first journey across media.** The first slice covers finding, showing, saving selected references, refining and retrieving in another project. Include images, documents/pages and video references with time-range excerpts. Declare supported acquisition, preview and inspection operations by medium and report unsupported operations and actual coverage. Keep the reference model extensible to audio, vector, 3D and interactive works without requiring every backend at launch.

8. **Make source access replaceable.** Provide library retrieval and supplied-file/URL acquisition alongside pluggable search and acquisition connectors configured by the caller or installation. Publish connector capabilities and credential requirements. Choose the first bundled search connector through engineering evaluation. Do not require a particular account or search service for deterministic library use.

**Check:** Ask "Find me landscape references": inspect whether the returned candidates are meaningfully varied, presentable and supported by source and inspection evidence within budget. Ask "What do we have that evokes a sense of discovery?": inspect whether the tool connects a photograph, an illustration and a camera study while explaining their different contributions. An unavailable preview must be reported, not shown as a blank card treated as reviewed. Refine and reorder results, then refer to "the second one" in the original selection: the reference and feedback must remain traceable, or the ambiguity must be explicit. Exercise the connected first journey with an image, a document/page and a video excerpt. Check both a headless caller and the optional gallery against the same library state. Human review assesses relevance and useful contrast.

**Left open:** First bundled connector, dependency and account requirements for each media operation, and gallery transport/hosting details. These engineering choices must preserve the agreed headless path, media coverage and common library operations. See the [implementation plan](../docs/04-implementation-plan.md).
