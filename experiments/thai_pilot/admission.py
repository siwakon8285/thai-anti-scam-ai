"""Typed, in-memory results for validating and publishing a Pilot claim."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Check:
    status: str
    witness: object | None = None
    reason: str | None = None
    at: str | None = None
    required: str | None = None
    blocked_by: str | None = None
    route_reason: str | None = None

    @classmethod
    def accepted(cls, witness):
        return cls("ACCEPTED", witness=witness)

    @classmethod
    def rejected(cls, reason, at):
        return cls("REJECTED", reason=reason, at=at)

    @classmethod
    def missing(cls, required, at):
        return cls("MISSING", required=required, at=at)

    @classmethod
    def waiting(cls, dependency):
        return cls("NOT_EVALUATED", blocked_by=dependency)

    @classmethod
    def inapplicable(cls, route):
        return cls("NOT_APPLICABLE", route_reason=route)


@dataclass(frozen=True, slots=True)
class SnapshotEnvelope:
    snapshot: object
    owner: object
    origin: object
    resource_digest: str
    graph_fingerprint: str
    snapshot_identity: object


@dataclass(frozen=True, slots=True)
class RoleCheck:
    claim_key: object
    result: Check


@dataclass(frozen=True, slots=True)
class RoleReport:
    checks: tuple[RoleCheck, ...]
    dependency: Check


@dataclass(frozen=True, slots=True)
class AdmissionReport:
    phase: str
    subject: object
    provenance: Check
    S: Check
    R: RoleReport
    B: Check
    C: Check


@dataclass(frozen=True, slots=True)
class PublicationGrant:
    owner: object
    frame: object
    origin: object
    basis: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PublicationDecision:
    analysis_verdict: str
    selected_projection: object
    claim_dependencies: tuple[str, ...]
    report_refs: tuple[AdmissionReport, ...]
    result: Check
