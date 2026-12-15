"""Interactive Owner inspection of four independent public Runtime paths."""

import argparse
from dataclasses import asdict, dataclass
from enum import Enum
from io import StringIO
import json
import sys
from threading import Lock
from traceback import format_exception_only

import experiments.thai_pilot as pilot
from experiments.thai_pilot import experimental_context
from experiments.thai_pilot.source_binding import candidate_is_admitted
from thai_ai import conversation, linguistic_analyzer, session
from thai_ai.normalization import normalize_text
from thai_ai.result import Result


NOT_EXPOSED = "NOT_EXPOSED"
EMPTY = "EMPTY"
_MISSING = object()
_PREVIEW = 12
TRACKS = {
    "A": "Pilot Standalone Analyzer",
    "B": "Pilot Opt-in Multi-turn",
    "C": "Production Conversational API",
    "D": "Production Name Memory API",
}
_FIELDS = (
    "CASE", "TRACK", "SESSION", "TURN", "INPUT", "STATUS", "ACTS", "FRAMES", "ROLES",
    "RELATIONS", "UNKNOWN", "PLAN", "RESPONSE", "CONTEXT", "PUBLICATION", "ERROR",
    "DELIVERED", "ACCEPTANCE", "PENDING", "ROUTE", "INTENT", "ISSUES", "LEXICAL", "CANDIDATES",
    "MEMORY", "RESOLVED_FRAMES", "PLAN_AUTHORIZATION", "INPUT_TRACE", "DIALOGUE_LINK",
    "PLAN_TRACE",
)


def _value(value):
    if value is _MISSING:
        return NOT_EXPOSED
    if isinstance(value, Enum):
        return _value(value.value)
    if value is None or value == "" or value == ():
        return EMPTY
    if isinstance(value, tuple):
        return tuple(_value(item) for item in value)
    return value


def fields_of(record, *names):
    """Read named scalar fields without dumping the record or following references."""
    if record is None:
        return NOT_EXPOSED
    return {name: _value(getattr(record, name, _MISSING)) for name in names}


def _preview(records):
    return {"total": len(records), "preview": records[:_PREVIEW]}


def _pilot_frames(frames):
    result = []
    for frame in frames:
        item = fields_of(frame, "predicate", "concept", "polarity", "negates", "modality", "scope",
                         "time", "aspect", "quantity", "degree", "direction", "embedded_modality")
        if frame.assessment is not None:
            item["assessment"] = fields_of(frame.assessment, "attachment", "quality_label", "modifier_polarity")
        if frame.event is not None:
            item["event"] = {
                "activity": frame.event.verb,
                "operators": tuple({
                    **fields_of(operator, "kind", "value"),
                    "raw_span": operator.evidence.raw_span,
                } for operator in frame.event.operators if operator.evidence is not None),
                "attachments": tuple({
                    **fields_of(attachment, "role", "concept", "label"),
                    "head": fields_of(attachment.head, "raw_span", "nfc_span"),
                    "cue": fields_of(attachment.cue, "raw_span", "nfc_span"),
                } for attachment in getattr(frame.event, "attachments", ())),
            }
        result.append(item)
    return _value(tuple(result))


def _pilot_candidate(candidate):
    edges = tuple(edge for edge in candidate.lexical_path if edge.entry.kind != "SPACE")
    return {"rules": _value(candidate.rules), "frames": _pilot_frames(candidate.frames),
            "path": _preview(tuple({
                **fields_of(edge.entry, "sense_id", "source"),
                "raw_span": edge.evidence.raw_span,
            } for edge in edges))}


def _pilot_result(row, analysis):
    if analysis is None:
        return
    lexemes = tuple(edge for edge in analysis.lexemes if edge.entry.kind not in ("SPACE", "UNKNOWN"))
    decision = analysis.plan.publication_decision
    row.update(
        STATUS=analysis.status,
        ACTS=_value(tuple(fields_of(act, "function", "span", "antecedent_turn_id") for act in analysis.acts)),
        FRAMES=_pilot_frames(analysis.frames),
        ROLES=_value(tuple({
            **fields_of(frame, "actor", "object", "requested_roles"),
            **({"assessed_person": _value(frame.assessment.person)} if frame.assessment is not None else {}),
        } for frame in analysis.frames)),
        RELATIONS=_value(tuple({
            **fields_of(rel, "kind", "source", "target", "qualifier"),
            "span_nfc": rel.evidence.nfc_span,
        } for rel in analysis.relations)),
        UNKNOWN=_value(tuple({"span_nfc": (a, b), "text": analysis.view.nfc[a:b]} for a, b in analysis.unknown)),
        ISSUES=_value(analysis.issues),
        PLAN_AUTHORIZATION=EMPTY if decision is None else fields_of(decision.result, "status", "reason"),
        PLAN_TRACE=fields_of(analysis.plan, "strategy", "goal", "basis", "answer_availability"),
        LEXICAL={"total": len(lexemes), "preview": tuple({
            **fields_of(edge, "surface", "transform"),
            **fields_of(edge.entry, "canonical", "kind", "concept", "status", "sense_id", "source"),
            "span_nfc": edge.evidence.nfc_span,
            "span_raw": edge.evidence.raw_span,
        } for edge in lexemes[:_PREVIEW])},
        CANDIDATES={"total": len(analysis.candidates), "selected_indices": _value(analysis.selected_indices),
                    "preview": tuple(_pilot_candidate(c) for c in analysis.candidates[:_PREVIEW])},
    )
    if analysis.resource_boundaries:
        boundaries = sorted(analysis.resource_boundaries, key=lambda edge: (edge.start, -edge.end))
        row["LEXICAL"]["resource_boundaries"] = _preview(tuple({
            "surface": edge.surface, "source": edge.entry.source,
            "span_nfc": edge.evidence.nfc_span, "span_raw": edge.evidence.raw_span,
            "synsets": edge.entry.arguments,
        } for edge in boundaries))
        row["LEXICAL"]["role_proofs"] = _preview(tuple({
            "surface": proof.surface, "synset": proof.synset, "role": proof.anchor.role,
            "class": proof.anchor.label, "head_span": proof.head_span,
        } for proof in analysis.graph_inferences))
    if analysis.search_domain is not None:
        trace = row["PLAN_TRACE"]
        trace["search_domain"] = asdict(analysis.search_domain)
        trace["semantic_authorization"] = asdict(analysis.plan.semantic_authorization)
        sources = analysis._sources
        if sources is not None:
            trace["competing_paths"] = _preview(tuple(tuple({
                **fields_of(edge, "surface"),
                **fields_of(edge.entry, "kind", "sense_id", "source"),
                "raw_span": edge.evidence.raw_span, "nfc_span": edge.evidence.nfc_span,
            } for edge in path) for path in sources.resource_paths[:_PREVIEW]))
            registrations = sources.diagnostic_registrations
            trace["admission"] = _preview(tuple({
                **_pilot_candidate(record.owner.candidate),
                "unknown": record.owner.candidate.unknown,
                "coverage": tuple((leaf.kind, leaf.evidence.raw_span, leaf.evidence.nfc_span)
                                  for leaf in record.coverage.leaves) if record.coverage else (),
            } for record in registrations))
        if analysis.selected_indices:
            candidate = analysis.candidates[analysis.selected_indices[0]]
            trace["selected_admitted"] = candidate_is_admitted(sources.registered_owner(candidate)) if sources else False
            trace["selected_claim_evidence"] = tuple({
                **fields_of(edge.entry, "kind", "concept", "sense_id", "source"),
                "raw_span": edge.evidence.raw_span, "nfc_span": edge.evidence.nfc_span,
            } for edge in candidate.lexical_path
                if any(edge.evidence is piece for frame in analysis.frames for piece in frame.evidence))


def _binding(value):
    if not isinstance(value, linguistic_analyzer.Binding):
        return _value(value)
    targets = tuple({
        **fields_of(target, "id", "kind", "role", "label"),
        "origin": (fields_of(target.origin, "source", "turn_id") if isinstance(target.origin, linguistic_analyzer.Origin)
                   else _value(target.origin)),
    } for target in value.targets)
    return {**fields_of(value, "status", "reason"), "targets": _value(targets)}


def _conversation_analysis(row, analysis):
    if analysis is None:
        return
    selected = tuple(item.interpretation for item in analysis.candidates if item.id in analysis.selected)
    frames = tuple(frame for interpretation in selected for frame in interpretation.frames)
    row.update(
        STATUS=analysis.status,
        ACTS=_value(tuple(fields_of(act, "function", "frame_id", "goal")
                          for interpretation in selected for act in interpretation.acts)),
        FRAMES=_value(tuple(fields_of(frame, "id", "predicate", "mode", "source", "polarity", "negates",
                                     "time", "aspect")
                            for frame in frames)),
        ROLES=_value(tuple({"frame_id": frame.id, "arguments": _value(tuple(
            {"role": arg.role, "value": _binding(arg.value)} for arg in frame.arguments
        ))} for frame in frames)),
        ISSUES=_value(tuple(fields_of(issue, "reason", "segment_id") for issue in analysis.issues)),
        CANDIDATES={"selected_ids": _value(analysis.selected), **_preview(tuple(
            fields_of(item, "id", "rule_id", "disposition", "reason") for item in analysis.candidates
        ))},
    )


def _name_result(row, result):
    row["STATUS"] = _value(result.status)
    row["MEMORY"] = fields_of(result.evidence, "interpretation", "owner", "outcome", "rule_id", "reason")
    prior = result.evidence.prior_fact_turn_id
    row["CONTEXT"] = EMPTY if prior is None else {"prior_fact_turn_id": prior}
    response = result.response
    if isinstance(response, Result):
        row["INTENT"] = response.intent
        response = response.response
    row["RESPONSE"] = _value(response)


class _LifecycleFence(RuntimeError):
    """No proven authority to start a new invocation."""


class _AdmissionBusy(RuntimeError):
    """The same ready lineage already has a claimant."""


@dataclass(frozen=True, slots=True, eq=False, repr=False)
class _InitialBinding:
    instance: object
    generation: int
    session: experimental_context.Session
    store: experimental_context.memory.Store


class _LineageOwner:
    """One private RAM lineage. No import, reset or resume from a snapshot."""

    __slots__ = ("_lock", "_initial", "_session", "_active", "_unused", "_suspended")

    def __init__(self):
        if hasattr(self, "_lock"):
            raise _LifecycleFence
        self._lock = Lock()
        state = experimental_context.new_session("r2-b-1")
        experimental_context._check_session(state)
        live = state.conversation
        if (live.closed or live.pending_ticket is not None or live.last_accepted_attempt
                or live.version.generation or state.memory.facts or state.memory.last_write):
            raise _LifecycleFence
        # Store scope is fresh at construction even for identical session labels.
        self._initial = _InitialBinding(state.scope, live.version.generation, state, state.memory)
        self._session = state
        self._unused = True
        self._active = None
        self._suspended = False

    def __reduce__(self):
        raise TypeError("live owner cannot be copied")

    @property
    def current(self):
        return self._initial

    @property
    def active(self):
        with self._lock:
            return self._active is not None

    def _exact(self):
        base, state = self._initial, self._session
        return (state is base.session and state.scope is base.instance
                and state.memory is base.store and base.store.scope is base.instance
                and state.conversation is state.bound_conversation
                and state.conversation.version.generation == base.generation == base.store.version.generation)

    def claim(self, base):
        with self._lock:
            if self._suspended or base is not self._initial or not self._exact():
                raise _LifecycleFence
            if self._active is not None:
                raise _AdmissionBusy
            if not self._unused:
                # Constructor readiness is exhausted. No later CP-SESSION in WP1.
                raise _LifecycleFence
            self._active = object()
            self._unused = False
            return self._active

    def release(self, token):
        with self._lock:
            if token is None or self._active is not token:
                raise _LifecycleFence
            self._active = None
            if not self._exact():
                self._suspended = True
                raise _LifecycleFence


def _live_snapshot(value):
    """Detach plain diagnostic data, rejecting opaque objects and subclasses."""
    kind = type(value)
    if kind is dict:
        return {_live_snapshot(k): _live_snapshot(v) for k, v in value.items()}
    if kind is tuple:
        return tuple(_live_snapshot(item) for item in value)
    if kind is list:
        return [_live_snapshot(item) for item in value]
    if value is None or kind is str or kind is int or kind is float or kind is bool:
        return value
    raise TypeError("unsupported live diagnostic")


class _LiveEvaluation:
    """Internal Track B preparation only. Deliberately no Legacy lifecycle or sink."""

    __slots__ = ("__owner", "__turn", "rows")

    def __init__(self):
        if hasattr(self, "_owner"):
            raise _LifecycleFence
        self.__owner = _LineageOwner()
        self.__turn = 0
        self.rows = []

    @property
    def _owner(self):
        return self.__owner

    @property
    def _turn(self):
        # Legacy dispatchers must not be able to advance this counter.
        return self.__turn

    def __reduce__(self):
        raise TypeError("live evaluation cannot be copied")

    def submit(self, text):
        fault = {"STATUS": "FAULT"}
        try:
            owner = self.__owner
            base = owner.current
            try:
                token = owner.claim(base)
            except _AdmissionBusy:
                return {"STATUS": "BUSY"}
            except _LifecycleFence:
                return {"STATUS": "LIFECYCLE_FENCE"}

            # Only the claimant enters this scope. No callback holds the lock.
            try:
                return self._submit_claimed(base, text)
            finally:
                owner.release(token)
        except Exception:
            # Append may already have taken effect. Never retry or reopen.
            return fault

    def _submit_claimed(self, base, text):
        try:
            result = _live_snapshot(self._prepare_row(base, text))
            # Detach history from both the internal row and the caller's data.
            history = _live_snapshot(result)
        except Exception as exc:
            # Formatting may reenter or fail. Never publish exception arguments.
            format_exception_only(exc)
            result = {"STATUS": "FAULT"}
            history = result.copy()
        self.rows.append(history)
        return result

    def _prepare_row(self, base, text):
        self.__turn += 1
        session_id = base.session.conversation.version.session_id
        row = dict.fromkeys(_FIELDS, NOT_EXPOSED)
        row.update(CASE=len(self.rows) + 1, TRACK="B", SESSION=session_id,
                   TURN=self._turn, INPUT=repr(text), ERROR=EMPTY)
        key = conversation.TurnKey(session_id, base.generation, self._turn)
        row["INPUT_TRACE"] = {"normalized": normalize_text(text).matching_text}
        prepared = experimental_context._prepare_turn(base.session, text, key=key)
        eligible = prepared.no_write()
        _pilot_result(row, prepared.analysis)
        trace = row["PLAN_TRACE"] if prepared.analysis is not None else {}
        row.update(STATUS="PREPARED" if eligible else "OUT_OF_SCOPE",
                   ROUTE=prepared.proposal.reply.route, PLAN=prepared.strategy,
                   PLAN_TRACE={**trace, "analysis": row["STATUS"], "provenance": prepared.provenance},
                   MEMORY={"op": prepared.reading.op if prepared.reading else None,
                           "validation": prepared.validation})
        return row


def _new_live_evaluation():
    """Explicit internal opt-in only. Never selected by Evaluation or the CLI."""
    return _LiveEvaluation()


class Evaluation:
    """One track with an active session and an in-memory case history."""

    def __init__(self, track, *, compose_connectives=False):
        if track not in TRACKS or (track != "A" and compose_connectives):
            raise ValueError("invalid_evaluation_track_or_options")
        self.track = track
        self.compose_connectives = compose_connectives
        self.rows = []
        self._session_number = 0
        self.new()

    def new(self):
        self._session_number += 1
        self.session_id = f"r2-{self.track.lower()}-{self._session_number}"
        self._turn = 0
        if self.track == "B":
            self._state = experimental_context.new_session(self.session_id)
        elif self.track == "C":
            self._state = conversation.new_conversation(session_id=self.session_id)
        elif self.track == "D":
            self._state = session.new_session(session_id=self.session_id)
        else:
            self._state = None

    def reset(self):
        if self.track == "B":
            self._state = experimental_context.reset_session(self._state)
        elif self.track == "C":
            self._state = conversation.reset_conversation(self._state)
        elif self.track == "D":
            self._state = session.reset_session(self._state, session_id=self.session_id)

    def submit(self, text, *, fail_delivery=False):
        if fail_delivery and self.track not in ("B", "C"):
            raise ValueError("track_has_no_delivery")
        self._turn += 1
        row = dict.fromkeys(_FIELDS, NOT_EXPOSED)
        row.update(CASE=len(self.rows) + 1, TRACK=self.track, SESSION=self.session_id,
                   TURN=self._turn, INPUT=repr(text), ERROR=EMPTY)
        try:
            if self.track == "A":
                analysis = pilot.analyze(text, compose_connectives=self.compose_connectives)
                _pilot_result(row, analysis)
                row.update(PLAN=analysis.plan.strategy, RESPONSE=_value(analysis.plan.text))
            elif self.track == "D":
                transition = session.transition(text, self._state, session_id=self.session_id, turn_id=f"t{self._turn}")
                self._state = transition.next_state
                _name_result(row, transition.result)
            else:
                self._submit_with_delivery(text, row, fail_delivery)
        except Exception as exc:
            row.update(STATUS="EXCEPTION", ERROR="".join(format_exception_only(exc)).rstrip())
        self.rows.append(row)
        return row

    def _submit_with_delivery(self, text, row, fail_delivery):
        sink = StringIO()
        # An empty short write is an actual delivery failure under the API contract.
        write = (lambda _: 0) if fail_delivery else sink.write
        if self.track == "B":
            version = self._state.conversation.version
            key = conversation.TurnKey(self.session_id, version.generation, self._turn)
            matching = normalize_text(text).matching_text
            row["INPUT_TRACE"] = {"raw": text, "runtime_input": text, "normalized": matching,
                                  "conversation_normalized": matching,
                                  "pilot_raw": NOT_EXPOSED, "pilot_nfc": NOT_EXPOSED}
            turn = experimental_context.step(self._state, text, write=write, flush=sink.flush, key=key)
            if turn.analysis is not None:
                row["INPUT_TRACE"].update(pilot_raw=turn.analysis.view.raw, pilot_nfc=turn.analysis.view.nfc,
                                          normalized=turn.analysis.view.nfc)
            self._state = turn.state
            reading = turn.memory_proposal
            memory_reading = EMPTY
            if reading is not None:
                source = reading.source
                memory_reading = {
                    **fields_of(reading, "op", "predicate", "reference", "label"),
                    "payload": fields_of(reading.value, "label", "modality"),
                    "construction": _value(source.construction if source else None),
                    "antecedent": _value(source.antecedent.turn_id if source and source.antecedent else None),
                    "raw_spans": tuple(piece.raw_span for piece in source.spans) if source else (),
                }
            row.update(PLAN=turn.strategy, RESPONSE=_value(turn.text), CONTEXT=_value(turn.context_origin),
                       PUBLICATION=turn.publication, DELIVERED=_value(sink.getvalue()),
                       DIALOGUE_LINK=fields_of(turn.dialogue_link, "kind", "source_turn", "interpretation",
                                               "source_spans", "answer_spans", "source_rules", "answer_rules",
                                               "question_id"),
                       PENDING=fields_of(turn.state.conversation.dialogue.pending, "id", "shape", "predicate"),
                       MEMORY={"op": EMPTY if reading is None else reading.op,
                               "status": turn.memory_status, "validation": turn.memory_validation,
                               "reading": memory_reading,
                               "write_proposal": "PREPARED" if turn.memory_validation == "WRITE" else EMPTY},
                       RESOLVED_FRAMES=_pilot_frames(turn.resolved_frames))
            if turn.memory_plan is not None:
                row["MEMORY"]["basis"] = turn.memory_plan.basis
                row["MEMORY"]["sources"] = [
                    {"slot": fact.key.predicate, "source_turn": fact.origin.turn_id,
                     "revision": fact.revision, "status": fact.epistemic}
                    for fact in turn.retrieved
                ]
            _pilot_result(row, turn.analysis)
            plan_trace = row["PLAN_TRACE"]
            row["PLAN_TRACE"] = {
                "published_strategy": turn.strategy,
                "response_provenance": turn.response_provenance,
                "pilot_plan": plan_trace,
                "memory_plan": EMPTY if turn.memory_plan is None else
                               fields_of(turn.memory_plan, "strategy", "goal", "basis", "answer_availability"),
            }
            return

        key = conversation.TurnKey(self.session_id, self._state.version.generation, self._turn)
        proposal = conversation.prepare_turn(text, self._state, key=key)
        accepted = conversation.accept_turn(self._state, proposal, key=key)
        self._state = accepted.state
        row["ACCEPTANCE"] = accepted.status
        if accepted.ticket is not None:
            delivered = conversation.deliver_reply(self._state, accepted.ticket, write=write, flush=sink.flush)
            self._state = delivered.state
            row.update(PUBLICATION=delivered.status, DELIVERED=_value(sink.getvalue()),
                       PENDING=EMPTY if delivered.state.dialogue.pending is None else
                       fields_of(delivered.state.dialogue.pending, "id", "shape", "role", "predicate"))
        reply = proposal.reply
        _conversation_analysis(row, reply.analysis)
        row.update(ROUTE=reply.route, PLAN=_value(reply.strategy), RESPONSE=_value(reply.text),
                   CONTEXT=EMPTY if reply.resolution is None else fields_of(
                       reply.resolution, "status", "reason", "antecedent_turn_id", "question_id", "target_ids", "value"
                   ))
        if reply.name_status is not None:
            row["STATUS"] = _value(reply.name_status)
        if reply.legacy is not None:
            row["INTENT"] = reply.legacy.intent


def _cell(value):
    if isinstance(value, str) and value in (EMPTY, NOT_EXPOSED):
        return value
    return json.dumps(value, ensure_ascii=False)


def show_case(row, output):
    print("\nFIELD           | VALUE\n----------------|------", file=output)
    for field in _FIELDS:
        value = row[field] if field == "INPUT" else _cell(row[field])
        print(f"{field:<15} | {value}", file=output)


def _show_summary(rows, output):
    print("CASE | TRACK | SESSION | TURN | STATUS | PUBLICATION | INPUT", file=output)
    for row in rows:
        print(" | ".join(str(row[name]) for name in
                         ("CASE", "TRACK", "SESSION", "TURN", "STATUS", "PUBLICATION", "INPUT")), file=output)


def _show_help(output, delivery):
    print(":reset    ล้างสถานะของ session ปัจจุบัน (Track A เริ่มด้วยบริบทว่างทุกข้อความ)", file=output)
    print(":new      เปิด session แยกด้วย ID ใหม่", file=output)
    print(":summary  แสดงดัชนีผลใน RAM", file=output)
    if delivery:
        print(":fail-next  ให้ sink ส่งข้อความถัดไปไม่ครบเพื่อทดสอบ publication", file=output)
    print(":help     แสดงคำสั่ง\n:quit     ออกจากโปรแกรม", file=output)


def main(argv=None, *, input_stream=None, output=None):
    parser = argparse.ArgumentParser(description="Owner Human Evaluation R2 (RAM only)")
    parser.add_argument("track", choices=TRACKS, help="; ".join(f"{key} {value}" for key, value in TRACKS.items()))
    parser.add_argument("--compose-connectives", action="store_true", help="Track A only")
    args = parser.parse_args(argv)
    if args.compose_connectives and args.track != "A":
        parser.error("--compose-connectives requires Track A")
    source = sys.stdin if input_stream is None else input_stream
    terminal = sys.stdout if output is None else output
    evaluation = Evaluation(args.track, compose_connectives=args.compose_connectives)
    delivery = args.track in ("B", "C")
    commands = ":help :reset :new :summary :quit" + (" :fail-next" if delivery else "")
    print(f"R2 {args.track} · {TRACKS[args.track]} · {evaluation.session_id}", file=terminal)
    if args.track == "A":
        print(f"compose_connectives={args.compose_connectives}", file=terminal)
    print(commands, file=terminal)
    fail_delivery = False
    while True:
        if source.isatty():
            print("คุณ> ", end="", flush=True, file=terminal)
        line = source.readline()
        if not line:
            return 0
        text = line.removesuffix("\n")
        command = text.strip()
        if command == ":quit":
            return 0
        if command == ":help":
            _show_help(terminal, delivery)
        elif command == ":summary":
            _show_summary(evaluation.rows, terminal)
        elif command in (":new", ":reset"):
            (evaluation.new if command == ":new" else evaluation.reset)()
            fail_delivery = False
            print(f"{command} · {evaluation.session_id}", file=terminal)
        elif command == ":fail-next" and delivery:
            fail_delivery = True
            print("Next turn uses an incomplete RAM-sink write.", file=terminal)
        else:
            show_case(evaluation.submit(text, fail_delivery=fail_delivery), terminal)
            fail_delivery = False


if __name__ == "__main__":
    raise SystemExit(main())
