import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from recaptcha_research.cli import (first_difference, host_log_summary, isa_summary,
                                    protobuf_fields, vm_header)

SOURCE = pathlib.Path(__file__).resolve().parents[2] / "src-orig"


class PreservedEvidenceTests(unittest.TestCase):
    def test_fixed_build_isa_has_complete_selector_partition(self):
        project = SOURCE / "consistent_flow_project_type1"
        result = isa_summary(project / "fixed_vm_isa.json", project / "opcode_semantics.json")
        self.assertEqual((result["selector_count"], result["variant_count"]), (89, 66))
        self.assertTrue(result["semantic_selector_coverage"])

    def test_vm_header_and_distinct_version(self):
        result = vm_header(SOURCE / "vm_raw.bin")
        self.assertTrue(result["compatible_with_documented_build"])
        self.assertEqual(result["length"], 40282)

    def test_host_trace_is_complete_and_original_differs_from_renamed_copy(self):
        base = SOURCE / "vm_offline_project_hostcalls"
        original = host_log_summary(base / "vm_host_calls.log.orig")
        self.assertEqual(original["event_counts"]["host_call"], 219)
        self.assertEqual(len(original["invocations"]), 3)
        self.assertTrue(original["sequence_monotonic"])
        self.assertFalse(first_difference(base / "vm_host_calls.log.orig",
                                          base / "vm_host_calls.log")["equal"])

    def test_real_mri_request_is_well_formed_wire_format(self):
        data = (SOURCE / "live_flow" / "mri_req.bin").read_bytes()
        fields = protobuf_fields(data)
        self.assertEqual(fields[0]["number"], 1)
        self.assertEqual(sum(f["length"] for f in fields), len(data))

    def test_truncated_wire_field_is_rejected(self):
        with self.assertRaises(ValueError):
            protobuf_fields(b"\x0a\x08abc")


if __name__ == "__main__":
    unittest.main()
