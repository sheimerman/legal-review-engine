"""Tests for the versioned policy definition and requirement registry (Increment 1B)."""

import re
import unittest
from pathlib import Path

from src.models import LegalAuthority, RequiredAction
from src.policy import (
    AG_THRESHOLDS,
    AUTHORITY_RANK,
    POLICY_VERSION,
    RECONCILIATION_REGISTRY,
    REGISTRY_VERSION,
    REQUIREMENT_REGISTRY,
    RULES,
    highest,
    is_reconciled_decision,
    is_registered,
)

BASELINE = Path(__file__).resolve().parent.parent / "docs" / "requirements-baseline.md"
RECONCILIATION = BASELINE.parent / "requirements-reconciliation.md"


class RequirementRegistry(unittest.TestCase):

    def test_registry_matches_the_baseline_document(self):
        text = BASELINE.read_text(encoding="utf-8")
        ids = set(re.findall(r"^\| ((?:AG|MU|CF|CL|GR|OF|EV|WF|AU|QL|UP)-\d{2}) \|", text, re.M))
        self.assertEqual(len(ids), 72)
        self.assertEqual(REQUIREMENT_REGISTRY, frozenset(ids))

    def test_membership_not_just_format(self):
        self.assertTrue(is_registered("AG-05"))
        self.assertTrue(is_registered("UP-03"))
        for well_formed_but_absent in ("AG-07", "MU-08", "UP-04", "QL-05", "AG-99"):
            with self.subTest(rid=well_formed_but_absent):
                self.assertFalse(is_registered(well_formed_but_absent))

    def test_every_rule_cites_registered_requirements(self):
        for rule in RULES.values():
            for rid in rule.requirement_ids:
                with self.subTest(rule=rule.rule_id, rid=rid):
                    self.assertTrue(is_registered(rid))

    def test_reconciliation_registry_matches_the_reconciliation_record(self):
        text = RECONCILIATION.read_text(encoding="utf-8")
        ids = set(re.findall(r"^\| (REC-\d{2}) \|", text, re.M))
        self.assertEqual(RECONCILIATION_REGISTRY, frozenset(ids))
        self.assertFalse(is_reconciled_decision("REC-26"))
        self.assertFalse(is_reconciled_decision("AG-01"))

    def test_every_rule_cites_registered_reconciliation_decisions(self):
        for rule in RULES.values():
            for rec in rule.reconciliation_ids:
                with self.subTest(rule=rule.rule_id, rec=rec):
                    self.assertTrue(is_reconciled_decision(rec))

    def test_versions_are_recorded(self):
        self.assertTrue(POLICY_VERSION)
        self.assertTrue(REGISTRY_VERSION)


class PolicyDefinition(unittest.TestCase):

    def test_thresholds_match_ag_01_to_ag_04(self):
        self.assertEqual([(str(m), r) for m, r in AG_THRESHOLDS],
                         [("12", "AG-STD-01"), ("18", "AG-STD-02"), ("24", "AG-STD-03")])
        self.assertEqual(RULES["AG-STD-01"].authority, None)
        self.assertEqual(RULES["AG-STD-02"].authority, LegalAuthority.COMMERCIAL_LEGAL_COUNSEL)
        self.assertEqual(RULES["AG-STD-03"].authority, LegalAuthority.SENIOR_LEGAL_COUNSEL)
        self.assertEqual(RULES["AG-STD-04"].authority, LegalAuthority.GENERAL_COUNSEL)
        self.assertEqual(RULES["AG-UNLIMITED"].authority, LegalAuthority.GENERAL_COUNSEL)

    def test_mutuality_rules_match_mu_01_to_mu_05(self):
        expected = {
            "MU-MUTUAL": (RequiredAction.NO_ACTION, None),
            "MU-FAVORS-OUR-COMPANY": (RequiredAction.APPROVAL, LegalAuthority.COMMERCIAL_LEGAL_COUNSEL),
            "MU-FAVORS-CUSTOMER": (RequiredAction.APPROVAL, LegalAuthority.SENIOR_LEGAL_COUNSEL),
            "MU-OUR-UNLIMITED": (RequiredAction.APPROVAL, LegalAuthority.GENERAL_COUNSEL),
            "MU-INDETERMINATE": (RequiredAction.INTERPRETATION,
                                 LegalAuthority.COMMERCIAL_LEGAL_COUNSEL),
        }
        for rule_id, (action, authority) in expected.items():
            with self.subTest(rule=rule_id):
                self.assertEqual((RULES[rule_id].action, RULES[rule_id].authority),
                                 (action, authority))

    def test_authority_hierarchy(self):
        clc, slc, gc = (LegalAuthority.COMMERCIAL_LEGAL_COUNSEL,
                        LegalAuthority.SENIOR_LEGAL_COUNSEL, LegalAuthority.GENERAL_COUNSEL)
        self.assertLess(AUTHORITY_RANK[clc], AUTHORITY_RANK[slc])
        self.assertLess(AUTHORITY_RANK[slc], AUTHORITY_RANK[gc])
        self.assertIs(highest([clc, None, gc, slc]), gc)
        self.assertIsNone(highest([None, None]))


if __name__ == "__main__":
    unittest.main()
