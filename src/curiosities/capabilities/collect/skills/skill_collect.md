# Collect references

Deterministic. CLI: `curiosities collect REQUEST --library PATH` (use `-` for stdin). Library: `lib.collect(SaveRequest(...), library)`.

Request: source with location (local file or HTTP(S)), optional title, creator, rights, context, acquisition_connector (direct by default) and excerpt `{start,end}` in seconds; or exact selection_id, selection_version and item_id. Optional collection, project and note. request_id makes retries idempotent; a conflicting payload with the same ID fails. Set retry_partial=true to retry missing acquisition. Optional limits override library defaults. A new request with refresh=true reacquires a remote source and preserves prior assets as revisions. Local file content changes are detected automatically on new requests.

Save retains unchanged originals, including whole videos. A selected interval retains an encoded MP4 excerpt and source anchors; it does not keep the whole parent. Pages retain HTML and extracted text, reporting embedded assets not acquired. FFmpeg is required for excerpts/video thumbnails; supported codecs depend on the installed FFmpeg. PDF inspection reads at most 20 pages of text. Unsupported media can still retain the original with coverage stated.

Returns Receipt with reference_id, complete/partial status, exact saved components and missing acquisitions. A partial result is not a downloaded-original success. Read the reference through manage get for asset hashes, paths and coverage. Saving does not establish aesthetic approval.

Example input: `{"request_id":"shot-1","source":{"location":"/path/reference.mp4","excerpt":{"start":2,"end":5}},"project":"project-a","note":"Camera movement only"}`.

Direct HTTP acquisition retains the returned representation: a video hosting page is an HTML snapshot, not a downloaded video. Hosted-stream acquisition requires an installed acquisition connector. Providers register a no-argument factory under curiosities.acquisition_connectors; its fetch(source, destination, limits) writes only its destination and returns filename/media_type. Connectors must honor byte/time/access limits and publish credentials and format coverage.
