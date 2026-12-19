import unittest

from tools.alternatives import compare_alternatives


def option(identifier, status="pass", *, cost=10, reliability=8):
    return dict(id=identifier, constraints={"window": status}, values={"cost": cost, "reliability": reliability})


class AlternativesTests(unittest.TestCase):
    def compare(self, *options):
        return compare_alternatives(options, {"cost": "min", "reliability": "max"}, ["window"], baseline="current")

    def test_hard_constraint_cannot_be_compensated(self):
        verdict = self.compare(option("current"), option("new", "fail", cost=0, reliability=100))
        self.assertEqual(verdict["ineligible"], ["new"])
        self.assertEqual(verdict["frontier"], ["current"])

    def test_missing_evidence_remains_explicit(self):
        verdict = self.compare(option("current"), option("new", "unknown"), option("third", cost=None))
        self.assertEqual(verdict["eligibility_unknown"], ["new"])
        self.assertEqual(verdict["incomplete"], ["third"])

    def test_pivotal_change_can_reverse_the_preferred_option(self):
        adverse = self.compare(option("current"), option("new", "fail", cost=5))
        revised = self.compare(option("current"), option("new", "pass", cost=5))
        self.assertEqual(adverse["frontier"], ["current"])
        self.assertEqual(revised["frontier"], ["new"])

    def test_tradeoffs_do_not_force_a_weighted_ranking(self):
        self.assertEqual(self.compare(option("current"), option("new", cost=5, reliability=5))["frontier"], ["current", "new"])
