"""CLI ticket validator (Bonus) for TES QR entry passes."""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional


def lookup_ticket(ticket_id: str, manifest_path: Path) -> Optional[dict]:
    """Return ticket record if ticket_id exists in manifest (case/space-insensitive)."""
    if not manifest_path.is_file():
        raise FileNotFoundError(
            f"Manifest not found at {manifest_path}. Run generate_passes.py first."
        )
    records = json.loads(manifest_path.read_text(encoding="utf-8"))
    normalized = ticket_id.strip().upper()
    return records.get(normalized)


def main() -> None:
    base_dir = Path(__file__).parent
    parser = argparse.ArgumentParser(description="Validate a scanned TES Ticket ID.")
    parser.add_argument("ticket_id", nargs="?", help="Scanned Ticket ID (e.g. TES26-XXXX-XXXX)")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=base_dir / "output" / "tickets_manifest.json",
        help="Path to tickets_manifest.json",
    )
    args = parser.parse_args()

    raw_id = args.ticket_id or input("Enter or scan Ticket ID: ").strip()
    record = lookup_ticket(raw_id, args.manifest)

    if record:
        print(f"VALID TICKET: {record['ticket_id']}")
        print(f"  Name   : {record['name']}")
        print(f"  Event  : {record['event']}")
        print(f"  Year   : {record['year']}")
        print(f"  Branch : {record['branch']}")
        sys.exit(0)
    else:
        print(f"INVALID TICKET ID: '{raw_id}'")
        sys.exit(1)


if __name__ == "__main__":
    main()
