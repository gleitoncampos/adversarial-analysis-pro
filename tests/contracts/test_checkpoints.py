from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.checkpoints import CheckpointStore, plan_resume


def unit(name, revision, status="inspected", dependencies=()):
    return dict(unit=name, revision=revision, status=status, dependencies=list(dependencies))


def checkpoint(units):
    return dict(target_revision="r1", scope="queue design", profile="default", phase="verify",
                rounds_used=1, meters=[dict(provider="fixture", unit="tokens", remaining=30, status="estimated")],
                units=units)


class CheckpointTests(unittest.TestCase):
    def test_resume_same_revision_reuses_completed_work_and_accounting(self):
        units = [unit("overview", "v1"), unit("appendix", "v1", "partial")]
        plan = plan_resume(checkpoint(units), current_revision="r1", current_scope="queue design", current_units=units)
        self.assertEqual(plan["reuse"], ["overview"])
        self.assertEqual(plan["review"], ["appendix"])
        self.assertEqual(plan["rounds_used"], 1)

    def test_revision_change_invalidates_dependents_and_revalidates_other_units(self):
        old = [unit("premise", "v1"), unit("conclusion", "v1", dependencies=["premise"]), unit("other", "v1")]
        current = [unit("premise", "v2"), *old[1:]]
        plan = plan_resume(checkpoint(old), current_revision="r2", current_scope="queue design", current_units=current)
        self.assertEqual(plan["reuse"], [])
        self.assertEqual(plan["review"], ["conclusion", "premise"])
        self.assertEqual(plan["revalidate"], ["other"])

    def test_missing_checkpoint_does_not_assume_unused_budget(self):
        plan = plan_resume(None, current_revision="r1", current_scope="queue design", current_units=[])
        self.assertEqual(plan["status"], "checkpoint_unavailable")
        self.assertIsNone(plan["rounds_used"])
        self.assertIsNone(plan["meters"])

    def test_masked_storage_deletes_only_the_selected_checkpoint(self):
        state = checkpoint([dict(unit("premise", "v1"), private="SYNTHETIC-private")])
        with TemporaryDirectory() as directory:
            storage = CheckpointStore(directory)
            storage.save("target", dict(state, raw_output="SYNTHETIC-private"))
            storage.save("other", state)
            self.assertNotIn("SYNTHETIC-private", (Path(directory) / "target.json").read_text(encoding="utf-8"))
            self.assertEqual(storage.load("target")["target_revision"], "r1")
            storage.delete("target")
            self.assertIsNone(storage.load("target"))
            self.assertIsNotNone(storage.load("other"))
            with self.assertRaisesRegex(ValueError, "Invalid review ID"):
                storage.delete("../other")
