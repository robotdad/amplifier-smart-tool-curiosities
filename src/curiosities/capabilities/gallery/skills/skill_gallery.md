# Present a working set

Deterministic, optional. CLI: `curiosities gallery SELECTION_ID SELECTION_VERSION --library PATH --port 0`. Library: `view = lib.gallery(GalleryRequest(...), library)`; inspect view.url and call view.close() when done. CLI runs until Ctrl+C. Nothing starts a server implicitly.

The gallery binds only 127.0.0.1 with a generated access token, serves previews from that exact library selection and queues select/save/comment/ask actions. It never silently downloads, approves or deletes works. No separate gallery database. Headless callers can use the same selections and `lib.record_action(payload, library)` without any server.

The caller receives actions using manage actions and acknowledges after applying its own interpretation/effects. A save action must be resolved into collect with exact selection/version/item identity. Source links open original sources; absent previews say so. UI content is text escaped. The token URL should be treated as private.
