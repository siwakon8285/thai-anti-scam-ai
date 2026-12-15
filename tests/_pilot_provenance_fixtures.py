"""Use the exact producer-owned projection when testing the Planner directly."""

from unittest.mock import patch

import experiments.thai_pilot as pilot

from experiments.thai_pilot import grammar
from experiments.thai_pilot.knowledge_r17 import foundation_knowledge
from experiments.thai_pilot.lexicon import build_lattice, edge_is_issued, paths
from experiments.thai_pilot.planner import plan
from experiments.thai_pilot.source_binding import owner_invocation


def owned_projection(analysis):
    sources = analysis._sources
    if sources is None:
        raise AssertionError("The Analyzer supplied no source authority")
    selected = tuple(analysis.candidates[index] for index in analysis.selected_indices)
    projection_owner = sources.owner_of_projection(analysis.frames) if analysis.status == "PARTIAL" else None
    selection = sources.select(selected, projection_owner=projection_owner)
    admitted = selection.admitted_owners(analysis.view)
    if not selected or len(admitted) != len(selected) or any(
        owner.candidate is not candidate for owner, candidate in zip(admitted, selected)
    ):
        raise AssertionError("The Analyzer's selected candidates must retain their admission")
    for owner in admitted:
        assert_issued_path(owner, origin=sources.origin, source=analysis.view)
    return selected, selection


def assert_issued_path(owner, *, origin, source):
    invocation = owner_invocation(owner)
    if invocation is None or owner.origin is not origin or origin.view is not source:
        raise AssertionError("Candidate owner has no authority for this Analysis and TextView")
    if not all(edge_is_issued(edge, source, invocation.snapshot) for edge in owner.candidate.lexical_path):
        raise AssertionError("Candidate path contains an edge from a different issuer")


def accepted_proof(admission):
    if admission.reason != "ACCEPTED" or admission.proof is None:
        raise AssertionError(f"Expected a B1 proof, got {admission.reason}")
    return admission.proof


def plan_owned(analysis, **options):
    selected, selection = owned_projection(analysis)
    return plan(analysis.view, analysis.status, selected, analysis.frames, analysis.acts, analysis.unknown,
                analysis.relations, _selection=selection, **options)


def reissued_peer(owner):
    """Parse a separately issued, equal path against the owner's original snapshot."""
    origin = owner.origin
    snapshot = owner_invocation(owner).snapshot
    budget = pilot.Budget()
    lattice, _ = build_lattice(origin.view, budget.max_edges, snapshot)
    path, = (path for path in paths(lattice, len(origin.view.nfc), budget.max_paths)
             if path == owner.candidate.lexical_path)
    reading, = (reading for reading in grammar.parse(
        path, None, budget.max_composition_steps, snapshot, conversation_foundation=True,
        compositional=True, clausal=bool(owner.candidate.relations), pragmatic=True, analysis_origin=origin,
    ) if reading.frames == owner.candidate.frames and reading.acts == owner.candidate.acts)
    rejections = set()
    peer = pilot._registered_reading(origin, reading, path, rejections)
    if peer is None or peer is owner or owner_invocation(peer).snapshot is not snapshot:
        raise AssertionError(f"Could not register an independent peer: {sorted(rejections)}")
    assert_issued_path(peer, origin=origin, source=origin.view)
    return peer


def analyze_equal_paths(raw, *, matches, reverse=False, knowledge=None, **options):
    """Offer two equivalent producer paths within one Analyzer invocation."""
    budget = options.get("budget", pilot.Budget())
    issued = []

    def duplicate_paths(source, max_edges, snapshot):
        lattice, lexemes = build_lattice(source, max_edges, snapshot)
        peer_lattice, _ = build_lattice(source, max_edges, snapshot)
        first, = (path for path in paths(lattice, len(source.nfc), budget.max_paths) if matches(path))
        second, = (path for path in paths(peer_lattice, len(source.nfc), budget.max_paths) if matches(path))
        if first != second or any(a is b for a, b in zip(first, second, strict=True)):
            raise AssertionError("The fixture needs equal paths with distinct evidence owners")
        if not all(edge_is_issued(edge, source, snapshot) for path in (first, second) for edge in path):
            raise AssertionError("Both paths must come from the invocation's lexical issuer")
        issued.extend((second, first) if reverse else (first, second))
        return lattice, lexemes

    with (patch.object(pilot, "build_lattice", side_effect=duplicate_paths),
          patch.object(pilot, "paths", side_effect=lambda *_: iter(issued))):
        return pilot.analyze(raw, graph_profile="A", knowledge=knowledge or foundation_knowledge(), **options)


def offer_owned_readings(analysis, *records, path=None):
    """Replay a producer path and vary only the Grammar records it carries."""
    (candidate,), selection = owned_projection(analysis)
    owner, = selection.admitted_owners(analysis.view)
    snapshot = owner_invocation(owner).snapshot
    path = candidate.lexical_path if path is None else path
    with (patch.object(pilot, "view", return_value=analysis.view),
          patch.object(pilot, "paths", return_value=(path,)),
          patch.object(pilot, "parse", return_value=records)):
        return pilot.analyze(analysis.view.raw, knowledge=snapshot, graph_profile="A",
                             conversation_foundation=True)
