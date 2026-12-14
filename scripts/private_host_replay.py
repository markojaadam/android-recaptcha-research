"""Owner-side strict host replay controls; never publish captured arguments."""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "src-orig"
PROJECT = SOURCE / "consistent_flow_project_type1"
VM = SOURCE / "vm_decoded.offline.bin"
TRACE_DIR = SOURCE / "vm_offline_project_hostcalls"


def controls() -> dict:
    sys.path.insert(0, str(PROJECT))
    from vmcore.bootstrap import FixedVMSession, prepare_vm_image
    from vmcore.host import (HostEnvironment, HostReplayMismatch, ReplayHostAdapter,
                             encode_host_value, load_host_trace, _canonical)

    cli = {}
    for label, filename in (("positive", "vm_host_calls.log.orig"),
                            ("negative", "vm_host_calls.log")):
        with tempfile.TemporaryDirectory() as temp:
            report = pathlib.Path(temp) / "report.json"
            args = [sys.executable, str(PROJECT / "vmtool.py"), "replay-host-trace",
                    str(VM), str(TRACE_DIR / filename), "--require-all-calls", "--json-out", str(report)]
            run = subprocess.run(args, cwd=ROOT, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                                 text=True, capture_output=True, timeout=90)
            payload = json.loads(report.read_text()) if report.exists() else {}
            mismatch_line = re.search(r"host call #(\d+) (argument mismatch)", run.stdout)
            cli[label] = {"exit_code": run.returncode, "report_emitted": report.exists(),
                          "mismatch_event_sequence": int(mismatch_line.group(1)) if mismatch_line else None,
                          "mismatch_kind": mismatch_line.group(2) if mismatch_line else None,
                          "ok": payload.get("ok"),
                          "host_calls_consumed": payload.get("host_calls_consumed"),
                          "results_equal": [i.get("result_matches") for i in payload.get("invocations", [])]}
            # Keep raw diagnostics only in memory. The structured check below establishes cause.

    trace = load_host_trace(TRACE_DIR / "vm_host_calls.log")
    trace.assert_replayable()

    class InspectingAdapter(ReplayHostAdapter):
        last_call = None

        def consume(self, call):
            self.last_call = call
            return super().consume(call)

    adapter = InspectingAdapter(trace)
    session = FixedVMSession(prepare_vm_image(VM.read_bytes()), host=HostEnvironment(adapter))
    mismatch = None
    for invocation in trace.invocations:
        try:
            session.invoke(invocation.entry_pc, trace.decode_argument(invocation), stop_at_external=False)
        except HostReplayMismatch as error:
            expected = adapter.events[adapter.position - 1]
            actual = adapter.last_call
            expected_shape = (expected.method.name, tuple(p.name for p in expected.method.parameter_types))
            actual_shape = (actual.method.name, tuple(p.name for p in actual.method.parameter_types))
            actual_args = tuple(encode_host_value(item) for item in actual.arguments)
            mismatch = {
                "event_sequence": expected.sequence,
                "host_index_zero_based": adapter.position - 1,
                "host_ordinal_one_based": adapter.position,
                "total_host_calls": len(trace.calls),
                "method_shape_equal": expected_shape == actual_shape,
                "pc_equal": expected.pc == actual.pc,
                "target_equal": _canonical(expected.target) == _canonical(encode_host_value(actual.target)),
                "arguments_equal": _canonical(expected.arguments) == _canonical(actual_args),
                "exception_type": type(error).__name__,
            }
            # The CLI produced exit 3; no raw output is retained or written.
            break
    ok = (cli["positive"]["exit_code"] == 0 and cli["positive"]["ok"] is True
          and cli["positive"]["host_calls_consumed"] == 219
          and cli["positive"]["results_equal"] == [True, True, True]
          and cli["negative"]["exit_code"] == 3
          and cli["negative"]["mismatch_event_sequence"] == 160
          and cli["negative"]["mismatch_kind"] == "argument mismatch"
          and mismatch is not None
          and mismatch["event_sequence"] == 160
          and mismatch["host_ordinal_one_based"] == 156
          and mismatch["method_shape_equal"] and mismatch["pc_equal"]
          and mismatch["target_equal"] and not mismatch["arguments_equal"]
          and mismatch["exception_type"] == "HostReplayMismatch")
    return {"status": "NEGATIVE_CONTROL_REPRODUCED" if ok else "FAILED",
            "cli": cli, "first_divergence": mismatch}


if __name__ == "__main__":
    print(json.dumps(controls(), indent=2))
