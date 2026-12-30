"""Check a verified archive in a clean Codex or Claude Code project and optionally invoke it."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from .run import CodexSession, ExecutionError, ROOT, discover_skill, install_skill, run_case
from tools.package_skill import build_package, verify_package

SYNTHETIC_CASE = {
    "id": "installation-smoke",
    "family": "decision",
    "artifact": (
        "Decision: confirm the supplied schedule fits the available maintenance window. "
        "S1. Work requires two sequential steps of ten and five minutes. "
        "S2. The maintenance window is twenty minutes and no other work is in scope."
    ),
}
JSON_BLOCK = re.compile(r"^(\x60\x60\x60|~~~)json\s*\n(.*?)^\1[^\S\n]*$", re.MULTILINE | re.DOTALL)


def validate_delivered_ledger(answer):
    from tools.validate_analysis import validate

    blocks = JSON_BLOCK.findall(answer)
    if len(blocks) != 1:
        raise ValueError("Expected one distinct fenced JSON ledger")
    ledger = json.loads(blocks[0][1])
    validate(ledger)
    if (ledger["kind"], ledger["profile"], ledger.get("runtime")) != ("ledger", "default", "native"):
        raise ValueError("Expected a Default Native ledger")
    if ledger["state"]["status"] != "complete" or ledger["verdict"]["outcome"] != "robust_within_scope":
        raise ValueError("Expected the clean schedule to pass within scope")
    if not ledger["verdict"]["evidence_ids"]:
        raise ValueError("Expected the verdict to reference evidence")
    return True


def clean_discovery(package, timeout):
    with TemporaryDirectory(prefix="aap-install-") as directory:
        root = Path(directory)
        project = root / "workspace"
        skill_path = install_skill(package, project)
        home = root / "codex"
        home.mkdir()
        session = CodexSession(project, timeout, dict(os.environ, CODEX_HOME=str(home)))
        try:
            return discover_skill(session, project, skill_path)
        finally:
            session.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--archive", type=Path)
    source.add_argument("--revision")
    parser.add_argument("--invoke-model", help="Explicitly authorize one Default Native test turn")
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--harness", choices=("codex", "claude-code"), default="codex")
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("Timeout must be positive")
    if args.harness == "claude-code" and not args.invoke_model:
        parser.error("Claude Code reports discovery only inside a model session; add --invoke-model")
    if args.invoke_model:
        try:
            from jsonschema import ValidationError
        except ImportError:
            parser.error("Live validation requires the optional jsonschema dependency")
    revision = None
    if args.archive is not None:
        package = args.archive.read_bytes()
    else:
        revision, package = build_package(ROOT, args.revision)
    version = verify_package(package)
    if args.harness == "claude-code":
        from . import claude_code
        host, execute = claude_code.claude_version(), claude_code.run_case
    else:
        host, execute = subprocess.check_output(["codex", "--version"], text=True).strip(), run_case
    result = dict(
        archive_sha256=sha256(package).hexdigest(), revision=revision, skill_version=version,
        host=host, discovered=False, invocation="not_requested", status="failed",
    )
    try:
        if args.harness == "codex":
            result["discovered"] = clean_discovery(package, args.timeout)
        if args.invoke_model:
            result["invocation"] = "failed"
            turn = execute(SYNTHETIC_CASE, "default", args.invoke_model, package, revision, host, args.timeout)
            result["turn"] = turn
            # Claude Code lists project skills in the session init event, inside the same clean project.
            result["discovered"] = result["discovered"] or bool(turn["skill_discovered"])
            if turn["status"] != "completed":
                raise ExecutionError(turn["error"] or "Native turn did not complete")
            if not turn["skill_discovered"] or not turn["invocation_acknowledged"]:
                raise ExecutionError("Native skill invocation was not confirmed")
            try:
                result["ledger_valid"] = validate_delivered_ledger(turn["answer"])
            except ValidationError as error:
                raise ValueError(f"Invalid ledger schema: {error.message}") from error
            result["invocation"] = "completed"
        result["status"] = "passed"
    except (ExecutionError, OSError, ValueError) as error:
        result["error"] = str(error)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "passed" else 1)


if __name__ == "__main__":
    main()
