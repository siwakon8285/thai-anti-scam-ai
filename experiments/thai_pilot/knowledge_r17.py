"""Cached project knowledge snapshots for Pilot capability profiles."""

from pathlib import Path
from functools import lru_cache
from threading import Lock

from .knowledge import _build_snapshot, read_resource
from .knowledge_r15 import attach_project_graph, grounded_knowledge

LEXICAL = Path(__file__).with_name("semantic_r17.jsonl")
COMPOSITIONAL = LEXICAL.with_name("semantic_r19.jsonl")

VARIATION = LEXICAL.with_name("variation_r20.jsonl")
PRAGMATIC = LEXICAL.with_name("pragmatic_r21.jsonl")
COMPOSITION_R23 = LEXICAL.with_name("semantic_r23.jsonl")
COMPOSITION_R24 = LEXICAL.with_name("semantic_r24.jsonl")
COMPOSITION_R25 = LEXICAL.with_name("semantic_r25.jsonl")
COMPOSITION_R28 = LEXICAL.with_name("semantic_r28.jsonl")
COMPOSITION_R29 = LEXICAL.with_name("semantic_r29.jsonl")
COMPOSITION_R30 = LEXICAL.with_name("semantic_r30.jsonl")
COPULA = LEXICAL.with_name("copula.jsonl")

_snapshot = None
_compositional = None
_joint = None
_pragmatic = None
_robust = None
_response = None
_hierarchical = None
_flexible = None
_foundation = None
_copula = None
_lock = Lock()


def conversation_knowledge():
    global _snapshot
    if _snapshot is None:
        base = grounded_knowledge()
        with _lock:
            if _snapshot is None:
                with LEXICAL.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _snapshot = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _snapshot


def compositional_knowledge():
    global _compositional
    if _compositional is None:
        base = conversation_knowledge()
        with _lock:
            if _compositional is None:
                with COMPOSITIONAL.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _compositional = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _compositional


def joint_knowledge():
    global _joint
    if _joint is None:
        base = compositional_knowledge()
        with _lock:
            if _joint is None:
                with VARIATION.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _joint = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _joint

def pragmatic_knowledge():
    global _pragmatic
    if _pragmatic is None:
        base = joint_knowledge()
        with _lock:
            if _pragmatic is None:
                with PRAGMATIC.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _pragmatic = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _pragmatic


def robust_knowledge():
    global _robust
    if _robust is None:
        base = pragmatic_knowledge()
        with _lock:
            if _robust is None:
                with COMPOSITION_R23.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _robust = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _robust


def response_knowledge():
    global _response
    if _response is None:
        base = robust_knowledge()
        with _lock:
            if _response is None:
                with COMPOSITION_R24.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _response = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _response


def hierarchical_knowledge():
    global _hierarchical
    if _hierarchical is None:
        base = response_knowledge()
        with _lock:
            if _hierarchical is None:
                with COMPOSITION_R25.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _hierarchical = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _hierarchical


def flexible_knowledge():
    global _flexible
    if _flexible is None:
        base = hierarchical_knowledge()
        with _lock:
            if _flexible is None:
                with COMPOSITION_R28.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _flexible = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _flexible


def foundation_knowledge():
    global _foundation
    if _foundation is None:
        base = flexible_knowledge()
        with _lock:
            if _foundation is None:
                additions = []
                for path in (COMPOSITION_R29, COMPOSITION_R30):
                    with path.open(encoding="utf-8") as stream:
                        additions.append(read_resource(stream))
                _foundation = attach_project_graph(_build_snapshot((*base.resources, *additions)))
    return _foundation


def copula_knowledge():
    """Extend the current Pilot without changing the pinned foundation snapshot."""
    global _copula
    if _copula is None:
        base = foundation_knowledge()
        with _lock:
            if _copula is None:
                with COPULA.open(encoding="utf-8") as stream:
                    addition = read_resource(stream)
                _copula = attach_project_graph(_build_snapshot((*base.resources, addition)))
    return _copula


@lru_cache(maxsize=1)
def _everyday_resource():
    with LEXICAL.with_name("everyday.jsonl").open(encoding="utf-8") as stream:
        return read_resource(stream)


@lru_cache(maxsize=4)
def everyday_knowledge(addition=None):
    """Compile the Track B event profile with an optional compatible resource."""
    resources = (*copula_knowledge().resources, _everyday_resource())
    if addition is not None:
        resources = (*resources, addition)
    return attach_project_graph(_build_snapshot(resources))
