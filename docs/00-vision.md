# Curiosities vision

Status: approved by the user on 2026-12-05. This vision establishes product direction; it does not claim implementation or approve the separate draft contracts.

Curiosities helps creative agents discover, keep, understand and reconnect reference works, preserving both where a reference came from and what makes it useful in a particular creative situation.

## Intended experience

Start with ordinary language: "Find me landscape references." The caller searches externally when needed and asks Curiosities what its library already holds, or supplies candidates for inspection. See useful, varied candidates, react to them, and say "save these two" without first inventing a taxonomy. Later ask "What do we have that evokes a sense of discovery?" and recover relevant works across projects, including unexpected connections with a clear explanation.

A reference can contribute architecture, atmosphere, camera movement, sound, composition, story function or a production technique. It need not contribute everything in the work. Images, vector work, text, 3D scenes, interactive scenes, audio and video belong in the vision. A technique learned from a workbook is useful alongside a photograph or a selected camera blocking revision. Implementation coverage will be stated per medium.

## Responsibility

The calling harness owns the creative conversation, project direction, external web/image/video search and presentation to the person. Curiosities searches its selected reference library and inspects, organizes and curates library works and candidates supplied by the caller. It can acquire a supplied file/URL or a recorded source; it does not independently search external sites for new works. A shared library makes deterministic storage, identity, provenance and retrieval operations available without a model. The tool is a library; CLI and optional gallery integrations are adapters.

The person can browse, select, comment and ask through the calling experience. Curiosities supplies addressable materials and records those actions precisely. It must not turn ideation into a document full of questions or require a gallery server for ordinary library use.

## What success means

A saved reference remains understandable beyond the chat that found it. A future project can discover it without inheriting another project's taste decisions. The caller receives a compact, useful selection and can retrieve the broader collection without loading everything into model context. Missing sources, uninspected portions and uncertain interpretations remain visible.

Feedback improves scoped retrieval and reusable techniques through attributable evidence. It does not silently rewrite a person's preferences, overwrite source media or claim a technique was successful merely because an agent suggested it.

## Boundaries

Curiosities is not the studio's production harness, media generator or final creative director. It can represent references relevant to image generation, vectors, Three.js, Blender, hosted or local video generation and combinations of them. Choosing and executing a production pipeline remains with the caller and its production tools.

Search is not automatic retention; retention is not approval for production; inspiration is not an instruction to copy a whole work. Unknown rights remain unknown. Repository code contains no private reference bank, credentials or generated media.

See [contracts and decisions](../contracts/README.md) for the current observable promises and [the work record](WORK-RECORD.md) for actual evidence.
