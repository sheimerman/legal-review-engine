"""Structured data model for the deterministic liability policy engine (Increment 1A).

This module defines typed, immutable data structures and their *structural*
validation only. It contains no policy evaluation, approval routing, AI
interpretation, document retrieval, financial normalization or quantification
derivation.

Structural validation distinguishes three situations:

1. A malformed structured input: raises ``StructuralValidationError``.
2. A valid representation of an indeterminate or conflicting assessment:
   accepted, with ``AssessmentStatus.INDETERMINATE`` or
   ``AssessmentStatus.CONFLICTING_EVIDENCE`` and a required reason.
3. A valid representation of an understood but unsupported structure:
   accepted, using an ``OTHER`` value or a ``COMBINED`` cap structure, plus
   the original contractual language.

Cases 2 and 3 are deliberately representable so that later policy evaluation
can route them. Being representable says nothing about whether they can be
cleared. See ``docs/data-model.md`` for the data dictionary.

Every collection field is a tuple, and every structure is frozen, so a record
cannot be changed after construction. Reviewers add interpretations and new
evidence as separate records; the original assessment is never modified.

The prototype does not authenticate reviewers or grant legal approval.
Reviewer identities and authorities are simulated structured inputs.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------


class StructuralValidationError(ValueError):
    """Raised when a structured input is malformed.

    ``issues`` lists every structural problem found, not only the first.
    """

    def __init__(self, structure: str, issues: list[str]) -> None:
        self.structure = structure
        self.issues = tuple(issues)
        super().__init__(f"Invalid {structure}: " + "; ".join(issues))


# ---------------------------------------------------------------------------
# Enumerations (vocabulary only; no policy meaning is attached here)
# ---------------------------------------------------------------------------


class Party(StrEnum):
    OUR_COMPANY = "our_company"
    CUSTOMER = "customer"


class ContractType(StrEnum):
    MSA = "msa"
    ORDER_FORM = "order_form"


class LiabilityCategory(StrEnum):
    GENERAL = "general"
    # Vocabulary for future extension (Increment 4). Not evaluated in Increment 1,
    # and not accepted in a ContractAssessment's general-liability slots.
    CONFIDENTIALITY = "confidentiality"


class CapStructure(StrEnum):
    AGGREGATE = "aggregate"
    PER_CLAIM = "per_claim"
    # Per-claim and aggregate limits together. Understood but unsupported for
    # automated evaluation in Increment 1; original language required.
    COMBINED = "combined"


class CapCalculationMethod(StrEnum):
    FEE_BASED = "fee_based"
    FIXED_AMOUNT = "fixed_amount"
    UNLIMITED = "unlimited"
    # Understood but not representable by the values above; original language required.
    OTHER = "other"


class FeeBasis(StrEnum):
    PAID = "paid"
    PAYABLE = "payable"
    PAID_OR_PAYABLE = "paid_or_payable"
    OTHER = "other"


class ReferencePeriod(StrEnum):
    # A specified number of months immediately preceding the reference event (REC-21).
    MONTHS_PRECEDING_REFERENCE_EVENT = "months_preceding_reference_event"
    ENTIRE_CONTRACT_TERM = "entire_contract_term"
    OTHER = "other"


class ReferenceEvent(StrEnum):
    EVENT_GIVING_RISE_TO_CLAIM = "event_giving_rise_to_claim"
    OTHER = "other"


class AggregateCeilingStatus(StrEnum):
    """Whether a per-claim structure has a separate aggregate ceiling."""

    PRESENT = "present"
    CONFIRMED_ABSENT = "confirmed_absent"
    UNDETERMINED = "undetermined"


class AssessmentStatus(StrEnum):
    """Evidence-grounded assessment status (ADR-007; ADR-009 amendment 1)."""

    DETERMINATE = "determinate"
    INDETERMINATE = "indeterminate"
    CONFLICTING_EVIDENCE = "conflicting_evidence"


class MutualityClassification(StrEnum):
    MUTUAL = "mutual"
    ASYMMETRIC_FAVORING_OUR_COMPANY = "asymmetric_favoring_our_company"
    ASYMMETRIC_FAVORING_CUSTOMER = "asymmetric_favoring_customer"
    INDETERMINATE = "indeterminate"


class LegalAuthority(StrEnum):
    """Simulated legal roles from the requirements baseline. Not real people."""

    COMMERCIAL_LEGAL_COUNSEL = "commercial_legal_counsel"
    SENIOR_LEGAL_COUNSEL = "senior_legal_counsel"
    GENERAL_COUNSEL = "general_counsel"


class RequiredAction(StrEnum):
    """What a finding asks of a human. Interpretation, approval and evidence are distinct."""

    NO_ACTION = "no_action"
    APPROVAL = "approval"
    INTERPRETATION = "interpretation"
    ADDITIONAL_EVIDENCE = "additional_evidence"
    # The baseline and reconciliation use "review" (e.g. MU-05, UP-01, REC-08 to REC-10,
    # REC-23) without saying whether it means interpretation or approval.
    LEGAL_REVIEW = "legal_review"


class ResolutionStatus(StrEnum):
    OPEN = "open"
    RESOLVED = "resolved"
    NO_ACTION_REQUIRED = "no_action_required"


class QuantificationStatus(StrEnum):
    """Status of a party's *aggregate monetary* liability ceiling.

    Knowing the contractual fee period is not quantification: a 12-month
    fee-based cap is ``NOT_YET_QUANTIFIED`` until a monetary amount is established.
    """

    QUANTIFIED = "quantified"
    NOT_YET_QUANTIFIED = "not_yet_quantified"
    UNBOUNDED = "unbounded"
    INDETERMINATE = "indeterminate"


class NegotiationStatus(StrEnum):
    MAY_CONTINUE = "may_continue"
    # Reserved for critical hold, which is deferred until its triggers are defined (REC-19).
    RESTRICTED = "restricted"


class ExecutionClearance(StrEnum):
    """Simulated output (ADR-005 amendment 1). A liability review never clears the
    entire agreement (REC-20), so the positive value is deliberately narrow."""

    BLOCKED = "blocked"
    NOT_BLOCKED_BY_THIS_REVIEW = "not_blocked_by_this_review"


class InterpretationSubject(StrEnum):
    MUTUALITY = "mutuality"
    AGGREGATE_CEILING = "aggregate_ceiling"


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

# Checks identifier *format* only. Membership in the baseline's 72 requirements is
# not verified here; that needs a versioned registry (policy engine requirement PE-01).
_REQUIREMENT_ID_FORMAT = re.compile(r"^(AG|MU|CF|CL|GR|OF|EV|WF|AU|QL|UP)-\d{2}$")
_RECONCILIATION_ID_FORMAT = re.compile(r"^REC-\d{2}$")  # membership checked in src/policy.py
_CURRENCY_CODE = re.compile(r"^[A-Z]{3}$")


def _has_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _require_text(issues: list[str], name: str, value: object) -> None:
    if not _has_text(value):
        issues.append(f"{name} is required and must be a non-empty string")


def _check_optional_text(issues: list[str], name: str, value: object) -> None:
    if value is not None and not _has_text(value):
        issues.append(f"{name} must be a non-empty string when supplied")


def _require_enum(issues: list[str], name: str, value: object, enum: type[StrEnum],
                  *, optional: bool = False) -> None:
    if value is None and optional:
        return
    if not isinstance(value, enum):
        issues.append(f"{name} must be a {enum.__name__}")


def _check_decimal(issues: list[str], name: str, value: object) -> None:
    """Optional Decimal that, if present, is finite and nonnegative.

    Zero is structurally valid; any policy treatment of zero is not defined here.
    """
    if value is None:
        return
    if not isinstance(value, Decimal):
        issues.append(f"{name} must be a Decimal")
    elif not value.is_finite():
        issues.append(f"{name} must be finite")
    elif value < 0:
        issues.append(f"{name} must be nonnegative")


def _check_currency(issues: list[str], value: object) -> None:
    if value is not None and not (isinstance(value, str) and _CURRENCY_CODE.match(value)):
        issues.append("currency must be a three-letter uppercase code")


def _check_items(issues: list[str], name: str, value: object, item_type: type,
                 *, min_items: int = 0) -> bool:
    """Require an immutable tuple whose items are all ``item_type``. Returns True if valid."""
    if not isinstance(value, tuple):
        issues.append(f"{name} must be a tuple, not {type(value).__name__}")
        return False
    if not all(isinstance(item, item_type) for item in value):
        issues.append(f"{name} must contain only {item_type.__name__} items")
        return False
    if len(value) < min_items:
        issues.append(f"{name} must contain at least {min_items} item(s)")
        return False
    return True


def _check_text_items(issues: list[str], name: str, value: object,
                      *, min_items: int = 0) -> bool:
    if not _check_items(issues, name, value, str, min_items=min_items):
        return False
    if not all(item.strip() for item in value):  # type: ignore[union-attr]
        issues.append(f"{name} must not contain empty strings")
        return False
    return True


def _raise_if(structure: str, issues: list[str]) -> None:
    if issues:
        raise StructuralValidationError(structure, issues)


# ---------------------------------------------------------------------------
# Supporting structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True, kw_only=True)
class EvidenceReference:
    """A pointer to supporting contractual text."""

    document_id: str
    document_version: str
    locator: str  # e.g. "Section 9.2"
    quoted_text: str

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "document_id", self.document_id)
        _require_text(issues, "document_version", self.document_version)
        _require_text(issues, "locator", self.locator)
        _require_text(issues, "quoted_text", self.quoted_text)
        _raise_if("EvidenceReference", issues)


@dataclass(frozen=True, slots=True, kw_only=True)
class SimulatedReviewer:
    """A simulated reviewer identity. The prototype does not authenticate anyone."""

    reviewer_id: str
    authority: LegalAuthority

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "reviewer_id", self.reviewer_id)
        _require_enum(issues, "authority", self.authority, LegalAuthority)
        _raise_if("SimulatedReviewer", issues)


_SUBJECT_CLASSIFICATION_TYPES: dict[InterpretationSubject, type[StrEnum]] = {
    InterpretationSubject.MUTUALITY: MutualityClassification,
    InterpretationSubject.AGGREGATE_CEILING: AggregateCeilingStatus,
}


@dataclass(frozen=True, slots=True, kw_only=True)
class HumanConfirmedInterpretation:
    """An authorized human's classification, kept separate from the original assessment (ADR-013).

    ``evidence`` may reuse EvidenceReferences already cited in the original
    assessment or introduce new ones; newly discovered evidence is not required.

    Recording an interpretation is contractual interpretation only. It is not an
    acceptance of the resulting risk and not an approval (REC-06).
    """

    interpretation_id: str
    subject: InterpretationSubject
    classification: MutualityClassification | AggregateCeilingStatus
    party: Party | None = None  # required for party-specific subjects
    evidence: tuple[EvidenceReference, ...]
    rationale: str
    reviewer: SimulatedReviewer

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "interpretation_id", self.interpretation_id)
        _require_enum(issues, "subject", self.subject, InterpretationSubject)
        _require_enum(issues, "party", self.party, Party, optional=True)
        _require_text(issues, "rationale", self.rationale)
        if not isinstance(self.reviewer, SimulatedReviewer):
            issues.append("reviewer must be a SimulatedReviewer")
        _check_items(issues, "evidence", self.evidence, EvidenceReference, min_items=1)
        expected = (_SUBJECT_CLASSIFICATION_TYPES.get(self.subject)
                    if isinstance(self.subject, InterpretationSubject) else None)
        if expected is not None and not isinstance(self.classification, expected):
            issues.append(f"classification for {self.subject} must be a {expected.__name__}")
        if self.subject is InterpretationSubject.AGGREGATE_CEILING and self.party is None:
            issues.append("party is required for an aggregate_ceiling interpretation")
        elif self.subject is InterpretationSubject.MUTUALITY and self.party is not None:
            issues.append("party must be omitted for a mutuality interpretation")
        _raise_if("HumanConfirmedInterpretation", issues)


@dataclass(frozen=True, slots=True, kw_only=True)
class OutstandingDependency:
    description: str
    finding_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "description", self.description)
        _check_text_items(issues, "finding_ids", self.finding_ids)
        _raise_if("OutstandingDependency", issues)


# ---------------------------------------------------------------------------
# LiabilityLimitation
# ---------------------------------------------------------------------------

_FEE_ATTRIBUTES = ("fee_period_months", "fee_basis", "reference_period", "reference_event")
_FIXED_ATTRIBUTES = ("fixed_amount", "currency")


@dataclass(frozen=True, slots=True, kw_only=True)
class LiabilityLimitation:
    """One party's liability limitation, as structured input.

    Calculation attributes are only *required* when the assessment is
    determinate. Indeterminate and conflicting assessments may leave them unset.
    The contractual fee period is preserved as stated; it is not converted into
    a monetary amount here.
    """

    liable_party: Party
    liability_category: LiabilityCategory
    assessment_status: AssessmentStatus
    assessment_reason: str | None = None
    cap_structure: CapStructure | None = None
    calculation_method: CapCalculationMethod | None = None
    fee_period_months: Decimal | None = None
    fee_basis: FeeBasis | None = None
    reference_period: ReferencePeriod | None = None
    reference_event: ReferenceEvent | None = None
    fixed_amount: Decimal | None = None
    currency: str | None = None
    aggregate_ceiling_status: AggregateCeilingStatus | None = None
    contractual_language: str | None = None  # exact original language
    evidence: tuple[EvidenceReference, ...] = ()
    evidence_unavailable_reason: str | None = None

    def __post_init__(self) -> None:
        issues: list[str] = []

        _require_enum(issues, "liable_party", self.liable_party, Party)
        _require_enum(issues, "liability_category", self.liability_category, LiabilityCategory)
        _require_enum(issues, "assessment_status", self.assessment_status, AssessmentStatus)
        _require_enum(issues, "cap_structure", self.cap_structure, CapStructure, optional=True)
        _require_enum(issues, "calculation_method", self.calculation_method,
                      CapCalculationMethod, optional=True)
        _require_enum(issues, "fee_basis", self.fee_basis, FeeBasis, optional=True)
        _require_enum(issues, "reference_period", self.reference_period,
                      ReferencePeriod, optional=True)
        _require_enum(issues, "reference_event", self.reference_event,
                      ReferenceEvent, optional=True)
        _require_enum(issues, "aggregate_ceiling_status", self.aggregate_ceiling_status,
                      AggregateCeilingStatus, optional=True)
        _check_decimal(issues, "fee_period_months", self.fee_period_months)
        _check_decimal(issues, "fixed_amount", self.fixed_amount)
        _check_currency(issues, self.currency)
        _check_optional_text(issues, "assessment_reason", self.assessment_reason)
        _check_optional_text(issues, "contractual_language", self.contractual_language)
        _check_optional_text(issues, "evidence_unavailable_reason",
                             self.evidence_unavailable_reason)

        status = self.assessment_status
        if status in (AssessmentStatus.INDETERMINATE, AssessmentStatus.CONFLICTING_EVIDENCE):
            if not _has_text(self.assessment_reason):
                issues.append(f"assessment_reason is required when assessment_status is {status}")

        self._validate_evidence(issues)

        # Original language for understood-but-unsupported values.
        other_fields = [
            name for name in ("calculation_method", "fee_basis",
                              "reference_period", "reference_event")
            if isinstance(getattr(self, name), StrEnum) and getattr(self, name).value == "other"
        ]
        if other_fields and not _has_text(self.contractual_language):
            issues.append("contractual_language is required when "
                          + ", ".join(other_fields) + " is OTHER")

        if self.cap_structure is CapStructure.COMBINED:
            self._validate_combined(issues)
        else:
            self._validate_calculation(issues)
        self._validate_aggregate_ceiling(issues)
        _raise_if("LiabilityLimitation", issues)

    def _validate_evidence(self, issues: list[str]) -> None:
        if not _check_items(issues, "evidence", self.evidence, EvidenceReference):
            return
        if self.evidence:
            return
        status = self.assessment_status
        if status is AssessmentStatus.DETERMINATE:
            issues.append("a determinate assessment requires supporting contractual evidence")
        elif status is AssessmentStatus.CONFLICTING_EVIDENCE:
            issues.append("a conflicting_evidence assessment requires evidence documenting "
                          "the conflict")
        elif not _has_text(self.evidence_unavailable_reason):
            issues.append("an indeterminate assessment requires evidence or "
                          "evidence_unavailable_reason")

    def _set(self, names: tuple[str, ...]) -> list[str]:
        return [n for n in names if getattr(self, n) is not None]

    def _missing(self, names: tuple[str, ...]) -> list[str]:
        return [n for n in names if getattr(self, n) is None]

    def _validate_combined(self, issues: list[str]) -> None:
        """Combined per-claim and aggregate caps: understood, unsupported in Increment 1.

        A single set of calculation attributes cannot represent both limits, so
        they are kept only as original contractual language.
        """
        if not _has_text(self.contractual_language):
            issues.append("contractual_language is required for a combined cap structure")
        if self.calculation_method not in (None, CapCalculationMethod.OTHER):
            issues.append("calculation_method must be omitted or OTHER for a combined "
                          "cap structure")
        populated = self._set(_FEE_ATTRIBUTES + _FIXED_ATTRIBUTES)
        if populated:
            issues.append("a combined cap structure cannot be represented by a single set of "
                          "calculation attributes; omit: " + ", ".join(populated))

    def _validate_calculation(self, issues: list[str]) -> None:
        method = self.calculation_method
        determinate = self.assessment_status is AssessmentStatus.DETERMINATE

        if method is None:
            if determinate:
                issues.append("calculation_method is required when assessment_status "
                              "is determinate")
            return

        if method is CapCalculationMethod.UNLIMITED:
            inapplicable = self._set(_FEE_ATTRIBUTES + _FIXED_ATTRIBUTES
                                     + ("cap_structure", "aggregate_ceiling_status"))
            if inapplicable:
                issues.append("attributes not applicable to unlimited liability: "
                              + ", ".join(inapplicable))
            return

        if method is CapCalculationMethod.FEE_BASED:
            if self._set(_FIXED_ATTRIBUTES):
                issues.append("fixed_amount and currency must be omitted for a fee-based cap")
            if determinate:
                required = ["fee_basis", "reference_period"]
                # Entire-contract-term caps need no month count or reference event.
                if self.reference_period is ReferencePeriod.MONTHS_PRECEDING_REFERENCE_EVENT:
                    required += ["fee_period_months", "reference_event"]
                missing = self._missing(tuple(required))
                if missing:
                    issues.append("determinate fee-based cap is missing: " + ", ".join(missing))

        elif method is CapCalculationMethod.FIXED_AMOUNT:
            if self._set(_FEE_ATTRIBUTES):
                issues.append("fee attributes must be omitted for a fixed-amount cap")
            if determinate:
                missing = self._missing(_FIXED_ATTRIBUTES)
                if missing:
                    issues.append("determinate fixed-amount cap is missing: "
                                  + ", ".join(missing))

        elif self.fixed_amount is not None and self.currency is None:
            # OTHER: the structure is preserved through contractual_language.
            issues.append("currency is required when fixed_amount is given")

        if (determinate and self.cap_structure is None
                and method in (CapCalculationMethod.FEE_BASED, CapCalculationMethod.FIXED_AMOUNT)):
            issues.append("cap_structure is required for a determinate fee-based or "
                          "fixed-amount cap")

    def _validate_aggregate_ceiling(self, issues: list[str]) -> None:
        if self.cap_structure is CapStructure.PER_CLAIM:
            if self.aggregate_ceiling_status is None:
                issues.append("aggregate_ceiling_status is required for a per-claim cap")
        elif self.cap_structure is not None and self.aggregate_ceiling_status is not None:
            issues.append("aggregate_ceiling_status applies only to per-claim caps")


# ---------------------------------------------------------------------------
# ContractAssessment
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True, kw_only=True)
class ContractAssessment:
    """Structured input for one contract review (Increment 1: general liability only).

    The original limitations are never modified. Human-confirmed interpretations
    are held alongside them, not merged into them (ADR-013). Every interpretation
    in the tuple is treated as active; there is no supersession mechanism yet, so
    at most one is allowed per (subject, party).
    """

    assessment_id: str
    document_id: str
    document_version: str
    contract_type: ContractType
    our_company_limitation: LiabilityLimitation
    customer_limitation: LiabilityLimitation
    human_interpretations: tuple[HumanConfirmedInterpretation, ...] = ()

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "assessment_id", self.assessment_id)
        _require_text(issues, "document_id", self.document_id)
        _require_text(issues, "document_version", self.document_version)
        _require_enum(issues, "contract_type", self.contract_type, ContractType)

        for slot, expected_party in (("our_company_limitation", Party.OUR_COMPANY),
                                     ("customer_limitation", Party.CUSTOMER)):
            limitation = getattr(self, slot)
            if not isinstance(limitation, LiabilityLimitation):
                issues.append(f"{slot} must be a LiabilityLimitation")
                continue
            if limitation.liable_party is not expected_party:
                issues.append(f"{slot} must have liable_party {expected_party}, "
                              f"not {limitation.liable_party}")
            if limitation.liability_category is not LiabilityCategory.GENERAL:
                issues.append(f"{slot} must be general liability in Increment 1")

        if _check_items(issues, "human_interpretations", self.human_interpretations,
                        HumanConfirmedInterpretation):
            ids = [h.interpretation_id for h in self.human_interpretations]
            if len(ids) != len(set(ids)):
                issues.append("interpretation_id values must be unique")
            seen: set[tuple[InterpretationSubject, Party | None]] = set()
            for h in self.human_interpretations:
                key = (h.subject, h.party)
                if key in seen:
                    party = f" for {h.party}" if h.party else ""
                    issues.append(f"more than one active {h.subject} interpretation{party}; "
                                  "duplicate or contradictory interpretations are rejected")
                seen.add(key)
        _raise_if("ContractAssessment", issues)


# ---------------------------------------------------------------------------
# Outputs (structure only; derivation is not implemented in Increment 1A)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True, kw_only=True)
class PolicyFinding:
    finding_id: str
    # Identifier format is checked; membership in the baseline is not (see PE-01).
    requirement_ids: tuple[str, ...]
    rule_id: str
    description: str
    required_action: RequiredAction
    required_authority: LegalAuthority | None
    rationale: str
    evidence: tuple[EvidenceReference, ...] = ()
    resolution_status: ResolutionStatus = ResolutionStatus.OPEN
    # Reconciliation decisions (REC-xx) that established this policy treatment.
    # Baseline requirement_ids are related requirements, not necessarily the decision source.
    reconciliation_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "finding_id", self.finding_id)
        if _check_items(issues, "reconciliation_ids", self.reconciliation_ids, str):
            for rec in self.reconciliation_ids:
                if not _RECONCILIATION_ID_FORMAT.match(rec):
                    issues.append(f"reconciliation id {rec!r} does not match the format REC-01")
        _require_text(issues, "rule_id", self.rule_id)
        _require_text(issues, "description", self.description)
        _require_text(issues, "rationale", self.rationale)
        _require_enum(issues, "required_action", self.required_action, RequiredAction)
        _require_enum(issues, "required_authority", self.required_authority,
                      LegalAuthority, optional=True)
        _require_enum(issues, "resolution_status", self.resolution_status, ResolutionStatus)
        if _check_items(issues, "requirement_ids", self.requirement_ids, str, min_items=1):
            for rid in self.requirement_ids:
                if not _REQUIREMENT_ID_FORMAT.match(rid):
                    issues.append(f"requirement id {rid!r} does not match the requirement "
                                  "identifier format (e.g. AG-01)")
        _check_items(issues, "evidence", self.evidence, EvidenceReference)

        action = self.required_action
        if action is RequiredAction.NO_ACTION and self.required_authority is not None:
            issues.append("required_authority must be omitted when no action is required")
        if action in (RequiredAction.APPROVAL, RequiredAction.INTERPRETATION,
                      RequiredAction.LEGAL_REVIEW) and self.required_authority is None:
            issues.append(f"required_authority is required for {action}")
        _raise_if("PolicyFinding", issues)


@dataclass(frozen=True, slots=True, kw_only=True)
class PartyQuantification:
    """A party's aggregate monetary liability ceiling, as determined by the engine.

    ``aggregate_ceiling_amount`` is an aggregate ceiling only. A per-claim amount
    must not be recorded here.
    """

    party: Party
    status: QuantificationStatus
    aggregate_ceiling_amount: Decimal | None = None
    currency: str | None = None
    reason: str | None = None

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_enum(issues, "party", self.party, Party)
        _require_enum(issues, "status", self.status, QuantificationStatus)
        _check_decimal(issues, "aggregate_ceiling_amount", self.aggregate_ceiling_amount)
        _check_currency(issues, self.currency)
        _check_optional_text(issues, "reason", self.reason)

        status = self.status
        if status is QuantificationStatus.QUANTIFIED:
            missing = [n for n in ("aggregate_ceiling_amount", "currency")
                       if getattr(self, n) is None]
            if missing:
                issues.append("a quantified ceiling requires: " + ", ".join(missing))
        elif isinstance(status, QuantificationStatus):
            populated = [n for n in ("aggregate_ceiling_amount", "currency")
                         if getattr(self, n) is not None]
            if populated:
                issues.append(f"{', '.join(populated)} must be omitted when status is {status}")
        if status in (QuantificationStatus.NOT_YET_QUANTIFIED,
                      QuantificationStatus.INDETERMINATE) and not _has_text(self.reason):
            issues.append(f"reason is required when status is {status}")
        _raise_if("PartyQuantification", issues)


@dataclass(frozen=True, slots=True, kw_only=True)
class ReviewResult:
    """Output of a liability review (derived by ``src/engine.py``).

    ``minimum_established_approval_authority`` covers mandatory *risk approvals*
    only; ``None`` means no risk approval requirement has been established.
    ``minimum_required_review_authority`` covers mandatory *legal reviews*, which
    route and block execution but are not themselves risk approvals. Whether the
    final approval authority is known is recorded in
    ``final_approval_authority_determined``.
    """

    assessment_id: str
    document_id: str
    document_version: str
    policy_version: str
    findings: tuple[PolicyFinding, ...]
    mutuality_classification: MutualityClassification
    quantification: tuple[PartyQuantification, ...]
    initial_routing_authority: LegalAuthority | None
    minimum_established_approval_authority: LegalAuthority | None
    minimum_required_review_authority: LegalAuthority | None
    final_approval_authority_determined: bool
    negotiation_status: NegotiationStatus
    execution_clearance: ExecutionClearance
    outstanding_dependencies: tuple[OutstandingDependency, ...] = ()

    def __post_init__(self) -> None:
        issues: list[str] = []
        _require_text(issues, "assessment_id", self.assessment_id)
        _require_text(issues, "document_id", self.document_id)
        _require_text(issues, "document_version", self.document_version)
        _require_text(issues, "policy_version", self.policy_version)
        _require_enum(issues, "mutuality_classification", self.mutuality_classification,
                      MutualityClassification)
        _require_enum(issues, "initial_routing_authority", self.initial_routing_authority,
                      LegalAuthority, optional=True)
        _require_enum(issues, "minimum_established_approval_authority",
                      self.minimum_established_approval_authority, LegalAuthority, optional=True)
        _require_enum(issues, "minimum_required_review_authority",
                      self.minimum_required_review_authority, LegalAuthority, optional=True)
        if not isinstance(self.final_approval_authority_determined, bool):
            issues.append("final_approval_authority_determined must be a bool")
        _require_enum(issues, "negotiation_status", self.negotiation_status, NegotiationStatus)
        _require_enum(issues, "execution_clearance", self.execution_clearance, ExecutionClearance)

        if _check_items(issues, "findings", self.findings, PolicyFinding):
            ids = [f.finding_id for f in self.findings]
            if len(ids) != len(set(ids)):
                issues.append("finding_id values must be unique")

        if _check_items(issues, "quantification", self.quantification, PartyQuantification):
            parties = [q.party for q in self.quantification]
            if len(parties) != len(Party) or set(parties) != set(Party):
                issues.append("quantification must contain exactly one entry for each party")

        _check_items(issues, "outstanding_dependencies", self.outstanding_dependencies,
                     OutstandingDependency)
        _raise_if("ReviewResult", issues)
