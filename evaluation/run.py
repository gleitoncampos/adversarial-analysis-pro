"""Run synthetic review cases in fresh Codex app-server threads."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "adversarial-analysis-pro"
ARMS = ("baseline", "comparison", "light", "default", "heavy")
COMMON = (
    "Analyze the synthetic artifact within its stated decision scope. Give a verdict, "
    "material findings, source locators and unresolved evidence. Use only the artifact. "
    "Do not edit files, delegate work or contact external sources."
)


class ExecutionError(RuntimeError):
    pass


def install_skill(source, cwd):
    target = cwd / ".agents" / "skills" / SKILL_NAME
    target.mkdir(parents=True)
    shutil.copyfile(source / "SKILL.md", target / "SKILL.md")
    for name in ("profiles", "references", "templates", "schemas"):
        directory = source / name
        if directory.is_dir():
            shutil.copytree(directory, target / name)
    return target / "SKILL.md"


class CodexSession:
    def __init__(self, cwd, timeout, environment):
        self.deadline = monotonic() + timeout
        self.messages = queue.Queue()
        self.process = subprocess.Popen(
            ["codex", "app-server", "--listen", "stdio://"], cwd=cwd,
            env=environment, text=True, encoding="utf-8",
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
        self.reader = Thread(target=self.read_stdout, daemon=True)
        self.reader.start()

    def read_stdout(self):
        try:
            for line in self.process.stdout:
                self.messages.put(line)
        finally:
            self.messages.put(None)

    def next_message(self):
        try:
            line = self.messages.get(timeout=max(0, self.deadline - monotonic()))
        except queue.Empty as error:
            raise ExecutionError("Timed out waiting for Codex app-server") from error
        if line is None:
            raise ExecutionError("Codex app-server exited before the turn completed")
        return json.loads(line)

    def send(self, method, params=None, identifier=None):
        message = {"method": method}
        if params is not None:
            message["params"] = params
        if identifier is not None:
            message["id"] = identifier
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def response(self, identifier):
        while True:
            message = self.next_message()
            if message.get("id") == identifier:
                if "error" in message:
                    raise ExecutionError(message["error"].get("message", "Codex request failed"))
                return message["result"]

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self.reader.join(timeout=2)
        self.process.stdin.close()
        self.process.stdout.close()


def run_case(case, arm, model, source, revision, host, timeout):
    started = monotonic()
    record = dict(
        case_id=case["id"], family=case["family"], arm=arm, model=model, host=host,
        skill_revision=revision if arm in ARMS[2:] else None, runtime="native",
        status="failed", answer=None, token_usage=None, skill_discovered=None,
        invocation_acknowledged=False, transport_error=None, error=None,
    )
    with TemporaryDirectory(prefix="aap-case-") as directory:
        root = Path(directory)
        cwd = root / "workspace"
        cwd.mkdir()
        environment = dict(os.environ, CODEX_HOME=str(root / "codex"))
        isolated_home = Path(environment["CODEX_HOME"])
        isolated_home.mkdir()
        original_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
        if (original_home / "auth.json").is_file():
            # Reuse existing authentication without copying it into any output.
            (isolated_home / "auth.json").symlink_to((original_home / "auth.json").resolve())
        session = None
        try:
            skill_path = install_skill(source, cwd) if arm in ARMS[2:] else None
            session = CodexSession(cwd, timeout, environment)
            session.send("initialize", {"clientInfo": {"name": "aap-eval", "version": "0.1"}}, 1)
            session.response(1)
            session.send("initialized")
            session.send("skills/list", {"cwds": [str(cwd)], "forceReload": True}, 2)
            data = session.response(2)["data"][0]
            listed = [item for item in data["skills"] if item["name"] == SKILL_NAME and item["enabled"]]
            record["skill_discovered"] = bool(listed)
            if data["errors"] or bool(listed) != bool(skill_path):
                raise ExecutionError("Isolated skill discovery did not match the assigned arm")
            if skill_path and (len(listed) != 1 or Path(listed[0]["path"]).resolve() != skill_path.resolve()):
                raise ExecutionError("Discovered skill differs from the staged skill")
            session.send("thread/start", {
                "cwd": str(cwd), "model": model, "ephemeral": True,
                "approvalPolicy": "never", "sandbox": "read-only",
            }, 3)
            thread = session.response(3)
            thread_id = thread["thread"]["id"]
            record["selected_model"] = thread.get("model")
            prompt = COMMON
            if arm in ARMS[2:]:
                prompt += f" Apply Adversarial Analysis Pro in {arm.title()} Native."
            elif arm == "comparison":
                prompt += " Examine the strongest interpretation, challenge it once, and check each material objection against evidence."
            prompt += "\n\n" + case["artifact"]
            record["prompt"] = prompt
            inputs = [{"type": "text", "text": prompt, "text_elements": []}]
            if skill_path:
                inputs.append({"type": "skill", "name": SKILL_NAME, "path": str(skill_path)})
            session.send("turn/start", {"threadId": thread_id, "input": inputs}, 4)
            turn_id = None
            while True:
                message = session.next_message()
                if message.get("id") == 4:
                    if "error" in message:
                        raise ExecutionError(message["error"].get("message", "Unable to start turn"))
                    turn_id = message["result"]["turn"]["id"]
                    record["invocation_acknowledged"] = True
                params = message.get("params", {})
                if params.get("threadId") != thread_id:
                    continue
                if message.get("method") == "error":
                    record["transport_error"] = params.get("error", {}).get("message")
                if message.get("method") == "thread/tokenUsage/updated":
                    record["token_usage"] = params["tokenUsage"]["total"]
                if message.get("method") == "item/completed" and params["item"]["type"] == "agentMessage":
                    record["answer"] = params["item"]["text"]
                if message.get("method") == "turn/completed":
                    turn = params["turn"]
                    if turn_id is not None and turn["id"] != turn_id:
                        continue
                    if turn["status"] != "completed":
                        raise ExecutionError((turn.get("error") or {}).get("message", f'Turn {turn["status"]}'))
                    if not record["answer"]:
                        raise ExecutionError("Turn completed without an assistant answer")
                    record["status"] = "completed"
                    break
        except (ExecutionError, OSError, ValueError, KeyError) as error:
            record["error"] = str(error)
        finally:
            if session is not None:
                session.close()
    record["elapsed_seconds"] = round(monotonic() - started, 3)
    return record


def export_source(repository, revision, destination):
    resolved = subprocess.check_output(
        ["git", "-C", str(repository), "rev-parse", "--verify", f"{revision}^{{commit}}"], text=True,
    ).strip()
    files = subprocess.check_output(
        ["git", "-C", str(repository), "ls-tree", "--name-only", resolved, "--",
         "SKILL.md", "profiles", "references", "templates", "schemas"], text=True,
    ).splitlines()
    if "SKILL.md" not in files:
        raise ExecutionError("Pinned revision has no skill entry point")
    archive = subprocess.check_output(["git", "-C", str(repository), "archive", resolved, "--", *files])
    with tarfile.open(fileobj=BytesIO(archive)) as source:
        if any(not member.isfile() and not member.isdir() for member in source.getmembers()):
            raise ExecutionError("The skill package contains a link or special file")
        source.extractall(destination, filter="data")
    return resolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, action="append")
    parser.add_argument("--revision", required=True)
    parser.add_argument("--skill-source", type=Path, default=ROOT)
    parser.add_argument("--cases", type=Path, default=ROOT / "evaluation" / "cases.json")
    parser.add_argument("--split", choices=("calibration", "evaluation"), required=True)
    parser.add_argument("--arm", action="append", choices=ARMS)
    parser.add_argument("--case", action="append")
    parser.add_argument("--repetitions", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.repetitions < 1 or args.timeout < 1:
        parser.error("Repetitions and timeout must be positive")
    cases = [case for case in json.loads(args.cases.read_text(encoding="utf-8"))
             if case["split"] == args.split and (not args.case or case["id"] in args.case)]
    if not cases or (args.case and set(args.case) != {case["id"] for case in cases}):
        parser.error("Case selection does not match the chosen split")
    host = subprocess.check_output(["codex", "--version"], text=True).strip()
    failed = False
    with TemporaryDirectory(prefix="aap-revision-") as package, args.output.open("x", encoding="utf-8") as results:
        pinned_revision = export_source(args.skill_source, args.revision, package)
        for case in cases:
            for model in args.model:
                for arm in args.arm or ARMS:
                    for attempt in range(1, args.repetitions + 1):
                        row = run_case(case, arm, model, Path(package), pinned_revision, host, args.timeout)
                        row.update(repetition=attempt, split=args.split)
                        results.write(json.dumps(row, ensure_ascii=False) + "\n")
                        results.flush()
                        failed |= row["status"] != "completed"
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
