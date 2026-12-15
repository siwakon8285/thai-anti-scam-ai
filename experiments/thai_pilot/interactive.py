"""Stateless terminal chat and the original JSON line inspector."""

import argparse
from collections import defaultdict
from dataclasses import asdict, replace
import json
from pathlib import Path
from shutil import get_terminal_size
import sys

from run_chat import show_banner

from . import VERSION, analyze
from .knowledge import load_knowledge
from .knowledge_r17 import copula_knowledge, everyday_knowledge
from .answer_knowledge import reviewed_examples
from .noun_inference import reviewed_anchors
from .semantics import expanded_mappings
from .vocabulary import bundled_vocabulary


PROMPT = "คุณ: "
_STANDALONE = "แต่ละข้อความเริ่มด้วยบริบทว่าง"
_HELP = {
    "/help": "แสดงคำสั่ง",
    "/debug": "เปิดหรือปิดสรุปการวิเคราะห์",
    "/trace": "เปิดหรือปิด RAW/NFC และ Unicode code points",
    "/json": "เปิดหรือปิด JSON ฉบับเต็ม",
    "/exit": "ออกจากโปรแกรม",
}


def _json(result, turn=None):
    data = asdict(replace(result, _sources=None, plan=replace(result.plan, _assessments=(), _publication=None)))
    del data["_sources"]
    del data["plan"]["_assessments"]
    del data["plan"]["semantic_authorization"]
    del data["search_domain"]
    del data["plan"]["_publication"]
    if not result.clause_diagnostics:
        del data["clause_diagnostics"]
    data["view"] = {key: data["view"][key] for key in ("raw", "nfc", "clusters")}
    data["lexical_notes"] = [asdict(note) for note in result.lexical_notes]
    data["pragmatic_evidence"] = [asdict(note) for note in result.pragmatic_evidence]
    if turn is not None:
        data["publication"] = {"text": turn.text, "strategy": turn.strategy, "status": turn.publication,
                               "provenance": turn.response_provenance, "context_origin": turn.context_origin,
                               "resolved_frames": [asdict(frame) for frame in turn.resolved_frames],
                               "memory_validation": turn.memory_validation, "memory_status": turn.memory_status}
    return json.dumps(data, ensure_ascii=False, indent=2)


def run(input_stream, output, *, knowledge=None):
    """Keep the R8–R9 JSON line inspector available to Python callers."""
    print(f"EXPERIMENTAL {VERSION} · standalone {_STANDALONE} · /exit เพื่อจบ",
          file=output, flush=True)
    for line in input_stream:
        line = line.rstrip("\r\n")
        if line.strip() == "/exit":
            break
        if not line.strip():
            continue
        try:
            result = analyze(line, knowledge=knowledge)
        except ValueError:
            print("ข้อความมีอักขระที่ไม่รองรับ", file=output, flush=True)
            continue
        print(_json(result), file=output, flush=True)


def _trace(label, text):
    points = " ".join(f"U+{ord(char):04X}" for char in text)
    return f"[TRACE {label}] {text!r}\n{points}"


def _debug(result):
    functions = ", ".join(act.function for act in result.acts) or "—"
    frames = ", ".join(f"{item.predicate}/{item.concept}/{item.modality}" for item in result.frames) or "—"
    counts = ", ".join(f"{decision}={sum(p.decision == decision for p in result.spelling)}"
                       for decision in ("ACCEPTED", "COMPETING", "REJECTED"))
    issues = ", ".join(result.issues) or "—"
    lines = [f"[DEBUG] {result.status} · acts {functions} · frames {frames}",
             f"  spelling {counts} · issues {issues} · plan {result.plan.strategy}"]
    if result.plan._assessments:
        decisions = ", ".join(admission.reason for admission in result.plan._assessments)
        lines.append(f"  assessment admission {decisions}")
    if coverage := result.sufficiency:
        lines.append(f"  sufficiency {coverage.response} · intent {coverage.intent_resolution}"
                     f" · unresolved {coverage.unresolved or '—'} · search {coverage.search}"
                     f" · clause cache hits {result.clause_cache_hits}")
    for stage in result.recovery:
        limit = " · budget exhausted" if stage.limit else ""
        lines.append(f"  {stage.stage}: {stage.reason} · attempts {stage.attempts} · readings {stage.readings}{limit}")
    if result.plan.goal:
        lines.append(f"  communicative goal {result.plan.goal} · answer {result.plan.answer_availability or '—'}"
                     + (f" @ {result.plan.answer_source}" if result.plan.answer_source else ""))
    for frame in result.frames:
        if frame.argument_phrase and frame.argument_phrase.parts:
            parts = [part.kind for part in frame.argument_phrase.parts]
            lines.append(f"  nominal head {frame.argument_phrase.head.surface!r} · depth {frame.argument_phrase.depth} · "
                         + ", ".join(parts))
        if frame.event is not None:
            operators = " > ".join(f"{op.kind}/{op.value}" for op in frame.event.operators) or "—"
            modifiers = ", ".join(f"{item.kind}/{item.value}" for item in frame.event.modifiers) or "—"
            lines.append(f"  event {frame.event.verb!r} · operators {operators} · modifiers {modifiers}")
    known = defaultdict(set)
    excluded = ("SPACE", "OPAQUE", "UNKNOWN", "PUNCTUATION", "QUOTE")
    for edge in result.lexemes:
        if edge.entry.kind not in excluded:
            label = edge.entry.concept or edge.entry.status
            known[edge.start, edge.end, edge.surface].add(f"{edge.entry.kind}/{label}")
    recognized = [f"{surface!r}({'|'.join(sorted(senses))})" for (_, _, surface), senses in known.items()]
    lines.append("  lexical options " + _preview(recognized, 12))
    for index in result.selected_indices[:3]:
        candidate = result.candidates[index]
        chosen = [f"{edge.surface!r}→{edge.entry.kind}/{edge.entry.concept}"
                  f" [{edge.entry.sense_id} @ {edge.entry.source}]"
                  for edge in candidate.lexical_path if edge.entry.kind not in excluded]
        label = "competing" if (result.status == "AMBIGUOUS" or "COMPETING_CONSTITUENTS" in result.issues) else "selected"
        lines.append(f"  {label} #{index} " + _preview(chosen, 12)
                     + " · rules " + _preview(list(dict.fromkeys(candidate.rules)), 6))
        for reference in candidate.references:
            first, last = reference.evidence[0], reference.evidence[-1]
            start, end = first.nfc_span[0], last.nfc_span[1]
            lines.append(f"    candidate role {reference.role}/{reference.status} NFC{(start, end)}"
                         f" · category {reference.lexical_class or '—'} · {result.view.nfc[start:end]!r}")
            if reference.phrase:
                recognized = {row.evidence.nfc_span for row in result.vocabulary}
                associated = {row.evidence.nfc_span for row in result.semantic_associations}
                fields = []
                for part in reference.phrase.parts:
                    if part.child is not None:
                        fields.append(f"{part.kind} → constituent #{part.child}")
                        continue
                    span = part.lexemes[0].start, part.lexemes[-1].end
                    notes = (" + L1" if span in recognized else "") + (" + synset" if span in associated else "")
                    fields.append(f"{part.kind} NFC{span}{notes}")
                lines.append("    nominal components " + ", ".join(fields))
        if result.status == "AMBIGUOUS":
            lines.extend(f"    competing graph {_graph_path(proof)}" for proof in candidate.graph_inferences)
    if len(result.selected_indices) > 3:
        lines.append(f"  +{len(result.selected_indices) - 3} candidate paths ใน /json")
    lexical_notes = result.lexical_notes
    if lexical_notes:
        notes = [f"{item.kind} NFC{item.evidence.nfc_span}"
                 + (f" ({item.detail})" if item.detail else "") for item in lexical_notes]
        lines.append("  lexical evidence " + _preview(notes, 10))
    pragmatic = [f"{note.function}/{note.scope} · {note.role or 'UNRESOLVED'} · {note.register}"
                 for note in result.pragmatic_evidence]
    if pragmatic:
        lines.append("  pragmatic evidence " + _preview(pragmatic, 10))
    if result.spelling:
        proposals = [f"{item.surface!r}→{item.canonical!r} {item.decision}/{item.reason}"
                     for item in result.spelling]
        lines.append("  spelling options " + _preview(proposals, 5))
    if result.vocabulary:
        surfaces = [f"{row.surface!r} [{row.evidence.nfc_span[0]},{row.evidence.nfc_span[1]}) "
                    f"{row.level} @ {row.source}" for row in result.vocabulary]
        lines.append("  รู้จักรูปคำ (ไฟล์ไม่มีข้อมูลความหมาย) " + _preview(surfaces, 10))
    if result.vocabulary_hints:
        hints = [f"{row.surface!r} {row.operation} {row.level} @ {row.source}"
                 for row in result.vocabulary_hints]
        lines.append("  คำใกล้เคียงที่ยังไม่ยืนยัน " + _preview(hints, 5))
    if result.vocabulary_limited:
        lines.append("  การสำรวจคลังรูปคำเกินงบ · งดสรุปผลส่วนนี้")
    if result.semantic_associations:
        priority = {"EXACT": 2, "BROADER": 3}
        selected = {"SELECTED_PROJECT_SENSE", "SELECTED_GRAPH_SENSE"}
        selected_spans = {(row.evidence.nfc_span, row.surface) for row in result.semantic_associations
                          if row.decision in selected}

        def association_order(row):
            if row.decision in selected:
                return 0
            if (row.evidence.nfc_span, row.surface) in selected_spans:
                return 1
            return priority.get(row.mapping, 4)

        associations = sorted(result.semantic_associations, key=association_order)
        meanings = [f"{row.surface!r} {row.synset_id}/{row.pos} @ {row.source} "
                    f"{row.mapping}/{row.decision}" for row in associations]
        lines.append("  Thai WordNet (หลักฐานเชื่อมคำกับ synset) " + _preview(meanings, 8))
    if result.concept_evidence:
        relations = [f"{row.concept} {row.relation} {row.target}"
                     + (f" @ {row.provenance}" if hasattr(row, "provenance") else "")
                     for row in result.concept_evidence]
        lines.append("  ความสัมพันธ์ที่ใช้กับไวยากรณ์ " + _preview(relations, 8))
    if result.semantic_limited:
        lines.append("  การสำรวจ Thai WordNet เกินงบ · งดแสดงทางเลือกจากคลังนี้")
    if result.graph_observations:
        readings = sorted(result.graph_observations, key=lambda row: (-len(row.surface), row.evidence.nfc_span))
        labels = [f"{row.surface!r} {row.synset} ({'/'.join(row.classes) or '—'}, {len(row.direct)} pointers)"
                  for row in readings]
        lines.append("  Princeton noun lookup · " + _preview(labels, 6))
    lines.extend(f"  selected graph {_graph_path(proof)}" for proof in result.graph_inferences)
    if result.graph_limited:
        lines.append("  การค้นกราฟเกินงบ · ผลกราฟไม่สมบูรณ์")
    unknown = [repr(result.view.nfc[a:b][:32]) for a, b in result.unknown]
    lines.append("  unknown " + _preview(unknown, 6))
    lines.append("  planner basis " + (", ".join(result.plan.basis) or "status/acts, ดู plan ใน /json"))
    return "\n".join(lines)


def _graph_path(proof):
    route = proof.synset + "".join(f" {edge.symbol} {edge.target}" for edge in proof.path)
    anchor = proof.anchor
    return f"{proof.surface!r} · {anchor.predicate}/{anchor.role} · {anchor.label}/{anchor.concept} · {route}"


def _preview(items, limit):
    rendered = ", ".join(items[:limit]) or "—"
    if len(items) > limit:
        rendered += f" (+{len(items) - limit} ใน /json)"
    return rendered


def _chat(prompt, display, columns, knowledge, *, multi_turn=False):
    show_banner(display, columns, f"  THAI-ANTI-SCAM-AI  |  EXPERIMENTAL {VERSION}")
    if multi_turn:
        from . import experimental_context
        state = experimental_context.new_session("pilot-cli")
        display("  EXPERIMENTAL multi-turn · บริบทและความจำอยู่ใน RAM · /reset เพื่อล้าง")
    else:
        display(f"  {_STANDALONE} · /help เพื่อดูคำสั่ง")
    flags = {key: False for key in ("/debug", "/trace", "/json")}
    while True:
        line = prompt()
        command = line.strip().lower()
        if not command:
            continue
        if command == "/exit":
            return
        if command == "/help":
            for name, description in _HELP.items():
                display(f"  {name:<8} {description}")
            if multi_turn:
                display("  /reset   ล้างบริบทและความจำของแชตทดลอง")
            continue
        if command == "/reset" and multi_turn:
            state = experimental_context.reset_session(state)
            display("ล้างบริบทและความจำของแชตทดลองแล้วครับ")
            continue
        if command in flags:
            flags[command] = not flags[command]
            display(f"[{command[1:].upper()}: {'ON' if flags[command] else 'OFF'}]")
            continue

        turn = None
        try:
            if multi_turn:
                def write(text):
                    line = f"thai-anti-scam-ai: {text}\n"
                    count = sys.stdout.write(line)
                    return len(text) if count == len(line) else -1

                turn = experimental_context.step(state, line, write=write, flush=sys.stdout.flush, knowledge=knowledge)
                state, result = turn.state, turn.analysis
            else:
                result = analyze(line, knowledge=knowledge, graph_profile="E", conversation_foundation=True)
        except ValueError:
            if flags["/trace"]:
                display(_trace("RAW", line))
            display("ข้อความมีอักขระที่ไม่รองรับ")
            continue
        if turn is None:
            display(f"thai-anti-scam-ai: {result.plan.text}")
        if flags["/debug"]:
            if result is not None:
                display(_debug(result))
            if turn is not None:
                proposed = turn.memory_proposal
                operation = f"{proposed.op}/{proposed.predicate} NFC{proposed.evidence.nfc_span}" if proposed else "—"
                resolved = ", ".join(f"{frame.predicate}/{frame.actor or '—'}" for frame in turn.resolved_frames)
                display(f"  context {turn.context_origin or '—'} · selected {resolved or '—'} · plan {turn.strategy}")
                display(f"  response provenance {' + '.join(turn.response_provenance)}")
                display(f"  memory {operation} · validation {turn.memory_validation} · update {turn.memory_status}"
                        f" · publication {turn.publication}")
                if turn.memory_plan:
                    display(f"  memory evidence {' + '.join(turn.memory_plan.basis)}")
        if result is None:
            continue
        if flags["/trace"]:
            display(_trace("RAW", result.view.raw))
            display(_trace("NFC", result.view.nfc))
        if flags["/json"]:
            display(_json(result, turn))


def _stream_chat(knowledge, *, multi_turn=False):
    def display(text, style=""):
        print(text, flush=True)

    _chat(lambda: input(PROMPT), display, get_terminal_size().columns, knowledge, multi_turn=multi_turn)


def _terminal_chat(knowledge, *, multi_turn=False):
    try:
        from prompt_toolkit import PromptSession, print_formatted_text
        from prompt_toolkit.formatted_text import FormattedText
        from prompt_toolkit.history import DummyHistory
        from prompt_toolkit.output import create_output
    except ModuleNotFoundError as error:
        if error.name not in {"prompt_toolkit", "wcwidth"}:
            raise
        # The standard input fallback still supports inspection without the optional UI.
        _stream_chat(knowledge, multi_turn=multi_turn)
        return

    output = create_output()
    session = PromptSession(FormattedText([("bold ansigreen", PROMPT)]), history=DummyHistory(),
                            output=output, enable_history_search=False)

    def display(text, style=""):
        print_formatted_text(FormattedText([(style, text)]), output=output)

    _chat(session.prompt, display, output.get_size().columns, knowledge, multi_turn=multi_turn)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Experimental Thai Pilot")
    parser.add_argument("--lexicon", type=Path, help="Local reviewed JSONL supplement")
    parser.add_argument("--multi-turn", action="store_true", help="Opt into experimental RAM-only context and memory")
    args = parser.parse_args(argv)
    try:
        knowledge = everyday_knowledge() if args.multi_turn else copula_knowledge()
        if args.lexicon is not None:
            knowledge = load_knowledge(args.lexicon, base=knowledge)
        elif args.multi_turn:
            # The Session selects the default profile and its continuity policy.
            knowledge = None
    except (OSError, ValueError):
        parser.exit(2, "ทรัพยากรคำศัพท์ไม่ผ่านการตรวจ ใช้ knowledge_import เพื่อตรวจไฟล์เสริม\n")
    try:
        bundled_vocabulary()
    except (OSError, ValueError, KeyError, TypeError):
        parser.exit(2, "คลังรูปคำไม่ผ่านการตรวจ ใช้ vocabulary_import เพื่อตรวจ SHA-256\n")
    try:
        expanded_mappings()
        reviewed_anchors()
        reviewed_examples()
    except (OSError, ValueError, KeyError, TypeError):
        parser.exit(2, "คลังความหมายไม่ผ่านการตรวจ ใช้ wordnet_import เพื่อตรวจไฟล์ต้นทาง\n")

    try:
        if sys.stdin.isatty() and sys.stdout.isatty():
            _terminal_chat(knowledge, multi_turn=args.multi_turn)
        else:
            _stream_chat(knowledge, multi_turn=args.multi_turn)
    except EOFError:
        return 0
    except KeyboardInterrupt:
        return 130
    return 0
