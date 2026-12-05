"""Bounded semantic library retrieval and curation of supplied references."""

import asyncio
from datetime import timedelta
import json
from pathlib import Path
import tempfile
import time
from typing import Any

import jsonschema
from PIL import Image

from curiosities.intelligence.interface import Intelligence, select_intelligence
from curiosities.intelligence.schemas import AgentRequest
from curiosities.library.media import acquire
from curiosities.library.models import (
    AssetRole,
    Candidate,
    DiscoverRequest,
    DiscoveryResult,
    Limits,
    Source,
    WorkingSet,
    now,
)
from curiosities.library.store import Store, digest, fail
from curiosities.schemas import (
    DEFAULT_INTELLIGENCE_MODELS,
    DEFAULT_INTELLIGENCE_REASONING_EFFORT,
    AgentProvider,
    ReasoningEffort,
)


async def _reason(
    intelligence: Intelligence,
    model: str,
    effort: ReasoningEffort | None,
    prompt: str,
    schema: dict[str, Any],
    seconds: float,
    images: list[Path] | None = None,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="curiosities-reason-") as folder:
        prepared: list[Path] = []
        for index, source in enumerate(images or []):
            target = Path(folder) / f"evidence-{index}.png"
            with Image.open(source) as picture:
                picture.convert("RGB").save(target)
            prepared.append(target)
        # Copilot forwards pixels only on the current user send; a submit-tool continuation can lose them.
        # A tool-free image turn returns JSON that we validate locally, retaining the same public result contract.
        run = await intelligence.start(
            AgentRequest(
                initial_message=(
                    "Return only one JSON object matching this schema, without Markdown fences: "
                    + json.dumps(schema)
                    + "\n"
                    + prompt
                )
                if prepared
                else prompt,
                model=model,
                reasoning_effort=effort,
                timeout_seconds=max(1, int(seconds)),
                output_schema=None if prepared else schema,
                tool_policy="none",
                images=prepared,
            )
        )
        try:
            result = await run.result()
        except BaseException:
            await run.cancel()
            raise
        if result.error or result.cancelled:
            raise fail(
                "reasoning-failed",
                result.error or "Model run was cancelled.",
                "Check the configured model or resume from the saved working set.",
            )
        output = result.output
        if output is None and prepared:
            text = result.text.strip()
            if text.startswith("```"):
                text = "\n".join(text.splitlines()[1:-1])
            output = json.loads(text)
        if output is None:
            raise fail(
                "reasoning-failed",
                "Model returned no structured answer.",
                "Check the model or resume from the saved working set.",
            )
        jsonschema.validate(output, schema)
        return output


def _inspect(
    source: Source, preview_url: str | None, limits: Limits
) -> tuple[list[tuple[bytes, str, str, AssetRole]], list[str], list[str]]:
    with tempfile.TemporaryDirectory(prefix="curiosities-inspect-") as folder:
        temporary = Store(Path(folder))
        inspected_source = Source(location=preview_url) if preview_url else source
        assets, coverage, missing = acquire(temporary, inspected_source, limits)
        selected: list[tuple[bytes, str, str, AssetRole]] = [
            (temporary.asset_path(a).read_bytes(), a.filename, a.media_type, a.role)
            for a in assets
            if a.role in {"preview", "inspection"}
        ]
        if preview_url:
            coverage.append("Inspection uses a source-provided preview, not the full original.")
        return selected, coverage, missing


async def discover(
    request: DiscoverRequest,
    library: Path | None = None,
    intelligence: Intelligence | None = None,
    agent_provider: AgentProvider | None = None,
    model: str | None = None,
    reasoning_effort: ReasoningEffort | None = DEFAULT_INTELLIGENCE_REASONING_EFFORT,
) -> DiscoveryResult:
    store = Store(library)
    limits = store.limits(request.limits)
    if limits.cost_usd is not None:
        raise fail(
            "unenforceable-cost-cap",
            "The installed SDK cannot guarantee a hard dollar cap before billing.",
            "Use an externally enforced provider limit or remove cost_usd and bound time/attempts instead.",
        )
    if intelligence is None and agent_provider not in {None, "amplifier-agent"}:
        raise fail(
            "restricted-runtime",
            "Discovery currently qualifies only Amplifier Agent with no built-in tools.",
            "Use amplifier-agent or inject an Intelligence implementation honoring tool_policy='none'.",
        )
    prior = None
    if request.previous_selection:
        prior = store.selection(request.previous_selection, request.previous_version)
        if prior.project != request.project:
            raise fail(
                "feedback-scope",
                "Refinement project differs from the earlier selection.",
                "Use the earlier project scope or start a new discovery.",
            )
    fingerprint = digest(request.model_dump_json().encode())
    checkpoint = store.maybe("run", request.request_id)
    if checkpoint:
        if checkpoint["fingerprint"] != fingerprint:
            raise fail(
                "request-conflict",
                "This discovery request ID has different context.",
                "Use a new request ID when changing direction.",
            )
        if checkpoint["terminal"]:
            return DiscoveryResult.model_validate(checkpoint["result"])
    if (
        not request.seeds
        and not request.candidates
        and not (prior and prior.candidates)
        and not store.search("", request.collection, request.project)
    ):
        selection = WorkingSet(intent=request.intent, project=request.project, candidates=[])
        result = DiscoveryResult(
            request_id=request.request_id,
            status="exhausted",
            selection=selection,
            warnings=[
                "The selected library has no retained references in this scope. The caller can search externally and supply identified candidates through seeds or candidates; Curiosities does not perform external search."
            ],
        )
        store.save_selection(selection)
        store.put(
            "run",
            request.request_id,
            {
                "fingerprint": fingerprint,
                "request": request.model_dump(mode="json"),
                "terminal": True,
                "result": result.model_dump(mode="json"),
            },
        )
        return result
    agent, chosen_model = select_intelligence(intelligence, agent_provider, model, DEFAULT_INTELLIGENCE_MODELS)
    with store.lock:
        current = store.maybe("run", request.request_id)
        if current:
            if current["fingerprint"] != fingerprint:
                raise fail(
                    "request-conflict",
                    "This request ID is already associated with different context.",
                    "Use a new ID for changed work.",
                )
            if current["terminal"]:
                return DiscoveryResult.model_validate(current["result"])
        lease = store.maybe("lease", request.request_id)
        if lease and lease["until"] > now().isoformat():
            raise fail(
                "run-active",
                "This request already has an active discovery run.",
                "Inspect its checkpoint instead of duplicating work, or wait until its lease expires.",
            )
        store.put("lease", request.request_id, {"until": (now() + timedelta(seconds=limits.seconds + 30)).isoformat()})
    selection = WorkingSet(intent=request.intent, project=request.project, candidates=[])
    result = DiscoveryResult(request_id=request.request_id, status="partial", selection=selection)
    started = time.monotonic()
    if checkpoint:
        result = DiscoveryResult.model_validate(checkpoint["result"])
        old_selection = result.selection
        selection = WorkingSet(intent=request.intent, project=request.project, candidates=old_selection.candidates)
        result.selection = selection
        result.warnings.append("Resumed from checkpoint; query planning is repeated but retained mutations are not.")

    def checkpoint_result(terminal: bool = False) -> None:
        store.save_selection(selection)
        store.put(
            "run",
            request.request_id,
            {
                "fingerprint": fingerprint,
                "request": request.model_dump(mode="json"),
                "terminal": terminal,
                "result": result.model_dump(mode="json"),
            },
        )

    checkpoint_result()
    try:
        async with asyncio.timeout(limits.seconds):
            await asyncio.to_thread(agent.preflight)
            planner_schema = {
                "type": "object",
                "properties": {"queries": {"type": "array", "items": {"type": "string"}, "maxItems": limits.attempts}},
                "required": ["queries"],
                "additionalProperties": False,
            }
            prompt = (Path(__file__).parents[0] / "prompts" / "discovery.txt").read_text(encoding="utf-8")
            context = {
                "intent": request.intent,
                "project": request.project,
                "feedback": request.feedback,
                "previous": prior.model_dump(mode="json") if prior else None,
            }
            planned = await _reason(
                agent,
                chosen_model,
                reasoning_effort,
                prompt
                + "\nPlan concise queries for the selected reference library only. Do not formulate external web queries or invent URLs. Use subject and evocative terms to retrieve existing references. Context: "
                + json.dumps(context),
                planner_schema,
                limits.seconds,
            )
            queries = [q[:500] for q in planned["queries"][: limits.attempts] if isinstance(q, str) and q.strip()] or [
                request.intent
            ]
            candidates = [c.model_copy(deep=True) for c in request.candidates]
            candidates.extend(Candidate(source=s, reason="Caller-supplied reference.") for s in request.seeds)
            if prior:
                candidates.extend(c.model_copy(deep=True) for c in prior.candidates)
            relevant = {}
            for query in [request.intent, *queries]:
                for ref in store.search(query, request.collection, request.project):
                    relevant.setdefault(ref.id, ref)
            if not relevant:
                relevant = {ref.id: ref for ref in store.search("", request.collection, request.project)}
            for ref in list(relevant.values())[: limits.candidates]:
                candidates.append(
                    Candidate(
                        source=ref.source,
                        reference_id=ref.id,
                        coverage=ref.coverage,
                        reason="Existing retained reference.",
                    )
                )
            unique: dict[str, Candidate] = {}
            for item in candidates:
                unique.setdefault(item.source.location + str(item.source.excerpt), item)
            selection.candidates = list(unique.values())[: limits.candidates]
            checkpoint_result()
            result.warnings.append(
                "Candidates come only from the selected library or caller-supplied references. Originals are retained only by an explicit save."
            )
            evidence: list[dict[str, Any]] = []
            images: list[Path] = []
            for candidate in selection.candidates[: limits.inspections]:
                item = candidate.model_dump(mode="json")
                if not candidate.reference_id:
                    remaining = max(0.1, limits.seconds - (time.monotonic() - started))
                    inspection_limits = Limits(
                        seconds=min(remaining, 20), max_bytes=min(limits.max_bytes, 8 * 1024 * 1024)
                    )
                    acquired, coverage, missing = await asyncio.to_thread(
                        _inspect, candidate.source, candidate.preview_url, inspection_limits
                    )
                    candidate.coverage = coverage or candidate.coverage
                    for data, filename, media_type, role in acquired:
                        asset = store.blob(data, filename, media_type, role)
                        if role == "preview":
                            candidate.preview_asset = asset
                            images.append(store.asset_path(asset))
                            item["image_index"] = len(images) - 1
                        elif role == "inspection":
                            candidate.inspection_text = data.decode("utf-8", errors="replace")[:12000]
                            item["extracted_text"] = candidate.inspection_text
                    if acquired:
                        result.inspected += 1
                    if missing:
                        result.warnings.extend(f"{candidate.id}: {failure}" for failure in missing)
                if candidate.reference_id:
                    reference = store.reference(candidate.reference_id)
                    for asset in reference.assets:
                        path = store.asset_path(asset)
                        if not path.is_file():
                            result.warnings.append(f"Missing retained asset for {candidate.id}: {asset.id}")
                        elif asset.role == "inspection":
                            item["extracted_text"] = path.read_text(encoding="utf-8", errors="replace")[:12000]
                        elif asset.role == "preview" and len(images) < 6:
                            images.append(path)
                            item["image_index"] = len(images) - 1
                    result.inspected += 1
                item["coverage"] = candidate.coverage
                evidence.append(item)
                checkpoint_result()
            ranking_schema = {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": {"type": "string"},
                                "reason": {"type": "string"},
                                "evidence_used": {"type": "string", "enum": ["metadata", "text", "image"]},
                                "dimensions": {"type": "object", "additionalProperties": {"type": "string"}},
                            },
                            "required": ["id", "reason", "dimensions", "evidence_used"],
                            "additionalProperties": False,
                        },
                    }
                },
                "required": ["items"],
                "additionalProperties": False,
            }
            ranked = await _reason(
                agent,
                chosen_model,
                reasoning_effort,
                prompt
                + "\nCurate candidates with useful contrasts and evidence-backed suggested dimensions (such as atmosphere, composition, motion or technique) for this intent. Report evidence_used honestly as metadata, text or image. If pixels are unavailable, use metadata and explain the limit. Never invent IDs or claim uninspected content. Images correspond to image_index.\n"
                + json.dumps(
                    {
                        "context": context,
                        "inspected": evidence,
                        "metadata_candidates": [c.model_dump(mode="json") for c in selection.candidates],
                    }
                ),
                ranking_schema,
                max(0.1, limits.seconds - (time.monotonic() - started)),
                images,
            )
            by_id = {c.id: c for c in selection.candidates}
            ordered: list[Candidate] = []
            for item in ranked["items"]:
                candidate = by_id.pop(item["id"], None)
                if candidate:
                    candidate.reason = item["reason"]
                    candidate.reason_author = f"{agent.implementation}:{chosen_model}"
                    candidate.dimensions = item.get("dimensions", {})
                    basis = item.get("evidence_used", "metadata")
                    if basis == "metadata":
                        result.warnings.append(
                            f"{candidate.id}: model curation used metadata only, not visual/content inspection."
                        )
                    elif basis == "image" and not (candidate.preview_asset or candidate.reference_id):
                        result.warnings.append(
                            f"{candidate.id}: unsupported visual evidence claim; treat as metadata only."
                        )
                    else:
                        candidate.coverage.append(f"Model reports using supplied {basis} evidence for interpretation.")
                    ordered.append(candidate)
            selection.candidates = ordered + list(by_id.values())
            result.status = (
                "complete" if selection.candidates and result.inspected > 0 and len(result.warnings) == 1 else "partial"
            )
            if not selection.candidates:
                result.status = "exhausted"
    except TimeoutError:
        result.status = "exhausted"
        result.warnings.append("Time budget exhausted; checkpoint contains useful partial candidates.")
    except asyncio.CancelledError:
        result.status = "cancelled"
        checkpoint_result()
        store.remove("lease", request.request_id)
        raise
    except Exception as error:
        result.status = "partial" if selection.candidates else "blocked"
        result.warnings.append(str(error))
    checkpoint_result(terminal=True)
    store.remove("lease", request.request_id)
    return result
