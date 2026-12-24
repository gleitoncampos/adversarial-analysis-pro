from io import BytesIO
from pathlib import Path
import unittest
from zipfile import ZipFile

from tools.package_skill import SKILL, build_package, verify_package

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "853795d6ecf88200356c58b20e2cb73aac1f1e5f"


class PackageTests(unittest.TestCase):
    def test_approved_revision_build_is_reproducible(self):
        revision, data = build_package(ROOT, BASELINE)
        self.assertEqual(revision, BASELINE)
        self.assertEqual(build_package(ROOT, BASELINE)[1], data)
        self.assertEqual(verify_package(data, "0.1.0"), "0.1.0")
        with ZipFile(BytesIO(data)) as archive:
            self.assertNotIn(f"{SKILL}/tests/acceptance.md", archive.namelist())

    def test_version_mismatch_is_refused(self):
        _, data = build_package(ROOT, BASELINE)
        with self.assertRaisesRegex(ValueError, "requested release"):
            verify_package(data, "1.0.0")

    def test_unsafe_path_is_refused(self):
        package = BytesIO()
        with ZipFile(package, "w") as archive:
            archive.writestr(f"{SKILL}/../outside.md", "synthetic")
        with self.assertRaisesRegex(ValueError, "Unexpected path"):
            verify_package(package.getvalue())


    def test_unshipped_runtime_references_are_refused(self):
        _, data = build_package(ROOT, BASELINE)
        for filename, suffix, missing in (
            ("SKILL.md", "\nRead `references/missing.md`.\n", "Missing referenced package file"),
            ("references/methods.md", "\nSee [example](../templates/missing.json).\n", "Missing linked package file"),
            ("references/methods.md", '\nSee [example](../templates/missing.json "Example").\n', "Missing linked package file"),
            ("references/methods.md", "\nSee [example][missing].\n\n[missing]: ../templates/missing.json\n", "Missing linked package file"),
        ):
            modified = BytesIO()
            with ZipFile(BytesIO(data)) as original, ZipFile(modified, "w") as output:
                for item in original.infolist():
                    content = original.read(item.filename)
                    if item.filename == f"{SKILL}/{filename}":
                        content += suffix.encode("utf-8")
                    output.writestr(item, content)
            with self.subTest(filename=filename), self.assertRaisesRegex(ValueError, missing):
                verify_package(modified.getvalue())

    def test_shipped_relative_links_are_accepted(self):
        _, data = build_package(ROOT, BASELINE)
        modified = BytesIO()
        with ZipFile(BytesIO(data)) as original, ZipFile(modified, "w") as output:
            for item in original.infolist():
                content = original.read(item.filename)
                if item.filename == f"{SKILL}/profiles/default.md":
                    content += b"\nSee [methods](../references/methods.md#rubric) and [light](light.md).\n"
                output.writestr(item, content)
        self.assertEqual(verify_package(modified.getvalue()), "0.1.0")

    def test_non_canonical_path_is_refused(self):
        _, data = build_package(ROOT, BASELINE)
        package = BytesIO()
        with ZipFile(BytesIO(data)) as source, ZipFile(package, "w") as archive:
            for entry in source.infolist():
                name = entry.filename.replace(f"{SKILL}/", f"{SKILL}/./", 1) if entry.filename == f"{SKILL}/SKILL.md" else entry.filename
                archive.writestr(name, source.read(entry.filename))
        with self.assertRaisesRegex(ValueError, "Unexpected path"):
            verify_package(package.getvalue())
