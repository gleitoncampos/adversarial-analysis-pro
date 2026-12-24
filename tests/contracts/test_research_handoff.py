import unittest

from tools.research_handoff import import_response, prepare_request

REQUEST = dict(
    request_id="REQ1", target_revision="rev1", question="What capacity was listed?",
    scope="Public report", claims=["C1"], falsifiers=["Capacity below demand"],
    existing_evidence_ids=[], budget=[{"unit": "calls", "amount": 1}],
    permitted_inputs=["Public report"], permitted_destinations=["research-host"],
)
RETURNED = dict(
    id="remote-1", source="Capacity report", locator="rev2 p. 4", observation="Capacity: eight units.", status="verified",
)


class ResearchHandoffTests(unittest.TestCase):
    def test_capability_fallback_and_recursion_bound(self):
        self.assertEqual(prepare_request(available=False, authorized_native=True, depth=1, request=REQUEST)["mode"], "native")
        self.assertEqual(prepare_request(available=True, authorized_native=False, depth=0, request=REQUEST)["mode"], "evidence_gap")
        planned = prepare_request(available=True, authorized_native=True, depth=1, request=dict(REQUEST, private="omitted"))
        self.assertEqual(planned["request"]["remaining_depth"], 0)
        self.assertNotIn("private", planned["request"])
        self.assertEqual(planned["request"]["permitted_destinations"], ["research-host"])
        for key in ("permitted_inputs", "permitted_destinations"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                prepare_request(available=True, authorized_native=True, depth=1, request={k: v for k, v in REQUEST.items() if k != key})

    def test_round_trip_complete_and_partial(self):
        for status, gaps in (("complete", []), ("partial", ["No response from a second source."])):
            with self.subTest(status=status):
                response = dict(request_id="REQ1", target_revision="rev1", status=status, gaps=gaps, usage=[], evidence=[RETURNED])
                result = import_response(REQUEST, response, [])
                self.assertEqual(result["status"], status)
                self.assertEqual(result["id_mapping"], {"remote-1": "E1"})
                self.assertEqual(result["evidence"][0]["locator"], RETURNED["locator"])
                self.assertEqual(result["evidence"][0]["status"], "unverified")
                self.assertEqual(result["remote_status"], {"remote-1": "verified"})

    def test_rejects_invalid_gaps_missing_evidence_and_remote_status(self):
        response = dict(request_id="REQ1", target_revision="rev1", status="blocked", gaps=["No access."], usage=[], evidence=[])
        import_response(REQUEST, response, [])
        cases = (
            ("blank gap", dict(response, gaps=[""]), "nonblank"),
            ("non-string gap", dict(response, gaps=[None]), "nonblank"),
            ("missing evidence", {k: v for k, v in response.items() if k != "evidence"}, "evidence"),
            ("missing remote status", dict(response, evidence=[{k: v for k, v in RETURNED.items() if k != "status"}]), "verification status"),
        )
        for name, invalid, message in cases:
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                import_response(REQUEST, invalid, [])

    def test_reuses_existing_evidence_and_rejects_wrong_revision(self):
        response = dict(request_id="REQ1", target_revision="rev1", status="complete", gaps=[], usage=[], evidence=[RETURNED])
        previous = dict(RETURNED, id="E5", status="verified")
        result = import_response(REQUEST, response, [previous])
        self.assertEqual(result["id_mapping"], {"remote-1": "E5"})
        self.assertEqual(result["evidence"], [previous])
        with self.assertRaisesRegex(ValueError, "does not match"):
            import_response(REQUEST, dict(response, target_revision="other"), [previous])
