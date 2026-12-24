import unittest

from tools.escalation import escalation_action

AVAILABLE = {"material_gap": True, "can_resolve": True, "authorized_resources": True}


class EscalationTests(unittest.TestCase):
    def test_manual_light_preserves_partial_work(self):
        self.assertEqual(escalation_action("manual", "light", "default", **AVAILABLE), "partial")

    def test_adaptive_checks_within_profile_only(self):
        self.assertEqual(escalation_action("adaptive", "light", "light", **AVAILABLE), "continue")
        self.assertEqual(escalation_action("adaptive", "light", "default", ceiling="heavy", **AVAILABLE), "partial")

    def test_autonomous_requires_explicit_ceiling_and_budget(self):
        self.assertEqual(escalation_action("autonomous", "light", "default", **AVAILABLE), "partial")
        self.assertEqual(escalation_action("autonomous", "light", "default", ceiling="default", **AVAILABLE), "continue")
        self.assertEqual(escalation_action("autonomous", "light", "heavy", ceiling="default", **AVAILABLE), "partial")
        facts = dict(AVAILABLE, authorized_resources=False)
        self.assertEqual(escalation_action("autonomous", "light", "default", ceiling="heavy", **facts), "partial")

    def test_missing_required_isolation_is_reported(self):
        for useful, expected in ((True, "partial"), (False, "blocked")):
            self.assertEqual(escalation_action("adaptive", "light", "light", isolation_available=False, useful_findings=useful, **AVAILABLE), expected)

    def test_no_material_gap_finishes(self):
        facts = dict(AVAILABLE, material_gap=False)
        self.assertEqual(escalation_action("adaptive", "light", "light", **facts), "complete")
