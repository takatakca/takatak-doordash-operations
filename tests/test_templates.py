from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.validate_templates import EXPECTED_SCHEMAS, REQUIRED_GITIGNORE, validate_repo

ROOT = Path(__file__).resolve().parents[1]


def make_fixture(root: Path) -> None:
    (root / "templates").mkdir(parents=True, exist_ok=True)
    for filename, header in EXPECTED_SCHEMAS.items():
        (root / "templates" / filename).write_text(",".join(header) + "\n", encoding="utf-8")
    (root / ".gitignore").write_text("\n".join(sorted(REQUIRED_GITIGNORE)) + "\n", encoding="utf-8")
    (root / "README.md").write_text("Synthetic public template fixture.\n", encoding="utf-8")


class TemplateValidationTests(unittest.TestCase):
    def test_repository_templates_are_clean_and_header_only(self) -> None:
        self.assertEqual(validate_repo(ROOT), [])

    def test_rejects_schema_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            make_fixture(root)
            path = root / "templates" / "cases.csv"
            path.write_text("case_id,wrong_column\n", encoding="utf-8")
            errors = validate_repo(root)
            self.assertTrue(any("schema mismatch" in error for error in errors))

    def test_rejects_populated_rows_without_echoing_private_values(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            make_fixture(root)
            private_marker = "SYNTHETIC" + "_CASE_123"
            path = root / "templates" / "cases.csv"
            header = ",".join(EXPECTED_SCHEMAS["cases.csv"])
            path.write_text(header + "\n" + private_marker + ",synthetic,,,,,,,,,,\n", encoding="utf-8")
            errors = validate_repo(root)
            rendered = "\n".join(errors)
            self.assertIn("populated data rows are forbidden", rendered)
            self.assertNotIn(private_marker, rendered)

    def test_rejects_private_evidence_paths_and_attachments(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            make_fixture(root)
            private_file = root / "private" / "source.pdf"
            private_file.parent.mkdir()
            private_file.write_text("synthetic only", encoding="utf-8")
            errors = validate_repo(root)
            rendered = "\n".join(errors)
            self.assertIn("private evidence directory", rendered)
            self.assertIn("private evidence file type", rendered)

    def test_detects_obvious_identifiers_without_echoing_them(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            make_fixture(root)
            email = "synthetic" + "@" + "example.test"
            phone = "514" + "-" + "555" + "-" + "0199"
            long_id = "1234" + "5678" + "90"
            (root / "README.md").write_text(
                "Contact " + email + "\nPhone " + phone + "\nReference " + long_id + "\n",
                encoding="utf-8",
            )
            errors = validate_repo(root)
            rendered = "\n".join(errors)
            self.assertIn("email address", rendered)
            self.assertIn("phone number", rendered)
            self.assertIn("long numeric identifier", rendered)
            self.assertNotIn(email, rendered)
            self.assertNotIn(phone, rendered)
            self.assertNotIn(long_id, rendered)


if __name__ == "__main__":
    unittest.main()
