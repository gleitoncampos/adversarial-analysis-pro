"""Build and verify a portable skill archive from committed files."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

SKILL = "adversarial-analysis-pro"
RELEASE_PATHS = ("SKILL.md", "README.md", "ATTRIBUTION.md", "LICENSE", "profiles", "references", "templates", "schemas")
LOCAL_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+[^)]*)?\)|^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)", re.MULTILINE)
ENTRY_REFERENCE = re.compile(r"`((?:profiles|references|templates|schemas)/[\w./-]+\.(?:json|md))`")
REQUIRED = {"SKILL.md", "profiles/light.md", "profiles/default.md", "profiles/heavy.md",
            "references/methods.md", "references/domains.md", "references/evidence-and-runtime.md",
            "templates/ledger.json", "templates/report.md"}


def check_runtime_references(archive, names):
    """Check relative links and the entry point's explicit runtime file paths."""
    for name in sorted(names):
        if not name.endswith(".md"):
            continue
        content = archive.read(f"{SKILL}/{name}").decode("utf-8")
        for inline, definition in LOCAL_LINK.findall(content):
            link = inline or definition
            target = urlsplit(link)
            if target.scheme or target.netloc or not target.path:
                continue
            relative = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(target.path)))
            if relative not in names:
                raise ValueError(f"{name}: Missing linked package file: {relative}")
        if name == "SKILL.md":
            for path in ENTRY_REFERENCE.findall(content):
                if path not in names:
                    raise ValueError(f"{name}: Missing referenced package file: {path}")


def verify_package(data, expected_version=None):
    with ZipFile(BytesIO(data)) as archive:
        names = set()
        for entry in archive.infolist():
            parts = PurePosixPath(entry.filename).parts
            canonical = "/".join(parts) + ("/" if entry.is_dir() else "")
            if not parts or parts[0] != SKILL or ".." in parts or "\\" in entry.filename or entry.filename != canonical:
                raise ValueError(f"Unexpected path in archive: {entry.filename}")
            if (entry.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError(f"Symbolic link is outside the package contract: {entry.filename}")
            relative = "/".join(parts[1:])
            if relative and relative.split("/")[0] not in RELEASE_PATHS:
                raise ValueError(f"Unexpected package member: {entry.filename}")
            if not entry.is_dir():
                if relative in names:
                    raise ValueError(f"Duplicate package member: {entry.filename}")
                names.add(relative)
        if REQUIRED - names:
            raise ValueError(f"Missing release assets: {', '.join(sorted(REQUIRED - names))}")
        damaged = archive.testzip()
        if damaged:
            raise ValueError(f"Damaged archive member: {damaged}")
        frontmatter = archive.read(f"{SKILL}/SKILL.md").decode("utf-8").split("---", 2)
        if len(frontmatter) != 3 or frontmatter[0].strip() or f"name: {SKILL}" not in frontmatter[1].splitlines():
            raise ValueError("Skill name does not match archive directory")
        version = re.search(r"^  version: ['\"]?([\w.+-]+)['\"]?\s*$", frontmatter[1], re.MULTILINE)
        if version is None or (expected_version is not None and version[1] != expected_version):
            raise ValueError("Skill version does not match the requested release")
        check_runtime_references(archive, names)
    return version[1]


def build_package(repository, revision):
    resolved = subprocess.check_output(
        ["git", "-C", str(repository), "rev-parse", "--verify", f"{revision}^{{commit}}"], text=True,
    ).strip()
    selected = subprocess.check_output(
        ["git", "-C", str(repository), "ls-tree", "--name-only", resolved, "--", *RELEASE_PATHS], text=True,
    ).splitlines()
    if not selected:
        raise ValueError("No skill files at revision")
    data = subprocess.check_output(
        ["git", "-C", str(repository), "archive", "--format=zip", f"--prefix={SKILL}/", resolved, "--", *selected],
    )
    return resolved, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    revision, data = build_package(Path(__file__).resolve().parents[1], args.revision)
    version = verify_package(data, args.version)
    with args.output.open("xb") as output:
        output.write(data)
    print(f"revision={revision} skill_version={version} sha256={sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
