"""Search providers return candidates, never implicit retained works."""

from importlib.metadata import entry_points
import json
from pathlib import Path
from typing import Protocol
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from curiosities.library.models import Candidate, Limits, Source
from curiosities.library.store import fail


class SearchConnector(Protocol):
    name: str

    def search(self, query: str, count: int, timeout: float) -> list[Candidate]: ...


class CommonsConnector:
    name = "commons"

    def search(self, query: str, count: int, timeout: float) -> list[Candidate]:
        params = urlencode(
            {
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": query,
                "gsrnamespace": 6,
                "gsrlimit": min(count, 50),
                "prop": "imageinfo",
                "iiprop": "url|extmetadata",
                "iiurlwidth": 640,
            }
        )
        request = Request(
            "https://commons.wikimedia.org/w/api.php?" + params,
            headers={"User-Agent": "Curiosities/0.1 (https://github.com/robotdad/amplifier-smart-tool-curiosities)"},
        )
        with urlopen(request, timeout=min(timeout, 15)) as response:
            payload = response.read(2_000_001)
            if len(payload) > 2_000_000:
                raise ValueError("Search response exceeded 2 MB.")
            data = json.loads(payload)
        if "error" in data:
            raise ValueError(str(data["error"]))
        found: list[Candidate] = []
        for page in data.get("query", {}).get("pages", {}).values():
            for info in page.get("imageinfo", []):
                metadata = info.get("extmetadata", {})
                found.append(
                    Candidate(
                        source=Source(
                            location=info["url"],
                            title=page["title"],
                            creator=metadata.get("Artist", {}).get("value"),
                            rights=metadata.get("LicenseShortName", {}).get("value"),
                            context={"source_page": info.get("descriptionurl"), "connector": self.name},
                        ),
                        preview_url=info.get("thumburl"),
                    )
                )
        return found[:count]


def connector_by_name(name: str) -> SearchConnector | None:
    if name == "library":
        return None
    if name == "commons":
        return CommonsConnector()
    for entry in entry_points(group="curiosities.search_connectors"):
        if entry.name == name:
            return entry.load()()
    raise fail(
        "connector-not-installed",
        f"No configured search connector named {name}.",
        "Use library, commons, an installed curiosities.search_connectors entry point, or inject a SearchConnector in Python.",
    )


class AcquisitionConnector(Protocol):
    name: str

    def fetch(self, source: Source, destination: Path, limits: Limits) -> tuple[str, str]: ...
