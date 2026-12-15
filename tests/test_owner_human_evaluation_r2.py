"""Harness contracts with synthetic inputs and public Runtime routes."""

from dataclasses import dataclass
from enum import Enum
from io import StringIO
from pathlib import Path
import subprocess
import sys
from unittest import TestCase
from unittest.mock import patch

from scripts.experiments import owner_human_evaluation_r2 as r2


class OwnerHarnessTests(TestCase):
    def test_pilot_summary_preserves_raw_input_and_selected_meaning(self):
        text = "  เขาดีแต่ผมไม่ได้อ่านคับ\t"
        harness = r2.Evaluation("A", compose_connectives=True)
        row = harness.submit(text)
        self.assertEqual(row["INPUT"], repr(text))
        self.assertEqual(row["STATUS"], "SUPPORTED")
        self.assertEqual(row["RELATIONS"][0]["kind"], "CONTRAST")
        self.assertIn("NEGATIVE", str(row["FRAMES"]))
        self.assertIn("SPEAKER", str(row["ROLES"]))
        self.assertIn("ไม่ได้อ่าน", row["RESPONSE"])
        self.assertEqual(row["PUBLICATION"], r2.NOT_EXPOSED)
        self.assertEqual(row["PLAN_AUTHORIZATION"]["status"], "ACCEPTED")
        self.assertEqual(row["UNKNOWN"], r2.EMPTY)
        self.assertTrue(row["LEXICAL"])
        terminal = StringIO()
        r2.show_case(row, terminal)
        self.assertIn(repr(text), terminal.getvalue())
        self.assertNotIn("Analysis(", terminal.getvalue())

    def test_explicit_projection_of_enums_and_records(self):
        class Code(Enum):
            KNOWN = "runtime-code"

        @dataclass
        class Result:
            code: Code
            detail: tuple
            private_detail: str = "omit"

        item = Result(Code.KNOWN, ())
        self.assertEqual(r2.fields_of(item, "code", "detail", "missing"),
                         {"code": "runtime-code", "detail": r2.EMPTY, "missing": r2.NOT_EXPOSED})
        self.assertEqual(r2.fields_of(None, "code"), r2.NOT_EXPOSED)

    def test_name_memory_reset_and_isolation(self):
        harness = r2.Evaluation("D")
        intro = harness.submit("ผมชื่อเมฆ")
        recall = harness.submit("ผมชื่ออะไร")
        self.assertEqual((intro["STATUS"], recall["STATUS"]), ("SET", "RECALLED"))
        self.assertIn("เมฆ", recall["RESPONSE"])
        self.assertEqual(recall["CONTEXT"]["prior_fact_turn_id"], "t1")
        self.assertEqual(recall["FRAMES"], r2.NOT_EXPOSED)
        self.assertEqual(recall["PUBLICATION"], r2.NOT_EXPOSED)
        self.assertEqual(harness.submit("ผมชื่อเมฆใช่ไหมครับ")["STATUS"], "CONFIRMED_MATCH")
        correction = harness.submit("เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อฟ้า")
        self.assertEqual(correction["STATUS"], "CORRECTED")
        self.assertIn("ฟ้า", harness.submit("ผมชื่ออะไร")["RESPONSE"])
        harness.reset()
        self.assertEqual(harness.submit("ผมชื่ออะไร")["STATUS"], "UNKNOWN_NAME")
        harness.submit("ผมชื่อฟ้า")
        harness.new()
        fresh = harness.submit("ผมชื่ออะไร")
        self.assertEqual(fresh["STATUS"], "UNKNOWN_NAME")
        self.assertNotEqual(fresh["SESSION"], recall["SESSION"])
        self.assertEqual(fresh["TURN"], 1)

    def test_tracks_use_distinct_public_results(self):
        a, b, c, d = (r2.Evaluation(track).submit("ผมเหนื่อย") for track in "ABCD")
        self.assertEqual([row["TRACK"] for row in (a, b, c, d)], list("ABCD"))
        self.assertEqual((a["PUBLICATION"], b["PUBLICATION"], c["PUBLICATION"], d["PUBLICATION"]),
                         (r2.NOT_EXPOSED, "PUBLISHED", "PUBLISHED", r2.NOT_EXPOSED))
        self.assertEqual(b["RESPONSE"], b["DELIVERED"])
        self.assertEqual(c["RESPONSE"], c["DELIVERED"])
        self.assertEqual((c["LEXICAL"], c["UNKNOWN"], d["ACTS"]), (r2.NOT_EXPOSED,) * 3)

    def test_failed_publication_does_not_supply_next_context(self):
        for track in "BC":
            with self.subTest(track=track):
                harness = r2.Evaluation(track)
                first = harness.submit("วันนี้เหนื่อย", fail_delivery=True)
                followup = harness.submit("สอบมาครับ")
                self.assertEqual(first["PUBLICATION"], "PUBLICATION_UNCONFIRMED")
                self.assertEqual(first["DELIVERED"], r2.EMPTY)
                self.assertNotIn("t1", str(followup["CONTEXT"]))
                harness.new()
                self.assertEqual(harness.submit("วันนี้เหนื่อย")["PUBLICATION"], "PUBLISHED")
                self.assertIn("t1", str(harness.submit("สอบมาครับ")["CONTEXT"]))
                harness.reset()
                self.assertNotIn("t1", str(harness.submit("สอบมาครับ")["CONTEXT"]))

    def test_pilot_memory_set_simulate_read_and_reset(self):
        harness = r2.Evaluation("B")
        before = harness.submit("จำไว้ว่า ผมมีขนม 5 ชิ้น")
        simulation = harness.submit("ถ้าหักขนมของผม 3 ชิ้น จะเหลือเท่าไหร่")
        after = harness.submit("ผมเหลือขนมเท่าไหร่")
        self.assertEqual([x["MEMORY"]["op"] for x in (before, simulation, after)], ["SET", "SIMULATE", "READ"])
        self.assertIn("2 ชิ้น", simulation["RESPONSE"])
        self.assertIn("5 ชิ้น", after["RESPONSE"])
        harness.new()
        self.assertEqual(harness.submit("ผมเหลือขนมเท่าไหร่")["MEMORY"]["status"], "UNKNOWN")
        harness.submit("จำไว้ว่า ผมมีขนม 5 ชิ้น")
        harness.reset()
        self.assertEqual(harness.submit("ผมเหลือขนมเท่าไหร่")["MEMORY"]["status"], "UNKNOWN")
        failed = harness.submit("จำไว้ว่า ผมมีขนม 5 ชิ้น", fail_delivery=True)
        self.assertEqual(failed["PUBLICATION"], "PUBLICATION_UNCONFIRMED")
        self.assertEqual(harness.submit("ผมเหลือขนมเท่าไหร่")["MEMORY"]["status"], "UNKNOWN")

    def test_unsupported_and_exception_remain_distinct(self):
        harness = r2.Evaluation("A")
        unsupported = harness.submit("ซซซ")
        with patch.object(r2.pilot, "analyze", side_effect=ValueError("synthetic-bad-input")):
            error = harness.submit("ข้อความ")
        self.assertEqual((unsupported["STATUS"], unsupported["ERROR"]), ("UNSUPPORTED", r2.EMPTY))
        self.assertEqual(error["STATUS"], "EXCEPTION")
        self.assertIn("ValueError: synthetic-bad-input", error["ERROR"])
        self.assertEqual(error["PLAN"], r2.NOT_EXPOSED)

    def test_entry_point_and_all_tracks_without_persistent_output(self):
        root = Path(__file__).resolve().parents[1]
        program = r"""
import io, os, sys
def verify(event, args):
    if event == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
        raise AssertionError("persistent write attempted")
    if event in {"os.mkdir", "socket.connect", "subprocess.Popen"}:
        raise AssertionError(event)
sys.addaudithook(verify)
from scripts.experiments.owner_human_evaluation_r2 import main
for track in "ABCD":
    messages = ":help\n  ผมชื่อเมฆ  \n:reset\n:new\nผมชื่ออะไร\n"
    if track in "BC":
        messages += ":fail-next\nวันนี้เหนื่อย\nสอบมาครับ\n"
    if track == "B":
        messages += "จำไว้ว่า ผมมีขนม 5 ชิ้น\nผมเหลือขนมเท่าไหร่\n"
    source = io.StringIO(messages + ":summary\n:quit\n")
    sink = io.StringIO()
    assert main([track], input_stream=source, output=sink) == 0
    assert repr("  ผมชื่อเมฆ  ") in sink.getvalue()
    assert "EXCEPTION" not in sink.getvalue()
    if track in "BC":
        assert "PUBLICATION_UNCONFIRMED" in sink.getvalue()
"""
        result = subprocess.run([sys.executable, "-B", "-c", program], cwd=root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
