"""Deterministic library retrieval, feedback, portability and lifecycle."""

import json
from pathlib import Path
from typing import Any
from zipfile import ZIP_DEFLATED, ZipFile

from curiosities.library.models import Annotation, Asset, Candidate, ManageRequest, Reference, WorkingSet
from curiosities.library.store import Store, digest, fail

EXPORT_KINDS = ("reference", "annotation", "receipt", "history", "selection", "action")


def manage(request: ManageRequest, library: Path | None = None) -> dict[str, Any]:
    store = Store(library)
    with store.lock:
        return _manage(request, store)


def _manage(request: ManageRequest, store: Store) -> dict[str, Any]:
    action = request.action
    if action == "info":
        return {
            "library": store.get("meta", "library"),
            "root": str(store.root),
            "config": store.maybe("meta", "config") or {},
            "retained": len(store.search()),
            "media": {
                "image": "original and decoded thumbnail",
                "video": "whole original, time excerpt, first frame only",
                "pdf": "original and first 20 pages of text",
                "html": "snapshot and text, embedded assets reported missing",
                "other": "original retention; no semantic inspection",
            },
        }
    if action == "actions":
        return {"actions": [a for a in store.rows("action") if not a["acknowledged"]]}
    if action == "acknowledge":
        row = store.get("action", request.action_id or "")
        row["acknowledged"] = True
        store.put("action", row["id"], row)
        return row
    if action == "configure":
        config = store.maybe("meta", "config") or {}
        if request.expiry_days is not None:
            config["expiry_days"] = request.expiry_days
        if request.limits is not None:
            config["limits"] = request.limits.model_dump(mode="json")
        store.put("meta", "config", config)
        return config
    if action == "present":
        refs = store.search(request.query, request.collection, request.project)
        selection = WorkingSet(
            intent=request.query or "Saved references",
            project=request.project,
            candidates=[Candidate(source=ref.source, reference_id=ref.id, coverage=ref.coverage) for ref in refs],
        )
        store.save_selection(selection)
        return selection.model_dump(mode="json")
    if action == "retrieve":
        refs = store.search(request.query, request.collection, request.project)
        return {
            "references": [ref.model_dump(mode="json") for ref in refs],
            "annotations": [
                a
                for a in store.rows("annotation")
                if a["target"] in {r.id for r in refs}
                and (a.get("project") is None or a.get("project") == request.project)
            ],
            "retrieval": "lexical; use discover for model-assisted evocative retrieval",
        }
    if action == "get":
        ref = store.reference(request.reference_id or "")
        return {
            "reference": ref.model_dump(mode="json"),
            "assets": {asset.id: str(store.asset_path(asset)) for asset in ref.assets},
            "missing_assets": [asset.id for asset in ref.assets if not store.asset_path(asset).is_file()],
            "annotations": [
                a
                for a in store.rows("annotation")
                if a["target"] == ref.id and (a.get("project") is None or a.get("project") == request.project)
            ],
        }
    if action in {"annotate", "feedback"}:
        annotation = request.annotation
        if annotation is None:
            raise fail(
                "annotation-required",
                "This operation needs an attributed annotation.",
                "Supply annotation with target, text, author and kind.",
            )
        if action == "feedback":
            selection = store.selection(request.selection_id or "", request.selection_version)
            if request.item_id not in {c.id for c in selection.candidates}:
                raise fail(
                    "selection-item",
                    "Feedback does not identify a presented item.",
                    "Use an item_id from the given selection version.",
                )
            if annotation.target != request.item_id or annotation.project != selection.project:
                raise fail(
                    "feedback-scope",
                    "Feedback target or project differs from its selection.",
                    "Keep feedback attached to that item and project.",
                )
            selection.feedback = [a for a in selection.feedback if a.id != annotation.id] + [annotation]
            store.save_selection(selection)
        else:
            if annotation.target_kind in {"work", "project-use", "excerpt"}:
                ref = store.reference(annotation.target)
                if annotation.target_kind == "project-use" and annotation.project is None:
                    raise ValueError("Project-use annotations require project scope.")
                if annotation.target_kind == "excerpt" and not (ref.source.excerpt or annotation.anchor):
                    raise ValueError("Excerpt annotations require an excerpt source or explicit anchor.")
            elif annotation.target_kind == "asset":
                if not any(a["id"] == annotation.target for row in store.rows("reference") for a in row["assets"]):
                    raise ValueError("Unknown asset target.")
            elif annotation.target_kind == "collection":
                if not any(annotation.target in row["collections"] for row in store.rows("reference")):
                    raise ValueError("Unknown collection target.")
            else:
                raise ValueError("Candidate feedback requires the feedback action and exact selection identity.")
        previous = store.maybe("annotation", annotation.id)
        if previous and previous != annotation.model_dump(mode="json"):
            raise fail(
                "annotation-conflict",
                "Annotation identity is already used.",
                "Use a new ID for a revision; preserve the earlier feedback.",
            )
        store.put("annotation", annotation.id, annotation.model_dump(mode="json"))
        return annotation.model_dump(mode="json")
    if action in {"remove", "delete", "restore"}:
        ref = store.reference(request.reference_id or "")
        if action == "remove":
            if not request.collection:
                raise fail(
                    "collection-required",
                    "Remove requires a collection.",
                    "Specify collection membership to remove; use delete for a retained reference.",
                )
            ref.collections = [c for c in ref.collections if c != request.collection]
        else:
            if action == "delete" and not request.confirm:
                return {
                    "status": "confirmation-required",
                    "reference": ref.model_dump(mode="json"),
                    "affected_uses": [a for a in store.rows("annotation") if a["target"] == ref.id],
                    "effect": "Recoverable deletion: hide reference, retain bytes and history until restore. No permanent purge.",
                }
            ref.retained = action == "restore"
        store.save_reference(ref)
        return {"reference": ref.model_dump(mode="json"), "bytes_preserved": True}
    if action == "cleanup":
        return store.cleanup()
    if action in {"export", "import"}:
        if request.path is None:
            raise fail(
                "archive-path", "Export/import needs an archive path.", "Provide path to a Curiosities ZIP archive."
            )
        return _archive(store, request)
    raise fail("operation", f"Unsupported action {action}.", "Use a documented manage action.")


def _archive(store: Store, request: ManageRequest) -> dict[str, Any]:
    path = request.path
    assert path is not None
    if request.action == "export":
        if path.exists():
            raise fail("archive-exists", "Export destination already exists.", "Choose a new archive filename.")
        records = {kind: store.rows(kind) for kind in EXPORT_KINDS}
        assets = {a["sha256"]: Asset.model_validate(a) for ref in records["reference"] for a in ref["assets"]}
        for kind in ("selection", "history"):
            for selection in records[kind]:
                for candidate in selection["candidates"]:
                    if candidate.get("preview_asset"):
                        asset = Asset.model_validate(candidate["preview_asset"])
                        assets[asset.sha256] = asset
        manifest = {
            "schema": 1,
            "library": store.get("meta", "library"),
            "includes_media": request.include_media,
            "records": records,
        }
        with path.open("xb") as output, ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False))
            if request.include_media:
                for sha, asset in assets.items():
                    source = store.asset_path(asset)
                    if digest(source.read_bytes()) != sha:
                        raise fail(
                            "corrupt-object",
                            f"Cannot export corrupt object {sha}.",
                            "Restore the original before exporting.",
                        )
                    archive.write(source, f"objects/{sha}")
        return {
            "path": str(path.resolve()),
            "includes_media": request.include_media,
            "references": len(records["reference"]),
        }
    limits = store.limits(request.limits)
    with ZipFile(path) as archive:
        if sum(item.file_size for item in archive.infolist()) > limits.max_bytes:
            raise fail(
                "archive-limit",
                "Uncompressed archive exceeds byte limit.",
                "Increase the import byte limit for this trusted archive.",
            )
        manifest = json.loads(archive.read("manifest.json"))
        if manifest.get("schema") != 1:
            raise ValueError("Unsupported archive schema.")
        records = manifest["records"]
        refs = [Reference.model_validate(row) for row in records["reference"]]
        for row in records["annotation"]:
            Annotation.model_validate(row)
        pending: list[tuple[str, str, dict[str, Any]]] = []
        for kind in EXPORT_KINDS:
            for row in records.get(kind, []):
                key = row["receipt"]["request_id"] if kind == "receipt" else row["id"]
                existing = store.maybe(kind, key)
                if existing and existing != row:
                    raise fail(
                        "import-conflict",
                        f"Different {kind} already uses ID {key}.",
                        "Import into a separate library or resolve the conflict explicitly.",
                    )
                pending.append((kind, key, row))
        imported_assets = [asset for ref in refs for asset in ref.assets]
        for kind in ("selection", "history"):
            for row in records.get(kind, []):
                selection = WorkingSet.model_validate(row)
                imported_assets.extend(
                    candidate.preview_asset for candidate in selection.candidates if candidate.preview_asset
                )
        for asset in imported_assets:
            if manifest["includes_media"]:
                content = archive.read(f"objects/{asset.sha256}")
                if digest(content) != asset.sha256 or len(content) != asset.bytes:
                    raise ValueError("Archive object checksum/size mismatch.")
                store.blob(content, asset.filename, asset.media_type, asset.role)
        with store.connection() as db:
            for kind, key, row in pending:
                db.execute("INSERT OR IGNORE INTO records VALUES (?,?,?)", (kind, key, json.dumps(row)))
    return {
        "references": len(refs),
        "includes_media": manifest["includes_media"],
        "warning": None
        if manifest["includes_media"]
        else "Records-only import; original assets must be provided separately.",
    }
