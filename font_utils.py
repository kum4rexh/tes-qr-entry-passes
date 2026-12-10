"""Cross-platform TrueType font discovery for TES QR entry passes."""

from pathlib import Path
from typing import Iterable, Optional
from PIL import ImageFont

SANS_BOLD_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Trebuchet MS Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)

SANS_REGULAR_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Supplemental/Trebuchet MS.ttf",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "C:/Windows/Fonts/arial.ttf",
)

MONO_BOLD_CANDIDATES = (
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
    "/System/Library/Fonts/Monaco.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "C:/Windows/Fonts/consolab.ttf",
)


def find_font_path(candidates: Iterable[str]) -> Optional[str]:
    """Return the first existing font file path from candidates, or None."""
    for candidate in candidates:
        if Path(candidate).is_file():
            return candidate
    return None


def load_font(candidates: Iterable[str], size: int) -> ImageFont.FreeTypeFont:
    """Load a TrueType font at the given size with graceful fallback."""
    font_path = find_font_path(candidates)
    if font_path:
        return ImageFont.truetype(font_path, size=size)
    return ImageFont.load_default(size=size)
