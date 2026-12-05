"""Transactional metadata and content-addressed objects, scoped to one library."""

from collections.abc import Generator
from contextlib import contextmanager
from datetime import timedelta
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from typing import Any

from filelock import FileLock
from platformdirs import user_data_path

from curiosities.library.models import Asset, AssetRole, Limits, Reference, WorkingSet, identity, now
from curiosities.schemas import CuriositiesError


def fail(code: str, message: str, remedy: str) -> CuriositiesError:
    return CuriositiesError(code, message, remedy)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Store:
    def __init__(self, root: Path | None = None) -> None:
        self.root = (
            (root or Path(os.environ.get("CURIOSITIES_LIBRARY") or user_data_path("curiosities", appauthor=False)))
            .expanduser()
            .resolve()
        )
        self.root.mkdir(parents=True, exist_ok=True)
        self.lock = FileLock(self.root / "mutation.lock", timeout=30)
        for folder in ("objects", "temporary"):
            (self.root / folder).mkdir(exist_ok=True)
        with self.connection() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS records (kind TEXT, id TEXT, body TEXT NOT NULL, PRIMARY KEY(kind,id))"
            )
            db.execute(
                "INSERT OR IGNORE INTO records VALUES ('meta', 'library', ?)",
                (json.dumps({"id": identity(), "schema": 1}),),
            )
        meta = self.get("meta", "library")
        if meta["schema"] != 1:
            raise fail(
                "library-version", "This library uses an unsupported schema.", "Use a compatible Curiosities version."
            )

        previous_cleanup = self.maybe("meta", "last-cleanup")
        if previous_cleanup is None or previous_cleanup["time"] < (now() - timedelta(hours=12)).isoformat():
            self.cleanup()

    def cleanup(self) -> dict[str, Any]:
        with self.lock:
            days = (self.maybe("meta", "config") or {}).get("expiry_days", 30)
            cutoff = now() - timedelta(days=days)
            active = {a["selection_id"] for a in self.rows("action") if not a["acknowledged"]}
            removed: list[str] = []
            for row in self.rows("selection"):
                selected = WorkingSet.model_validate(row)
                if selected.updated < cutoff and selected.id not in active:
                    if selected.feedback:
                        self.put("history", selected.id, selected.model_dump(mode="json"))
                    self.remove("selection", selected.id)
                    removed.append(selected.id)
            self.put("meta", "last-cleanup", {"time": now().isoformat()})
            return {
                "expired_selections": removed,
                "retained_originals_untouched": True,
                "stored_bytes_preserved": True,
                "expiry_days": days,
            }

    @contextmanager
    def connection(self) -> Generator[sqlite3.Connection]:
        db = sqlite3.connect(self.root / "library.sqlite3", timeout=30)
        try:
            with db:
                yield db
        finally:
            db.close()

    def get(self, kind: str, key: str) -> dict[str, Any]:
        with self.connection() as db:
            row = db.execute("SELECT body FROM records WHERE kind=? AND id=?", (kind, key)).fetchone()
        if row is None:
            raise fail(
                "record-not-found",
                f"No {kind} record {key} in this library.",
                "Check the library root and record identity.",
            )
        return json.loads(row[0])

    def maybe(self, kind: str, key: str) -> dict[str, Any] | None:
        try:
            return self.get(kind, key)
        except CuriositiesError as error:
            if error.code != "record-not-found":
                raise
            return None

    def rows(self, kind: str) -> list[dict[str, Any]]:
        with self.connection() as db:
            return [
                json.loads(row[0]) for row in db.execute("SELECT body FROM records WHERE kind=? ORDER BY id", (kind,))
            ]

    def put(self, kind: str, key: str, body: dict[str, Any]) -> None:
        with self.connection() as db:
            db.execute(
                "INSERT INTO records VALUES (?,?,?) ON CONFLICT(kind,id) DO UPDATE SET body=excluded.body",
                (kind, key, json.dumps(body)),
            )

    def remove(self, kind: str, key: str) -> None:
        with self.connection() as db:
            db.execute("DELETE FROM records WHERE kind=? AND id=?", (kind, key))

    def limits(self, supplied: Limits | None) -> Limits:
        configured = self.maybe("meta", "config") or {}
        merged = Limits().model_dump()
        merged.update(configured.get("limits", {}))
        if supplied is not None:
            merged.update(supplied.model_dump(exclude_unset=True))
        return Limits.model_validate(merged)

    def asset_path(self, asset: Asset) -> Path:
        if len(asset.sha256) != 64 or any(c not in "0123456789abcdef" for c in asset.sha256):
            raise fail(
                "invalid-asset", "Invalid content hash in asset record.", "Restore the library from a valid export."
            )
        return self.root / "objects" / asset.sha256

    def blob(self, data: bytes, filename: str, media_type: str, role: AssetRole) -> Asset:
        sha = digest(data)
        asset = Asset(
            id=sha, sha256=sha, filename=Path(filename).name, media_type=media_type, bytes=len(data), role=role
        )
        target = self.asset_path(asset)
        if target.exists():
            if digest(target.read_bytes()) != sha:
                raise fail(
                    "corrupt-object",
                    f"Stored content {sha} does not match its hash.",
                    "Restore the original object before saving again.",
                )
        else:
            stage = self.root / "temporary" / identity()
            try:
                stage.write_bytes(data)
                stage.replace(target)
            finally:
                stage.unlink(missing_ok=True)
        return asset

    def blob_file(self, source: Path, filename: str, media_type: str, role: AssetRole) -> Asset:
        stage = self.root / "temporary" / identity()
        checksum = hashlib.sha256()
        size = 0
        try:
            with source.open("rb") as reader, stage.open("xb") as output:
                while chunk := reader.read(1024 * 1024):
                    checksum.update(chunk)
                    output.write(chunk)
                    size += len(chunk)
            sha = checksum.hexdigest()
            asset = Asset(
                id=sha, sha256=sha, filename=Path(filename).name, media_type=media_type, bytes=size, role=role
            )
            target = self.asset_path(asset)
            if target.exists():
                with target.open("rb") as existing:
                    if hashlib.file_digest(existing, "sha256").hexdigest() != sha:
                        raise fail(
                            "corrupt-object",
                            "Existing object does not match its hash.",
                            "Restore the library object before continuing.",
                        )
            else:
                stage.replace(target)
            return asset
        finally:
            stage.unlink(missing_ok=True)

    def reference(self, key: str) -> Reference:
        return Reference.model_validate(self.get("reference", key))

    def save_reference(self, reference: Reference) -> None:
        self.put("reference", reference.id, reference.model_dump(mode="json"))

    def selection(self, key: str, version: str | None) -> WorkingSet:
        selection = WorkingSet.model_validate(self.get("selection", key))
        if version != selection.version:
            raise fail(
                "stale-selection",
                "The presented selection version does not match.",
                "Use the version returned with that working set.",
            )
        return selection

    def save_selection(self, selection: WorkingSet) -> None:
        selection.updated = now()
        self.put("selection", selection.id, selection.model_dump(mode="json"))

    def search(self, query: str = "", collection: str | None = None, project: str | None = None) -> list[Reference]:
        annotations = self.rows("annotation")
        words = query.casefold().split()
        found: list[tuple[int, Reference]] = []
        for row in self.rows("reference"):
            ref = Reference.model_validate(row)
            if not ref.retained or (collection and collection not in ref.collections):
                continue
            notes = [
                a
                for a in annotations
                if a["target"] == ref.id and (a.get("project") is None or a.get("project") == project)
            ]
            text = (
                json.dumps(ref.source.model_dump(), ensure_ascii=False).casefold()
                + json.dumps(notes, ensure_ascii=False).casefold()
            )
            score = sum(word in text for word in words)
            if not words or score:
                found.append((score, ref))
        return [ref for _, ref in sorted(found, key=lambda pair: (-pair[0], pair[1].id))]
