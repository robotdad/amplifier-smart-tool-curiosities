"""Portable reference records and public capability requests."""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, Self
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


def identity() -> str:
    return uuid4().hex


def now() -> datetime:
    return datetime.now(UTC)


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Limits(Record):
    seconds: float = Field(default=120, gt=0, le=3600)
    candidates: int = Field(default=12, ge=1, le=100)
    inspections: int = Field(default=6, ge=0, le=30)
    attempts: int = Field(default=3, ge=1, le=10)
    max_bytes: int = Field(default=512 * 1024 * 1024, gt=0)
    cost_usd: float | None = Field(default=None, ge=0)


class Excerpt(Record):
    start: float = Field(ge=0)
    end: float = Field(gt=0)

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if self.end <= self.start:
            raise ValueError("Excerpt end must follow start.")
        return self


class Source(Record):
    location: str = Field(min_length=1)
    title: str = ""
    creator: str | None = None
    rights: str | None = None
    excerpt: Excerpt | None = None
    context: dict[str, Any] = Field(default_factory=dict)
    acquisition_connector: str = "direct"


AssetRole = Literal["original", "excerpt", "snapshot", "preview", "inspection"]


class Asset(Record):
    id: str
    sha256: str = Field(pattern="^[0-9a-f]{64}$")
    filename: str
    media_type: str
    bytes: int = Field(ge=0)
    role: AssetRole
    acquired: datetime = Field(default_factory=now)


class Annotation(Record):
    id: str = Field(default_factory=identity)
    target: str
    target_kind: Literal["work", "asset", "excerpt", "collection", "project-use", "candidate"] = "work"
    anchor: dict[str, Any] = Field(default_factory=dict)
    text: str
    author: str
    kind: Literal["observation", "interpretation", "user-decision"]
    project: str | None = None
    dimension: str | None = None
    evidence: str | None = None
    created: datetime = Field(default_factory=now)


class Reference(Record):
    id: str
    source: Source
    assets: list[Asset] = Field(default_factory=list)
    coverage: list[str] = Field(default_factory=list)
    missing: list[str] = Field(default_factory=list)
    created: datetime = Field(default_factory=now)
    retained: bool = False
    collections: list[str] = Field(default_factory=list)


class Receipt(Record):
    request_id: str
    reference_id: str
    status: Literal["complete", "partial"]
    saved: list[str]
    missing: list[str]


class Candidate(Record):
    id: str = Field(default_factory=identity)
    source: Source
    preview_url: str | None = None
    preview_asset: Asset | None = None
    inspection_text: str = ""
    reason: str = ""
    reason_author: str | None = None
    dimensions: dict[str, str] = Field(default_factory=dict)
    reference_id: str | None = None
    coverage: list[str] = Field(default_factory=lambda: ["Source metadata only; content not inspected."])


class WorkingSet(Record):
    id: str = Field(default_factory=identity)
    version: str = Field(default_factory=identity)
    intent: str
    candidates: list[Candidate]
    project: str | None = None
    feedback: list[Annotation] = Field(default_factory=list)
    updated: datetime = Field(default_factory=now)


class SaveRequest(Record):
    request_id: str = Field(default_factory=identity)
    source: Source | None = None
    selection_id: str | None = None
    selection_version: str | None = None
    item_id: str | None = None
    collection: str | None = None
    project: str | None = None
    note: str | None = None
    limits: Limits | None = None
    retry_partial: bool = False
    refresh: bool = False

    @model_validator(mode="after")
    def selection_or_source(self) -> Self:
        selected = all([self.selection_id, self.selection_version, self.item_id])
        if (self.source is not None) == bool(selected):
            raise ValueError("Provide a source or a complete selection_id, selection_version, item_id, exclusively.")
        if not selected and any([self.selection_id, self.selection_version, self.item_id]):
            raise ValueError("Selection identity is incomplete.")
        return self


class ManageRequest(Record):
    action: Literal[
        "info",
        "configure",
        "actions",
        "acknowledge",
        "present",
        "retrieve",
        "get",
        "annotate",
        "feedback",
        "remove",
        "delete",
        "restore",
        "cleanup",
        "export",
        "import",
    ]
    query: str = ""
    action_id: str | None = None
    reference_id: str | None = None
    project: str | None = None
    collection: str | None = None
    annotation: Annotation | None = None
    selection_id: str | None = None
    selection_version: str | None = None
    item_id: str | None = None
    path: Path | None = None
    include_media: bool = True
    expiry_days: int | None = Field(default=None, ge=1)
    limits: Limits | None = None
    confirm: bool = False


class DiscoverRequest(Record):
    intent: str = Field(min_length=1, max_length=10000)
    project: str | None = None
    collection: str | None = None
    seeds: list[Source] = Field(default_factory=list, max_length=100)
    candidates: list[Candidate] = Field(default_factory=list, max_length=100)
    previous_selection: str | None = None
    previous_version: str | None = None
    feedback: str | None = None
    limits: Limits | None = None
    request_id: str = Field(default_factory=identity)


class DiscoveryResult(Record):
    request_id: str
    status: Literal["complete", "partial", "blocked", "exhausted", "cancelled"]
    selection: WorkingSet
    warnings: list[str] = Field(default_factory=list)
    inspected: int = 0
    cost_usd: float | None = None


class GalleryRequest(Record):
    selection_id: str
    selection_version: str
    port: int = Field(default=0, ge=0, le=65535)
