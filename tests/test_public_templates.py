"""Safety checks for the public, header-only operations templates."""

import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"

EXPECTED_HEADERS = {
    "business-inventory.csv": [
        "business_reference", "business_name", "case_date_range",
        "case_status_filter", "inventory_result", "full_threads_read",
        "unread_cases", "access_blocker", "next_action", "last_verified",
    ],
    "cases.csv": [
        "case_id", "topic", "store_reference", "status", "source_reference",
        "last_verified", "next_action", "owner", "deadline", "amount",
        "currency", "evidence_reference",
    ],
    "dispute-line-items.csv": [
        "source_case", "store_reference", "charge_date", "order_reference",
        "category", "original_charge", "prior_credit", "claimed_balance",
        "verified_balance", "currency", "source_document", "evidence_status",
        "original_deadline", "appeal_deadline", "submission_status",
        "written_outcome", "next_action", "last_verified",
    ],
    "financial-statements.csv": [
        "period", "report_type", "scope", "status", "source_file_reference",
        "private_storage_reference", "exported_at", "reconciled_at", "notes",
    ],
    "store-routing.csv": [
        "store_reference", "brand", "location_reference", "current_protocol",
        "requested_protocol", "legacy_provider_status", "replacement_ready",
        "test_status", "last_verified", "next_action",
    ],
}

REQUIRED_PRIVATE_GUARDS = {
    "private/", "private-data/", "exports/", "financials/", "statements/",
    "customer-data/", ".env", "*.pdf", "*.zip", "*.xlsx", "*.xls",
    "*.log", "*.pem", "*.key",
}


class PublicTemplateSafetyTests(unittest.TestCase):
    def test_only_canonical_csv_templates_are_present(self):
        actual = {path.name for path in TEMPLATES.glob("*.csv")}
        self.assertEqual(actual, set(EXPECTED_HEADERS))

    def test_public_csv_templates_are_header_only(self):
        for filename, expected_header in EXPECTED_HEADERS.items():
            with self.subTest(template=filename):
                with (TEMPLATES / filename).open(
                    newline="", encoding="utf-8-sig"
                ) as source:
                    rows = list(csv.reader(source))

                self.assertEqual(
                    rows,
                    [expected_header],
                    f"{filename} must remain an empty schema; populated records "
                    "belong only in authorized private storage.",
                )
                self.assertEqual(len(expected_header), len(set(expected_header)))
                self.assertTrue(all(column.strip() for column in expected_header))

    def test_gitignore_has_private_evidence_guardrails(self):
        ignore_lines = {
            line.strip()
            for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }
        self.assertTrue(REQUIRED_PRIVATE_GUARDS.issubset(ignore_lines))


if __name__ == "__main__":
    unittest.main()
