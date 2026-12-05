"""Optional loopback gallery over the same selection and action records."""

import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
from threading import Thread
from typing import Any
from urllib.parse import parse_qs, urlparse

from curiosities.library.media import PageText
from curiosities.library.models import GalleryRequest, WorkingSet, identity, now
from curiosities.library.store import Store, fail


class Gallery:
    def __init__(self, server: ThreadingHTTPServer, token: str) -> None:
        self.server = server
        self.url = f"http://127.0.0.1:{server.server_port}/?token={token}"
        self.thread = Thread(target=server.serve_forever, daemon=True)
        self.thread.start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


def gallery(request: GalleryRequest, library: Path | None = None) -> Gallery:
    store = Store(library)
    selection = store.selection(request.selection_id, request.selection_version)
    token = secrets.token_urlsafe(32)

    address = {"port": 0}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def respond(self, status: int, content: bytes, media_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", media_type)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(content)

        def authorized(self) -> bool:
            parsed = urlparse(self.path)
            supplied = self.headers.get("X-Curiosities-Token") or parse_qs(parsed.query).get("token", [""])[0]
            return (
                hmac.compare_digest(supplied, token) and self.headers.get("Host", "") == f"127.0.0.1:{address['port']}"
            )

        def do_GET(self) -> None:
            if not self.authorized():
                self.respond(403, b"Forbidden", "text/plain")
                return
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self.respond(
                    200,
                    (Path(__file__).parents[0] / "templates" / "gallery.html").read_bytes(),
                    "text/html; charset=utf-8",
                )
            elif parsed.path == "/data":
                body = _data(store, selection)
                self.respond(200, json.dumps(body).encode(), "application/json")
            elif parsed.path.startswith("/asset/"):
                wanted = parsed.path.removeprefix("/asset/")
                available = _assets(store, selection)
                asset = available.get(wanted)
                if asset is None or not asset.media_type.startswith("image/"):
                    self.respond(404, b"Preview unavailable", "text/plain")
                else:
                    try:
                        self.respond(200, store.asset_path(asset).read_bytes(), asset.media_type)
                    except OSError:
                        self.respond(404, b"Preview unavailable", "text/plain")
            else:
                self.respond(404, b"Not found", "text/plain")

        def do_POST(self) -> None:
            if not self.authorized() or urlparse(self.path).path != "/action":
                self.respond(403, b"Forbidden", "text/plain")
                return
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                self.respond(413, b"Invalid action size", "text/plain")
                return
            try:
                payload = json.loads(self.rfile.read(length))
                action = record_action(payload, store.root)
                self.respond(200, json.dumps(action).encode(), "application/json")
            except Exception as error:
                self.respond(400, str(error).encode(), "text/plain")

    server = ThreadingHTTPServer(("127.0.0.1", request.port), Handler)
    address["port"] = server.server_port
    return Gallery(server, token)


def record_action(payload: dict[str, Any], library: Path | None = None) -> dict[str, Any]:
    store = Store(library)
    selection = store.selection(payload.get("selection_id", ""), payload.get("selection_version"))
    if payload.get("item_id") not in {c.id for c in selection.candidates} or payload.get("action") not in {
        "select",
        "save",
        "comment",
        "ask",
    }:
        raise fail(
            "gallery-action",
            "Unknown action or item in this selection.",
            "Use select, save, comment or ask with a presented item.",
        )
    text = payload.get("text", "")
    if not isinstance(text, str) or len(text) > 10000:
        raise ValueError("Action text must be at most 10000 characters.")
    action = {
        "id": identity(),
        "selection_id": selection.id,
        "selection_version": selection.version,
        "item_id": payload["item_id"],
        "action": payload["action"],
        "text": text,
        "project": selection.project,
        "created": now().isoformat(),
        "acknowledged": False,
    }
    store.put("action", action["id"], action)
    return action


def _assets(store: Store, selection: WorkingSet) -> dict[str, Any]:
    assets = {}
    for candidate in selection.candidates:
        if candidate.preview_asset:
            assets[candidate.preview_asset.id] = candidate.preview_asset
        if candidate.reference_id:
            for asset in store.reference(candidate.reference_id).assets:
                if asset.role == "preview":
                    assets[asset.id] = asset
    return assets


def _data(store: Store, selection: WorkingSet) -> dict[str, Any]:
    body = selection.model_dump(mode="json")
    for candidate in body["candidates"]:
        if candidate["source"].get("creator"):
            author = PageText()
            author.feed(candidate["source"]["creator"])
            candidate["source"]["creator"] = " ".join(author.text)
        preview = candidate.get("preview_asset")
        if preview is None and candidate["reference_id"]:
            preview = next(
                (
                    a.model_dump(mode="json")
                    for a in store.reference(candidate["reference_id"]).assets
                    if a.role == "preview"
                ),
                None,
            )
        candidate["preview_id"] = preview["id"] if preview else None
    return body
