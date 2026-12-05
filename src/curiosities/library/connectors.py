"""Acquisition adapters retrieve explicitly identified references."""

from pathlib import Path
from typing import Protocol

from curiosities.library.models import Limits, Source


class AcquisitionConnector(Protocol):
    name: str

    def fetch(self, source: Source, destination: Path, limits: Limits) -> tuple[str, str]: ...
