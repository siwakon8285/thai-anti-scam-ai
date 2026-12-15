"""Local aggregate-only side-by-side evaluation on a caller-owned JSONL file."""

import argparse
from collections import Counter
from dataclasses import dataclass, fields
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import platform
from unicodedata import unidata_version

from thai_ai import conversation
from thai_ai._conversation_context import argument
from thai_ai._linguistic_types import Binding, Evidence, records
from thai_ai.response_planner import _ancestry_is_public
from thai_ai.normalization import normalize_text

from . import VERSION, analyze, context_from_turn
from .knowledge import BUNDLED, SEMANTIC, SUPPLEMENT
from .knowledge_r15 import GRAPH, LEXICAL, MAPPINGS as R15_MAPPINGS
from .knowledge_r17 import (COMPOSITIONAL, VARIATION, PRAGMATIC, COMPOSITION_R23, COMPOSITION_R24,
                            COMPOSITION_R25, COMPOSITION_R28, COMPOSITION_R29, COMPOSITION_R30,
                            LEXICAL as R17_LEXICAL)
from .answer_knowledge import ANSWER_RESOURCE
from .model import Analysis, Frame
from . import noun_graph
from .noun_inference import ANCHORS
from .semantics import MAPPINGS
from .vocabulary import MANIFEST, WORD_LIST
from . import wordnet


_PROTOCOLS = (2, 3)
_STATUSES = ("SUPPORTED", "PARTIAL", "AMBIGUOUS", "UNSUPPORTED", "ABSTAIN")
_FRAME_KEYS = frozenset(field.name for field in fields(Frame)
                        if field.name not in ("evidence", "embedded_modality", "recipient_label", "event", "quantity",
                                              "question_range", "argument_phrase", "temporal"))
_RELATION_KEYS = ("kind", "source", "target", "qualifier")
_CRITICAL = ("actor", "polarity", "modality")
_LEGACY_ACTS = {"GREETING": "GREET", "FAREWELL": "CLOSE", "THANKS": "THANK",
                "BOT_IDENTITY": "REQUEST_INFO", "BOT_CAPABILITIES": "REQUEST_INFO", "HELP": "REQUEST_ACTION"}


@dataclass(frozen=True, slots=True)
class ShadowTurn:
    baseline: conversation.Reply
    pilot: Analysis


def shadow(messages):
    """Give both engines identical input and baseline-published prior context."""
    state = conversation.new_conversation(session_id="shadow")
    for attempt, text in enumerate(messages, 1):
        key = conversation.TurnKey("shadow", state.version.generation, attempt)
        pilot = analyze(text, context=context_from_turn(state, key=key))
        proposed = conversation.prepare_turn(text, state, key=key)
        accepted = conversation.accept_turn(state, proposed, key=key)
        sink = StringIO()
        publication = conversation.deliver_reply(accepted.state, accepted.ticket, write=sink.write, flush=sink.flush)
        if publication.status != "PUBLISHED" or sink.getvalue() != proposed.reply.text:
            raise ValueError("baseline_publication_failed")
        state = publication.state
        yield ShadowTurn(proposed.reply, pilot)


def _role(frame, *roles):
    for role in roles:
        binding = argument(frame, role)
        if isinstance(binding, Binding):
            return binding.targets[0].role if binding.status == "RESOLVED" else None
    return None


def _baseline(reply):
    analysis = reply.analysis
    if analysis is not None and analysis.status == "NO_ANALYSIS":
        issues = {issue.reason for issue in analysis.issues}
        return dict(status="AMBIGUOUS" if "AMBIGUOUS_PARSE" in issues else "UNSUPPORTED",
                    frames=[], acts=[], antecedent=None, strategy=reply.strategy, relations=[])
    if analysis is None:
        intent = reply.legacy.intent if reply.legacy else None
        status = "UNSUPPORTED" if intent in ("UNKNOWN", "EMPTY_INPUT") else "SUPPORTED"
        acts = [_LEGACY_ACTS[intent]] if intent in _LEGACY_ACTS else []
        return dict(status=status, frames=[], acts=acts, antecedent=None, strategy=reply.strategy, relations=[])
    selected = [candidate.interpretation for candidate in analysis.candidates if candidate.id in analysis.selected]
    issues = {issue.reason for issue in analysis.issues}
    status = ("AMBIGUOUS" if "AMBIGUOUS_PARSE" in issues else
              "PARTIAL" if "UNCOVERED_SEGMENT" in issues else "SUPPORTED")
    frames = []
    acts = []
    segments = {s.id: s for s in analysis.segments}
    for reading in selected:
        for f in reading.frames:
            mood = next((a.kind for a in reading.affects if a.frame_id == f.id), None)
            theme = argument(f, "THEME")
            predicate = f.predicate
            concept = mood or (theme if type(theme) is str and predicate == "DO_ACTIVITY" else None)
            if f.predicate == "RECOMMEND":
                predicate = "EAT" if theme == "MEAL" else "DO_ACTIVITY"
            degree = next((item.form_id for item in records(reading)
                           if isinstance(item, Evidence) and item.class_id == "DEGREE"), None)
            degree = "HIGH" if degree and degree.startswith("มาก") else None
            frames.append(dict(predicate=predicate, concept=concept, actor=_role(f, "ACTOR", "EXPERIENCER", "OWNER"),
                               time=f.time, aspect=f.aspect, polarity=f.polarity, modality=f.mode, degree=degree,
                               negates="PREDICATE" if f.negates else None, requested_role=f.requested_role,
                               requested_roles=[f.requested_role] if f.requested_role else [],
                               scope="HYPOTHETICAL" if f.mode == "HYPOTHETICAL" else f.source,
                               object=theme if f.predicate in ("EAT", "MEET") and type(theme) is str else None))
        for act in reading.acts:
            frame = next((f for f in reading.frames if f.id == act.frame_id), None)
            if not _ancestry_is_public(segments[act.segment_id], segments):
                continue
            acts.append("REQUEST_ADVICE" if frame and frame.predicate == "RECOMMEND" else act.function)
    return dict(status=status, frames=frames, acts=acts, strategy=reply.strategy, relations=[],
                antecedent=reply.resolution.antecedent_turn_id if reply.resolution else None)


def _pilot(analysis):
    return dict(status=analysis.status, frames=[{k: list(f.requested_roles) if k == "requested_roles" else getattr(f, k)
                                                for k in _FRAME_KEYS} for f in analysis.frames],
                acts=[a.function for a in analysis.acts],
                relations=[{k: getattr(r, k) for k in _RELATION_KEYS} for r in analysis.relations],
                antecedent=next((a.antecedent_turn_id for a in analysis.acts if a.antecedent_turn_id), None),
                strategy=analysis.plan.strategy)


def _same(expected, actual):
    for field in ("acts", "antecedent", "strategy"):
        if field in expected and expected[field] != actual[field]:
            return False
    for key in ("frames", "relations"):
        if key in expected and (len(expected[key]) != len(actual[key]) or
                not all(all(k in observed and observed[k] == v for k, v in wanted.items())
                        for wanted, observed in zip(expected[key], actual[key], strict=True))):
            return False
    return True


def _score(expected, actual):
    status = actual["status"]
    if expected.get("status", status) == status and _same(expected, actual):
        return "MATCH"
    if status in ("ABSTAIN", "UNSUPPORTED", "AMBIGUOUS"):
        return status
    return "PARTIAL" if status == "PARTIAL" else "MISMATCH"


def _valid_spelling(items, size):
    if type(items) is not list:
        return False
    end = 0
    for item in items:
        if (type(item) is not dict or set(item) != {"start", "end", "canonical"}
                or type(item["start"]) is not int or type(item["end"]) is not int
                or not end <= item["start"] < item["end"] <= size
                or type(item["canonical"]) is not str or not item["canonical"]):
            return False
        end = item["end"]
    return True


def _valid_turn(turn, protocol):
    allowed = {"text", "status", "frames", "acts", "antecedent", "strategy", "relations"}
    if protocol == 3:
        allowed.add("spelling")
    if (type(turn) is not dict or not set(turn) <= allowed or type(turn.get("text")) is not str
            or len(turn) < 2 or "status" in turn and turn["status"] not in _STATUSES):
        return False
    if "acts" in turn and (type(turn["acts"]) is not list or any(type(a) is not str for a in turn["acts"])):
        return False
    if "frames" in turn and (type(turn["frames"]) is not list or any(
        type(f) is not dict or not f or not set(f) <= _FRAME_KEYS
        or any((type(v) is not list or any(role not in ("ACTOR", "THEME", "VALUE") for role in v))
               if k == "requested_roles" else v is not None and type(v) not in (str, bool)
               for k, v in f.items()) for f in turn["frames"]
    )):
        return False
    if "relations" in turn and (type(turn["relations"]) is not list or any(
        type(r) is not dict or not r or not set(r) <= set(_RELATION_KEYS) or any(
            v is not None and (type(v) is not int or v < 0) if k in ("source", "target")
            else v is not None and type(v) is not str for k, v in r.items()
        ) for r in turn["relations"]
    )):
        return False
    if "spelling" in turn:
        if not _valid_spelling(turn["spelling"], len(normalize_text(turn["text"]).matching_text)):
            return False
    return all(turn.get(k) is None or type(turn[k]) is str for k in ("antecedent", "strategy"))


def _count_critical(stats, expected, actual):
    for i, wanted in enumerate(expected.get("frames", ())):
        observed = actual["frames"][i] if i < len(actual["frames"]) else {}
        for name in _CRITICAL:
            if name not in wanted:
                continue
            counts = stats.setdefault(name, Counter())
            counts["total"] += 1
            outcome = "missing" if name not in observed else "correct" if observed[name] == wanted[name] else "wrong"
            counts[outcome] += 1


def _count_semantic(stats, expected, actual):
    fields = ("frames", "relations", "acts", "antecedent")
    if not any(field in expected for field in fields):
        return
    stats["gold_turns"] += 1
    for field in ("frames", "relations", "acts"):
        if field not in expected:
            continue
        wanted, observed = expected[field], actual[field]
        stats["extra_" + field] += max(0, len(observed) - len(wanted))
        for index, target in enumerate(wanted):
            found = observed[index] if index < len(observed) else {}
            pairs = target.items() if field != "acts" else (("act", target),)
            if field == "acts" and index < len(observed):
                found = {"act": found}
            for key, value in pairs:
                stats["gold_fields"] += 1
                outcome = "missing" if key not in found else "correct" if found[key] == value else "wrong"
                stats[outcome + "_fields"] += 1
    if "antecedent" in expected:
        stats["gold_fields"] += 1
        stats["correct_fields" if actual["antecedent"] == expected["antecedent"]
              else "wrong_fields"] += 1


def _count_spelling(stats, expected, analysis):
    if "spelling" not in expected:
        return
    gold = {(row["start"], row["end"], row["canonical"]) for row in expected["spelling"]}
    actual = {(*p.evidence.nfc_span, p.canonical) for p in analysis.spelling if p.decision == "ACCEPTED"}
    stats["gold_turns"] += 1
    stats["exact_turns"] += gold == actual
    stats["gold_edits"] += len(gold)
    stats["accepted_edits"] += len(actual)
    stats["correct_edits"] += len(gold & actual)
    stats["missing_edits"] += len(gold - actual)
    stats["unexpected_edits"] += len(actual - gold)
    if not gold:
        stats["negative_control_turns"] += 1
        stats["overcorrected_turns"] += bool(actual)


def evaluate(records, *, protocol=2):
    if type(protocol) is not int or protocol not in _PROTOCOLS:
        raise ValueError("invalid_evaluation_protocol")
    slices = {}
    sessions = turns = 0
    for record in records:
        if (type(record) is not dict or set(record) != {"slice", "turns"} or record.get("slice") not in "A B C D E F".split()
                or type(record.get("turns")) is not list or not record["turns"]
                or not all(_valid_turn(t, protocol) for t in record["turns"])):
            raise ValueError("invalid_evaluation_record")
        stats = slices.setdefault(record["slice"], {**{k: Counter() for k in
                                  ("pilot", "baseline", "pilot_status", "baseline_status", "pilot_match_kinds",
                                   "baseline_match_kinds")}, "pilot_critical": {}, "baseline_critical": {}})
        sessions += 1
        for expected, observed in zip(record["turns"], shadow(t["text"] for t in record["turns"]), strict=True):
            turns += 1
            for name, reading in (("baseline", _baseline(observed.baseline)), ("pilot", _pilot(observed.pilot))):
                score = _score(expected, reading)
                stats[name][score] += 1
                if score == "MATCH":
                    stats[name + "_match_kinds"][reading["status"]] += 1
                stats[name + "_status"][reading["status"]] += 1
                _count_critical(stats[name + "_critical"], expected, reading)
                if protocol == 3:
                    _count_semantic(stats.setdefault(name + "_semantic", Counter()), expected, reading)
            if protocol == 3:
                _count_spelling(stats.setdefault("pilot_spelling", Counter()), expected, observed.pilot)
    if not turns:
        raise ValueError("empty_evaluation")
    return dict(protocol=f"thai-pilot-evaluation.{protocol}", pilot_version=VERSION, sessions=sessions, turns=turns, slices=slices)


def _fingerprint(paths, root):
    digest = sha256()
    for path in sorted(paths):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def resource_fingerprints():
    package = Path(__file__).resolve().parent
    root = package.parents[1]
    pilot = _fingerprint(
        (*package.glob("*.py"), BUNDLED, SUPPLEMENT, SEMANTIC, MAPPINGS, LEXICAL, GRAPH, R15_MAPPINGS,
         MANIFEST, WORD_LIST, wordnet.MANIFEST, wordnet.SOURCE, wordnet.NOTICE, wordnet.CITATION,
         ANCHORS, noun_graph.MANIFEST, noun_graph.SOURCE, noun_graph.NOTICE,
         R17_LEXICAL, ANSWER_RESOURCE, COMPOSITIONAL, VARIATION, PRAGMATIC, COMPOSITION_R23, COMPOSITION_R24,
         COMPOSITION_R25, COMPOSITION_R28, COMPOSITION_R29, COMPOSITION_R30), root)
    return pilot, _fingerprint((root / "thai_ai").glob("*.py"), root)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jsonl", type=Path)
    parser.add_argument("--protocol", type=int, choices=_PROTOCOLS, default=2)
    args = parser.parse_args(argv)
    digest = sha256()

    def read(handle):
        for line in handle:
            digest.update(line)
            if line.strip():
                yield json.loads(line)

    try:
        with args.jsonl.open("rb") as file:
            result = evaluate(read(file), protocol=args.protocol)
    except (OSError, ValueError, TypeError):
        parser.exit(2, "Evaluation input or publication validation failed.\n")
    result["input_sha256"] = digest.hexdigest()
    result["resource_sha256"], result["baseline_sha256"] = resource_fingerprints()
    result["environment"] = dict(python=platform.python_version(), unicode=unidata_version,
                                 os=platform.system(), arch=platform.machine())
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
