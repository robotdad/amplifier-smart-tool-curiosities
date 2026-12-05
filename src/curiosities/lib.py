"""Top level entry point for the Curiosities library."""

from pathlib import Path
from typing import Any

from curiosities.capabilities.collect import collect as collect_module
from curiosities.capabilities.discover import discover as discover_module
from curiosities.capabilities.gallery import gallery as gallery_module
from curiosities.capabilities.intelligence_models import intelligence_models
from curiosities.capabilities.manage import manage as manage_module
from curiosities.core import manifest
from curiosities.core import skill as skill_module
from curiosities.intelligence.interface import Intelligence
from curiosities.library.connectors import SearchConnector
from curiosities.library.models import (
    DiscoverRequest,
    DiscoveryResult,
    GalleryRequest,
    ManageRequest,
    Receipt,
    SaveRequest,
)
from curiosities.schemas import (
    DEFAULT_INTELLIGENCE_REASONING_EFFORT,
    AgentProvider,
    IntelligenceModels,
    Manifest,
    ReasoningEffort,
)


def list_intelligence_models() -> IntelligenceModels:
    """The models of the installed agent providers, each with its reasoning efforts, and what runs when given none."""
    return intelligence_models.list_intelligence_models()


def load_manifest() -> Manifest:
    """The tool's manifest as structured data, read from the SMART_TOOL.md shipped inside the package."""
    return manifest.load_manifest()


def skill(capability: str | None = None) -> str:
    """The tool's skill, or the named capability's own skill, wrapped so a reader knows where the tool's files are."""
    return skill_module.skill(capability)


def version() -> str:
    """The installed package's version, from its metadata."""
    return skill_module.version()


def collect(request: SaveRequest, library: Path | None = None) -> Receipt:
    """Retain an original or exact selection with a durable receipt, without a model."""
    return collect_module.collect(request, library)


def manage(request: ManageRequest, library: Path | None = None) -> dict[str, Any]:
    """Retrieve, annotate, configure, move and manage library records deterministically."""
    return manage_module.manage(request, library)


async def discover(
    request: DiscoverRequest,
    library: Path | None = None,
    intelligence: Intelligence | None = None,
    agent_provider: AgentProvider | None = None,
    model: str | None = None,
    reasoning_effort: ReasoningEffort | None = DEFAULT_INTELLIGENCE_REASONING_EFFORT,
    connector: SearchConnector | None = None,
) -> DiscoveryResult:
    """Run bounded query planning and curation using Amplifier Agent by default."""
    return await discover_module.discover(
        request, library, intelligence, agent_provider, model, reasoning_effort, connector
    )


def gallery(request: GalleryRequest, library: Path | None = None) -> gallery_module.Gallery:
    """Start an explicitly requested loopback gallery; caller closes the returned handle."""
    return gallery_module.gallery(request, library)


def record_action(payload: dict[str, Any], library: Path | None = None) -> dict[str, Any]:
    """Queue the same scoped action a gallery user can submit."""
    return gallery_module.record_action(payload, library)
