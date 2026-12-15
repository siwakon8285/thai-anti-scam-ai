"""WP1-B. Exercise only the private pre-acceptance entry, never CLI activation."""

import json
import subprocess
import sys
import traceback
from uuid import uuid4
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, ExitStack
from copy import copy
from dataclasses import replace
from threading import Barrier, Event, Lock, Thread, enumerate as active_threads, local
from time import monotonic, monotonic_ns
from typing import NamedTuple
import unittest
from unittest.mock import patch

from experiments.thai_pilot import experimental_context as pilot
from scripts.experiments import owner_human_evaluation_r2 as runner
from thai_ai import conversation as cv


DOG = "วันนี้ผมได้ลูกหมามา"
READ = "ดิฉันมีสมุดกี่เล่ม?"
SET = "จำไว้ว่า ดิฉันมีสมุด 7 เล่ม"


class Record(NamedTuple):
    case: object
    lineage: object
    invocation: str
    operation: str
    stage: str
    kind: str
    outcome: str
    sequence: int
    timestamp: int
    call: int
    producer: str
    serial: int

    @property
    def identity(self):
        return self.case, self.producer, self.serial


class Link(NamedTuple):
    case: object
    relationship: int
    parent: int
    parent_invocation: str
    child: int
    child_invocation: str
    kind: str
    evidence: tuple


class Final(NamedTuple):
    case: str
    producer: str
    count: int
    last: int
    entries: tuple


class RelationshipFinal(NamedTuple):
    case: str
    producer: str
    total: int
    ids: tuple


class Observer:
    """Per-case stack evidence only. Competing threads are independent callers."""

    def __init__(self, *producers):
        self.case = uuid4().hex
        self.origin = {p: [] for p in producers}
        self.lock = Lock()
        self.thread = local()
        self.sent = {p: 0 for p in producers}
        self.owned = {p: [] for p in producers}
        self.finals = {}
        self.relationship_finals = {}
        self.events = []
        self.links = []
        self.sequence = Counter()
        self.calls = 0

    def finish(self, producer):
        with self.lock:
            if producer not in self.origin:
                raise ValueError("unregistered producer")
            if producer in self.finals:
                raise ValueError("duplicate final")
            ids = tuple(link.relationship for link in self.owned[producer])
            issued = self.origin[producer]
            entries = tuple((e.serial, e.kind, e.call) for e in issued)
            self.finals[producer] = Final(self.case, producer, len(issued), self.sent[producer],
                                          entries)
            self.relationship_finals[producer] = RelationshipFinal(self.case, producer, len(ids), ids)

    def _emit(self, operation, kind, outcome, call):
        p, lineage, inv = self.thread.context
        if p in self.finals:
            raise ValueError("closed producer")
        self.sent[p] += 1
        self.sequence[inv] += 1
        event = Record(self.case, lineage, inv, operation,
                       "entry" if kind == "called" else "exit", kind, outcome,
                       self.sequence[inv], monotonic_ns(), call, p, self.sent[p])
        self.origin[p].append(event)
        self.events.append(event)
        return event

    @contextmanager
    def invocation(self, producer, lineage, invocation):
        previous = getattr(self.thread, "context", None)
        self.thread.context = producer, lineage, invocation
        try:
            yield
        finally:
            self.thread.context = previous

    def observe(self, operation, func, *args, **kwargs):
        parent = getattr(self.thread, "parent", None)
        with self.lock:
            self.calls += 1
            start = self._emit(operation, "called", "", self.calls)
            if parent:
                link = Link(self.case, start.call, parent.call, parent.invocation,
                            start.call, start.invocation, "stack", (parent.identity, start.identity))
                # The stack probe issuing the child Called owns this edge.
                self.owned[start.producer].append(link)
                self.links.append(link)
        self.thread.parent = start
        try:
            result = func(*args, **kwargs)
        except BaseException as exc:
            with self.lock:
                self._emit(operation, "raised", type(exc).__name__, start.call)
            raise
        else:
            with self.lock:
                self._emit(operation, "returned", type(result).__name__, start.call)
            return result
        finally:
            self.thread.parent = parent

    def validate(self):
        # Only after join/drain. Reconstruct nesting independently from the stream.
        def require(condition, reason):
            if not condition:
                raise ValueError(reason)

        require(self.sent.keys() == self.finals.keys(),
                f"missing final {self.sent.keys() ^ self.finals.keys()}")
        stacks = {p: [] for p in self.sent}
        serial, seq, calls, edges = Counter(), Counter(), {}, {}
        identities = {}
        for e in self.events:
            if e.identity in identities:
                reason = "duplicate event" if identities[e.identity] == e else "conflicting event"
                raise ValueError(f"{reason} {e.identity}")
            identities[e.identity] = e
            require(e.producer in stacks, "unregistered producer")
            serial[e.producer] += 1
            seq[e.invocation] += 1
            require(e.case is self.case and e.serial == serial[e.producer], "producer gap")
            require(e.sequence == seq[e.invocation], "invocation gap")
            stack = stacks[e.producer]
            if e.kind == "called":
                require(e.call not in calls, "duplicate call")
                calls[e.call] = e
                if stack:
                    edges[e.call] = stack[-1]
                stack.append(e)
            else:
                require(e.kind in ("returned", "raised") and stack and stack[-1].call == e.call,
                        "unpaired terminal")
                require(stack.pop()[:4] == e[:4], "wrong attribution")
        require(not any(stacks.values()), f"incomplete call {stacks}")
        require(self.sent.keys() == self.relationship_finals.keys(), "missing relationship final")
        owners = {}
        for p, final in self.finals.items():
            issued = self.origin[p]
            require(final.count == serial[p], f"missing event {p} after {serial[p]} of {final.last}")
            require(final.case == self.case and final.producer == p
                    and final.last == final.count == len(issued)
                    and final.entries == tuple((e.serial, e.kind, e.call) for e in issued),
                    f"conflicting final {p}")
            for e in issued:
                require(identities.get(e.identity) == e, f"source mismatch {e.identity}")
            final = self.relationship_finals[p]
            require(final.case == self.case and final.producer == p
                    and final.total == len(final.ids)
                    and final.ids == tuple(link.relationship for link in self.owned[p]),
                    f"relationship ownership {p} {final.ids}")
            for rid in final.ids:
                require(rid not in owners, f"duplicate owner {p} {rid}")
                owners[rid] = p
        for link in self.links:
            parent = edges.pop(link.child, None)
            child = calls.get(link.child)
            require(parent and child and link.relationship == child.call
                    and owners.pop(link.relationship, None) == child.producer
                    and link in self.owned[child.producer]
                    and link == Link(self.case, link.relationship, parent.call, parent.invocation,
                                     child.call, child.invocation, "stack",
                                     (parent.identity, child.identity)), f"invalid link {link.relationship}")
        require(not edges and not owners, f"missing relationship {owners}")
        return Counter((e.invocation, e.operation, e.kind) for e in self.events)


class ObserverTests(unittest.TestCase):
    def test_stream_controls(self):
        def sample():
            obs = Observer("p")
            with obs.invocation("p", 1, "a"):
                for _ in range(2):
                    obs.observe("repeat", int)
            obs.finish("p")
            return obs

        for fault, reason in (("call", "duplicate call"), ("event", "duplicate event"),
                              ("tail", "missing event"), ("terminal", "incomplete"),
                              ("double", "unpaired"), ("orphan", "unpaired"),
                              ("gap", "producer gap"), ("final", "missing final"),
                              ("conflict", "conflicting event"), ("mixed", "unpaired"),
                              ("wrong_result", "source mismatch")):
            with self.subTest(fault=fault):
                obs = sample()
                events = obs.events
                if fault == "call":
                    events[2] = events[2]._replace(call=1)
                elif fault == "event":
                    events.append(events[0])
                elif fault == "conflict":
                    events.append(events[0]._replace(outcome="different"))
                elif fault == "mixed":
                    events[2] = events[1]._replace(sequence=3, serial=3, kind="raised")
                elif fault == "wrong_result":
                    events[1] = events[1]._replace(outcome="str")
                elif fault == "tail":
                    del events[-2:]
                elif fault == "terminal":
                    events.pop()
                elif fault == "double":
                    events[2] = events[1]._replace(sequence=3, serial=3)
                elif fault == "orphan":
                    events[0] = events[0]._replace(kind="raised")
                elif fault == "gap":
                    del events[1]
                else:
                    obs.finals.clear()
                with self.assertRaisesRegex(ValueError, reason):
                    obs.validate()

    def test_reentrant_attribution(self):
        obs = Observer("p", "idle")

        def nested():
            with obs.invocation("p", 1, "b"):
                obs.observe("same", int)

        with obs.invocation("p", 1, "a"):
            obs.observe("same", nested)
        obs.finish("p")
        obs.finish("idle")
        self.assertEqual(obs.validate()["b", "same", "returned"], 1)
        link, = obs.links
        with patch.object(obs, "events", obs.events.copy()):
            obs.events[2] = obs.events[2]._replace(invocation="a", sequence=2)
            with self.assertRaisesRegex(ValueError, "wrong attribution"):
                obs.validate()
        obs.links[0] = link._replace(parent_invocation="b")
        with self.assertRaises(ValueError):
            obs.validate()

    def test_relationship_controls(self):
        obs = Observer("p", "idle")

        def nested():
            with obs.invocation("p", 1, "child"):
                obs.observe("same", int)

        with obs.invocation("p", 1, "parent"):
            obs.observe("same", nested)
            obs.observe("same", int)
        obs.finish("p")
        obs.finish("idle")
        self.assertEqual(obs.validate()["parent", "same", "returned"], 2)
        link, = obs.links
        self.assertEqual(obs.finals["idle"], (obs.case, "idle", 0, 0, ()))
        envelopes = obs.relationship_finals
        self.assertEqual(envelopes["idle"], (obs.case, "idle", 0, ()))
        for fault, links in (
            ("missing", []), ("duplicate", [link, link]),
            ("duplicate_edge", [link, link._replace(relationship=99)]),
            ("orphan", [link._replace(child=99)]),
            ("self", [link._replace(parent=link.child)]),
            ("wrong_child", [link._replace(child_invocation="parent")]),
            ("bad_reference", [link._replace(evidence=link.evidence[::-1])]),
        ):
            with self.subTest(fault=fault), patch.object(obs, "links", links):
                with self.assertRaises(ValueError):
                    obs.validate()
        for fault in ("idle_missing", "double_owner", "wrong_owner", "missing_owner",
                      "final_count", "final_events", "orphan_id", "duplicate_final", "idle_envelope"):
            with self.subTest(fault=fault), patch.dict(obs.finals), patch.dict(envelopes):
                f = envelopes["p"]
                if fault == "idle_envelope":
                    del envelopes["idle"]
                if fault == "duplicate_final":
                    with self.assertRaises(ValueError):
                        obs.finish("p")
                    continue
                if fault == "idle_missing":
                    del obs.finals["idle"]
                if fault in ("double_owner", "wrong_owner"):
                    envelopes["idle"] = envelopes["idle"]._replace(total=1, ids=f.ids)
                if fault in ("wrong_owner", "missing_owner"):
                    envelopes["p"] = f._replace(total=0, ids=())
                if fault == "final_count":
                    obs.finals["p"] = obs.finals["p"]._replace(last=0)
                if fault == "final_events":
                    obs.finals["p"] = obs.finals["p"]._replace(entries=obs.finals["p"].entries[::-1])
                if fault == "orphan_id":
                    envelopes["p"] = f._replace(ids=(99,))
                with self.assertRaises(ValueError):
                    obs.validate()

    def test_concurrent_collection(self):
        obs = Observer("a", "b")
        barrier = Barrier(2, timeout=5)

        def collect(p):
            with obs.invocation(p, p, p):
                for _ in range(20):
                    obs.observe("wait", barrier.wait)
            obs.finish(p)

        with ThreadPoolExecutor(2) as pool:
            list(pool.map(collect, ("a", "b")))
        self.assertEqual(obs.validate(), Counter({(p, "wait", k): 20 for p in "ab"
                                                  for k in ("called", "returned")}))

        self.assertEqual(obs.links, [])
        for p in "ab":
            for field in ("lineage", "invocation"):
                with self.subTest(producer=p, field=field), patch.object(obs, "events", obs.events.copy()):
                    for i, event in enumerate(obs.events):
                        if event.producer == p:
                            obs.events[i] = event._replace(**{field: "other"})
                    with self.assertRaisesRegex(ValueError, "source mismatch"):
                        obs.validate()


class HarnessTests(unittest.TestCase):
    def test_worker_failures(self):
        for mode, started in (("partial", ["A"]), ("worker", ["A", "B"]),
                              ("paused", ["A", "B"])):
            with self.subTest(mode=mode):
                report = _supervise(mode)
                self.assertEqual(report["status"], "HARNESS_FAILURE", report)
                self.assertTrue(report["errors"])
                if mode == "worker":
                    self.assertEqual(report["workers"]["B"], {"exception": "RuntimeError"})
                if mode == "paused":
                    self.assertIn("injected supervisor failure", str(report["errors"]))
                self.assertEqual(report["started"], started)
                self.assertEqual(report["joined"], started)
                self.assertEqual(sorted(report["workers"]), started)
                self.assertTrue(report["restored"] and report["reaped"])
                self.assertFalse(report["forced"])

    def test_deadline_and_cleanup(self):
        for mode, expected in (("slow", "TIMEOUT"), ("stuck", "FORCED_CLEANUP"),
                               ("missing", "INCOMPLETE_EVIDENCE"), ("cleanup", "HARNESS_FAILURE")):
            with self.subTest(mode=mode):
                report = _supervise(mode)
                self.assertEqual(report["status"], expected, report)
                self.assertLess(report["elapsed"], report["budget"])
                if mode == "missing":
                    self.assertEqual(report["exit"], 0)
                if mode == "slow":
                    self.assertIn("delayed BUSY", str(report["errors"]))
                self.assertTrue(report["reaped"])
                self.assertEqual(report["forced"], mode == "stuck")
                if mode == "stuck":
                    self.assertTrue(report["timeout"])
                    self.assertFalse(report["restored"])
                    self.assertEqual(report["mode"], "stuck")
                    self.assertTrue(report["cleanup_errors"])
                    self.assertNotEqual(report["joined"], report["started"])
                    self.assertLess(report["exit"], 0)
                if mode in ("slow", "cleanup"):
                    self.assertEqual(report["joined"], ["A", "B"])
                    self.assertTrue(report["restored"])
                if mode == "cleanup":
                    self.assertTrue(report["cleanup_errors"])


class EntryTests(unittest.TestCase):
    def test_default_off(self):
        legacy = runner.Evaluation("B")
        self.assertFalse(hasattr(legacy, "_owner"))
        self.assertEqual(legacy._turn, 0)

    def test_private_entry_required(self):
        # Interface gate only. Missing entry is not behavioral evidence.
        self.assertTrue(callable(getattr(runner, "_new_live_evaluation", None)),
                        "BLOCKED: no internal Track B entry")


def _supervise(mode):
    """One isolated interpreter per attempt. The budget includes shutdown."""
    start = monotonic()
    budget = 4 if mode == "stuck" else 15
    deadline = start + budget
    command = ("from tests.test_task_022_slice1_wp1b import _child; "
               "import sys; _child(sys.argv[1])")
    proc = subprocess.Popen([sys.executable, "-B", "-c", command, mode],
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    forced = []
    expired = False
    data = b""
    try:
        try:
            data, _ = proc.communicate(timeout=max(0, deadline - 1 - monotonic()))
        except subprocess.TimeoutExpired as exc:
            expired = True
            data = exc.output or b""
    finally:
        try:
            for action, until in (("terminate", deadline - .6), ("kill", deadline)):
                if proc.poll() is not None:
                    break
                forced.append(action)
                getattr(proc, action)()
                try:
                    proc.wait(timeout=max(0, until - monotonic()))
                except subprocess.TimeoutExpired:
                    continue
            if proc.poll() is None:
                # unittest catches SystemExit as a test error and continues.
                raise KeyboardInterrupt(f"Unreaped QA03 child {proc.pid}, stop suite")
        finally:
            proc.stdout.close()
    try:
        report = json.loads(data)
    except (ValueError, UnicodeError):
        report = {}
    if expired or forced:
        report.update(status="FORCED_CLEANUP" if forced else "TIMEOUT", restored=False)
    elif proc.returncode or not report or report.get("mode") != mode:
        report = {"status": "INCOMPLETE_EVIDENCE", "mode": mode}
    report.update(pid=proc.pid, exit=proc.returncode, reaped=proc.returncode is not None,
                  forced=bool(forced), signals=forced, timeout=expired or report["status"] == "TIMEOUT",
                  budget=budget, elapsed=monotonic() - start)
    if report["elapsed"] > budget:
        report.update(status="TIMEOUT", timeout=True)
    return report


def _child(mode):
    if mode == "missing":
        return
    case = LiveTests("test_atomic_contention")
    case.setUp()
    report = case._contend(mode)
    payload = json.dumps(report)
    if len(payload) <= 262144:
        print(payload, flush=True)
    if report["joined"] != report["started"]:
        # Never unwind patches underneath a live worker. Parent owns escalation.
        Event().wait()


@unittest.skipUnless(hasattr(runner, "_new_live_evaluation"), "BLOCKED: live entry absent")
class LiveTests(unittest.TestCase):
    def setUp(self):
        self.app = runner._new_live_evaluation()
        self.owner = self.app._owner
        self.base = self.owner.current
        self.assertIs(self.base.session.memory, self.base.store)
        self.assertIs(self.base.instance, self.base.session.scope)
        self.assertEqual(self.base.generation, self.base.session.conversation.version.generation)

    def test_binding_and_release(self):
        other = runner._new_live_evaluation()._owner
        for bad in (replace(self.base), other.current,
                    replace(self.base, session=replace(self.base.session)),
                    replace(self.base, generation=self.base.generation + 1),
                    replace(self.base, store=replace(self.base.store)),
                    replace(self.base, instance=other.current.instance)):
            with self.assertRaises(runner._LifecycleFence):
                self.owner.claim(bad)
        claim = self.owner.claim(self.base)
        foreign = other.claim(other.current)
        try:
            with self.assertRaises(runner._LifecycleFence):
                self.owner.release(foreign)
            self.assertIs(self.owner._active, claim)
            with self.assertRaises(runner._AdmissionBusy):
                self.owner.claim(self.base)
        finally:
            self.owner.release(claim)
            other.release(foreign)
        with self.assertRaises(runner._LifecycleFence):
            self.owner.release(claim)
        self.check_closed()

    def check_closed(self):
        self.assertIsNone(self.owner._active)
        self.assertIs(self.owner.current, self.base)
        before = self.app._turn, len(self.app.rows)
        self.assertEqual(self.app.submit(READ), {"STATUS": "LIFECYCLE_FENCE"})
        self.assertEqual((self.app._turn, len(self.app.rows)), before)

    def test_no_lifecycle_or_delivery_escape(self):
        for obj in (self.app, self.owner):
            with self.assertRaises(TypeError):
                copy(obj)
            with self.assertRaises(runner._LifecycleFence):
                obj.__init__()
        for name in ("reset", "new", "_state", "_submit_with_delivery"):
            self.assertFalse(hasattr(self.app, name))
        with self.assertRaises(TypeError):
            self.app.submit(READ, fail_delivery=True)
        self.assertEqual(self.app._turn, 0)

    def test_legacy_dispatch_cannot_consume_live_attempt(self):
        # A retained unbound Legacy dispatcher has no claim on this runner.
        with self.assertRaises((AttributeError, TypeError, runner._LifecycleFence)):
            runner.Evaluation.submit(self.app, READ)
        self.assertEqual((self.app._turn, self.app.rows, self.owner._active), (0, [], None))
        self.assertEqual(self.app.submit(READ)["TURN"], 1)

    def test_owner_cannot_be_rebound(self):
        other = runner._new_live_evaluation()
        with self.assertRaises(AttributeError):
            self.app._owner = other._owner
        self.assertIs(self.app._owner, self.owner)

    def test_real_preparation(self):
        for text, op, validation, status, plan in (
            (READ, "READ", "UNKNOWN", "PREPARED", "MEMORY_READ"),
            (SET, "SET", "WRITE", "OUT_OF_SCOPE", "MEMORY_UPDATE"),
            ("แก้จำนวนสมุดของฉันเป็น 9 เล่ม", "CORRECT", "NO_CHANGE", "OUT_OF_SCOPE", "MEMORY_UPDATE"),
            ("จำไว้ว่า ดิฉันมีสมุด 7 ตัว", "SET", "INVALID_CLAIM", "OUT_OF_SCOPE", "MEMORY_UPDATE"),
            ("ผมจะไปเที่ยวห้าง", None, "NO_CHANGE", "PREPARED", "ACKNOWLEDGE_EVENT"),
            ("ผมชื่อเมฆ", None, "NO_CHANGE", "PREPARED", None),
            ("   ", None, "NO_CHANGE", "PREPARED", None),
        ):
            with self.subTest(text=text), ExitStack() as stack:
                app = runner._new_live_evaluation()
                base = app._owner.current
                forbidden = []
                for module, name in ((cv, "accept_turn"), (cv, "deliver_reply"),
                                     (cv, "record_publication"), (cv, "_finalize"),
                                     (pilot.memory, "commit"), (pilot, "step"), (runner, "StringIO")):
                    forbidden.append(stack.enter_context(patch.object(module, name, wraps=getattr(module, name))))
                prep = stack.enter_context(patch.object(pilot, "_prepare_turn", wraps=pilot._prepare_turn))
                row = app.submit(text)
                self.assertEqual(row["STATUS"], status, row["ERROR"])
                self.assertEqual((row["MEMORY"]["op"], row["MEMORY"]["validation"]), (op, validation))
                if plan:
                    self.assertEqual(row["PLAN"], plan)
                if text == "ผมชื่อเมฆ":
                    self.assertEqual(row["ROUTE"], "NAME")
                if text == "ผมจะไปเที่ยวห้าง":
                    self.assertEqual(row["PLAN_TRACE"]["analysis"], "PARTIAL")
                    self.assertEqual(row["PLAN_TRACE"]["semantic_authorization"]["kind"],
                                     "SAFE_PARTIAL_RESPONSE")
                self.assertIs(app._owner.current, base)
                self.assertIsNone(app._owner._active)
                self.assertEqual(prep.call_count, 1)
                self.assertFalse(any(spy.called for spy in forbidden))
                for field in ("RESPONSE", "ACCEPTANCE", "PUBLICATION", "PENDING", "DELIVERED"):
                    self.assertEqual(row[field], runner.NOT_EXPOSED)

    def test_atomic_contention(self):
        report = _supervise("live")
        if report["status"] == "BEHAVIORAL_RED":
            self.fail(report["errors"])
        if report["status"] != "AB_VERIFIED":
            raise RuntimeError(report)
        self.assertTrue(report["reaped"] and report["restored"])
        self.assertFalse(report["forced"] or report["timeout"])
        self.assertEqual(report["joined"], ["A", "B"])
        self.assertTrue(report["drained"])
        self.assertEqual(report["extra_threads"], 0)

    def _contend(self, mode):
        obs = Observer("A", "B")
        owner_type = type(self.owner)
        claim, release = owner_type.claim, owner_type.release
        granted, returned, resume, cancel = Event(), Event(), Event(), Event()
        deadline = monotonic() + (1 if mode == "stuck" else 8)
        lock = Lock()
        requests = {"A": DOG, "B": READ}
        results, grants, releases, rejected = {}, [], [], []
        report = dict(mode=mode, case=obs.case, started=[], joined=[], workers={}, errors=[],
                      cleanup_errors=[], sync=[], restored=False, status="HARNESS_FAILURE")
        sync = report["sync"]
        errors = report["errors"]
        cleanup = report["cleanup_errors"]

        def mark(p, step, **facts):
            with lock:
                sync.append(dict(actor=p, step=step, **facts))

        barrier = Barrier(3, action=lambda: mark("barrier", "common_release"))

        def error(where, target):
            with lock:
                target.append((where, traceback.format_exc(limit=6)))

        def wait(signal, name):
            if not signal.wait(max(0, deadline - monotonic())):
                raise TimeoutError(name)

        def compete(owner, base):
            p = obs.thread.context[2]
            mark(p, "at_claim", exact_owner=owner is self.owner, exact_base=base is self.base,
                 initial=owner._unused and not owner._suspended and owner._active is None)
            barrier.wait(max(0, deadline - monotonic()))
            mark(p, "common_release_received")
            try:
                token = obs.observe("claim", claim, owner, base)
            except runner._AdmissionBusy:
                with lock:
                    rejected.append((p, owner._active))
                raise
            with lock:
                grants.append((p, token))
            mark(p, "grant_held", active=owner._active is token)
            granted.set()
            if mode == "stuck":
                Event().wait()
            wait(resume, "grant pause")
            mark(p, "resume_received", active=owner._active is token, emergency=cancel.is_set())
            return token

        def relinquish(owner, token):
            p = obs.thread.context[2]
            mark(p, "release_entry", exact_owner=owner is self.owner, active=owner._active is token)
            result = obs.observe("release", release, owner, token)
            with lock:
                releases.append((p, token))
            mark(p, "release_return", cleared=owner._active is None)
            return result

        def invoke(p):
            try:
                if mode == "worker" and p == "B":
                    raise RuntimeError("injected worker exception")
                with obs.invocation(p, self.base.instance, p):
                    mark(p, "started", request=repr(requests[p]), invocation=p)
                    result = obs.observe("submit", self.app.submit, requests[p])
                    with lock:
                        results[p] = result
                        report["workers"][p] = {"status": result["STATUS"], "case": result.get("CASE")}
                    if result["STATUS"] == "BUSY":
                        mark(p, "busy_at_caller", active=self.owner._active is not None,
                             turn=self.app._turn, rows=len(self.app.rows))
                        if mode == "slow":
                            wait(cancel, "delayed signal")
                        returned.set()
            except BaseException as exc:
                error(p, errors)
                with lock:
                    report["workers"][p] = {"exception": type(exc).__name__}
                barrier.abort()
            finally:
                try:
                    obs.finish(p)
                except BaseException:
                    error("finish " + p, errors)

        stack = ExitStack()
        originals = []

        def fail_cleanup():
            raise RuntimeError("injected cleanup failure")

        def install(module, name, replacement):
            originals.append((module, name, getattr(module, name)))
            stack.enter_context(patch.object(module, name, replacement))

        def watch(module, name):
            original = getattr(module, name)
            install(module, name, lambda *a, **kw: obs.observe(name, original, *a, **kw))

        assign = type(self.app).__setattr__

        def track_turn(app, name, value):
            if name == "_LiveEvaluation__turn":
                return obs.observe("turn_change", assign, app, name, value)
            return assign(app, name, value)

        baseline_threads = set(active_threads())
        threads = {p: Thread(target=invoke, args=(p,)) for p in requests}
        try:
            self.assertTrue(self.owner._exact() and self.owner._unused)
            self.assertFalse(self.owner.active or self.owner._suspended)
            install(type(self.app), "__setattr__", track_turn)
            install(owner_type, "claim", compete)
            install(owner_type, "release", relinquish)
            for mod, op in ((type(self.app), "_submit_claimed"), (type(self.app), "_prepare_row"),
                            (pilot, "_prepare_turn"), (cv, "accept_turn"), (cv, "deliver_reply"),
                            (cv, "_finalize"), (cv, "record_publication"), (cv.TurnKey, "__init__"),
                            (pilot.memory, "prepare"), (pilot.memory, "commit"), (runner, "_pilot_result")):
                watch(mod, op)
            if mode == "cleanup":
                stack.callback(fail_cleanup)
            for p, thread in threads.items():
                if mode == "partial" and p == "B":
                    raise RuntimeError("injected partial startup")
                thread.start()
            barrier.wait(max(0, deadline - monotonic()))
            mark("supervisor", "rendezvous_complete")
            wait(granted, "no grant")
            if mode == "paused":
                raise AssertionError("injected supervisor failure while paused")
            if mode == "slow" and not returned.wait(.05):
                raise TimeoutError("delayed BUSY")
            wait(returned, "no BUSY at caller")
            with lock:
                winner, token = grants[0]
                loser, held = rejected[0]
                valid = (len(grants) == len(rejected) == 1 and winner != loser
                         and results[loser] == {"STATUS": "BUSY"}
                         and self.owner._active is token is held and token is not None
                         and not self.app._turn and not self.app.rows)
            mark("supervisor", "busy_received", winner=winner, loser=loser, exact_active=valid)
            if not valid:
                raise AssertionError("invalid BUSY or claim at pause")
            mark("supervisor", "permit_winner")
            resume.set()
        except BaseException as exc:
            error("supervisor", errors)
            if isinstance(exc, TimeoutError):
                report["status"] = "TIMEOUT"
            elif mode == "live" and isinstance(exc, AssertionError):
                report["status"] = "BEHAVIORAL_RED"
        finally:
            if not resume.is_set():
                mark("supervisor", "emergency_release")
                cancel.set()
                resume.set()
            barrier.abort()
            join_by = min(deadline + 1, monotonic() + (.2 if mode == "stuck" else 2))
            for p, thread in threads.items():
                if thread.ident is None:
                    continue
                report["started"].append(p)
                try:
                    thread.join(max(0, join_by - monotonic()))
                    if not thread.is_alive():
                        report["joined"].append(p)
                    else:
                        cleanup.append("still running " + p)
                except BaseException:
                    error("join " + p, cleanup)
            report["extra_threads"] = len(set(active_threads()) - baseline_threads)
            if report["extra_threads"]:
                cleanup.append("undrained threads")
            if report["joined"] == report["started"] and not report["extra_threads"]:
                try:
                    counts = obs.validate()
                    report["drained"] = sorted(report["workers"]) == report["joined"]
                    if not report["drained"]:
                        cleanup.append("missing worker result")
                except BaseException:
                    error("observer", cleanup)
                finally:
                    try:
                        stack.close()
                    except BaseException:
                        error("patches", cleanup)
                    report["restored"] = all(getattr(m, n) is original for m, n, original in originals)
                    if not report["restored"]:
                        cleanup.append("restore failed")
        if report["joined"] != report["started"] or report["extra_threads"]:
            return report
        report["events"] = [e._replace(lineage="initial" if e.lineage is self.base.instance else "foreign")
                            for e in obs.events]
        report["links"] = obs.links
        report["finals"] = obs.finals
        report["relationship_finals"] = obs.relationship_finals
        if errors or cleanup:
            return report
        try:
            self._verify_pair(report, obs, counts, results, grants, releases, rejected)
        except AssertionError:
            error("behavior", errors)
            report["status"] = "BEHAVIORAL_RED"
        except Exception:
            error("incomplete", errors)
            report["status"] = "INCOMPLETE_EVIDENCE"
        else:
            report["status"] = "AB_VERIFIED"
        return report

    def _verify_pair(self, report, obs, counts, results, grants, releases, rejected):
        winner, = (p for p in results if results[p]["STATUS"] != "BUSY")
        loser, = set(results) - {winner}
        self.assertEqual(results[winner]["STATUS"], "PREPARED")
        self.assertEqual(results[winner]["INPUT"], repr(DOG if winner == "A" else READ))
        self.assertEqual([e.outcome for e in obs.events if e.kind == "raised" and e.invocation == loser],
                         ["_AdmissionBusy"])
        self.assertEqual(counts[loser, "submit", "returned"], 1)
        self.assertEqual([e.operation for e in obs.events if e.invocation == loser and e.kind == "called"],
                         ["submit", "claim"])
        for name in ("submit", "claim", "_prepare_turn", "_pilot_result", "release"):
            self.assertEqual(counts[winner, name, "returned"], 1)
        self.assertGreaterEqual(counts[winner, "__init__", "called"], 1)
        self.assertEqual(len(grants), 1)
        self.assertEqual(grants, releases)
        self.assertEqual(grants[0][0], winner)
        self.assertIs(grants[0][1], releases[0][1])
        self.assertEqual(rejected[0][0], loser)
        self.assertIs(rejected[0][1], grants[0][1])
        self.assertEqual(results[loser], {"STATUS": "BUSY"})
        self.assertEqual((results[winner]["CASE"], results[winner]["TURN"]), (1, 1))
        self.assertEqual(counts[loser, "claim", "raised"], 1)
        for p, request in (("A", DOG), ("B", READ)):
            self.assertEqual(counts[p, "claim", "called"], 1)
            self.assertEqual(counts[p, "submit", "called"], 1)
            self.assertTrue(all(e.invocation == p and e.lineage is self.base.instance
                                for e in obs.origin[p]))
            steps = [r for r in report["sync"] if r["actor"] == p]
            self.assertEqual(steps[0], dict(actor=p, step="started", request=repr(request), invocation=p))
            self.assertEqual(steps[1], dict(actor=p, step="at_claim", exact_owner=True,
                                            exact_base=True, initial=True))
            self.assertEqual([r["step"] for r in steps[2:]], ["common_release_received"] + (
                ["grant_held", "resume_received", "release_entry", "release_return"]
                if p == winner else ["busy_at_caller"]))
            for r in steps:
                for field in ("active", "exact_owner", "cleared"):
                    self.assertTrue(r.get(field, True))
                self.assertFalse(r.get("emergency") or r.get("turn") or r.get("rows"))
        self.assertEqual(sum(r["step"] == "common_release" for r in report["sync"]), 1)
        self.assertTrue(all(link.parent_invocation == link.child_invocation for link in obs.links))
        self.assertEqual([r["step"] for r in report["sync"] if r["actor"] == "supervisor"],
                         ["rendezvous_complete", "busy_received", "permit_winner"])
        self.assertEqual(counts[winner, "_prepare_row", "called"], 1)
        self.assertEqual(counts[winner, "turn_change", "returned"], 1)
        self.assertEqual(counts[winner, "_submit_claimed", "returned"], 1)
        self.assertEqual(counts[winner, "release", "called"], 1)
        self.assertEqual([e.operation for e in obs.origin[winner] if e.kind == "called"][:4],
                         ["submit", "claim", "_submit_claimed", "_prepare_row"])
        self.assertEqual([e.operation for e in obs.origin[winner][-4:]],
                         ["_submit_claimed", "release", "release", "submit"])
        report.update(winner=winner, loser=loser, exact_token_released_once=True)
        self.assertEqual((self.app._turn, self.app.rows), (1, [results[winner]]))
        self.check_closed()  # C cannot be granted on recycled constructor evidence.
        report["constructor_reuse"] = "LIFECYCLE_FENCE"

    def test_diagnostic_lifetime(self):
        other = runner._new_live_evaluation()
        original = runner._pilot_result
        reached = Event()
        resume = Event()
        seen = []

        def diagnostic(row, analysis):
            if row["INPUT"] == repr(DOG):
                token = self.owner._active
                self.assertEqual(self.app.submit(READ), {"STATUS": "BUSY"})
                seen.append(token)
                reached.set()
                if not resume.wait(8):
                    raise TimeoutError("release diagnostic")
                self.assertIs(self.owner._active, token)
            return original(row, analysis)

        with patch.object(runner, "_pilot_result", diagnostic), ThreadPoolExecutor(3) as pool:
            first = pool.submit(self.app.submit, DOG)
            try:
                self.assertTrue(reached.wait(5))
                self.assertIsNotNone(seen[0])
                self.assertEqual(pool.submit(self.app.submit, READ).result(3), {"STATUS": "BUSY"})
                self.assertEqual(pool.submit(other.submit, READ).result(3)["STATUS"], "PREPARED")
                self.assertIsNot(other._owner.current.instance, self.base.instance)
                self.assertEqual((self.app._turn, self.app.rows), (1, []))
            finally:
                resume.set()
            self.assertEqual(first.result(5)["STATUS"], "PREPARED")
        self.check_closed()

    def test_fault_exits(self):
        for module, name in ((pilot, "_prepare_turn"), (runner, "_pilot_result"),
                             (runner, "normalize_text")):
            with self.subTest(name=name):
                app = runner._new_live_evaluation()
                owner = app._owner
                base = owner.current
                checkpoints = []
                nested = []
                formatted = []
                original = runner.format_exception_only

                def fail(*args, **kwargs):
                    checkpoints.append(owner._active)
                    raise ValueError("one shot")

                def formatting(exc):
                    nested.append(app.submit(READ))
                    checkpoints.append(owner._active)
                    formatted.extend(original(exc))
                    return formatted

                with patch.object(module, name, fail), patch.object(runner, "format_exception_only", formatting):
                    row = app.submit(DOG)
                self.assertEqual(row, {"STATUS": "FAULT"})
                self.assertEqual(nested, [{"STATUS": "BUSY"}])
                self.assertIn("one shot", "".join(formatted))
                self.assertIsNotNone(checkpoints[0])
                self.assertEqual(checkpoints, [checkpoints[0]] * 2)
                self.assertIsNone(owner._active)
                self.assertIs(owner.current, base)
                self.assertEqual((app._turn, len(app.rows)), (1, 1))

    def capture_nested(self, observations):
        def state():
            return self.app._turn, len(self.app.rows), self.owner._active, self.owner.current

        before = state()
        result = self.app.submit(READ)
        observations.append((before, result, state()))

    def check_nested(self, observations):
        self.assertEqual(len(observations), 1)
        before, result, after = observations[0]
        self.assertEqual(result, {"STATUS": "BUSY"}, "nested submit must be BUSY")
        self.assertEqual(before[:2], (1, 0))
        self.assertIsNotNone(before[2])
        self.assertIs(before[3], self.base)
        self.assertEqual(after, before)

    def test_append_failure(self):
        observations = []

        class Rows(list):
            def append(rows, row):
                self.capture_nested(observations)
                raise RuntimeError("append")

        self.app.rows = Rows()
        self.assertEqual(self.app.submit(DOG), {"STATUS": "FAULT"})
        self.check_nested(observations)
        self.check_closed()

    def test_construction_failure(self):
        observations = []

        class Broken(str):
            def __repr__(text):
                self.capture_nested(observations)
                raise RuntimeError("construction")

        self.assertEqual(self.app.submit(Broken(DOG)), {"STATUS": "FAULT"})
        self.check_nested(observations)
        self.check_closed()

    def test_wrong_nested_outcome_fails_outside_submit(self):
        submit = type(self.app).submit

        def wrong_nested(app, text):
            result = submit(app, text)
            return {"STATUS": "FAULT"} if result["STATUS"] == "BUSY" else result

        with patch.object(type(self.app), "submit", wrong_nested):
            for name in ("test_append_failure", "test_construction_failure"):
                with self.subTest(path=name):
                    case = LiveTests(name)
                    case.setUp()
                    with self.assertRaisesRegex(AssertionError, "nested submit must be BUSY"):
                        getattr(case, name)()


class CallerBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.app = runner._new_live_evaluation()
        self.owner = self.app._owner
        self.base = self.owner.current
        self.releases = []
        release = type(self.owner).release

        def observe(owner, token):
            self.releases.append((owner, token))
            return release(owner, token)

        self.enterContext(patch.object(type(self.owner), "release", observe))

    def check_result(self, result, status, token):
        # Exact builtins only. Reject exceptions, tracebacks, wrappers and
        # scalar subclasses with hidden attributes at any depth, including keys.
        mutable = set()

        def visit(value):
            if type(value) in (dict, list):
                mutable.add(id(value))
            for private in (self.owner, self.base, self.base.session, self.base.store, token):
                self.assertIsNot(value, private)
            if type(value) is dict:
                for key, item in value.items():
                    visit(key)
                    visit(item)
            elif type(value) in (tuple, list):
                for item in value:
                    visit(item)
            else:
                self.assertIn(type(value), (str, int, float, bool, type(None)))

        visit(result)
        self.assertEqual(result["STATUS"], status)
        if status not in ("PREPARED", "OUT_OF_SCOPE"):
            self.assertEqual(result, {"STATUS": status})
        return mutable

    def check_winner(self, result, status="FAULT"):
        (owner, token), = self.releases
        self.assertIs(owner, self.owner)
        self.assertIsNotNone(token)
        self.check_result(result, status, token)
        self.assertIsNone(owner._active)
        self.check_result(self.app.submit(READ), "LIFECYCLE_FENCE", token)
        self.assertEqual(len(self.releases), 1)

    def test_active_observation(self):
        token = self.owner.claim(self.base)
        try:
            self.assertIs(self.owner.active, True)
            with self.assertRaises(runner._LifecycleFence):
                self.owner.release(self.owner.active)
            self.assertIs(self.owner._active, token)
        finally:
            self.owner.release(token)
        self.assertIs(self.owner.active, False)

    def test_busy_loser_and_fence(self):
        token = self.owner.claim(self.base)
        try:
            self.check_result(self.app.submit(READ), "BUSY", token)
            self.assertEqual(self.releases, [])
            self.assertIs(self.owner._active, token)
        finally:
            self.owner.release(token)
        self.check_result(self.app.submit(READ), "LIFECYCLE_FENCE", token)
        self.assertEqual(len(self.releases), 1)
        self.assertEqual((self.app._turn, self.app.rows), (0, []))

    def test_admission_fault(self):
        with patch.object(type(self.owner), "claim", side_effect=ValueError(self.owner)):
            self.check_result(self.app.submit(READ), "FAULT", object())
        self.assertEqual(self.releases, [])

    def test_preparation_fault(self):
        with patch.object(pilot, "_prepare_turn", side_effect=ValueError(self.base)):
            self.check_winner(self.app.submit(READ))

    def test_row_fault(self):
        class Broken(str):
            def __repr__(text):
                raise ValueError(self.owner._active)

        self.check_winner(self.app.submit(Broken(DOG)))

    def test_append_unknown_outcome(self):
        nested = []

        class Rows(list):
            def append(rows, row):
                super().append(row)
                nested.append(self.app.submit(READ))
                raise RuntimeError(self.owner)

        self.app.rows = Rows()
        self.check_winner(self.app.submit(DOG))
        self.assertEqual(nested, [{"STATUS": "BUSY"}])
        self.assertEqual(len(self.app.rows), 1)

    def test_formatting_fault(self):
        with patch.object(pilot, "_prepare_turn", side_effect=ValueError(self.base)), \
             patch.object(runner, "format_exception_only", side_effect=RuntimeError(self.owner)) as fmt:
            self.check_winner(self.app.submit(DOG))
            fmt.assert_called_once()

    def test_trace_fault_is_not_admission(self):
        class Trace:
            def keys(trace):
                raise runner._AdmissionBusy(self.owner._active)

        def diagnostic(row, analysis):
            row["PLAN_TRACE"] = Trace()

        with patch.object(runner, "_pilot_result", diagnostic):
            self.check_winner(self.app.submit(DOG))

    def test_nested_authority_in_diagnostics(self):
        original = runner._pilot_result

        def diagnostic(row, analysis):
            original(row, analysis)
            row["PLAN_TRACE"]["nested"] = [(self.owner._active, self.base, self.owner)]

        with patch.object(runner, "_pilot_result", diagnostic):
            self.check_winner(self.app.submit(DOG))
        for row in self.app.rows:
            self.check_result(row, "FAULT", self.releases[0][1])

    def test_normal_history_and_caller_are_independent(self):
        internal = []
        prepare = type(self.app)._prepare_row

        def capture(app, base, text):
            row = prepare(app, base, text)
            row["PLAN_TRACE"]["probe"] = ({"items": [1]},)
            internal.append(row)
            return row

        with patch.object(type(self.app), "_prepare_row", capture):
            result = self.app.submit(DOG)
        self.check_winner(result, "PREPARED")
        original, = internal
        stored, = self.app.rows
        self.assertEqual(result, original)
        self.assertEqual(stored, original)
        graphs = [self.check_result(row, "PREPARED", self.releases[0][1])
                  for row in (original, stored, result)]
        self.assertTrue(graphs[0].isdisjoint(graphs[1]))
        self.assertTrue(graphs[0].isdisjoint(graphs[2]))
        self.assertTrue(graphs[1].isdisjoint(graphs[2]))
        result["PLAN_TRACE"]["probe"][0]["items"].append(2)
        for row in (stored, original):
            self.assertEqual(row["PLAN_TRACE"]["probe"][0]["items"], [1])

    def test_append_projection_fault(self):
        snapshot = runner._live_snapshot
        observations = []

        def project(value):
            if type(value) is dict and "CASE" in value:
                observations.append((self.owner._active, self.app.submit(READ)))
                if len(observations) == 2:
                    raise RuntimeError(self.owner)
            return snapshot(value)

        with patch.object(runner, "_live_snapshot", project):
            result = self.app.submit(DOG)
        self.check_winner(result)
        self.assertEqual(observations, [(self.releases[0][1], {"STATUS": "BUSY"})] * 2)
        self.assertEqual(self.app.rows, [{"STATUS": "FAULT"}])
        self.assertIsNot(result, self.app.rows[0])

    def test_unsupported_nested_object_never_reaches_append(self):
        seen = []
        original = runner._pilot_result

        class Rows(list):
            def append(rows, row):
                seen.append(row)
                super().append(row)

        def diagnostic(row, analysis):
            original(row, analysis)
            row["PLAN_TRACE"]["nested"] = ({"opaque": [object()]},)

        self.app.rows = Rows()
        with patch.object(runner, "_pilot_result", diagnostic):
            result = self.app.submit(DOG)
        self.check_winner(result)
        self.assertEqual(seen, [{"STATUS": "FAULT"}])
        self.check_result(seen[0], "FAULT", self.releases[0][1])

    def test_success_detached_from_append(self):
        original = runner._pilot_result
        internal = []
        received = []

        def capture(row, analysis):
            original(row, analysis)
            internal.append(row)

        class Rows(list):
            def append(rows, row):
                received.append((row, self.owner._active, self.app.submit(READ)))
                super().append(row)
                row["PLAN_TRACE"]["injected"] = self.owner._active

        self.app.rows = Rows()
        with patch.object(runner, "_pilot_result", capture):
            result = self.app.submit(DOG)
        self.check_winner(result, "PREPARED")
        (appended, token, nested), = received
        self.assertIs(token, self.releases[0][1])
        self.assertEqual(nested, {"STATUS": "BUSY"})
        self.assertIs(appended, self.app.rows[0])
        self.assertIs(appended["PLAN_TRACE"].pop("injected"), token)
        self.check_result(appended, "PREPARED", token)
        appended["PLAN_TRACE"]["changed"] = True
        self.assertNotIn("changed", result["PLAN_TRACE"])
        self.assertNotIn("changed", internal[0]["PLAN_TRACE"])
        self.assertIsNot(appended, internal[0])

    def test_result_construction_fault(self):
        nested = []

        def fail(value):
            nested.append(self.app.submit(READ))
            raise ValueError(self.owner._active)

        with patch.object(runner, "_live_snapshot", fail):
            self.check_winner(self.app.submit(READ))
        self.assertEqual(nested, [{"STATUS": "BUSY"}])

    def test_release_suspends_drift(self):
        with patch.object(type(self.owner), "_exact", side_effect=[True, False]):
            result = self.app.submit(READ)
        self.check_winner(result)
        self.assertTrue(self.owner._suspended)


class IntentEvidenceTests(unittest.TestCase):
    """QA-02: observe the real selection and the original, pre-filter Reading."""

    unresolved = "จำไว้ว่า ดิฉันมีวัตถุทดสอบกข 7 เล่ม"
    simulate = "ถ้าหักขนมของฉัน 2 ชิ้นจะเหลือเท่าไร"

    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.forbidden = []
        for module, name in ((cv, "accept_turn"), (cv, "deliver_reply"), (cv, "_finalize"),
                             (cv, "record_publication"), (pilot.memory, "commit"),
                             (pilot, "_next_session"), (runner, "StringIO")):
            self.forbidden.append(stack.enter_context(patch.object(module, name, wraps=getattr(module, name))))

    def tearDown(self):
        for spy in self.forbidden:
            spy.assert_not_called()

    def check_live(self, text, expected, op, classification, *, plans, recognition="_counted_reading"):
        app = runner._new_live_evaluation()
        base = app._owner.current
        captured = {}
        stages = []
        completing = False
        complete = pilot.continuity.complete_reading

        def completion(*args, **kwargs):
            nonlocal completing
            completing = True
            try:
                return complete(*args, **kwargs)
            finally:
                completing = False

        def observe(module, name):
            original = getattr(module, name)

            def call(*args, **kwargs):
                stage = name
                if name == "_analyze_request" and completing and recognition == "_project_command":
                    stage = "resource_completion"
                stages.append(stage)
                result = original(*args, **kwargs)
                captured.setdefault(stage, []).append(result)
                return result

            stack.enter_context(patch.object(module, name, call))

        with ExitStack() as stack:
            stack.enter_context(patch.object(pilot.continuity, "complete_reading", completion))
            for module, name in ((pilot, "_prepare_turn"), (pilot, "_analyze_request"),
                                 (cv, "prepare_turn"), (pilot.language, recognition),
                                 (pilot.language, "_read_evidence"),
                                 (pilot, "plan_memory"), (pilot.memory, "prepare")):
                observe(module, name)
            row = app.submit(text)
        self.assertEqual(row["STATUS"], expected, row["ERROR"])
        self.assertIs(app._owner.current, base)
        self.assertIs(app._owner.current.store, base.store)
        self.assertEqual(base.store.facts, ())
        for name in ("_prepare_turn", "_analyze_request", "prepare_turn", "_read_evidence", recognition):
            self.assertEqual(len(captured.get(name, ())), 1, name)
        self.assertIn([s for s in stages if s in ("_analyze_request", "resource_completion",
                                                  "_read_evidence", recognition)],
                      (["_analyze_request", "_read_evidence", recognition],
                       ["_analyze_request", "resource_completion", "_read_evidence", recognition]))
        self.assertEqual(len(captured.get("plan_memory", ())), plans)
        self.assertLessEqual(len(captured.get("prepare", ())), 1)
        prepared, = captured["_prepare_turn"]
        if op == "SIMULATE" or not plans:
            self.assertEqual(captured.get("prepare", []), [])
        raw, = captured[recognition]
        self.assertIsNotNone(raw, "recognized operation discarded at binding")
        self.assertIs(raw, captured["_read_evidence"][0])
        self.assertEqual(raw.op, op)
        self.assertIs(raw.source.turn, prepared.proposal.key)
        self.assertTrue(hasattr(prepared, "intent_reading"), "missing pre-filter Reading")
        self.assertIs(prepared.intent_reading, raw)
        self.assertEqual(prepared.intent_status(), classification)
        self.assertEqual(prepared.no_write(), classification == "PROVEN_NON_WRITE")
        return prepared

    def test_missing_fact_read(self):
        result = self.check_live(READ, "PREPARED", "READ", "PROVEN_NON_WRITE", plans=1)
        self.assertEqual((result.validation, result.strategy), ("UNKNOWN", "MEMORY_READ"))
        self.assertIs(result.reading, result.intent_reading)
        self.assertIsNone(result.write)

    def test_unresolved_write(self):
        for text, op in ((self.unresolved, "SET"), ("แก้จำนวนวัตถุทดสอบกขของฉันเป็น 5 เล่ม", "CORRECT")):
            with self.subTest(op=op):
                result = self.check_live(text, "OUT_OF_SCOPE", op, "WRITE_PRESENT", plans=0)
                self.assertEqual(result.intent_reading.reason, "UNRESOLVED_ENTITY")
                self.assertIsNone(result.intent_reading.entity)
                self.assertIsNone(result.reading)
                self.assertIsNone(result.write)

    def test_unknown_simulation(self):
        result = self.check_live(self.simulate, "OUT_OF_SCOPE", "SIMULATE",
                                 "INSUFFICIENT_EVIDENCE", plans=1)
        self.assertEqual(result.validation, "UNKNOWN")
        self.assertIsNone(result.write)
        self.assertEqual(result.retrieved, ())

    def test_unresolved_simulation(self):
        result = self.check_live("ถ้าหักวัตถุทดสอบกขของฉัน 2 ชิ้นจะเหลือเท่าไร",
                                 "OUT_OF_SCOPE", "SIMULATE", "INSUFFICIENT_EVIDENCE", plans=0)
        self.assertEqual(result.intent_reading.reason, "UNRESOLVED_ENTITY")
        self.assertIsNone(result.reading)
        self.assertIsNone(result.write)

    def test_complete_simulation_preview(self):
        # Pure computation over a detached preview. No Live owner or installation.
        base = pilot.new_session("preview")
        seed = pilot._prepare_turn(base, "จำไว้ว่า ฉันมีขนม 8 ชิ้น", key=cv.TurnKey("preview", 0, 1))
        self.assertEqual(seed.validation, "WRITE")
        preview = seed.write.preview.state
        detached = replace(base, memory=preview)
        original = pilot.memory.prepare
        proposals = []

        def capture(*args, **kwargs):
            proposal = original(*args, **kwargs)
            proposals.append(proposal)
            return proposal

        with patch.object(pilot.memory, "prepare", wraps=capture) as prepare:
            result = pilot._prepare_turn(detached, self.simulate,
                                         key=cv.TurnKey("preview", 0, 2))
        prepare.assert_called_once()
        self.assertIs(prepare.call_args.args[0], preview)
        simulation, = proposals
        self.assertIs(simulation.base, preview)
        self.assertIs(simulation.preview.state, preview)
        self.assertIs(detached.memory, preview)
        self.assertIs(base.memory, seed.write.base)
        self.assertEqual(simulation.preview.value, pilot.memory.Quantity(6, "piece"))
        self.assertEqual((result.reading.op, result.validation, result.strategy),
                         ("SIMULATE", "SIMULATED", "MEMORY_SIMULATE"))
        self.assertIs(result.retrieved[0], preview.facts[0])
        self.assertEqual(preview.facts[0].value.amount, 8)
        self.assertEqual(base.memory.facts, ())
        self.assertIsNone(result.write)
        self.assertTrue(result.no_write())
        self.assertTrue(hasattr(result, "intent_status"), "missing intent classification")
        self.assertEqual(result.intent_status(), "PROVEN_NON_WRITE")

    def test_legacy_read_filter(self):
        knowledge = pilot.everyday_knowledge()
        key = cv.TurnKey("legacy", 0, 1)
        for text, expected in ((READ, "READ"), (SET, "SET"), (self.unresolved, None),
                               (self.simulate, "SIMULATE")):
            with self.subTest(op=expected):
                analysis = pilot._analyze_request(text, turn=key, knowledge=knowledge, graph_profile="E",
                                                  conversation_foundation=True, preserve_lexical_evidence=True,
                                                  acknowledge_independent=True)
                reading = pilot.language.read(analysis, knowledge, key, pilot._analyze_request)
                self.assertEqual(reading.op if reading else None, expected)
                if reading:
                    self.assertIs(reading.source.turn, key)
                    self.assertEqual(reading.predicate, "QUANTITY")

    def assert_project_source(self, reading, text, key, construction, *fields):
        from unicodedata import normalize

        self.assertIs(reading.source.turn, key)
        self.assertEqual(reading.source.construction, construction)
        # The full match precedes the captured fields. READ has no separate cue or detail.
        self.assertEqual(len(reading.source.spans), 1 + len(fields))
        nfc = normalize("NFC", text)
        for evidence, fragment in zip((reading.evidence, *reading.source.spans),
                                      (text, text, *fields), strict=True):
            for source, span, expected in ((text, evidence.raw_span, fragment),
                                           (nfc, evidence.nfc_span, normalize("NFC", fragment))):
                start = source.index(expected)
                self.assertEqual(span, (start, start + len(expected)), expected)
                self.assertEqual(source[slice(*span)], expected)

    def test_project_unresolved_set_and_correct(self):
        for op, text in (("SET", "จำไว้ว่า เป้าหมายโครงการนั้นคือปลูกผัก"),
                         ("CORRECT", "แก้เป้าหมายโครงการนั้นเป็นปลูกต้นไม้")):
            with self.subTest(op=op):
                result = self.check_live(text, "OUT_OF_SCOPE", op, "WRITE_PRESENT",
                                         plans=0, recognition="_project_command")
                intent = result.intent_reading
                self.assertEqual((intent.reason, intent.label), ("UNRESOLVED_PROJECT", "นั้น"))
                self.assertEqual(intent.source.construction, op + "_GOAL")
                cue, detail = ("จำไว้ว่า", "ปลูกผัก") if op == "SET" else ("แก้", "ปลูกต้นไม้")
                self.assert_project_source(intent, text, result.proposal.key, op + "_GOAL",
                                           cue, "เป้าหมาย", "นั้น", detail)
                self.assertIsNone(intent.entity)
                self.assertIsNone(intent.value)
                self.assertIsNone(result.reading)
                self.assertIsNone(result.memory_plan)
                self.assertIsNone(result.write)
                self.assertFalse(result.no_write())

    def test_project_named_controls(self):
        for op, text in (("SET", "จำไว้ว่า เป้าหมายโครงการสวนดาดฟ้าคือปลูกผัก"),
                         ("CORRECT", "แก้เป้าหมายโครงการสวนดาดฟ้าเป็นปลูกต้นไม้"),
                         ("READ", "เป้าหมายโครงการสวนดาดฟ้าที่ฝากจำไว้คืออะไร")):
            with self.subTest(op=op):
                status, intent = (("PREPARED", "PROVEN_NON_WRITE") if op == "READ"
                                  else ("OUT_OF_SCOPE", "WRITE_PRESENT"))
                result = self.check_live(text, status, op, intent, plans=1, recognition="_project_command")
                self.assertIs(result.intent_reading, result.reading)
                self.assertIsNotNone(result.reading.entity)
                self.assertEqual(result.reading.label, "สวนดาดฟ้า")
                fields = {
                    "SET": ("จำไว้ว่า", "เป้าหมาย", "สวนดาดฟ้า", "ปลูกผัก"),
                    "CORRECT": ("แก้", "เป้าหมาย", "สวนดาดฟ้า", "ปลูกต้นไม้"),
                    "READ": ("เป้าหมาย", "สวนดาดฟ้า"),
                }
                self.assert_project_source(result.intent_reading, text, result.proposal.key,
                                           op + "_GOAL", *fields[op])

    def test_project_incomplete_detail(self):
        text = "จำไว้ว่า ข้อสรุปโครงการสวนดาดฟ้าคืออาจเลื่อนไปก่อน"
        with patch.object(pilot.memory, "prepare", wraps=pilot.memory.prepare) as prepare:
            result = self.check_live(text, "OUT_OF_SCOPE", "SET", "INSUFFICIENT_EVIDENCE",
                                     plans=0, recognition="_project_command")
        prepare.assert_not_called()
        intent = result.intent_reading
        self.assert_project_source(intent, text, result.proposal.key, "SET_DECISION",
                                   "จำไว้ว่า", "ข้อสรุป", "สวนดาดฟ้า", "อาจเลื่อนไปก่อน")
        self.assertEqual(intent.reason, "INCOMPLETE_PROJECT_DETAIL")
        self.assertEqual(intent.label, "สวนดาดฟ้า")
        self.assertIsNone(intent.value)
        self.assertIsNone(intent.entity)
        self.assertIsNone(result.memory_plan)
        self.assertNotEqual(result.intent_status(), "PROVEN_NON_WRITE")
        self.assertFalse(result.no_write())
        self.assertIsNone(result.reading)
        self.assertIsNone(result.write)

    def test_legacy_project_filter(self):
        lang = pilot.language
        knowledge = pilot.everyday_knowledge()
        key = cv.TurnKey("project-legacy", 0, 1)
        for op, pattern, template in (
            ("SET", lang._PROJECT_WRITE, "จำไว้ว่า เป้าหมายโครงการ{}คือปลูกผัก"),
            ("CORRECT", lang._PROJECT_CORRECT, "แก้เป้าหมายโครงการ{}เป็นปลูกต้นไม้"),
        ):
            for project in ("นั้น", "สวนดาดฟ้า"):
                with self.subTest(op=op, project=project):
                    text = template.format(project)
                    analysis = pilot._analyze_request(text, turn=key, knowledge=knowledge,
                                                      graph_profile="E", conversation_foundation=True)
                    match = pattern.fullmatch(analysis.view.nfc)
                    self.assertIsNotNone(match)
                    direct = lang._project_command(analysis.view, knowledge, key, match, op, "GOAL")
                    legacy = lang.read(analysis, knowledge, key, pilot._analyze_request)
                    if project == "นั้น":
                        self.assertIsNone(direct)
                        self.assertIsNone(legacy)
                    else:
                        self.assertEqual((direct.op, direct.label), (op, project))
                        self.assertEqual(legacy, direct)
                        cue, detail = ("จำไว้ว่า", "ปลูกผัก") if op == "SET" else ("แก้", "ปลูกต้นไม้")
                        for reading in (direct, legacy):
                            self.assert_project_source(reading, text, key, op + "_GOAL",
                                                       cue, "เป้าหมาย", project, detail)
