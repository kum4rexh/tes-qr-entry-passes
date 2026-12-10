"""Generate deterministic QR entry passes and a ticket manifest from registrations CSV."""

import argparse
import csv
import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import qrcode
from PIL import Image, ImageDraw
from qrcode.constants import ERROR_CORRECT_M

from font_utils import (
    MONO_BOLD_CANDIDATES,
    SANS_BOLD_CANDIDATES,
    SANS_REGULAR_CANDIDATES,
    load_font,
)

EVENT_NAME = "TES Winter Tech Bootcamp 2026"
EVENT_CODE = "TES26"
EVENT_DATE = "Dec 10, 2026  |  Main Auditorium"

PASS_W = 900
PASS_H = 1400

BG_OUTER = "#090D16"
CARD_BG = "#0F172A"
CARD_INNER = "#111C33"
BORDER_COLOR = "#1E293B"
ACCENT_CYAN = "#38BDF8"
ACCENT_INDIGO = "#818CF8"
ACCENT_GREEN = "#34D399"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"


@dataclass(frozen=True)
class EntryTicket:
    """Validated registration paired with its deterministic ticket ID."""

    ticket_id: str
    name: str
    email: str
    year: str
    branch: str
    event: str


def clean_whitespace(value: str) -> str:
    """Collapse internal runs of whitespace and strip outer spaces."""
    return " ".join((value or "").split())


def make_ticket_id(email: str, event_code: str = EVENT_CODE) -> str:
    """Generate a deterministic, collision-resistant ticket ID for an email + event."""
    normalized = f"{event_code}:{email.strip().lower()}".encode("utf-8")
    digest = hashlib.sha256(normalized).hexdigest().upper()
    return f"{event_code}-{digest[:4]}-{digest[4:8]}"


def format_year(raw_year: str) -> str:
    """Format numeric year nicely (e.g., '1' -> '1st Year')."""
    y = clean_whitespace(raw_year)
    suffixes = {"1": "1st Year", "2": "2nd Year", "3": "3rd Year", "4": "4th Year"}
    return suffixes.get(y, f"Year {y}" if y else "N/A")


def load_tickets(csv_path: Path, event_name: str = EVENT_NAME) -> Tuple[List[EntryTicket], dict]:
    """Load registrations CSV, skipping blank rows and duplicate emails."""
    seen_emails = set()
    tickets: List[EntryTicket] = []
    stats = {"total_rows": 0, "blank_skipped": 0, "duplicate_skipped": 0}

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            stats["total_rows"] += 1
            if not any(clean_whitespace(v) for v in row.values()):
                stats["blank_skipped"] += 1
                continue

            name = clean_whitespace(row.get("name", ""))
            email_raw = clean_whitespace(row.get("email", ""))
            year = clean_whitespace(row.get("year", ""))
            branch = clean_whitespace(row.get("branch", ""))

            if not name or not email_raw:
                stats["blank_skipped"] += 1
                continue

            email = email_raw.lower()
            if email in seen_emails:
                stats["duplicate_skipped"] += 1
                continue

            seen_emails.add(email)
            tickets.append(
                EntryTicket(
                    ticket_id=make_ticket_id(email),
                    name=name,
                    email=email,
                    year=year,
                    branch=branch or "N/A",
                    event=event_name,
                )
            )

    return tickets, stats


def fit_single_or_two_line(draw: ImageDraw.ImageDraw, text: str, max_width: int) -> Tuple[List[str], object]:
    """Scale font down or split across two lines so long names never overflow."""
    for size in range(44, 25, -2):
        font = load_font(SANS_BOLD_CANDIDATES, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_width:
            return [text], font

    words = text.split()
    if len(words) > 1:
        best_idx = min(
            range(1, len(words)),
            key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))),
        )
        lines = [" ".join(words[:best_idx]), " ".join(words[best_idx:])]
    else:
        lines = [text]

    for size in range(32, 20, -2):
        font = load_font(SANS_BOLD_CANDIDATES, size)
        w = max(
            draw.textbbox((0, 0), line, font=font)[2]
            - draw.textbbox((0, 0), line, font=font)[0]
            for line in lines
        )
        if w <= max_width:
            return lines, font

    return lines, load_font(SANS_BOLD_CANDIDATES, 20)


def make_qr_image(payload: str, box_size: int = 440) -> Image.Image:
    """Render a crisp high-contrast QR code image holding the ticket ID."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_M,
        box_size=12,
        border=3,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#090D16", back_color="#FFFFFF").convert("RGB")
    return qr_img.resize((box_size, box_size), Image.Resampling.NEAREST)


def render_pass(ticket: EntryTicket) -> Image.Image:
    """Render a high-contrast 900x1400 digital entry pass for a participant."""
    img = Image.new("RGB", (PASS_W, PASS_H), BG_OUTER)
    draw = ImageDraw.Draw(img)

    margin = 48
    card_rect = [margin, margin, PASS_W - margin, PASS_H - margin]
    draw.rounded_rectangle(card_rect, radius=32, fill=CARD_BG, outline=BORDER_COLOR, width=3)

    # Top accent bar cleanly inset inside card corners
    draw.rounded_rectangle(
        [margin + 32, margin + 12, PASS_W - margin - 32, margin + 20],
        radius=4,
        fill=ACCENT_CYAN,
    )

    # Header pill: TES OFFICIAL ENTRY PASS
    pill_x0, pill_y0, pill_x1, pill_y1 = 96, 108, 430, 152
    draw.rounded_rectangle(
        [pill_x0, pill_y0, pill_x1, pill_y1],
        radius=22,
        fill=CARD_INNER,
        outline=BORDER_COLOR,
        width=2,
    )
    draw.ellipse([pill_x0 + 18, pill_y0 + 16, pill_x0 + 30, pill_y0 + 28], fill=ACCENT_GREEN)
    pill_font = load_font(SANS_BOLD_CANDIDATES, 17)
    draw.text((pill_x0 + 42, pill_y0 + 22), "TES · OFFICIAL ENTRY PASS", font=pill_font, fill=TEXT_PRIMARY, anchor="lm")

    # Event title & metadata
    event_font = load_font(SANS_BOLD_CANDIDATES, 44)
    sub_font = load_font(SANS_REGULAR_CANDIDATES, 22)
    draw.text((96, 198), "TES Winter Tech", font=event_font, fill=TEXT_PRIMARY, anchor="la")
    draw.text((96, 250), "Bootcamp 2026", font=event_font, fill=ACCENT_CYAN, anchor="la")
    draw.text((96, 316), EVENT_DATE, font=sub_font, fill=TEXT_MUTED, anchor="la")

    # Participant info panel
    info_rect = [96, 378, PASS_W - 96, 650]
    draw.rounded_rectangle(info_rect, radius=20, fill=CARD_INNER, outline=BORDER_COLOR, width=2)

    label_font = load_font(SANS_BOLD_CANDIDATES, 16)
    val_font = load_font(SANS_BOLD_CANDIDATES, 26)

    draw.text((132, 412), "ATTENDEE NAME", font=label_font, fill=TEXT_MUTED, anchor="la")
    name_lines, name_font = fit_single_or_two_line(draw, ticket.name, max_width=636)
    if len(name_lines) == 1:
        draw.text((132, 444), name_lines[0], font=name_font, fill=TEXT_PRIMARY, anchor="la")
    else:
        draw.text((132, 438), name_lines[0], font=name_font, fill=TEXT_PRIMARY, anchor="la")
        draw.text((132, 476), name_lines[1], font=name_font, fill=TEXT_PRIMARY, anchor="la")

    draw.line([(132, 540), (PASS_W - 132, 540)], fill=BORDER_COLOR, width=2)

    draw.text((132, 566), "YEAR", font=label_font, fill=TEXT_MUTED, anchor="la")
    draw.text((132, 594), format_year(ticket.year), font=val_font, fill=TEXT_PRIMARY, anchor="la")

    draw.text((460, 566), "BRANCH", font=label_font, fill=TEXT_MUTED, anchor="la")
    draw.text((460, 594), ticket.branch, font=val_font, fill=ACCENT_INDIGO, anchor="la")

    # Ticket perforation divider + side notches
    perf_y = 708
    for x in range(104, PASS_W - 104, 24):
        draw.line([(x, perf_y), (x + 12, perf_y)], fill="#334155", width=3)
    notch_r = 24
    draw.ellipse([margin - notch_r, perf_y - notch_r, margin + notch_r, perf_y + notch_r], fill=BG_OUTER)
    draw.ellipse([PASS_W - margin - notch_r, perf_y - notch_r, PASS_W - margin + notch_r, perf_y + notch_r], fill=BG_OUTER)

    # White QR backing card
    qr_box = 410
    pad = 22
    panel_w = qr_box + pad * 2
    px0 = (PASS_W - panel_w) // 2
    py0 = 744
    draw.rounded_rectangle(
        [px0, py0, px0 + panel_w, py0 + panel_w],
        radius=24,
        fill="#FFFFFF",
    )
    qr_img = make_qr_image(ticket.ticket_id, box_size=qr_box)
    img.paste(qr_img, (px0 + pad, py0 + pad))

    # Ticket ID pill below QR
    id_font = load_font(MONO_BOLD_CANDIDATES, 28)
    id_pill_y0 = py0 + panel_w + 24
    draw.rounded_rectangle(
        [180, id_pill_y0, PASS_W - 180, id_pill_y0 + 56],
        radius=14,
        fill=CARD_INNER,
        outline=ACCENT_CYAN,
        width=2,
    )
    draw.text(
        (PASS_W // 2, id_pill_y0 + 28),
        ticket.ticket_id,
        font=id_font,
        fill=ACCENT_CYAN,
        anchor="mm",
    )
    draw.text(
        (PASS_W // 2, id_pill_y0 + 80),
        "SCAN QR CODE AT ENTRY DESK",
        font=label_font,
        fill=TEXT_MUTED,
        anchor="mm",
    )

    return img


def slugify(value: str) -> str:
    """Create a safe filename stem from a participant name."""
    return re.sub(r"[^A-Za-z0-9]+", "_", value.strip()).strip("_") or "attendee"


def export_manifest(tickets: List[EntryTicket], manifest_path: Path, js_path: Path) -> None:
    """Write ticket lookup data as JSON and standalone JS for offline HTML validation."""
    records: Dict[str, dict] = {t.ticket_id: asdict(t) for t in tickets}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    js_path.write_text(
        "// Auto-generated by generate_passes.py\n"
        f"window.TES_TICKETS = {json.dumps(records, indent=2)};\n",
        encoding="utf-8",
    )


def main() -> None:
    base_dir = Path(__file__).parent
    parser = argparse.ArgumentParser(description="Generate deterministic TES QR entry passes.")
    parser.add_argument("--csv", type=Path, default=base_dir / "registrations.csv")
    parser.add_argument("--output-dir", type=Path, default=base_dir / "output" / "passes")
    parser.add_argument("--manifest", type=Path, default=base_dir / "output" / "tickets_manifest.json")
    parser.add_argument("--event", type=str, default=EVENT_NAME)
    args = parser.parse_args()

    tickets, stats = load_tickets(args.csv, event_name=args.event)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for old_png in args.output_dir.glob("*.png"):
        old_png.unlink()

    print(f"Loaded {stats['total_rows']} CSV rows:")
    print(f"  - Blank rows skipped     : {stats['blank_skipped']}")
    print(f"  - Duplicate emails skipped: {stats['duplicate_skipped']}")
    print(f"  - Unique passes generated: {len(tickets)}\n")

    for idx, ticket in enumerate(tickets, start=1):
        pass_img = render_pass(ticket)
        out_path = args.output_dir / f"{idx:02d}_{slugify(ticket.name)}.png"
        pass_img.save(out_path, format="PNG")
        print(f"[{idx:02d}/{len(tickets):02d}] {ticket.ticket_id} | {ticket.name} -> {out_path.name}")

    js_path = args.manifest.parent / "validator_data.js"
    export_manifest(tickets, args.manifest, js_path)
    print(f"\nManifest saved: {args.manifest}")


if __name__ == "__main__":
    main()
