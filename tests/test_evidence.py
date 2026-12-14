import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from recaptcha_research.cli import protobuf_fields, read_varint, vm_header  # noqa: E402
from validate_public import validate  # noqa: E402


class PublicEvidenceTests(unittest.TestCase):
    def test_published_derived_evidence(self):
        result = validate()
        self.assertEqual(set(result["checks"].values()), {"PUBLIC_REPRODUCED"})

    def test_claim_boundaries(self):
        result = validate()
        self.assertEqual(result["reported_private_execution_claims"]["fixed_vm_host_replay"], "PRIVATE_REPRODUCED")
        self.assertEqual(result["recorded_not_rerun"],
                         ["trace_8187", "vm_matrix_11", "exact_mrr_11833"])
        self.assertNotIn("fixed_vm_host_replay", result["checks"])

    def test_derived_metadata_has_no_payload(self):
        for path in (ROOT / "data").glob("*.json"):
            data = json.loads(path.read_text())
            self.assertNotIn("arguments", data)
            self.assertNotIn("payload", data)
            self.assertNotIn("object_id", data)

    def test_truncated_wire_field_is_rejected(self):
        with self.assertRaises(ValueError):
            protobuf_fields(b"\x0a\x08abc")

    def test_invalid_wire_type_is_rejected(self):
        with self.assertRaises(ValueError):
            protobuf_fields(b"\x0b")

    def test_truncated_varint_is_rejected(self):
        with self.assertRaises(ValueError):
            read_varint(b"\x80", 0)

    def test_vm_header_rejects_short_image(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as temp:
            path = pathlib.Path(temp) / "short"
            path.write_bytes(b"abc")
            with self.assertRaises(ValueError):
                vm_header(path)


if __name__ == "__main__":
    unittest.main()
