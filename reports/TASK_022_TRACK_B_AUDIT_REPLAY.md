# TASK-022 · Read-only Track B replay

รันจากรากโครงการด้วย CPython 3.14.8. คัดเฉพาะ Python block ผ่าน awk เพื่อสร้าง JSON หลักฐาน. ตัวเรียกพฤติกรรมคือ Public Session `new_session` และ `step`. Profiling อ่านเส้นทางที่เกิดขึ้นในการเรียกนั้น. การรันเปรียบเทียบปิด instrumentation และตรวจว่าข้อความ ผลส่ง และ state เท่ากัน. ชุดนี้ใช้ข้อความที่ระบุใน TASK และกรณีควบคุมสมมติ.

```bash
awk '/^```python$/{p=1;next} /^```$/{if(p)exit} p' reports/TASK_022_TRACK_B_AUDIT_REPLAY.md |
  python3 -B - > reports/TASK_022_TRACK_B_AUDIT_TRACE.json
```

```python
from dataclasses import asdict, is_dataclass
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys

from experiments.thai_pilot import experimental_context as pilot

GROUPS = {
    "L": ("หมา", "หมาผม", "พาหมา", "โรงเรียน", "ห้าง", "ขนมหวาน"),
    "S": ("ผมชอบหมา", "ผมชอบเลี้ยงหมา", "วันนี้หมาผมป่วย", "ผมต้องไปพาหมาไปหาหมอ",
          "วันนี้ฝนตกแรงมากครับ", "ผมไปโรงเรียนไม่ได้", "ผมเลยนอนต่อครับ", "ผมชอบกินขนมหวาน"),
    "D": ("ทำอะไรได้บ้าง", "ถามคุณ", "คุณทำอะไรได้บ้าง", "ทำอะไรได้บ้าง",
          "ผมทำอะไรได้บ้าง", "ทำอะไรได้บ้าง"),
    "A": ("ผมชื่อผา", "จริง ๆ ผมชื่อเติ้น", "ผมชื่อต้น",
          "เมื่อกี้บอกชื่อผิด จริง ๆ ผมชื่อต้น", "ผมชื่ออะไร"),
    "B": ("พรุ่งนี้ผมอยากไปเที่ยว", "ไปหาอะไรกินที่ห้างด้วย"),
    "C": ("ผมชอบชา", "ผมชอบกินขนม", "ผมชอบกินข้าว", "ผมไปโรงเรียน", "ผมไปทำงาน",
          "ผมไปทำงานไม่ได้", "ผมไปไม่ได้", "ผมอ่านหนังสือไม่ได้", "คุณอ่านหนังสือได้ไหม",
          "ผมอ่านหนังสือไม่ไหว", "วันนี้ฉันเหนื่อย", "สอบมา"),
    "E": ("พรุ่งนี้ผมอยากไปเที่ยว", "ไปกินข้าว", "พรุ่งนี้ผมจะเขียน",
          "จำไว้ว่า พรุ่งนี้ผมจะเขียน", "แผนเขียนที่ฉันฝากจำไว้คืออะไร"),
    "P": ("เขาไม่ดี. ผมไปร้านกาแฟมา", "เขาไม่ดี. ซซซ"),
}

def plain(value):
    return asdict(value) if is_dataclass(value) else value

def edge(token):
    if token is None:
        return None
    return {"surface": token.surface, "span": plain(token.evidence),
            "kind": token.entry.kind, "concept": token.entry.concept, "source": token.entry.source,
            "status": token.entry.status, "canonical": token.entry.canonical,
            "entry": token.entry.lexeme_id, "sense": token.entry.sense_id, "transform": token.transform}

def candidate(item):
    return {"rules": item.rules, "frames": [plain(f) for f in item.frames],
            "acts": [plain(a) for a in item.acts], "relations": [plain(r) for r in item.relations],
            "references": [plain(r) for r in item.references],
            "unknown": item.unknown, "unknown_codepoints": sum(b-a for a,b in item.unknown),
            "path": [edge(e) for e in item.lexical_path]}

def pending(state):
    dialogue = state.conversation.dialogue
    return {"pending": plain(dialogue.pending), "origin": plain(dialogue.pending_origin),
            "topic": plain(dialogue.topic), "previous_act": plain(dialogue.previous_act),
            "assistant_act": plain(dialogue.assistant_act), "events": list(map(plain, dialogue.events)),
            "affects": list(map(plain, dialogue.affects)), "referents": list(map(plain, dialogue.referents)),
            "focus": plain(state.focus), "topics": list(map(plain, state.topics)),
            "store_revision": state.memory.version.revision, "name": plain(state.conversation.name_state.name_fact),
            "name_revision": state.conversation.name_state.version.revision,
            "active": list(map(plain, state.memory.facts)), "superseded": list(map(plain, state.memory.superseded))}

def snapshot_files():
    files = []
    for root in ("thai_ai", "experiments/thai_pilot", "tests", "datasets/regression", ".github/workflows"):
        files.extend(p for p in Path(root).rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    files.append(Path("scripts/experiments/owner_human_evaluation_r2.py"))
    return {p.as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(files)}

NOUN_LINES = {
    "break": "NO_PREFIX",
    "continue": None,
    "unresolved = [sid for sid, matches in classified.items() if not matches]": "TAXONOMY",
}
body = Path("experiments/thai_pilot/noun_inference.py").read_text().splitlines()
noun_lines = {}
for index, line in enumerate(body):
    line_no = index + 1
    if 238 <= line_no <= 263 and (tag := NOUN_LINES.get(line.strip())):
        noun_lines[line_no] = tag
    if 238 <= line_no <= 263 and line.strip() == "continue":
        previous = body[index-1].strip()
        if "forbidden" in previous:
            noun_lines[line_no] = "ANCHOR_GROUNDING_OR_CUE_GUARD"
        if "in mappings" in previous:
            noun_lines[line_no] = "REVIEWED_MAPPING_GUARD"

def observe(public_state, text, tracked):
    log = {key: [] for key in ("lattices", "paths", "grammar", "producers", "admissions",
                                "graph_search", "session_ingress", "memory_read")}
    def profile(frame, event, value):
        if event != "return":
            return
        function = frame.f_code.co_name
        file = Path(frame.f_code.co_filename).name
        args = frame.f_locals
        caller = frame.f_back.f_code.co_name if frame.f_back else None
        if file == "lexicon.py" and function == "build_lattice" and value:
            source = args["view"]
            graph, exported = value
            knowledge = args["knowledge"]
            log["lattices"].append({"raw": source.raw, "nfc": source.nfc, "clusters": list(map(plain, source.clusters)),
                                    "snapshot": knowledge.digest, "max_edges": args["max_edges"],
                                    "adjacency": {i: list(map(edge, e)) for i,e in graph.items()},
                                    "observed_only": [edge(e) for e in exported if e.entry.status == "LEXICAL_ONLY"]})
        elif file == "lexicon.py" and function == "paths" and value:
            log["paths"].append({"caller": caller, "max_paths": args["max_paths"], "path": list(map(edge,value))})
        elif file == "grammar.py" and function == "parse":
            log["grammar"].append({"caller": caller, "path_without_layout": list(map(edge,args["tokens"])),
                                   "context": plain(args["context"]), "clausal": args["clausal"],
                                   "reattach": args["reattach"], "returned": list(map(candidate,value or ()))})
        elif file == "grammar.py" and function in ("_event", "_nominal", "_preferred_activity"):
            cursor = args.get("cursor")
            log["producers"].append({"function": function, "input": list(map(edge,args.get("tokens",()))),
                                     "actor": args.get("actor"), "time": args.get("time"),
                                     "motion": edge(args.get("motion")), "verb_or_head": edge(args.get("verb") or args.get("head")),
                                     "entity": edge(args.get("entity")), "modality_token": edge(args.get("modal")),
                                     "negative_token": edge(args.get("negative")),
                                     "rest": list(map(edge,cursor.rest)) if cursor is not None else None,
                                     "returned": list(map(candidate,value or ()))})
        elif file == "__init__.py" and function == "_registered_reading":
            log["admissions"].append({"candidate": candidate(args["candidate"]), "accepted_owner": value is not None,
                                      "rejections_so_far": sorted(args["rejections"])})
        elif file == "conversation.py" and function == "prepare_turn" and value:
            prepared = value._name_transition.result
            norm = args["normalized"]
            log["session_ingress"].append({"matching_text": norm.matching_text, "route": value.reply.route,
                                           "legacy_intent": getattr(value.reply.legacy, "intent", None),
                                           "legacy_rule": getattr(value.reply.legacy, "rule_id", None),
                                           "legacy_reason": getattr(value.reply.legacy, "reason_code", None),
                                           "pre_pilot_reply": value.reply.text,
                                           "name_status": prepared.status, "name_evidence": plain(prepared.evidence)})
        elif file == "memory_language.py" and function == "read":
            log["memory_read"].append(plain(value))
    def trace(frame, event, unused):
        if frame.f_code.co_name != "infer_edges" or not frame.f_code.co_filename.endswith("/noun_inference.py"):
            return None
        if event == "line" and (tag := noun_lines.get(frame.f_lineno)):
            local = frame.f_locals
            record = {"reason": tag, "lemma":local["lemma"], "head":edge(local["head"]),
                      "anchors":[a.label for a in local.get("role_anchors", ())]}
            if tag == "TAXONOMY":
                record.update(offsets=tuple(local["offsets"]),
                              classified={sid:[a.label for a,_ in matches]
                                          for sid,matches in local["classified"].items()})
            if tag == "ANCHOR_GROUNDING_OR_CUE_GUARD":
                record["forbidden_inside"] = [(a,b) for a,b in local["forbidden"] if local["start"]<=a and b<=local["end"]]
            log["graph_search"].append(record)
        return trace

    sink = StringIO()
    if tracked:
        sys.settrace(trace)
        sys.setprofile(profile)
    try:
        turn = pilot.step(public_state, text, write=sink.write, flush=sink.flush)
    finally:
        sys.setprofile(None)
        sys.settrace(None)
    analysis = turn.analysis
    output = {"input":text, "turn":turn.turn_id, "reply":turn.text, "delivered":sink.getvalue(),
              "publication":turn.publication, "strategy":turn.strategy, "provenance":turn.response_provenance,
              "antecedent":turn.context_origin, "resolved_frames":list(map(plain,turn.resolved_frames)),
              "memory_status":turn.memory_status, "memory_validation":turn.memory_validation,
              "memory_input":plain(turn.memory_proposal), "retrieved":list(map(plain,turn.retrieved)),
              "before":pending(public_state), "after":pending(turn.state)}
    if analysis is not None:
        plan = analysis.plan
        decision = plan.publication_decision
        output["analysis"] = {"raw":analysis.view.raw,"nfc":analysis.view.nfc,"status":analysis.status,
            "issues":analysis.issues,"unknown":analysis.unknown,"selected_indices":analysis.selected_indices,
            "frames":list(map(plain,analysis.frames)),"acts":list(map(plain,analysis.acts)),
            "relations":list(map(plain,analysis.relations)),"candidates":list(map(candidate,analysis.candidates)),
            "vocabulary":list(map(plain,analysis.vocabulary)), "hints":list(map(plain,analysis.vocabulary_hints)),
            "associations":list(map(plain,analysis.semantic_associations)),
            "graph_observations":list(map(plain,analysis.graph_observations)),
            "graph_inferences":list(map(plain,analysis.graph_inferences)),
            "spelling":list(map(plain,analysis.spelling)), "search":list(map(plain,analysis.recovery)),
            "stage_limits":[analysis.truncated,analysis.vocabulary_limited,analysis.semantic_limited,analysis.graph_limited],
            "graph_visits":analysis.graph_nodes_visited,"diagnostics":list(map(plain,analysis.clause_diagnostics)),
            "plan":{"strategy":plan.strategy,"basis":plan.basis,"text":plan.text,"goal":plan.goal,
                    "grant":decision.result.status if decision else None}}
    return turn.state, output, log

files_before = snapshot_files()
results = {}
for group, messages in GROUPS.items():
    instrumented = pilot.new_session("audit-" + group)
    plain_state = pilot.new_session("audit-" + group)
    rows = []
    for text in messages:
        instrumented, row, trace = observe(instrumented,text,True)
        plain_state, match, _ = observe(plain_state,text,False)
        # Internal owners are excluded from the projection above.
        assert row == match, (group,text)
        assert row["publication"] == "PUBLISHED" and row["reply"] == row["delivered"]
        row["runtime"] = trace
        rows.append(row)
    results[group] = rows
assert snapshot_files() == files_before
print(json.dumps({"groups":results, "matched_uninstrumented":True, "sha256_unchanged":files_before},
                 ensure_ascii=False, indent=2))
```
