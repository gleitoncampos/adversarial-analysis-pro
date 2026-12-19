import unittest

from tools.argument_graph import affected_by_refutation, check_graph


def graph(*links):
    return {
        "nodes": [{"id": node, "label": node} for node in ("A1", "C1", "C2", "O1")],
        "edges": [{"source": source, "target": target, "relation": relation} for source, target, relation in links],
    }


class GraphTests(unittest.TestCase):
    def test_dependency_cycle_is_invalid(self):
        with self.assertRaisesRegex(ValueError, "Circular"):
            check_graph(graph(("C1", "C2", "depends_on"), ("C2", "C1", "depends_on")))

    def test_contestation_cycle_is_valid(self):
        check_graph(graph(("O1", "C1", "challenges"), ("C1", "O1", "answers")))

    def test_refuted_premise_reaches_only_transitive_dependents(self):
        document = graph(("C1", "A1", "depends_on"), ("C2", "C1", "depends_on"), ("O1", "A1", "challenges"))
        self.assertEqual(affected_by_refutation(document, {"A1"}), {"C1", "C2"})

    def test_unknown_refuted_premise(self):
        with self.assertRaisesRegex(ValueError, "not a graph node"):
            affected_by_refutation(graph(), {"A99"})
