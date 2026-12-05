"""Bounded acquisition and explicitly sampled media inspection."""

from html.parser import HTMLParser
from importlib.metadata import entry_points
import json
import mimetypes
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

from PIL import Image
from pypdf import PdfReader

from curiosities.library.models import Asset, AssetRole, Limits, Source
from curiosities.library.store import Store, fail


class PageText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.text: list[str] = []
        self.embedded: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self.hidden += 1
        if tag in {"img", "video", "audio", "iframe", "source"}:
            self.embedded.extend(value for key, value in attrs if key == "src" and value)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden and data.strip():
            self.text.append(data.strip())


def fetch(source: Source, destination: Path, limits: Limits) -> tuple[str, str]:
    if source.acquisition_connector != "direct":
        entry = next(
            (
                e
                for e in entry_points(group="curiosities.acquisition_connectors")
                if e.name == source.acquisition_connector
            ),
            None,
        )
        if entry is None:
            raise fail(
                "acquisition-connector",
                "Requested acquisition connector is not installed.",
                "Install its curiosities.acquisition_connectors entry point or use direct acquisition.",
            )
        return entry.load()().fetch(source, destination, limits)
    location = source.location
    parsed = urlparse(location)
    started = time.monotonic()
    if parsed.scheme in {"http", "https"}:
        if parsed.username or parsed.password:
            raise fail(
                "url-credentials",
                "Embedded URL credentials are unsupported.",
                "Use a connector with explicit credentials.",
            )
        request = Request(
            location,
            headers={"User-Agent": "Curiosities/0.1 (https://github.com/robotdad/amplifier-smart-tool-curiosities)"},
        )
        with urlopen(request, timeout=min(limits.seconds, 15)) as response:
            if urlparse(response.url).scheme not in {"http", "https"}:
                raise ValueError("Unsupported redirect scheme.")
            media_type = response.headers.get_content_type()
            filename = Path(unquote(parsed.path)).name or "page.html"
            total = 0
            with destination.open("wb") as output:
                while chunk := response.read(65536):
                    total += len(chunk)
                    if total > limits.max_bytes or time.monotonic() - started > limits.seconds:
                        raise fail(
                            "acquisition-limit",
                            "Acquisition reached its byte or time limit.",
                            "Resume with sufficient acquisition limits; no partial bytes are reported as an original.",
                        )
                    output.write(chunk)
            return filename, media_type
    if parsed.scheme and not (len(parsed.scheme) == 1 and len(location) > 1 and location[1] == ":"):
        raise fail(
            "source-scheme", f"Unsupported source scheme {parsed.scheme}.", "Supply a local path or HTTP(S) URL."
        )
    path = Path(location).expanduser().resolve(strict=True)
    if not path.is_file():
        raise ValueError("Source must be a regular file.")
    if path.stat().st_size > limits.max_bytes:
        raise fail(
            "acquisition-limit",
            "The original exceeds the acquisition byte limit.",
            "Increase max_bytes to retain this original.",
        )
    with path.open("rb") as reader, destination.open("wb") as output:
        while chunk := reader.read(65536):
            if time.monotonic() - started > limits.seconds or output.tell() + len(chunk) > limits.max_bytes:
                raise fail(
                    "acquisition-limit",
                    "The original reached its acquisition limits.",
                    "Retry with sufficient acquisition limits.",
                )
            output.write(chunk)
    return path.name, mimetypes.guess_type(path.name)[0] or "application/octet-stream"


def ffmpeg(args: list[str], seconds: float) -> None:
    executable = shutil.which("ffmpeg")
    if executable is None:
        raise fail(
            "ffmpeg-missing",
            "FFmpeg is needed for video previews and excerpts.",
            "Install FFmpeg and put ffmpeg on PATH.",
        )
    result = subprocess.run([executable, "-nostdin", "-v", "error", "-y", *args], capture_output=True, timeout=seconds)
    if result.returncode:
        raise fail(
            "media-decode",
            result.stderr.decode("utf-8", errors="replace")[-1000:],
            "Check source format and FFmpeg codec support.",
        )


def acquire(store: Store, source: Source, limits: Limits) -> tuple[list[Asset], list[str], list[str]]:
    assets: list[Asset] = []
    coverage: list[str] = []
    missing: list[str] = []
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="acquire-", dir=store.root / "temporary") as folder:
        workspace = Path(folder)
        raw = workspace / "source"
        try:
            filename, media_type = fetch(source, raw, limits)
            media = workspace / ("input" + Path(filename).suffix)
            raw.rename(media)
            role: AssetRole = "snapshot" if media_type == "text/html" else "original"
            if source.excerpt is not None:
                if not media_type.startswith(("video/", "audio/")):
                    raise ValueError("Time excerpts require video or audio.")
                probe = shutil.which("ffprobe")
                if probe is None:
                    raise ValueError("FFprobe is required to verify excerpt duration; install it with FFmpeg.")
                info = subprocess.run(
                    [probe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(media)],
                    capture_output=True,
                    check=True,
                    timeout=max(0.1, limits.seconds - (time.monotonic() - started)),
                )
                duration = float(json.loads(info.stdout)["format"]["duration"])
                if source.excerpt.end > duration + 0.05:
                    raise ValueError(f"Selected interval ends after the source duration ({duration} seconds).")
                target = workspace / "excerpt.mp4"
                ffmpeg(
                    [
                        "-ss",
                        str(source.excerpt.start),
                        "-i",
                        str(media),
                        "-t",
                        str(source.excerpt.end - source.excerpt.start),
                        "-map",
                        "0:v?",
                        "-map",
                        "0:a?",
                        "-c:v",
                        "libx264",
                        "-preset",
                        "fast",
                        "-c:a",
                        "aac",
                        str(target),
                    ],
                    max(0.1, limits.seconds - (time.monotonic() - started)),
                )
                if target.stat().st_size > limits.max_bytes:
                    raise ValueError("Generated excerpt exceeds byte limit.")
                media, filename, media_type, role = target, "excerpt.mp4", "video/mp4", "excerpt"
                coverage.append(
                    f"Selected interval {source.excerpt.start} to {source.excerpt.end} seconds; full parent not retained."
                )
            assets.append(store.blob_file(media, filename, media_type, role))
            remaining = max(0.1, limits.seconds - (time.monotonic() - started))
            try:
                if media_type.startswith("image/"):
                    with Image.open(media) as image:
                        image.thumbnail((960, 960))
                        preview = workspace / "preview.png"
                        image.convert("RGB").save(preview)
                    assets.append(store.blob(preview.read_bytes(), "preview.png", "image/png", "preview"))
                    coverage.append("Decoded image and generated preview; no semantic visual judgment.")
                elif media_type.startswith("video/"):
                    preview = workspace / "preview.jpg"
                    ffmpeg(
                        [
                            "-i",
                            str(media),
                            "-frames:v",
                            "1",
                            "-vf",
                            "scale=960:960:force_original_aspect_ratio=decrease",
                            str(preview),
                        ],
                        remaining,
                    )
                    assets.append(store.blob(preview.read_bytes(), "preview.jpg", "image/jpeg", "preview"))
                    coverage.append("First decoded video frame only; motion and full clip not inspected.")
                elif media_type == "application/pdf":
                    pdf = PdfReader(media)
                    text = "\n".join(page.extract_text() or "" for page in pdf.pages[:20])[:100000]
                    assets.append(store.blob(text.encode(), "inspection.txt", "text/plain", "inspection"))
                    coverage.append(
                        f"Extracted text from first {min(20, len(pdf.pages))} of {len(pdf.pages)} pages; visual page layout not inspected."
                    )
                elif media_type.startswith("text/"):
                    text = media.read_text(encoding="utf-8", errors="replace")[:100000]
                    if media_type == "text/html":
                        page = PageText()
                        page.feed(text)
                        text = "\n".join(page.text)
                        if page.embedded:
                            missing.append(f"Embedded assets not retained: {json.dumps(page.embedded[:50])}")
                    assets.append(store.blob(text.encode(), "inspection.txt", "text/plain", "inspection"))
                    coverage.append("Text extraction limited to first 100000 characters; linked pages not acquired.")
                else:
                    coverage.append(
                        "Original retained; content inspection and preview unsupported for this media type."
                    )
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, ExceptionGroup) as error:
                missing.append(f"Preview/inspection unavailable: {error}")
            except Exception as error:
                missing.append(f"Preview/inspection failed ({type(error).__name__}): {error}")
        except Exception as error:
            missing.append(f"Acquisition failed ({type(error).__name__}): {error}")
    return assets, coverage, missing
