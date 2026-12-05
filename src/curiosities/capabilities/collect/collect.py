"""Retain exact sources or presented selections and return durable receipts."""

import hashlib
import json
from pathlib import Path

from curiosities.library.media import acquire
from curiosities.library.models import Annotation, Receipt, Reference, SaveRequest
from curiosities.library.store import Store, digest, fail


def collect(request: SaveRequest, library: Path | None = None) -> Receipt:
    store = Store(library)
    with store.lock:
        return _collect(request, store)


def _collect(request: SaveRequest, store: Store) -> Receipt:
    payload = request.model_dump(mode="json", exclude={"retry_partial", "limits"})
    fingerprint = digest(json.dumps(payload, sort_keys=True).encode())
    existing = store.maybe("receipt", request.request_id)
    if existing:
        if existing["fingerprint"] != fingerprint:
            raise fail(
                "request-conflict",
                "This request identity already describes another save.",
                "Use a new request_id for a different mutation.",
            )
        receipt = Receipt.model_validate(existing["receipt"])
        if receipt.status == "complete" or not request.retry_partial:
            return receipt
    selected = None
    selection_project = None
    source = request.source
    if source is None:
        selection = store.selection(request.selection_id or "", request.selection_version)
        candidates = [candidate for candidate in selection.candidates if candidate.id == request.item_id]
        if not candidates:
            raise fail(
                "selection-item",
                "The item is not in this presented selection.",
                "Use an item_id from this selection version.",
            )
        selected = candidates[0]
        selection_project = selection.project
        source = selected.source
    canonical = source.model_dump(mode="json", include={"location", "excerpt"})
    key = digest(json.dumps(canonical, sort_keys=True).encode())
    previous = store.maybe("reference", key)
    ref = Reference.model_validate(previous) if previous else Reference(id=key, source=source)
    local_changed = False
    local_path = Path(source.location).expanduser()
    if source.excerpt is None and local_path.is_file() and ref.assets:
        with local_path.open("rb") as original:
            checksum = hashlib.file_digest(original, "sha256").hexdigest()
        local_changed = checksum not in {a.sha256 for a in ref.assets if a.role in {"original", "snapshot"}}
    if (
        request.refresh
        or local_changed
        or not ref.assets
        or ref.missing
        or any(not store.asset_path(a).is_file() for a in ref.assets)
    ):
        assets, coverage, missing = acquire(store, source, store.limits(request.limits))
        ref.assets = list({(a.id, a.role): a for a in [*ref.assets, *assets]}.values())
        ref.coverage = coverage or ref.coverage
        ref.missing = missing
    ref.retained = True
    if request.collection and request.collection not in ref.collections:
        ref.collections.append(request.collection)
    store.save_reference(ref)
    if selected and selected.reason_author:
        for dimension, text in selected.dimensions.items():
            note_id = digest((request.request_id + ":dimension:" + dimension).encode())
            if not store.maybe("annotation", note_id):
                annotation = Annotation(
                    id=note_id,
                    target=ref.id,
                    text=text,
                    author=selected.reason_author,
                    kind="interpretation",
                    project=selection_project,
                    dimension=dimension,
                    evidence="; ".join(selected.coverage),
                )
                store.put("annotation", annotation.id, annotation.model_dump(mode="json"))
    if request.project or request.note:
        annotation = Annotation(
            id=digest((request.request_id + ":use").encode()),
            target=ref.id,
            text=request.note or "Selected for this project.",
            author="caller",
            kind="user-decision",
            project=request.project,
        )
        store.put("annotation", annotation.id, annotation.model_dump(mode="json"))
    receipt = Receipt(
        request_id=request.request_id,
        reference_id=ref.id,
        status="partial" if ref.missing else "complete",
        saved=[
            "source metadata",
            *[f"{a.role}: {a.filename} ({a.bytes} bytes; sha256 {a.sha256})" for a in ref.assets],
        ],
        missing=ref.missing,
    )
    store.put("receipt", request.request_id, {"fingerprint": fingerprint, "receipt": receipt.model_dump(mode="json")})
    return receipt
