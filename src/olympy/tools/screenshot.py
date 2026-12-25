"""Offline screenshot validation and capture planning."""

from dataclasses import dataclass
from pathlib import Path

MIN_SCREENSHOT_BYTES = 10 * 1024
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


@dataclass(frozen=True)
class ScreenshotReport:
    """Screenshot file-size and optional PNG-dimension check."""

    path: Path
    size_bytes: int
    passed: bool
    detail: str
    width: int | None = None
    height: int | None = None


@dataclass(frozen=True)
class ScreenshotPlan:
    """A capture plan that describes work without running a browser."""

    engine: str
    url: str
    output: Path
    command: tuple[str, ...]


def validate_screenshot(path: str | Path) -> ScreenshotReport:
    """Check that the screenshot exists and exceeds the minimum byte size."""
    image_path = Path(path)
    try:
        with image_path.open("rb") as image_file:
            header = image_file.read(24)
    except FileNotFoundError:
        return ScreenshotReport(image_path, 0, False, "Screenshot file does not exist.")
    size = image_path.stat().st_size
    width = height = None
    if header.startswith(_PNG_SIGNATURE) and len(header) >= 24 and header[12:16] == b"IHDR":
        width = int.from_bytes(header[16:20], "big")
        height = int.from_bytes(header[20:24], "big")
    passed = size > MIN_SCREENSHOT_BYTES
    detail = (
        f"Screenshot exceeds {MIN_SCREENSHOT_BYTES} bytes."
        if passed
        else f"Screenshot must exceed {MIN_SCREENSHOT_BYTES} bytes."
    )
    return ScreenshotReport(image_path, size, passed, detail, width, height)


def plan_screenshot(
    url: str, output: str | Path, engine: str = "playwright"
) -> ScreenshotPlan:
    """Return an explicit capture command without executing it or using network."""
    normalized_engine = engine.lower()
    if normalized_engine not in {"playwright", "obscura"}:
        raise ValueError("engine must be 'playwright' or 'obscura'")
    target = Path(output)
    if normalized_engine == "playwright":
        command = ("playwright", "screenshot", url, str(target))
    else:
        command = ("obscura", "screenshot", url, "--output", str(target))
    return ScreenshotPlan(normalized_engine, url, target, command)
