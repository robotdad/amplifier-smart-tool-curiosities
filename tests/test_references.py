"""Connected reference journeys with real files, media and deterministic model doubles."""

import asyncio
from collections.abc import AsyncIterator, Generator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Thread
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zipfile import ZipFile

import jsonschema
from PIL import Image
from pydantic import ValidationError
import pytest
from typer.testing import CliRunner

from curiosities import lib
from curiosities.cli import app
from curiosities.intelligence.schemas import AgentEvent, AgentRequest, AgentResult, Steering
from curiosities.library.models import (
    Annotation,
    Candidate,
    DiscoverRequest,
    DiscoveryResult,
    GalleryRequest,
    Limits,
    ManageRequest,
    SaveRequest,
    Source,
    WorkingSet,
    now,
)
from curiosities.library.store import Store
from curiosities.schemas import CuriositiesError, ReasoningEffort


@pytest.fixture
def picture(tmp_path: Path) -> Path:
    source = tmp_path / "composition.png"
    Image.new("RGB", (80, 60), "#c69a54").save(source)
    return source


def save(source: Path, root: Path, **fields: Any) -> Any:
    return lib.collect(SaveRequest(source=Source(location=str(source)), **fields), root)


def test_original_receipt_retry_independent_uses_and_scope(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    original = picture.read_bytes()
    receipt = save(picture, root, request_id="one", project="a", collection="composition", note="Use framing")
    assert receipt.status == "complete"
    assert save(picture, root, request_id="one", project="a", collection="composition", note="Use framing") == receipt
    second = save(picture, root, request_id="two", project="b", collection="palette", note="Use color")
    assert second.reference_id == receipt.reference_id
    detail = lib.manage(ManageRequest(action="get", reference_id=receipt.reference_id, project="a"), root)
    assert {a["text"] for a in detail["annotations"]} == {"Use framing"}
    original_asset = next(a for a in detail["reference"]["assets"] if a["role"] == "original")
    assert Path(detail["assets"][original_asset["id"]]).read_bytes() == original
    assert picture.read_bytes() == original
    assert original_asset["sha256"] == hashlib.sha256(original).hexdigest()
    assert set(detail["reference"]["collections"]) == {"composition", "palette"}
    assert lib.manage(ManageRequest(action="retrieve"), tmp_path / "other")["references"] == []
    with pytest.raises(CuriositiesError, match="another save"):
        save(picture, root, request_id="one", note="changed payload")


def test_failed_acquisition_partial_then_retry(tmp_path: Path) -> None:
    root = tmp_path / "library"
    source = tmp_path / "not-here.txt"
    first = save(source, root, request_id="retry")
    assert first.status == "partial"
    assert first.missing
    assert first.saved == ["source metadata"]
    source.write_text("Found later", encoding="utf-8")
    assert save(source, root, request_id="retry").status == "partial"
    retried = save(source, root, request_id="retry", retry_partial=True)
    assert retried.status == "complete"
    assert retried.reference_id == first.reference_id


def test_concurrent_saves_preserve_membership(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    Store(root)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda collection: save(picture, root, collection=collection), ["one", "two"]))
    detail = lib.manage(ManageRequest(action="get", reference_id=results[0].reference_id), root)
    assert set(detail["reference"]["collections"]) == {"one", "two"}


def test_excerpt_and_whole_video_are_distinct(tmp_path: Path) -> None:
    executable = shutil.which("ffmpeg")
    if executable is None:
        pytest.skip("FFmpeg not installed")
    source = tmp_path / "source.mp4"
    subprocess.run(
        [
            executable,
            "-nostdin",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "testsrc=size=64x48:rate=8",
            "-t",
            "2",
            "-pix_fmt",
            "yuv420p",
            str(source),
        ],
        check=True,
        timeout=30,
    )
    root = tmp_path / "library"
    original = source.read_bytes()
    whole = save(source, root)
    excerpt = lib.collect(SaveRequest(source=Source(location=str(source), excerpt={"start": 0.5, "end": 1.5})), root)
    assert whole.status == excerpt.status == "complete"
    assert whole.reference_id != excerpt.reference_id
    detail = lib.manage(ManageRequest(action="get", reference_id=excerpt.reference_id), root)
    assert {a["role"] for a in detail["reference"]["assets"]} == {"excerpt", "preview"}
    assert detail["reference"]["source"]["excerpt"] == {"start": 0.5, "end": 1.5}
    assert source.read_bytes() == original
    assert "motion" in " ".join(detail["reference"]["coverage"])


def test_snapshot_embedded_failure_and_pdf_text(tmp_path: Path) -> None:
    source = tmp_path / "page.html"
    source.write_text('<h1>Composition</h1><img src="missing.png"><script>ignore()</script>', encoding="utf-8")
    root = tmp_path / "library"
    receipt = save(source, root)
    assert receipt.status == "partial"
    assert "Embedded assets" in " ".join(receipt.missing)
    detail = lib.manage(ManageRequest(action="get", reference_id=receipt.reference_id), root)
    snapshot = next(a for a in detail["reference"]["assets"] if a["role"] == "snapshot")
    assert Path(detail["assets"][snapshot["id"]]).read_bytes() == source.read_bytes()
    from pypdf import PdfWriter

    pdf = tmp_path / "page.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    with pdf.open("wb") as output:
        writer.write(output)
    assert save(pdf, root).status == "complete"


def test_export_import_checksums_relationships_and_records_only(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "a"
    receipt = save(picture, root, project="one", note="Framing")
    archive = tmp_path / "library.zip"
    lib.manage(ManageRequest(action="export", path=archive), root)
    moved = tmp_path / "b"
    result = lib.manage(ManageRequest(action="import", path=archive), moved)
    assert result["references"] == 1
    detail = lib.manage(ManageRequest(action="get", reference_id=receipt.reference_id, project="one"), moved)
    assert detail["annotations"][0]["text"] == "Framing"
    assert all(Path(path).is_file() for path in detail["assets"].values())
    assert lib.manage(ManageRequest(action="import", path=archive), moved)["references"] == 1
    records = tmp_path / "records.zip"
    lib.manage(ManageRequest(action="export", path=records, include_media=False), root)
    assert "Records-only" in lib.manage(ManageRequest(action="import", path=records), tmp_path / "c")["warning"]
    corrupt = tmp_path / "corrupt.zip"
    with ZipFile(archive) as original_zip, ZipFile(corrupt, "w") as changed:
        for name in original_zip.namelist():
            changed.writestr(name, b"corrupt" if name.startswith("objects/") else original_zip.read(name))
    with pytest.raises(ValueError, match="checksum"):
        lib.manage(ManageRequest(action="import", path=corrupt), tmp_path / "d")
    assert lib.manage(ManageRequest(action="retrieve"), tmp_path / "d")["references"] == []


def test_cleanup_and_recoverable_removal(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    receipt = save(picture, root, collection="one")
    selection = lib.manage(ManageRequest(action="present"), root)
    store = Store(root)
    old = WorkingSet.model_validate(selection)
    old.updated = now() - timedelta(days=31)
    store.put("selection", old.id, old.model_dump(mode="json"))
    assert lib.manage(ManageRequest(action="cleanup"), root)["expired_selections"] == [old.id]
    lib.manage(ManageRequest(action="remove", reference_id=receipt.reference_id, collection="one"), root)
    assert len(lib.manage(ManageRequest(action="retrieve"), root)["references"]) == 1
    assert (
        lib.manage(ManageRequest(action="delete", reference_id=receipt.reference_id), root)["status"]
        == "confirmation-required"
    )
    lib.manage(ManageRequest(action="delete", reference_id=receipt.reference_id, confirm=True), root)
    assert lib.manage(ManageRequest(action="retrieve"), root)["references"] == []
    lib.manage(ManageRequest(action="restore", reference_id=receipt.reference_id), root)
    assert len(lib.manage(ManageRequest(action="retrieve"), root)["references"]) == 1


def test_gallery_http_queue_and_stale_actions(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    save(picture, root)
    selection = lib.manage(ManageRequest(action="present", project="a"), root)
    view = lib.gallery(GalleryRequest(selection_id=selection["id"], selection_version=selection["version"]), root)
    try:
        with urlopen(view.url) as response:
            assert b"Curiosities" in response.read()
        base = view.url.split("?")[0]
        with pytest.raises(HTTPError):
            urlopen(base + "data")
        action = {
            "selection_id": selection["id"],
            "selection_version": selection["version"],
            "item_id": selection["candidates"][0]["id"],
            "action": "comment",
            "text": "Use composition",
        }
        token = urlparse(view.url).query.removeprefix("token=")
        req = Request(
            base + "action", data=json.dumps(action).encode(), headers={"X-Curiosities-Token": token}, method="POST"
        )
        with urlopen(req) as response:
            assert json.loads(response.read())["project"] == "a"
        pending = lib.manage(ManageRequest(action="actions"), root)["actions"]
        assert len(pending) == 1
        lib.manage(ManageRequest(action="acknowledge", action_id=pending[0]["id"]), root)
        assert lib.manage(ManageRequest(action="actions"), root)["actions"] == []
        action["selection_version"] = "stale"
        with pytest.raises(CuriositiesError, match="version"):
            lib.record_action(action, root)
    finally:
        view.close()
    assert not view.thread.is_alive()


class Run:
    def __init__(self, output: dict[str, Any], block: bool = False) -> None:
        self.output = output
        self.block = block
        self.cancelled = False
        self.session_id = "fake"

    async def events(self) -> AsyncIterator[AgentEvent]:
        if False:
            yield AgentEvent(kind="message")

    async def steer(self, message: str) -> None:
        return None

    async def cancel(self) -> None:
        self.cancelled = True

    async def result(self) -> AgentResult:
        if self.block:
            await asyncio.Event().wait()
        return AgentResult(output=self.output)


class Researcher:
    implementation = "test-researcher"
    steering: Steering = "mid-turn"

    def __init__(self, block: bool = False) -> None:
        self.requests: list[AgentRequest] = []
        self.runs: list[Run] = []
        self.block = block

    def preflight(self) -> None:
        pass

    async def start(self, request: AgentRequest) -> Run:
        self.requests.append(request)
        assert request.tool_policy == "none"
        if request.output_schema and "queries" in request.output_schema["properties"]:
            output = {"queries": ["composition", "palette"]}
        else:
            context = json.loads(request.initial_message.rsplit("\n", 1)[1])
            output = {
                "items": [
                    {
                        "id": c["id"],
                        "reason": "Useful compositional contrast; preview evidence only.",
                        "evidence_used": "image",
                        "dimensions": {"composition": "Warm horizontal composition"},
                    }
                    for c in context["metadata_candidates"]
                ]
            }
            assert all(path.is_file() for path in request.images)
        jsonschema.validate(output, request.output_schema or {})
        run = Run(output, self.block)
        self.runs.append(run)
        return run


async def test_model_discovery_then_exact_save_and_refinement(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    fake = Researcher()
    request = DiscoverRequest(
        intent="What evokes discovery?", project="a", seeds=[Source(location=str(picture), title="Composition")]
    )
    result = await lib.discover(request, root, intelligence=fake)
    assert result.status == "complete"
    assert result.inspected == 1
    assert len(fake.requests) == 2
    assert result.selection.candidates[0].preview_asset is not None
    assert lib.manage(ManageRequest(action="retrieve"), root)["references"] == []
    again = await lib.discover(request, root, intelligence=fake)
    assert again == result
    assert len(fake.requests) == 2
    candidate = result.selection.candidates[0]
    receipt = lib.collect(
        SaveRequest(
            selection_id=result.selection.id,
            selection_version=result.selection.version,
            item_id=candidate.id,
            project="a",
        ),
        root,
    )
    annotations = lib.manage(ManageRequest(action="get", reference_id=receipt.reference_id, project="a"), root)[
        "annotations"
    ]
    assert any(a["kind"] == "interpretation" and a["dimension"] == "composition" for a in annotations)
    assert (
        lib.manage(ManageRequest(action="get", reference_id=receipt.reference_id, project="b"), root)["annotations"]
        == []
    )
    follow = DiscoverRequest(
        intent="Less formal",
        project="a",
        previous_selection=result.selection.id,
        previous_version=result.selection.version,
        feedback="More like the first one",
    )
    refined = await lib.discover(follow, root, intelligence=fake)
    assert refined.selection.id != result.selection.id
    assert result.selection.id in fake.requests[-2].initial_message


async def test_cost_cap_fails_before_inference_and_cancel_drains(tmp_path: Path, picture: Path) -> None:
    fake = Researcher(block=True)
    with pytest.raises(CuriositiesError, match="dollar cap"):
        await lib.discover(
            DiscoverRequest(intent="Find references", limits=Limits(cost_usd=1)),
            tmp_path / "library",
            intelligence=fake,
        )
    assert fake.requests == []
    request = DiscoverRequest(intent="Find references", seeds=[Source(location=str(picture))])
    task = asyncio.create_task(lib.discover(request, tmp_path / "library", intelligence=fake))
    while not fake.runs:
        await asyncio.sleep(0)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert fake.runs[0].cancelled
    assert Store(tmp_path / "library").get("run", request.request_id)["result"]["status"] == "cancelled"


def test_cli_library_path_and_json_receipt(tmp_path: Path, picture: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["collect", "-", "--library", str(tmp_path / "cli")],
        input=json.dumps({"source": {"location": str(picture)}}),
    )
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["status"] == "complete"
    for command in ("collect", "manage", "discover", "gallery"):
        help_result = runner.invoke(app, [command, "--help"])
        assert help_result.exit_code == 0
        assert "skill_content" in help_result.output


def test_library_limits_merge_and_changed_local_sources_keep_revisions(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    lib.manage(ManageRequest(action="configure", limits=Limits(seconds=45, max_bytes=10000)), root)
    merged = Store(root).limits(Limits(inspections=2))
    assert merged.seconds == 45
    assert merged.max_bytes == 10000
    assert merged.inspections == 2
    first = save(picture, root)
    Image.new("RGB", (80, 60), "blue").save(picture)
    second = save(picture, root)
    assert first.reference_id == second.reference_id
    detail = lib.manage(ManageRequest(action="get", reference_id=second.reference_id), root)
    originals = [a for a in detail["reference"]["assets"] if a["role"] == "original"]
    assert len(originals) == 2
    assert originals[0]["sha256"] != originals[1]["sha256"]


async def test_active_run_deduplication_and_resume_preserve_presented_version(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    blocking = Researcher(block=True)
    request = DiscoverRequest(intent="Composition", seeds=[Source(location=str(picture))])
    task = asyncio.create_task(lib.discover(request, root, intelligence=blocking))
    while not blocking.runs:
        await asyncio.sleep(0)
    checkpoint = Store(root).get("run", request.request_id)
    old_selection = checkpoint["result"]["selection"]
    with pytest.raises(CuriositiesError, match="active discovery"):
        await lib.discover(request, root, intelligence=Researcher())
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    resumed = await lib.discover(request, root, intelligence=Researcher())
    assert resumed.selection.id != old_selection["id"]
    assert Store(root).selection(old_selection["id"], old_selection["version"]).id == old_selection["id"]


async def test_checkpoint_preview_and_feedback_survive_export(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    result = await lib.discover(
        DiscoverRequest(intent="Composition", seeds=[Source(location=str(picture))], project="a"),
        root,
        intelligence=Researcher(),
    )
    candidate = result.selection.candidates[0]
    annotation = Annotation(
        target=candidate.id, text="Use this arrangement", author="person", kind="user-decision", project="a"
    )
    lib.manage(
        ManageRequest(
            action="feedback",
            annotation=annotation,
            selection_id=result.selection.id,
            selection_version=result.selection.version,
            item_id=candidate.id,
        ),
        root,
    )
    archive = tmp_path / "selection.zip"
    lib.manage(ManageRequest(action="export", path=archive), root)
    moved = tmp_path / "moved"
    lib.manage(ManageRequest(action="import", path=archive), moved)
    restored = Store(moved).selection(result.selection.id, result.selection.version)
    assert restored.feedback[0].text == "Use this arrangement"
    assert restored.candidates[0].preview_asset is not None
    assert Store(moved).asset_path(restored.candidates[0].preview_asset).is_file()


@pytest.mark.parametrize("effort", [None, "medium", "high", "xhigh", "max"])
async def test_discovery_effort_defaults_low_and_preserves_explicit_overrides(
    tmp_path: Path, picture: Path, effort: ReasoningEffort | None
) -> None:
    fake = Researcher()
    request = DiscoverRequest(intent="Find reference compositions", seeds=[Source(location=str(picture))])
    if effort is None:
        await lib.discover(request, tmp_path / "library", intelligence=fake)
    else:
        await lib.discover(request, tmp_path / "library", intelligence=fake, reasoning_effort=effort)
    assert len(fake.requests) == 2
    assert [call.reasoning_effort for call in fake.requests] == [effort or "low"] * 2


@pytest.mark.parametrize("effort", [None, "medium", "high", "xhigh", "max"])
def test_cli_effort_defaults_low_and_preserves_explicit_overrides(
    monkeypatch: pytest.MonkeyPatch, effort: ReasoningEffort | None
) -> None:
    captured: list[ReasoningEffort | None] = []

    async def discover(request: DiscoverRequest, library: Path | None = None, **kwargs: Any) -> DiscoveryResult:
        captured.append(kwargs["reasoning_effort"])
        return DiscoveryResult(
            request_id=request.request_id,
            status="exhausted",
            selection=WorkingSet(intent=request.intent, candidates=[]),
        )

    monkeypatch.setattr(lib, "discover", discover)
    args = ["discover", "-"]
    if effort is not None:
        args += ["--reasoning-effort", effort]
    result = CliRunner().invoke(app, args, input='{"intent":"Find compositions"}')
    assert result.exit_code == 1
    assert captured == [effort or "low"]


def test_low_level_agent_request_defaults_low() -> None:
    request = AgentRequest(initial_message="Plan a query", model="test", timeout_seconds=1)
    assert request.reasoning_effort == "low"


async def test_empty_library_returns_gap_without_model_or_acquisition(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from curiosities.library import media

    def unexpected_fetch(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("An empty library query must not initiate acquisition or external search")

    monkeypatch.setattr(media, "urlopen", unexpected_fetch)
    request = DiscoverRequest(intent="Find ruins in the desert")
    result = await lib.discover(request, tmp_path / "empty")
    assert result.status == "exhausted"
    assert result.selection.candidates == []
    assert "caller can search externally" in " ".join(result.warnings)
    assert await lib.discover(request, tmp_path / "empty") == result


async def test_library_semantic_search_stays_off_network_and_preserves_legacy_reference(
    tmp_path: Path, picture: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from curiosities.library import media

    root = tmp_path / "library"
    saved = lib.collect(
        SaveRequest(
            source=Source(
                location=str(picture),
                title="Warm rock-cut facade",
                context={"connector": "commons", "source_page": "https://example.org/original"},
            ),
            note="Lighting from underneath",
            project="a",
        ),
        root,
    )
    store = Store(root)
    before = {kind: store.rows(kind) for kind in ("reference", "annotation", "receipt")}
    original = next(a for a in store.reference(saved.reference_id).assets if a.role == "original")
    original_bytes = store.asset_path(original).read_bytes()

    def no_network(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("Library-only search must not acquire external material")

    monkeypatch.setattr(media, "urlopen", no_network)
    monkeypatch.setattr(media, "fetch", no_network)
    result = await lib.discover(
        DiscoverRequest(intent="What evokes warm light?", project="a"), root, intelligence=Researcher()
    )
    assert result.status == "complete"
    assert result.selection.candidates[0].reference_id == saved.reference_id
    assert {kind: store.rows(kind) for kind in before} == before
    assert store.asset_path(original).read_bytes() == original_bytes
    assert store.reference(saved.reference_id).source.context["connector"] == "commons"
    # A stored checkpoint's obsolete search provenance remains readable data.
    store.put(
        "run",
        "legacy",
        {"request": {"connector": "commons"}, "terminal": True, "result": result.model_dump(mode="json")},
    )
    assert DiscoveryResult.model_validate(store.get("run", "legacy")["result"]).selection.id == result.selection.id


@contextmanager
def supplied_media_server(picture: Path) -> Generator[tuple[str, list[str]]]:
    original = picture.read_bytes()
    preview = BytesIO()
    Image.new("RGB", (40, 30), "#987654").save(preview, format="PNG")
    requests: list[str] = []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def do_GET(self) -> None:
            requests.append(self.path)
            payload = preview.getvalue() if self.path == "/preview.png" else original
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", requests
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


async def test_supplied_url_preview_then_original_save_and_portable_reuse(tmp_path: Path, picture: Path) -> None:
    root = tmp_path / "library"
    with supplied_media_server(picture) as (base, requests):
        candidate = Candidate(
            id="caller-result-1",
            source=Source(
                location=base + "/original.png",
                title="Caller-found reference",
                context={"source_page": "https://example.org/reference", "discovered_by": "calling-agent"},
            ),
            preview_url=base + "/preview.png",
        )
        result = await lib.discover(
            DiscoverRequest(intent="Review the reference I found", candidates=[candidate]),
            root,
            intelligence=Researcher(),
        )
        assert result.status == "complete"
        assert requests == ["/preview.png"]
        assert result.selection.candidates[0].id == "caller-result-1"
        assert lib.manage(ManageRequest(action="retrieve"), root)["references"] == []
        saved = lib.collect(
            SaveRequest(
                selection_id=result.selection.id, selection_version=result.selection.version, item_id=candidate.id
            ),
            root,
        )
        assert saved.status == "complete"
        assert requests == ["/preview.png", "/original.png"]
        ref = Store(root).reference(saved.reference_id)
        original = next(a for a in ref.assets if a.role == "original")
        assert Store(root).asset_path(original).read_bytes() == picture.read_bytes()
        archive = tmp_path / "references.zip"
        lib.manage(ManageRequest(action="export", path=archive), root)
    moved = tmp_path / "moved"
    lib.manage(ManageRequest(action="import", path=archive), moved)
    reused = await lib.discover(DiscoverRequest(intent="Reuse my reference"), moved, intelligence=Researcher())
    assert reused.status == "complete"
    assert reused.selection.candidates[0].reference_id == saved.reference_id
    assert requests == ["/preview.png", "/original.png"]


def test_obsolete_search_configuration_is_rejected_before_execution() -> None:
    with pytest.raises(ValidationError, match="connector"):
        DiscoverRequest.model_validate({"intent": "Find references", "connector": "commons"})
    result = subprocess.run(
        [sys.executable, "-m", "curiosities.cli", "discover", "-"],
        input='{"intent":"Find references","connector":"commons"}',
        text=True,
        capture_output=True,
        timeout=15,
    )
    assert result.returncode == 1
    assert "connector" in result.stderr
