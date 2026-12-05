# Manage a reference library

Deterministic. CLI: `curiosities manage REQUEST --library PATH`; stdin uses `-`. Library: `lib.manage(ManageRequest(...), library)`. Default root follows OS user-data conventions or CURIOSITIES_LIBRARY. An explicit library chooses only that library; no global library scanning.

Actions:
- info: library identity, storage root, configuration and actual media coverage.
- configure: limits object and/or expiry_days. Per-call limits override stored limits; unspecified calls use stored or installation defaults.
- retrieve: optional query, collection and project; returns retained references and annotations in that project or shared scope. Lexical retrieval only; discover adds model curation.
- get: reference_id and optional project; reference, resolved asset paths and scoped annotations.
- present: deterministic retrieval into an addressable selection with id/version for gallery or caller presentation.
- annotate: annotation with target ID, target_kind (work, asset, excerpt, collection or project-use), optional anchor, text, author, kind (observation/interpretation/user-decision), optional project/dimension/evidence. New revisions use new annotation IDs.
- feedback: annotation plus selection_id/version and item_id; exact presented item/project required.
- actions: pending select/save/comment/ask actions queued by gallery or lib.record_action. Caller owns interpretation and effects. acknowledge uses action_id after handling it.
- remove: reference_id and collection removes membership only.
- delete: reference_id returns affected uses; confirm=true hides it recoverably. Bytes/history are retained; permanent purge is not implemented. restore makes it retained again.
- cleanup: expire inactive selections using configurable expiry_days (default 30); preserve feedback history and retained originals.
- export: path to a NEW ZIP, optional include_media (default true).
- import: path to a Curiosities ZIP, optional limits. Checks checksums, format and conflicting IDs; never extracts arbitrary archive paths. Records-only imports declare absent media. Conflicts require a separate library or explicit resolution, not silent overwrite.

Returns a JSON object for the action. Source works, assets, annotations, project uses and overlapping collections remain distinct. Source originals and credentials are outside product Git. Record export/import is independent of an Amplifier session.
