"""Unit tests for TES QR entry pass generation and validation."""

import tempfile
import unittest
from pathlib import Path

from generate_passes import export_manifest, load_tickets, make_ticket_id
from validate_ticket import lookup_ticket


class TestPasses(unittest.TestCase):
    def test_ticket_id_is_deterministic_and_unique(self) -> None:
        id1 = make_ticket_id("Aarav.Sharma@example.test")
        id2 = make_ticket_id("  aarav.sharma@example.test  ")
        id3 = make_ticket_id("diya.nair@example.test")
        self.assertEqual(id1, id2)
        self.assertNotEqual(id1, id3)
        self.assertTrue(id1.startswith("TES26-"))

    def test_csv_dedup_and_validation_manifest(self) -> None:
        csv_path = Path(__file__).parent / "registrations.csv"
        tickets, stats = load_tickets(csv_path)
        self.assertEqual(stats["blank_skipped"], 3)
        self.assertEqual(stats["duplicate_skipped"], 4)
        self.assertEqual(len(tickets), 25)
        self.assertEqual(len({t.ticket_id for t in tickets}), 25)

        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            js_file = Path(tmp) / "data.js"
            export_manifest(tickets, manifest, js_file)

            sample = tickets[0]
            found = lookup_ticket(sample.ticket_id.lower(), manifest)
            self.assertIsNotNone(found)
            self.assertEqual(found["name"], sample.name)
            self.assertIsNone(lookup_ticket("TES26-0000-FAKE", manifest))


if __name__ == "__main__":
    unittest.main()
