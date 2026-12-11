"""Versioned simulated policy definition and requirement registry (Increment 1B).

Everything here is a *simulated* policy taken from the requirements baseline
(docs/requirements-baseline.md) as reconciled (docs/requirements-reconciliation.md).
It is not attorney-approved.

This is a deliberately small, explicit module, not a configuration framework:
thresholds, the authority hierarchy and the rule catalogue are plain constants.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from src.models import LegalAuthority, RequiredAction

POLICY_VERSION = "SIM-LIABILITY-POLICY-0.1.0"

# ---------------------------------------------------------------------------
# Requirement registry (PE-01)
# ---------------------------------------------------------------------------

REGISTRY_VERSION = "BASELINE-2026-12-10"

# Prefix and count per section, from the baseline's identifier summary (72 total).
_BASELINE_COUNTS = (
    ("AG", 6), ("MU", 7), ("CF", 4), ("CL", 6), ("GR", 9), ("OF", 10),
    ("EV", 5), ("WF", 9), ("AU", 9), ("QL", 4), ("UP", 3),
)

REQUIREMENT_REGISTRY: frozenset[str] = frozenset(
    f"{prefix}-{n:02d}" for prefix, count in _BASELINE_COUNTS for n in range(1, count + 1)
)


def is_registered(requirement_id: str) -> bool:
    return requirement_id in REQUIREMENT_REGISTRY


# Reconciled simulated decisions REC-01 to REC-25 (docs/requirements-reconciliation.md §1).
RECONCILIATION_VERSION = "RECONCILIATION-2026-12-11"
RECONCILIATION_REGISTRY: frozenset[str] = frozenset(f"REC-{n:02d}" for n in range(1, 26))


def is_reconciled_decision(reconciliation_id: str) -> bool:
    return reconciliation_id in RECONCILIATION_REGISTRY


# ---------------------------------------------------------------------------
# Authority hierarchy (REC-07)
# ---------------------------------------------------------------------------

AUTHORITY_RANK: dict[LegalAuthority, int] = {
    LegalAuthority.COMMERCIAL_LEGAL_COUNSEL: 1,
    LegalAuthority.SENIOR_LEGAL_COUNSEL: 2,
    LegalAuthority.GENERAL_COUNSEL: 3,
}

AUTHORITY_LABEL: dict[LegalAuthority, str] = {
    LegalAuthority.COMMERCIAL_LEGAL_COUNSEL: "Commercial Legal Counsel",
    LegalAuthority.SENIOR_LEGAL_COUNSEL: "Senior Legal Counsel",
    LegalAuthority.GENERAL_COUNSEL: "General Counsel",
}


def highest(authorities) -> LegalAuthority | None:
    present = [a for a in authorities if a is not None]
    return max(present, key=AUTHORITY_RANK.__getitem__) if present else None


# Minimum authority for a human-confirmed interpretation (REC-06, REC-12).
INTERPRETATION_AUTHORITY = LegalAuthority.COMMERCIAL_LEGAL_COUNSEL

# ---------------------------------------------------------------------------
# Standard aggregate thresholds for our company (AG-01 to AG-04; REC-04, REC-21, REC-22)
# Upper bounds are inclusive, in months. Above the last bound: AG-04.
# Contract value never alters these (AG-06).
# ---------------------------------------------------------------------------

AG_THRESHOLDS: tuple[tuple[Decimal, str], ...] = (
    (Decimal("12"), "AG-STD-01"),
    (Decimal("18"), "AG-STD-02"),
    (Decimal("24"), "AG-STD-03"),
)
AG_ABOVE_LAST_THRESHOLD = "AG-STD-04"

# ---------------------------------------------------------------------------
# Rule catalogue
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PolicyRule:
    rule_id: str
    requirement_ids: tuple[str, ...]
    action: RequiredAction
    authority: LegalAuthority | None
    summary: str
    # Reconciliation decisions that established this treatment. Empty when the baseline
    # requirement itself is the direct source. requirement_ids are related requirements.
    reconciliation_ids: tuple[str, ...]


_CLC = LegalAuthority.COMMERCIAL_LEGAL_COUNSEL
_SLC = LegalAuthority.SENIOR_LEGAL_COUNSEL
_GC = LegalAuthority.GENERAL_COUNSEL
_A = RequiredAction

_RULE_LIST = (
    # General aggregate liability: our company only (REC-01), independent of mutuality (REC-02).
    PolicyRule("AG-STD-01", ("AG-01", "AG-06"), _A.NO_ACTION, None,
               "Standard aggregate cap up to 12 months", ("REC-01", "REC-04", "REC-05", "REC-21", "REC-22")),
    PolicyRule("AG-STD-02", ("AG-02", "AG-06"), _A.APPROVAL, _CLC,
               "Standard aggregate cap above 12 through 18 months", ("REC-01", "REC-04", "REC-05", "REC-21", "REC-22")),
    PolicyRule("AG-STD-03", ("AG-03", "AG-06"), _A.APPROVAL, _SLC,
               "Standard aggregate cap above 18 through 24 months", ("REC-01", "REC-04", "REC-05", "REC-21", "REC-22")),
    PolicyRule("AG-STD-04", ("AG-04", "AG-06"), _A.APPROVAL, _GC,
               "Standard aggregate cap above 24 months", ("REC-01", "REC-04", "REC-05", "REC-21", "REC-22")),
    PolicyRule("AG-UNLIMITED", ("AG-05",), _A.APPROVAL, _GC,
               "Unlimited liability", ("REC-01", "REC-04")),
    PolicyRule("AG-ZERO-MONTHS", ("UP-01", "UP-02", "UP-03"), _A.LEGAL_REVIEW, _CLC,
               "Zero-month cap: no established policy treatment", ()),
    PolicyRule("AG-FIXED-AMOUNT", ("QL-01", "UP-01"), _A.LEGAL_REVIEW, _CLC,
               "Fixed-dollar cap: review; not converted to a fee period", ("REC-08",)),
    PolicyRule("AG-NONSTANDARD-BASIS", ("QL-03", "UP-01"), _A.LEGAL_REVIEW, _CLC,
               "Alternative fee basis, reference period or reference event", ("REC-09", "REC-14", "REC-23")),
    PolicyRule("AG-ENTIRE-TERM", ("QL-01", "UP-01"), _A.LEGAL_REVIEW, _CLC,
               "Entire-contract-term cap: not equivalent to a standard fee period", ("REC-10",)),
    PolicyRule("AG-PER-CLAIM-NO-AGGREGATE", ("UP-01",), _A.APPROVAL, _GC,
               "Per-claim cap with confirmed absence of an aggregate ceiling", ("REC-11", "REC-13")),
    PolicyRule("AG-PER-CLAIM-CEILING-UNDETERMINED", ("UP-01", "UP-02"), _A.INTERPRETATION, _CLC,
               "Per-claim cap whose aggregate ceiling cannot be determined", ("REC-12", "REC-13")),
    PolicyRule("AG-UNSUPPORTED-STRUCTURE", ("UP-01", "UP-02", "UP-03"), _A.LEGAL_REVIEW, _CLC,
               "Understood but unsupported cap structure", ()),
    PolicyRule("AG-INDETERMINATE", ("UP-01", "UP-02"), _A.INTERPRETATION, _CLC,
               "Our liability limitation cannot be determined", ()),
    PolicyRule("AG-CONFLICTING-EVIDENCE", ("EV-05", "UP-01"), _A.INTERPRETATION, _CLC,
               "Conflicting evidence about our liability limitation", ()),
    # Evidence
    PolicyRule("EV-EVIDENCE-UNAVAILABLE", ("EV-04",), _A.ADDITIONAL_EVIDENCE, None,
               "No supporting evidence supplied for a limitation", ()),
    # Mutuality (REC-02, REC-05)
    PolicyRule("MU-MUTUAL", ("MU-01",), _A.NO_ACTION, None,
               "Substantively mutual", ("REC-02",)),
    PolicyRule("MU-FAVORS-OUR-COMPANY", ("MU-02",), _A.APPROVAL, _CLC,
               "Asymmetry favoring our company", ("REC-02",)),
    PolicyRule("MU-FAVORS-CUSTOMER", ("MU-03",), _A.APPROVAL, _SLC,
               "Asymmetry favoring the customer", ("REC-02",)),
    PolicyRule("MU-OUR-UNLIMITED", ("MU-04",), _A.APPROVAL, _GC,
               "Our liability unlimited while the customer's is capped", ("REC-02",)),
    PolicyRule("MU-INDETERMINATE", ("MU-05",), _A.INTERPRETATION, _CLC,
               "Mutuality cannot be determined (indeterminate limitation)", ("REC-06",)),
    PolicyRule("MU-CONFLICTING-EVIDENCE", ("MU-05", "EV-05"), _A.INTERPRETATION, _CLC,
               "Mutuality cannot be determined (conflicting evidence)", ("REC-06",)),
    PolicyRule("MU-INCOMPARABLE", ("MU-05", "UP-01", "UP-02"), _A.INTERPRETATION, _CLC,
               "Mutuality not automatically comparable (different or unsupported bases)",
               ("REC-06", "REC-13", "REC-14")),
    # Human-confirmed interpretation that could not be applied (ADR-013)
    PolicyRule("HCI-NOT-APPLIED", ("UP-01", "UP-02", "UP-03"), _A.INTERPRETATION, _CLC,
               "Human-confirmed interpretation not applied", ("REC-06",)),
)

RULES: dict[str, PolicyRule] = {rule.rule_id: rule for rule in _RULE_LIST}


def _validate_definition() -> None:
    """Fail at import if the policy definition references unknown requirements."""
    problems = []
    if len(RULES) != len(_RULE_LIST):
        problems.append("duplicate rule_id in rule catalogue")
    if len(REQUIREMENT_REGISTRY) != 72:
        problems.append(f"registry holds {len(REQUIREMENT_REGISTRY)} IDs, expected 72")
    for rule in _RULE_LIST:
        for rid in rule.requirement_ids:
            if not is_registered(rid):
                problems.append(f"{rule.rule_id} references unregistered requirement {rid}")
        for rec in rule.reconciliation_ids:
            if not is_reconciled_decision(rec):
                problems.append(f"{rule.rule_id} references unknown reconciliation decision {rec}")
        if (rule.action is RequiredAction.NO_ACTION) != (rule.authority is None) and \
                rule.action is not RequiredAction.ADDITIONAL_EVIDENCE:
            problems.append(f"{rule.rule_id} has inconsistent action and authority")
    for _, rule_id in AG_THRESHOLDS:
        if rule_id not in RULES:
            problems.append(f"threshold references unknown rule {rule_id}")
    if problems:
        raise RuntimeError("Invalid policy definition: " + "; ".join(problems))


_validate_definition()
