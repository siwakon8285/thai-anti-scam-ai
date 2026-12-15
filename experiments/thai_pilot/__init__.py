"""Opt-in Thai language pilot. The Terminal does not import this package."""

from collections import Counter
from dataclasses import asdict, replace
from functools import cache, partial
from itertools import accumulate
import json

from thai_ai.conversation import project_context

from .grammar import ClauseCache, parse
from .knowledge import KnowledgeBase, pilot_knowledge, semantic_knowledge, snapshot_authority
from .knowledge_r15 import LEXICAL_SOURCE, grounded_knowledge
from .knowledge_r17 import compositional_knowledge, conversation_knowledge, copula_knowledge
from .lexicon import (CapacityLimit, Lexeme, _issue_edges, build_lattice, edge_is_issued,
                      incorporate_boundaries, paths, resource_boundaries)
from .model import (Analysis, Budget, Candidate, ClauseDiagnostic, ContextCue, Plan, SearchDomain, SearchStage,
                    SemanticAuthorization, candidate_structure_issue)
from .noun_graph import MANIFEST as NOUN_MANIFEST
from .noun_graph import NounLimit, NounSearch, bundled_noun_graph
from .noun_inference import COUNTED_PREDICATES, infer_edges, observations, reviewed_anchors
from .orthography import Evidence, is_nonempty_span, view
from .planner import plan, plan_resource_partial
from .sufficiency import (assess, independent_clause, independent_focus, partial_acquisition_focus,
                          partial_motion_focus, safe_partial_claims)
from .semantics import bundled_mappings, expanded_mappings, inspect_associations, used_class_relations
from .source_binding import (AnalysisOrigin, AnalysisSources, CandidateOwner, SearchEvidence, SourceSelection,
                             _assessment_proposal, _valid_candidate, admit_candidate, begin_analysis,
                             graph_witness_is_owned, has_analysis_binding, issue_graph_edges, mark_search_incomplete,
                             record_construction_readings, record_repair_path, search_evidence,
                             take_rejected_assessments)
from .spelling import Repairs
from .vocabulary import MANIFEST as WORD_LIST_MANIFEST
from .vocabulary import VocabularyLimit, bundled_vocabulary, inspect_vocabulary
from .wordnet import MANIFEST as WORDNET_MANIFEST
from .wordnet import WordNetLimit, bundled_wordnet


__all__ = ("Analysis", "Budget", "ContextCue", "analyze", "context_from_turn")
VERSION = "thai-pilot.r32.1"


def context_from_turn(state, *, key):
    projected = project_context(state, key=key)
    pending = projected.pending_question
    if pending is None or pending.origin.source != "PUBLISHED_ASSISTANT":
        return None
    descriptor = state.dialogue.pending
    return ContextCue(descriptor.predicate, descriptor.role, pending.origin.turn_id)


def _semantic_key(candidate):
    return (tuple((replace(frame, evidence=(), argument_phrase=None),
                   frame.argument_phrase.semantic_key() if frame.argument_phrase and frame.argument_phrase.parts else None)
                  for frame in candidate.frames),
            candidate.acts, candidate.unknown, candidate.relations, candidate.pragmatics, candidate.references)


def _registered_reading(origin, candidate, path, rejections):
    if type(candidate) is not Candidate:
        rejections.add("INVALID_CANDIDATE_RECORD")
        return None
    owner = CandidateOwner.from_reading(origin, candidate, path)
    issue, validation = admit_candidate(owner)
    if issue is not None:
        rejections.add(issue)
        return None
    if (progress := search_evidence(origin)) is not None:
        progress.registrations.append(validation)
    return owner


def _has_assessment(owner):
    return any(frame.assessment is not None for frame in owner.candidate.frames)


def _remember_reading(groups, key, owner):
    new = key not in groups
    if new:
        groups[key] = [owner]
    elif _has_assessment(owner):
        groups[key].append(owner)
    if (progress := search_evidence(owner.origin)) is not None:
        progress.record_reading(owner, new=new)
    return new


def _merge_readings(groups, incoming):
    for key, owners in incoming.items():
        if key in groups and _has_assessment(owners[0]):
            groups[key].extend(owners)
        else:
            groups[key] = owners


def _common(candidates, field):
    first, *others = candidates
    return tuple(value for value in getattr(first, field)
                 if all(value in getattr(other, field) for other in others))


def _shared_partial(leaders):
    """Compare supported claims and attachment boundaries, not unknown word divisions."""
    if not all(item.unknown and item.references and not item.spelling_variants and not item.graph_inferences
               for item in leaders):
        return False

    def key(item):
        roles = tuple((ref.role, ref.lexical_class, ref.status,
                       ref.evidence[0].nfc_span[0], ref.evidence[-1].nfc_span[1],
                       tuple((part.lexemes[0].entry.concept, part.lexemes[0].evidence.nfc_span)
                             for part in ref.phrase.parts if part.kind == "PROPERTY") if ref.phrase else ())
                      for ref in item.references)
        return item.frames, item.acts, item.unknown, item.relations, item.pragmatics, roles

    first, *others = leaders
    baseline = key(first)
    return all(key(item) == baseline for item in others)


def _result(text, status, lexemes=(), candidates=(), frames=(), acts=(), issues=(), unknown=(), relations=(),
            spelling=(), selected_indices=(), *, refined_plan=False, graph_responses=False,
            conversation_foundation=False, acknowledge_independent=False, compose_connectives=False,
            clause_cache=None, origin=None, sources=None, assessment_focus=None,
            projection_owner=None, resource_claims=None):
    valid_indices = (type(selected_indices) is tuple
                     and all(type(index) is int and 0 <= index < len(candidates) for index in selected_indices)
                     and len(set(selected_indices)) == len(selected_indices))
    problem = None
    rejected_indices = {}
    if valid_indices:
        rejected_indices = {index: reason for index in selected_indices
                            if (reason := candidate_structure_issue(candidates[index], text))}
        selected_indices = tuple(index for index in selected_indices if index not in rejected_indices)
        if rejected_indices:
            reasons = tuple(dict.fromkeys(rejected_indices.values()))
            issues = (*issues, *reasons)
            if not selected_indices:
                problem = reasons[0]
    else:
        problem = "INVALID_CANDIDATE_SELECTION"
        selected_indices = ()
        issues = (*issues, problem)
    selected = tuple(candidates[index] for index in selected_indices)
    if origin is None:
        origin = sources.origin if sources is not None else AnalysisOrigin(text, None)
    rejected = take_rejected_assessments(origin)
    if rejected and origin.view is text:
        if sources is None:
            sources = AnalysisSources(origin, (), rejected_assessments=rejected)
        elif sources.origin is origin:
            sources = replace(sources, rejected_assessments=rejected)
    assessment_projection = any(_assessment_proposal(candidate) for candidate in selected) and not any(
        candidate.graph_inferences for candidate in selected
    )
    if sources is None or sources.origin is not origin or origin.view is not text:
        sources = None
        selection = SourceSelection(origin, ())
    else:
        if status == "PARTIAL" and projection_owner is None:
            projection_owner = sources.owner_of_projection(frames, inspect_assessment=assessment_projection)
        selection = sources.select(selected, assessment_focus=assessment_focus, projection_owner=projection_owner)
    admitted = selection.admitted_owners(text)
    # Keep the original projection available to B1 for rejection diagnostics.
    # A snapshot-bound result projects only selected candidates with receipts.
    inspection_frames = frames
    if selected and len(admitted) != len(selected) and (has_analysis_binding(origin) or not assessment_projection):
        eligible = {id(owner.candidate) for owner in admitted}
        selected_indices = tuple(index for index in selected_indices if id(candidates[index]) in eligible)
        selected = tuple(candidates[index] for index in selected_indices)
        owned = {id(frame) for candidate in selected for frame in candidate.frames}
        retained = tuple(frame for frame in frames if id(frame) in owned)
        if not selected or len(retained) != len(frames):
            issues = (*issues, "CANDIDATE_NOT_ADMITTED")
            if (len(selected) == len(retained) == len(acts) == 1 and not relations and not unknown
                    and len(selected[0].frames) == len(selected[0].acts) == 1
                    and acts[0] is selected[0].acts[0] and not selected[0].relations and not selected[0].unknown):
                frames = inspection_frames = retained
            else:
                frames = ()
            if not frames and (selected or not assessment_projection):
                problem = "CANDIDATE_NOT_ADMITTED"
    if frames and not admitted and any(type(candidate) is Candidate and candidate.graph_inferences
                                       for candidate in candidates):
        frames = ()
        if problem is None:
            problem = "CANDIDATE_NOT_ADMITTED"
            issues = (*issues, problem)
    offered = (selected if refined_plan or status in ("ABSTAIN", "PARTIAL")
               else tuple(candidate for index, candidate in enumerate(candidates) if index not in rejected_indices))
    if problem is None and resource_claims is not None:
        response = plan_resource_partial(text, selection, inspection_frames, acts, unknown, resource_claims)
    elif problem is None:
        response = plan(text, status, offered, inspection_frames, acts, unknown, relations,
                        spelling=any(p.decision == "COMPETING" for p in spelling), refined=refined_plan,
                        graph_responses=graph_responses, conversation_foundation=conversation_foundation,
                        acknowledge_independent=acknowledge_independent, compose_connectives=compose_connectives,
                        repaired=any(p.decision == "ACCEPTED" for p in spelling), _selection=selection)
    else:
        response = Plan("ABSTAIN", "ผมยังยืนยันทางอ่านของข้อความนี้ไม่ได้ครับ")
    if (status == "SUPPORTED" and len(admitted) == 1 and not admitted[0].candidate.unknown
            and frames and response.strategy != "ABSTAIN"):
        response = replace(response, semantic_authorization=SemanticAuthorization("COMPLETE_FRAME", response.basis))
    return Analysis(text, status, lexemes, candidates, frames, acts, issues, unknown,
                    status == "ABSTAIN", response, relations, spelling, selected_indices,
                    sufficiency=assess(status, selected, response), clause_cache_hits=clause_cache.hits if clause_cache else 0,
                    _sources=sources)


def _uncovered(text, graph):
    """Group unmatched spans on the deterministic longest lexical path for inspection."""
    end = len(text.nfc)
    if type(graph) is not dict:
        raise ValueError("invalid_lexical_lattice: expected adjacency dictionary")
    if end and 0 not in graph:
        raise ValueError("invalid_lexical_lattice: missing adjacency at offset 0")
    # Protected spans skip interior offsets. A valid edge must lead to another
    # adjacency bucket or the end of the source, even on an unchosen branch.
    boundaries = {cluster.span[0] for cluster in text.clusters}
    for start, edges in graph.items():
        if type(start) is not int or start not in boundaries or type(edges) not in (tuple, list) or not edges:
            raise ValueError(f"invalid_lexical_lattice: invalid adjacency bucket at offset {start!r}")
        for edge in edges:
            if (type(edge) is not Lexeme or type(edge.evidence) is not Evidence
                    or not is_nonempty_span(edge.evidence.nfc_span) or edge.start != start
                    or (edge.end != end and edge.end not in graph)):
                raise ValueError(f"invalid_lexical_lattice: invalid edge at offset {start}")

    spans = []
    index = 0
    while index < end:
        edge = max(graph[index], key=lambda candidate: candidate.end)
        if edge.entry.kind in ("UNKNOWN", "OPAQUE"):
            if spans and spans[-1][1] == edge.start:
                spans[-1] = spans[-1][0], edge.end
            else:
                spans.append((edge.start, edge.end))
        index = edge.end
    return tuple(spans)


def _representative_variants(text, variants, proposals):
    """Keep the shortest trace for each identical reconstructed spelling."""
    groups = {}
    for variant in sorted(variants):
        edits = sorted((proposals[i].edit for i in variant), key=lambda edit: edit.evidence.nfc_span)
        repaired = text
        for edit in reversed(edits):
            start, end = edit.evidence.nfc_span
            repaired = repaired[:start] + edit.after + repaired[end:]
        group = groups.setdefault(repaired, {})
        if group and len(variant) < len(next(iter(group))):
            group.clear()
        if group and len(variant) > len(next(iter(group))):
            continue
        # The same physical edit may be witnessed by both a single word and a pair.
        # Retain the most local witness, while distinct edit coordinates still compete.
        def width(indices):
            return sum(p.evidence.nfc_span[1] - p.evidence.nfc_span[0]
                       for p in (proposals[i] for i in indices))
        previous = group.get(tuple(edits), ())
        if not previous or width(variant) < width(previous[0]):
            group[tuple(edits)] = [variant]
        elif width(variant) == width(previous[0]):
            previous.append(variant)
    return [variant for group in groups.values() for same_edit in group.values() for variant in same_edit]


def _recover(originals, origin, budget, lexemes, knowledge, expanded_readings, refinements, foundation, compositional, joint, pragmatic,
             rejections, *, progress, role_spans=(), compose_connectives=False):
    source = origin.view
    grounded_spans = {(edge.start, edge.end) for edge in lexemes
                      if edge.entry.status == "GROUNDED" and edge.entry.sense_id}
    protected = [(edge.start, edge.end) for edge in lexemes if edge.entry.status == "LEXICAL_ONLY"
                 and (edge.start, edge.end) not in grounded_spans]
    repairs = Repairs(source, budget.max_spelling_steps, budget.max_edges - len(lexemes),
                      knowledge, (*protected, *role_spans), compound_repair=expanded_readings, known_prefix=refinements, joint=joint)
    readings, support, owner_support = {}, {}, {}
    parsed = {}
    for original in originals:
        original_edges = {id(edge) for edge in original}
        for path, indices in repairs.paths(original):
            if path not in parsed:
                if len(parsed) >= budget.max_paths:
                    raise CapacityLimit
                progress.recovery_attempts += 1
                derived = tuple(edge for edge in path if id(edge) not in original_edges)
                _issue_edges(source, knowledge, derived)
                progress.derived_edges.update((id(edge), edge) for edge in derived)
                record_repair_path(origin, path, (repairs.proposals[index].edit for index in indices))
                owned_readings = []
                # A spelling hypothesis does not authorize binding a previous turn.
                for candidate in parse(path, None, budget.max_composition_steps, knowledge,
                                       acquisition_desire=expanded_readings, modal_scopes=refinements,
                                       conversation_foundation=foundation, compositional=compositional, pragmatic=pragmatic,
                                       analysis_origin=origin, compose_connectives=compose_connectives):
                    owner = _registered_reading(origin, candidate, path, rejections)
                    if owner is None or owner.candidate.unknown:
                        continue
                    key = _semantic_key(candidate)
                    _remember_reading(readings, key, owner)
                    owned_readings.append((key, owner))
                    if len(readings) > budget.max_paths:
                        raise CapacityLimit
                parsed[path] = tuple(owned_readings)
            for key, owner in parsed[path]:
                support.setdefault(key, set()).add(indices)
                if _has_assessment(owner):
                    owner_support.setdefault(owner, set()).add(indices)
    accepted = set()
    if len(readings) == 1:
        variants, = support.values()
        # Prefer an equivalent one-step transposition over two local edits.
        # This operates after semantic arbitration and only on identical reconstructions.
        if any(repairs.proposals[i].kind == "BOUNDARY" for variant in variants for i in variant):
            variants = _representative_variants(source.nfc, variants, repairs.proposals)
        first, *remaining = variants
        accepted = set(first).intersection(*remaining)
    rules = {}
    for key, variants in support.items():
        for variant in variants:
            for index in variant:
                rules.setdefault(index, set()).update(readings[key][0].candidate.rules)
    proposals = tuple(
        replace(proposal, decision="ACCEPTED" if i in accepted else "COMPETING",
                reason="UNIQUE_COMPLETE_SUPPORT" if i in accepted else "UNRESOLVED_ALTERNATIVE",
                rules=tuple(sorted(rules[i])))
        if i in rules else proposal for i, proposal in enumerate(repairs.proposals)
    )
    for key, owners in readings.items():
        for index, owner in enumerate(owners):
            variants = tuple(sorted(owner_support.get(owner, support[key])))
            updated = replace(owner, candidate=replace(owner.candidate, spelling_variants=variants))
            if admit_candidate(updated)[0] is None:
                owners[index] = updated
    return readings, proposals, len(parsed)


def _lexical_only_interiors(lexemes, size):
    """Interior positions of an exact lexical-only form may not end a partial reading."""
    spans = [(edge.start + 1, edge.end) for edge in lexemes
             if edge.entry.status == "LEXICAL_ONLY" and edge.end > edge.start + 1]
    if not spans:
        return frozenset()
    changes = [0] * (size + 1)
    for start, end in spans:
        changes[start] += 1
        changes[end] -= 1
    return frozenset(index for index, count in enumerate(accumulate(changes)) if count)


def analyze(text, *, context=None, budget=Budget(), knowledge=None, external_vocabulary=True,
            external_semantics=True, profile=None, response_refinements=None, graph_profile=None,
            conversation_foundation=None, compositional=None, joint_recovery=None, acknowledge_independent=None,
            compose_connectives=False):
    return _analyze_request(text, context=context, budget=budget, knowledge=knowledge,
                            external_vocabulary=external_vocabulary, external_semantics=external_semantics,
                            profile=profile, response_refinements=response_refinements, graph_profile=graph_profile,
                            conversation_foundation=conversation_foundation, compositional=compositional,
                            joint_recovery=joint_recovery, acknowledge_independent=acknowledge_independent,
                            compose_connectives=compose_connectives)


def _analyze_request(text, *, turn=None, context=None, budget=Budget(), knowledge=None, external_vocabulary=True,
                     external_semantics=True, profile=None, response_refinements=None, graph_profile=None,
                     conversation_foundation=None, compositional=None, joint_recovery=None, acknowledge_independent=None,
                     compose_connectives=False, preserve_lexical_evidence=False):
    if type(external_vocabulary) is not bool:
        raise TypeError("invalid_external_vocabulary")
    if type(external_semantics) is not bool:
        raise TypeError("invalid_external_semantics")
    if profile not in (None, "A", "B", "C", "D", "E"):
        raise ValueError("invalid_ablation_profile")
    if graph_profile not in (None, "A", "B", "C", "D", "E"):
        raise ValueError("invalid_graph_ablation_profile")
    if response_refinements is not None and type(response_refinements) is not bool:
        raise TypeError("invalid_response_refinements")
    if conversation_foundation is not None and type(conversation_foundation) is not bool:
        raise TypeError("invalid_conversation_foundation")
    if compositional is not None and type(compositional) is not bool:
        raise TypeError("invalid_compositional")
    if joint_recovery is not None and type(joint_recovery) is not bool:
        raise TypeError("invalid_joint_recovery")
    if type(compose_connectives) is not bool:
        raise TypeError("invalid_compose_connectives")
    foundation = external_semantics and (
        profile is None and graph_profile is None and knowledge is None
        if conversation_foundation is None else conversation_foundation
    )
    composed = foundation if compositional is None else compositional
    joint = composed if joint_recovery is None else joint_recovery
    explicit_graph = graph_profile is not None
    mode = graph_profile or ("E" if profile is None and knowledge is None else "A")
    profile = profile or "E"
    expanded = external_semantics and profile != "A"
    refined_plan = external_semantics and (profile == "E" if response_refinements is None else response_refinements)
    if knowledge is None:
        if joint:
            knowledge = copula_knowledge()
        elif composed:
            knowledge = compositional_knowledge()
        elif foundation:
            knowledge = conversation_knowledge()
        elif expanded:
            knowledge = grounded_knowledge(graph=profile in ("C", "E"))
        else:
            knowledge = semantic_knowledge() if external_semantics else pilot_knowledge()
    if acknowledge_independent is None:
        acknowledge_independent = joint and profile == "E" and knowledge is copula_knowledge()
    elif type(acknowledge_independent) is not bool:
        raise TypeError("invalid_acknowledge_independent")
    if type(budget) is not Budget:
        raise TypeError("invalid_budget")
    search = NounSearch(bundled_noun_graph(), budget.max_graph_steps) if external_semantics and mode != "A" else None
    result = _analyze(text, context=context, budget=budget, knowledge=knowledge,
                      expanded_readings=external_semantics, refinements=expanded and profile in ("D", "E"),
                      refined_plan=refined_plan, graph_search=search if mode in ("C", "D", "E") else None,
                      theme_alternatives=external_semantics and mode in ("D", "E"),
                      graph_responses=external_semantics and mode == "E" and response_refinements is not False,
                      foundation=foundation, compositional=composed, joint=joint, external_vocabulary=external_vocabulary,
                      acknowledge_independent=acknowledge_independent, compose_connectives=compose_connectives,
                      turn=turn, preserve_lexical_evidence=preserve_lexical_evidence)
    if result.status == "ABSTAIN" or not result.view.nfc:
        return result
    if external_vocabulary:
        result = _inspect_vocabulary(result, budget)
    if external_semantics:
        result = replace(result, concept_evidence=used_class_relations(result))
        try:
            associations = inspect_associations(
                result, bundled_wordnet(), expanded_mappings() if expanded else bundled_mappings(),
                budget.max_semantic_steps)
        except WordNetLimit:
            return replace(result, semantic_limited=True)
        result = replace(result, semantic_associations=associations)
        if search and (explicit_graph or result.status != "SUPPORTED" or result.graph_inferences):
            try:
                seen = observations(associations, search, reviewed_anchors() if mode != "B" else ())
            except NounLimit:
                return replace(result, graph_limited=True, graph_steps=budget.max_graph_steps,
                               graph_nodes_visited=search.visits)
            return replace(result, graph_observations=seen, graph_steps=budget.max_graph_steps - search.remaining,
                           graph_nodes_visited=search.visits)
        return result
    return result


def _inspect_vocabulary(result, budget):
    opaque = tuple((edge.start, edge.end) for edge in result.lexemes if edge.entry.kind == "OPAQUE")
    project = {(edge.start, edge.end) for edge in result.lexemes
               if edge.entry.sense_id and edge.entry.source != LEXICAL_SOURCE}
    # Preserve independent surface evidence for newly grounded forms. A
    # grounded prefix must also leave the standalone diagnostic hint visible.
    full = len(result.view.nfc)
    unresolved = result.unknown == ((0, full),) or any(
        edge.start == 0 and edge.entry.source == LEXICAL_SOURCE
        and result.unknown == ((edge.end, full),) for edge in result.lexemes)
    try:
        vocabulary, hints = inspect_vocabulary(
            result.view, bundled_vocabulary(), opaque, project,
            unresolved=result.status == "UNSUPPORTED" and unresolved,
            max_steps=budget.max_vocabulary_steps,
        )
    except VocabularyLimit:
        return replace(result, vocabulary_limited=True)
    return replace(result, vocabulary=vocabulary, vocabulary_hints=hints)


def _valid_graph_acquisition(candidate, source, inferred_ids):
    """Require the original inferred edge in the THEME slot of this parsed path."""
    focus = partial_acquisition_focus(candidate)
    if focus is None or len(candidate.graph_inferences) != 1:
        return False
    act, (frame,) = focus
    phrase = frame.argument_phrase
    inferred = tuple(edge for edge in candidate.lexical_path if edge.inference is not None)
    if len(inferred) != 1 or not phrase or phrase.head is not inferred[0]:
        return False
    noun, = inferred
    proof, = candidate.graph_inferences
    if (id(noun) not in inferred_ids or noun.inference is not proof
            or noun.evidence != proof.evidence or noun.entry.concept != frame.object
            or frame.polarity != "POSITIVE" or frame.modality != "ASSERTED"
            or tuple(part.quantity for part in phrase.parts if part.kind == "QUANTITY") != (frame.quantity,)):
        return False
    heads = tuple(edge for edge in candidate.lexical_path
                  if edge.entry.kind == "ACQUIRE" and edge.entry.status == "GROUNDED"
                  and proof.licenses(edge, frame.predicate, "THEME", frame.scope))
    if len(heads) != 1:
        return False
    head, = heads
    return (head.entry.concept == frame.concept
            and act.span[0] <= head.start < head.end <= noun.start < noun.end <= act.span[1]
            and all(edge.evidence in frame.evidence and edge.evidence == source.span(edge.start, edge.end)
                    for edge in (head, noun)))


def _arbitrate_partial_acquisition(candidates, owners, stages):
    """Compare independent readings, preserving graph proofs on their admitted owners."""
    if any(stage.limit for stage in stages):
        return "ABSTAIN", ()
    owner_ids = {id(candidate) for candidate in owners}
    selected = tuple(i for i, candidate in enumerate(candidates)
                     if id(candidate) in owner_ids
                     or (not candidate.graph_inferences
                         and not any(edge.inference for edge in candidate.lexical_path)
                         and independent_clause(candidate)))
    leaders = tuple(candidates[i] for i in selected)
    if not leaders:
        return "UNSUPPORTED", ()
    return ("PARTIAL" if independent_focus(leaders) else "AMBIGUOUS"), selected


def _graph_readings(origin, paths_by_start, lexemes, knowledge, budget, search, rejections, *, refinements, compositional,
                    pragmatic, foundation, clause_cache, progress, compose_connectives=False, preference_spans=None):
    source = origin.view
    discovered = {}
    remaining_edges = budget.max_edges - len(lexemes)
    try:
        for key, witness in infer_edges(source, lexemes, knowledge, bundled_wordnet(), expanded_mappings(),
                                        search, reviewed_anchors(), origin=origin, preference_spans=preference_spans):
            if not graph_witness_is_owned(origin, knowledge, witness):
                rejections.add("FOREIGN_GRAPH_EVIDENCE")
                continue
            if key not in discovered and len(discovered) >= remaining_edges:
                raise CapacityLimit
            discovered[key] = witness
    finally:
        # A cutoff can follow a completed hypothesis before graph paths can be parsed.
        augmented = issue_graph_edges(origin, knowledge, discovered.values())
        progress.derived_edges.update((id(edge), edge) for edge in augmented)
    if not augmented:
        return {}, (), ()
    lattice = dict(paths_by_start)
    for edge in augmented:
        lattice[edge.start] = (*lattice.get(edge.start, ()), edge)
    readings = {}
    partials = {}
    inferred_ids = {id(edge) for edge in augmented}
    clausal = compositional and bool(knowledge.semantic_concept("PURPOSE"))
    options = dict(acquisition_desire=True, modal_scopes=refinements,
                   conversation_foundation=foundation, compositional=compositional, pragmatic=pragmatic,
                   clause_cache=clause_cache, analysis_origin=origin, compose_connectives=compose_connectives)

    def registered_paths(path, *, clausal=False):
        return tuple(owner
                     for reading in parse(path, None, budget.max_composition_steps, knowledge, clausal=clausal, **options)
                     if (owner := _registered_reading(origin, reading, path, rejections)) is not None)

    for path in paths(lattice, len(source.nfc), budget.max_paths):
        if sum(edge.inference is not None for edge in path) != 1:
            continue
        parsed = registered_paths(path)
        if clausal and not any(not owner.candidate.unknown for owner in parsed):
            parsed = registered_paths(path, clausal=True)
        for owner in parsed:
            reading = owner.candidate
            if not reading.graph_inferences or not clausal and len(reading.frames) != 1:
                continue
            if reading.unknown:
                if foundation and not readings and len(partials) <= budget.max_paths:
                    if _valid_graph_acquisition(reading, source, inferred_ids):
                        key = _semantic_key(reading), path
                        if key not in partials:
                            partials[key] = owner
                            progress.record_reading(owner, new=True)
                continue
            shared_role = COUNTED_PREDICATES | {"PREFER"}
            proof_keys = tuple(proof.anchor.label if proof.anchor.predicate in shared_role else proof.synset
                               for proof in reading.graph_inferences)
            key = _semantic_key(reading), proof_keys
            if (not _remember_reading(readings, key, owner) and not _has_assessment(owner)
                    and all(proof.anchor.predicate in shared_role for proof in reading.graph_inferences)):
                readings[key].append(owner)
            if len(readings) > budget.max_paths:
                raise CapacityLimit
    if readings:
        # The new admission rule applies only when the existing complete
        # graph path offers no reading. Preserve its candidate budget.
        return readings, augmented, ()
    if len(partials) > budget.max_paths:
        raise CapacityLimit
    return readings, augmented, tuple(partials.values())


@cache
def _resource_manifest(path):
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return (manifest.get("source_id", path.parent.name),
            manifest.get("revision", manifest.get("wordnet_version", "3.0")), manifest["index_sha256"])


def _analyze(text, *, context, budget, knowledge, expanded_readings, refinements, refined_plan,
             graph_search, theme_alternatives, graph_responses, foundation, compositional, joint, external_vocabulary,
             turn, acknowledge_independent=False, compose_connectives=False, preserve_lexical_evidence=False):
    if context is not None and type(context) is not ContextCue:
        raise TypeError("invalid_context_cue")
    if type(budget) is not Budget:
        raise TypeError("invalid_budget")
    if type(knowledge) is not KnowledgeBase:
        raise TypeError("invalid_knowledge")
    pragmatic = any(row.entry.status == "GROUNDED" for row in knowledge.lexical_class("ADDRESS_PREFIX"))
    clause_cache = ClauseCache(budget.max_edges)
    source = view(text, max_chars=budget.max_chars)
    progress = SearchEvidence()
    origin = begin_analysis(source, turn, knowledge, progress=progress,
                            noun_graph=graph_search.graph if graph_search is not None else None)
    finish = partial(_result, refined_plan=refined_plan, graph_responses=graph_responses,
                     conversation_foundation=foundation, acknowledge_independent=acknowledge_independent,
                     clause_cache=clause_cache, origin=origin, compose_connectives=compose_connectives)
    lexemes = ()
    spelling = ()
    stages = []
    rejections = set()

    def incomplete(stage=None, *, graph_limited=False, domain=None, resource_evidence=(), resource_paths=()):
        mark_search_incomplete(origin)
        registrations = tuple(progress.registrations)
        sources = AnalysisSources(origin, (), diagnostic_registrations=registrations,
                                  validated_readings=tuple(progress.validated_readings),
                                  search_rejections=tuple(sorted(rejections)), resource_boundaries=resource_evidence,
                                  resource_paths=tuple(resource_paths))
        candidates = tuple(record.owner.candidate for record in registrations)
        unresolved = tuple(sorted({span for candidate in candidates for span in candidate.unknown}))
        discovered = {id(edge): edge for edge in (*lexemes, *progress.derived_edges.values())
                      if edge_is_issued(edge, source, knowledge)}
        issue = "GRAPH_CAPACITY_LIMIT" if graph_limited else "CAPACITY_LIMIT"
        result = finish(source, "ABSTAIN", tuple(discovered.values()), candidates, issues=(issue,),
                        unknown=unresolved, spelling=spelling, sources=sources)
        recovery = (*stages, stage) if stage is not None else tuple(stages)
        return replace(result, recovery=recovery, search_domain=domain, graph_limited=graph_limited,
                       graph_steps=budget.max_graph_steps - max(0, graph_search.remaining) if graph_limited else 0,
                       graph_nodes_visited=graph_search.visits if graph_limited else 0)

    if len(source.raw) > budget.max_chars or len(source.nfc) > budget.max_chars:
        return incomplete(SearchStage("EXACT", "INPUT_BUDGET", 0, 0, True))

    clausal = compositional and bool(knowledge.semantic_concept("PURPOSE"))
    nominal_layer = clausal and bool(knowledge.lexical_class("NOMINAL_PROPERTY"))
    @cache
    def recognizes_surface(start, end):
        return bundled_vocabulary().contains(source.nfc[start:end])

    parse_path = partial(parse, max_steps=budget.max_composition_steps, knowledge=knowledge,
                         acquisition_desire=expanded_readings, modal_scopes=refinements,
                         theme_alternatives=theme_alternatives, conversation_foundation=foundation,
                         compositional=compositional, pragmatic=pragmatic,
                         recognize=recognizes_surface if external_vocabulary else None, clause_cache=clause_cache,
                         analysis_origin=origin, compose_connectives=compose_connectives)
    try:
        graph, lexemes = build_lattice(source, budget.max_edges, knowledge)
    except CapacityLimit as limit:
        lexemes = limit.partial_lattice or ()
        return incomplete(SearchStage("EXACT", "LEXICAL_EDGES", 0, 0, True))

    phase, reason, attempts = "EXACT", "LEXICAL_PATHS", 0
    try:
        lexical_interiors = _lexical_only_interiors(lexemes, len(source.nfc))
        rejected_lexical_cut = False
        alternatives = {}
        incomplete_paths = []
        attachment_paths = []
        clause_paths = []
        complete = False
        motion_frontier = False
        for path in paths(graph, len(source.nfc), budget.max_paths):
            attempts += 1
            motion_frontier |= preserve_lexical_evidence and len(path) >= 4 and all(
                edge.entry.status == "GROUNDED" and edge.entry.kind == kind
                for edge, kind in zip(path[:4], ("PERSON", "MODAL", "MOTION", "VERB"), strict=True))
            for candidate in parse_path(path, context):
                owner = _registered_reading(origin, candidate, path, rejections)
                if owner is None:
                    continue
                if any(start in lexical_interiors for start, _ in candidate.unknown):
                    rejected_lexical_cut = True
                    continue
                _remember_reading(alternatives, _semantic_key(candidate), owner)
                complete |= not candidate.unknown
                if len(alternatives) > budget.max_paths:
                    raise CapacityLimit
            if not complete:
                classes = {edge.entry.kind for edge in path}
                if clausal:
                    period = any(edge.entry.kind == "PUNCTUATION" and edge.surface == "." for edge in path)
                    aspect_boundary = "ASPECT" in classes and (
                        "AFFECT" in classes or nominal_layer and ("MOVE" in classes or period))
                    classification_boundary = nominal_layer and period and "CLASSIFICATION_COPULA" in classes
                    purpose_link = any(edge.entry.kind == "LINK" and edge.entry.concept == "PURPOSE" for edge in path)
                    if aspect_boundary or classification_boundary or purpose_link:
                        clause_paths.append(path)
                if "UNKNOWN" in classes:
                    incomplete_paths.append(path)
                elif (joint and not classes & {"OPAQUE", "QUOTE"}
                      and classes & {"PHASE_PREFIX", "PHASE_SUFFIX", "STOP"} and classes & {"MANNER", "DURATION"}):
                    attachment_paths.append(path)
        stages.append(SearchStage(phase, reason, attempts, len(alternatives)))
        if not complete and attachment_paths:
            phase, reason, attempts = "ATTACHMENT", "KNOWN_PHASE_AND_ADJUNCT", 0
            progress.stage_readings = 0
            retry_count = 0
            for path in attachment_paths:
                attempts += 1
                if attempts > budget.max_reattach:
                    raise CapacityLimit
                for candidate in parse_path(path, context, reattach=True):
                    owner = _registered_reading(origin, candidate, path, rejections)
                    if owner is None or "PHASE_ATTACHMENT" not in candidate.rules or candidate.unknown:
                        continue
                    retry_count += 1
                    if retry_count > budget.max_reattach or len(alternatives) >= budget.max_paths:
                        raise CapacityLimit
                    _remember_reading(alternatives, _semantic_key(candidate), owner)
                    complete = True
            stages.append(SearchStage(phase, reason, attempts, retry_count))
        if not complete and clause_paths:
            phase, reason, attempts = "COMPOSITION", "TYPED_CLAUSE_BOUNDARY", 0
            progress.stage_readings = 0
            retry_count = 0
            for path in clause_paths:
                attempts += 1
                for candidate in parse_path(path, None, clausal=True):
                    owner = _registered_reading(origin, candidate, path, rejections)
                    if owner is None or any(start in lexical_interiors for start, _ in candidate.unknown):
                        continue
                    if _remember_reading(alternatives, _semantic_key(candidate), owner):
                        retry_count += 1
                    if len(alternatives) > budget.max_paths:
                        raise CapacityLimit
                    complete |= not candidate.unknown
            stages.append(SearchStage(phase, reason, attempts, retry_count))
        if not complete and incomplete_paths:
            phase, reason, attempts = "ORTHOGRAPHY", "UNKNOWN_SPANS", 0
            progress.stage_readings = 0
            role_spans = set()
            for owners in alternatives.values():
                reading = owners[0].candidate
                for reference in reading.references:
                    start = reference.evidence[0].nfc_span[0]
                    end = reference.evidence[-1].nfc_span[1]
                    phrase = reference.phrase
                    recognized_base = phrase and (phrase.recognized_surface or any(
                        node.recognized_surface for node in phrase.constituents))
                    if (reference.lexical_class or recognized_base
                            or external_vocabulary and recognizes_surface(start, end)):
                        role_spans.add((start, end))
            recovered, spelling, attempts = _recover(
                incomplete_paths, origin, budget, lexemes, knowledge,
                expanded_readings, refinements, foundation, compositional, joint, pragmatic, rejections,
                progress=progress, role_spans=sorted(role_spans), compose_connectives=compose_connectives)
            _merge_readings(alternatives, recovered)
            if len(alternatives) > budget.max_paths:
                raise CapacityLimit
            stages.append(SearchStage(phase, reason, attempts, len(recovered)))
    except CapacityLimit:
        if phase == "ORTHOGRAPHY":
            attempts = progress.recovery_attempts
        return incomplete(SearchStage(phase, reason, attempts, progress.stage_readings, True))

    graph_partials = ()
    if graph_search and not any(not owners[0].candidate.unknown for owners in alternatives.values()):
        progress.stage_readings = 0
        try:
            extra, observations, graph_partials = _graph_readings(
                origin, graph, lexemes, knowledge, budget, graph_search, rejections, refinements=refinements,
                compositional=compositional, pragmatic=pragmatic, foundation=foundation,
                clause_cache=clause_cache, progress=progress, compose_connectives=compose_connectives)
            _merge_readings(alternatives, extra)
            if len(alternatives) + len(graph_partials) > budget.max_paths:
                raise CapacityLimit
        except (NounLimit, CapacityLimit):
            stage = SearchStage("GRAPH", "ROLE_INFERENCE", graph_search.visits, progress.stage_readings, True)
            return incomplete(stage, graph_limited=True)
        lexemes = (*lexemes, *observations)
        stages.append(SearchStage("GRAPH", "ROLE_INFERENCE", graph_search.visits, len(extra) + len(graph_partials)))

    evidence = ()
    examined_paths = []
    domain = None
    if preserve_lexical_evidence and not alternatives and not graph_partials and (gaps := _uncovered(source, graph)):
        enumerated = attempts = completed = grammar_readings = 0
        rejection_counts = Counter()
        resource_groups = {}
        competing_edges = ()
        role_hypotheses = ["BOUNDARY_ONLY"]
        consumed = dict(boundary_steps=0, boundary_edges=0)
        records_before = len(progress.registrations)
        reason = "RESOURCE_BOUNDARIES"
        progress.stage_readings = 0
        resources = tuple(_resource_manifest(path) for path in (
            *((WORD_LIST_MANIFEST,) if external_vocabulary else ()),
            *((WORDNET_MANIFEST, NOUN_MANIFEST) if graph_search is not None else ()),
        ))

        def search_domain(frontier, semantic_groups=0):
            admitted = len(progress.registrations) - records_before
            status = ("INCOMPLETE_BUDGET_EXHAUSTED" if frontier != "EXHAUSTED"
                      else "COMPLETE_WITH_READING" if admitted else "COMPLETE_WITHOUT_READING")
            return SearchDomain(status, snapshot_authority(knowledge).graph_fingerprint, knowledge.digest, resources,
                                tuple(stages), gaps, "FULL_PATH_WITH_RESOURCE_EDGE; EXACT_COMPETITORS_PRECHECKED",
                                tuple(role_hypotheses), tuple(asdict(budget).items()),
                                (*consumed.items(), ("graph_steps", budget.max_graph_steps - graph_search.remaining)
                                 if graph_search is not None else ("graph_steps", 0)),
                                frontier, enumerated, attempts, completed, grammar_readings, admitted,
                                semantic_groups, tuple(sorted(rejection_counts.items())))

        try:
            evidence = resource_boundaries(
                source, graph, gaps, knowledge, bundled_vocabulary() if external_vocabulary else None,
                bundled_wordnet() if graph_search is not None else None,
                max_edges=budget.max_edges - len(lexemes),
                max_steps=min(budget.max_vocabulary_steps, budget.max_semantic_steps), usage=consumed)
            overlay = incorporate_boundaries(graph, evidence)
            if evidence:
                reason = "RESOURCE_PATHS"
                observed = {id(edge) for edge in evidence}
                competing_edges = tuple(edge for edges in overlay.values() for edge in edges)
                for path in paths(overlay, len(source.nfc), budget.max_paths):
                    examined_paths.append(path)
                    enumerated += 1
                    if not any(id(edge) in observed for edge in path):
                        continue
                    attempts += 1
                    reason = "RESOURCE_GRAMMAR"
                    readings = parse_path(path, context)
                    completed += 1
                    grammar_readings += len(readings)
                    significant = tuple(edge for edge in path if edge.entry.kind != "SPACE")
                    record_construction_readings(origin, knowledge, significant, readings, resource_transfer=True)
                    for reading in readings:
                        rejected = set()
                        owner = _registered_reading(origin, reading, path, rejected)
                        if owner is None:
                            rejection_counts.update("RESOURCE_ADMISSION:" + issue for issue in rejected)
                            rejections.update(rejected)
                            continue
                        key = _semantic_key(owner.candidate)
                        group = resource_groups.setdefault(key, [])
                        progress.record_reading(owner, new=not group)
                        group.append(owner)
                    reason = "RESOURCE_PATHS"
            stages.append(SearchStage("LEXICAL_EVIDENCE", "RESOURCE_BOUNDARIES", attempts, len(resource_groups)))
        except CapacityLimit as limit:
            evidence = limit.partial_lattice or evidence
            stage = SearchStage("LEXICAL_EVIDENCE", reason, attempts, len(resource_groups), True)
            role_hypotheses.append("PREFERENCE_ROLE:NOT_REACHED")
            domain = replace(search_domain(reason, len(resource_groups)), producers=(*stages, stage))
            if motion_frontier or resource_groups:
                return incomplete(stage, domain=domain, resource_evidence=evidence, resource_paths=examined_paths)
            # No reply in this domain depended on the optional overlay. Retain
            # the cutoff in diagnostics without disabling independent routing.
            stages.append(stage)
        spans = frozenset(edge.evidence.nfc_span for edge in evidence if edge.entry.arguments)
        if graph_search is not None and spans and not stages[-1].limit and any(
                edge.entry.kind == "PREFER" for edge in lexemes):
            role_hypotheses.append("PREFERENCE_ROLE:THEME")
            progress.stage_readings = 0
            previous_visits = graph_search.visits
            prior_rejections = rejections.copy()
            try:
                extra, inferred, _ = _graph_readings(
                    origin, graph, (*lexemes, *evidence), knowledge, budget, graph_search, rejections, refinements=refinements,
                    compositional=compositional, pragmatic=pragmatic, foundation=foundation,
                    clause_cache=clause_cache, progress=progress, compose_connectives=compose_connectives,
                    preference_spans=spans)
            except (NounLimit, CapacityLimit):
                rejection_counts.update("PREFERENCE_ROLE:" + issue for issue in rejections - prior_rejections)
                stage = SearchStage("GRAPH", "PREFERENCE_ROLE", graph_search.visits - previous_visits,
                                    progress.stage_readings, True)
                return incomplete(stage, graph_limited=True, resource_evidence=evidence, resource_paths=examined_paths,
                                  domain=replace(search_domain("PREFERENCE_ROLE", len(resource_groups)),
                                                 producers=(*stages, stage)))
            _merge_readings(alternatives, extra)
            rejection_counts.update("PREFERENCE_ROLE:" + issue for issue in rejections - prior_rejections)
            lexemes = (*lexemes, *inferred)
            stages.append(SearchStage("GRAPH", "PREFERENCE_ROLE", graph_search.visits - previous_visits, len(extra)))
        else:
            role_hypotheses.append("PREFERENCE_ROLE:NOT_APPLICABLE")
        if domain is None:
            domain = search_domain("EXHAUSTED", len(resource_groups.keys() | alternatives.keys()))
        transferred = tuple(group[0] for group in resource_groups.values())
        activity_partials = transferred and all(
            owner.candidate.rules == ("ACTIVITY",) and owner.candidate.unknown
            and len(owner.candidate.frames) == 1 for owner in transferred)
        if activity_partials and not alternatives and len(transferred) == 1 and (
                partial_motion_focus(transferred[0].candidate) or transferred[0].candidate.frames[0].actor is None):
            first = transferred[0].candidate
            claims = safe_partial_claims(first, competing_edges)
            projected = partial_motion_focus(first)
            projected_owners = set(resource_groups[_semantic_key(first)]) if projected else set()
            sources = AnalysisSources(origin, transferred if projected else (),
                                      tuple(tuple(group) for group in resource_groups.values()
                                            if projected and len(group) > 1),
                                      diagnostic_registrations=tuple(record for record in progress.registrations
                                                                     if record.owner not in projected_owners),
                                      resource_boundaries=evidence, resource_paths=tuple(examined_paths))
            candidates = tuple(owner.candidate for owner in transferred)
            if projected:
                result = finish(source, "PARTIAL", lexemes, candidates, first.frames, first.acts,
                                ("UNKNOWN_COMPLEMENT",), first.unknown, first.relations, spelling, (0,),
                                sources=sources, projection_owner=transferred[0], resource_claims=claims)
            else:
                result = finish(source, "PARTIAL", lexemes, candidates, issues=("UNRESOLVED_PROJECTION",),
                                sources=sources, resource_claims=())
            return replace(result, recovery=tuple(stages), search_domain=domain)

    representatives = tuple(owners[0] for owners in alternatives.values())
    equivalent_groups = tuple(tuple(owners) for owners in alternatives.values() if len(owners) > 1)
    overlay_owners = {owner for group in resource_groups.values() for owner in group} if domain else set()
    sources = AnalysisSources(origin, (*representatives, *graph_partials), equivalent_groups,
                              resource_boundaries=evidence, resource_paths=tuple(examined_paths),
                              diagnostic_registrations=tuple(record for record in progress.registrations
                                                             if record.owner in overlay_owners))
    if graph_partials:
        candidates = tuple(owner.candidate for owner in sources.owners)
        status, indices = _arbitrate_partial_acquisition(candidates, tuple(owner.candidate for owner in graph_partials), stages)
        if status == "ABSTAIN":
            return incomplete()
        leaders = tuple(candidates[i] for i in indices)
        selected = tuple(range(len(leaders)))
        if status == "AMBIGUOUS":
            return replace(finish(source, status, lexemes, leaders, acts=_common(leaders, "acts"),
                                  issues=("AMBIGUOUS_PARSE",), unknown=_common(leaders, "unknown"),
                                  relations=_common(leaders, "relations"), spelling=spelling,
                                  selected_indices=selected, sources=sources), recovery=tuple(stages))
        if len(leaders) == 1:
            winner, = leaders
            return replace(finish(source, status, lexemes, leaders, winner.frames, winner.acts,
                                  ("UNRESOLVED_ARGUMENT",), winner.unknown, winner.relations, spelling, selected,
                                  sources=sources),
                           graph_inferences=winner.graph_inferences, recovery=tuple(stages))
        _, focus_frames = independent_focus(leaders)
        # Keep proof-bearing Frames on their original candidates. Publish only
        # the common focus and any literally shared Frames from the fragment.
        shared = _common(leaders, "frames")
        focus, = focus_frames
        if focus not in shared:
            alternatives_in_focus = tuple(partial_acquisition_focus(item)[1][0] for item in leaders)
            evidence = tuple(piece for piece in focus.evidence
                             if all(piece in frame.evidence for frame in alternatives_in_focus))
            shared = (*shared, replace(focus, evidence=evidence, argument_phrase=None))
        return replace(finish(source, status, lexemes, leaders, shared, _common(leaders, "acts"),
                              ("COMPETING_CONSTITUENTS",), _common(leaders, "unknown") or leaders[0].unknown,
                              _common(leaders, "relations"), spelling, selected, sources=sources), recovery=tuple(stages))

    if not alternatives:
        unknown = _uncovered(source, graph)
        issue = "UNKNOWN_OR_OPAQUE_SPAN" if unknown else "UNSUPPORTED_CONSTRUCTION"
        issues = (issue, "LEXICAL_ONLY_CONSTRUCTION") if rejected_lexical_cut else (issue,)
        result = finish(source, "UNSUPPORTED", lexemes, issues=(*issues, *sorted(rejections)),
                        unknown=unknown, spelling=spelling)
        diagnostics = {}

        def retain_clause(path, span, cue, reading):
            if any(start in lexical_interiors for start, _ in reading.unknown):
                return
            evidence = tuple(source.span(start, end) for start, end in reading.unknown)
            record = ClauseDiagnostic(source.span(*span), cue, reading.frames, reading.acts, evidence, path)
            if record not in diagnostics and len(diagnostics) >= budget.max_paths:
                raise CapacityLimit
            diagnostics.setdefault(record, None)

        if foundation and compositional and unknown and any(
                edge.entry.kind == "PUNCTUATION" and edge.surface == "." for edge in lexemes):
            # Run only on exact input paths, after ordinary analysis and planning.
            # No diagnostic reading enters registration or SourceSelection.
            try:
                for path in incomplete_paths:
                    if all(edge_is_issued(edge, source, knowledge) for edge in path):
                        parse_path(path, None, inspect_clauses=partial(retain_clause, path))
            except CapacityLimit:
                pass
        trace_sources = result._sources
        if evidence and trace_sources is not None:
            trace_sources = replace(trace_sources, resource_boundaries=evidence, resource_paths=tuple(examined_paths))
        return replace(result, recovery=tuple(stages), clause_diagnostics=tuple(diagnostics), search_domain=domain,
                       _sources=trace_sources or (sources if diagnostics or evidence else None))
    candidates = tuple(owner.candidate for owner in sources.owners)
    rank = lambda item: sum(end - start for start, end in item.unknown)
    best = min(map(rank, candidates))
    selected = tuple(i for i, item in enumerate(candidates) if rank(item) == best)
    leaders = tuple(candidates[i] for i in selected)
    if len(leaders) > 1:
        if _shared_partial(leaders):
            projected = leaders[0]
            return replace(finish(source, "PARTIAL", lexemes, candidates, projected.frames, projected.acts,
                                  ("COMPETING_CONSTITUENTS",), projected.unknown, projected.relations, spelling, selected,
                                  sources=sources, projection_owner=sources.registered_owner(projected)),
                           recovery=tuple(stages))
        if joint:
            spelling = tuple(replace(item, decision="COMPETING", reason="UNRESOLVED_ALTERNATIVE")
                             if item.decision == "ACCEPTED" else item for item in spelling)
        frames = () if any(leader.graph_inferences for leader in leaders) else _common(leaders, "frames")
        return replace(finish(source, "AMBIGUOUS", lexemes, candidates, frames,
                       _common(leaders, "acts"), ("AMBIGUOUS_PARSE",), _common(leaders, "unknown"),
                       spelling=spelling, selected_indices=selected, sources=sources), recovery=tuple(stages))
    winner, = leaders
    status = "PARTIAL" if winner.unknown else "SUPPORTED"
    issues = ()
    if winner.unknown:
        kind = ("UNRESOLVED_SCOPE" if any(frame.scope == "UNRESOLVED" for frame in winner.frames)
                else "UNRESOLVED_ARGUMENT" if winner.references
                else "UNKNOWN_MODIFIER" if all(frame.predicate == "FEEL" for frame in winner.frames)
                else "UNKNOWN_COMPLEMENT")
        issues = (kind,)
    return replace(finish(source, status, lexemes, candidates, winner.frames, winner.acts,
                          issues, winner.unknown, winner.relations, spelling, selected, sources=sources,
                          projection_owner=sources.registered_owner(winner) if winner.unknown else None),
                   graph_inferences=sources.graph_proofs(winner), recovery=tuple(stages), search_domain=domain)
