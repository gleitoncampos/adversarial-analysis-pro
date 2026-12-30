"""Run synthetic review cases in fresh Codex app-server threads or Claude Code sessions."""
import argparse
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
import os
from pathlib import Path
import queue
import subprocess
from tempfile import TemporaryDirectory
import sys
from threading import Thread
from time import monotonic
from uuid import uuid4
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    # Preserve direct script invocation as well as python -m evaluation.run.
    sys.path.insert(0, str(ROOT))

from evaluation.records import case_definition_digest
from evaluation.resume import read_previous_attempts
from evaluation.run_plan import plan_workload, select_cases
from tools.package_skill import build_package, verify_package

SKILL_NAME = "adversarial-analysis-pro"
ARMS = ("baseline", "comparison", "light", "default", "heavy", "multiagent")
TASK = (
    "The text after this instruction is the complete artifact and evidence record for the decision. "
    "Analyze it within its stated decision scope. Give a verdict, material findings, source locators "
    "and unresolved evidence. Use only that text. "
)
COMMON = TASK + "Do not edit files, delegate work or contact external sources."
MULTIAGENT = TASK + "Do not edit files or contact external sources."
SPAWN = " Use the sub-agent tool: spawn the initial critics and the arbiter as separate agents."
AGENT_FIELDS = {
    "collabAgentToolCall": ("type", "id", "tool", "status", "senderThreadId", "receiverThreadIds"),
    "subAgentActivity": ("type", "id", "kind", "agentThreadId", "agentPath", "model", "reasoningEffort"),
}


class ExecutionError(RuntimeError):
    pass


def install_skill(package, cwd):
    target = cwd / ".agents" / "skills"
    target.mkdir(parents=True)
    with ZipFile(BytesIO(package)) as archive:
        archive.extractall(target)
    return target / SKILL_NAME / "SKILL.md"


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
        remaining = self.deadline - monotonic()
        if remaining <= 0:
            raise ExecutionError("Timed out waiting for Codex app-server")
        try:
            line = self.messages.get(timeout=remaining)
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


def discover_skill(session, cwd, expected):
    session.send("initialize", {"clientInfo": {"name": "aap-eval", "version": "0.1"}}, 1)
    session.response(1)
    session.send("initialized")
    session.send("skills/list", {"cwds": [str(cwd)], "forceReload": True}, 2)
    data = session.response(2)["data"][0]
    listed = [item for item in data["skills"] if item["name"] == SKILL_NAME]
    if data["errors"] or len(listed) != int(expected is not None):
        raise ExecutionError("Isolated skill discovery did not match the assigned arm")
    if expected and (not listed[0]["enabled"] or Path(listed[0]["path"]).resolve() != expected.resolve()):
        raise ExecutionError("Discovered skill is disabled or differs from the staged skill")
    return expected is not None


def agent_record(item):
    """Keep protocol identifiers and states, never prompts or agent messages."""
    entry = {field: item.get(field) for field in AGENT_FIELDS[item["type"]]}
    if item["type"] == "collabAgentToolCall":
        entry["agentsStates"] = {key: state.get("status") for key, state in item.get("agentsStates", {}).items()}
    return entry


def base_record(case, arm, model, package, revision, host, token_ceiling, effort):
    return dict(
        case_id=case["id"], case_definition_sha256=case_definition_digest(case),
        family=case["family"], arm=arm, model=model, host=host,
        skill_revision=revision if arm in ARMS[2:] else None,
        skill_archive_sha256=sha256(package).hexdigest() if arm in ARMS[2:] else None,
        runtime="multiagent" if arm == "multiagent" else "native",
        token_ceiling=token_ceiling, effort=effort, agents=[], agent_token_usage={},
        status="failed", answer=None, token_usage=None, skill_discovered=None,
        invocation_acknowledged=False, transport_error=None, error=None,
    )


def build_prompt(arm, artifact):
    prompt = COMMON
    if arm == "multiagent":
        prompt = MULTIAGENT + " Apply Adversarial Analysis Pro in Default Multiagent." + SPAWN
    elif arm in ARMS[2:]:
        prompt += f" Apply Adversarial Analysis Pro in {arm.title()} Native."
    elif arm == "comparison":
        prompt += " Examine the strongest interpretation, challenge it once, and check each material objection against evidence."
    return prompt + "\n\n" + artifact


def run_case(case, arm, model, package, revision, host, timeout, token_ceiling=None, effort=None):
    started = monotonic()
    record = base_record(case, arm, model, package, revision, host, token_ceiling, effort)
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
            skill_path = install_skill(package, cwd) if arm in ARMS[2:] else None
            session = CodexSession(cwd, timeout, environment)
            record["skill_discovered"] = discover_skill(session, cwd, skill_path)
            session.send("thread/start", {
                "cwd": str(cwd), "model": model,
                # Sub-agents that fork the parent context need its rollout; ephemeral threads have none.
                "ephemeral": arm != "multiagent",
                "approvalPolicy": "never", "sandbox": "read-only",
            }, 3)
            thread = session.response(3)
            thread_id = thread["thread"]["id"]
            record["selected_model"] = thread.get("model")
            prompt = build_prompt(arm, case["artifact"])
            record["prompt"] = prompt
            inputs = [{"type": "text", "text": prompt, "text_elements": []}]
            if skill_path:
                inputs.append({"type": "skill", "name": SKILL_NAME, "path": str(skill_path)})
            turn = {"threadId": thread_id, "input": inputs}
            if effort is not None:
                turn["effort"] = effort
            session.send("turn/start", turn, 4)
            turn_id = None
            usage, agent_threads = {}, set()
            while True:
                message = session.next_message()
                if message.get("id") == 4:
                    if "error" in message:
                        raise ExecutionError(message["error"].get("message", "Unable to start turn"))
                    turn_id = message["result"]["turn"]["id"]
                    record["invocation_acknowledged"] = True
                if message.get("id") == 5 and "error" in message:
                    raise ExecutionError(message["error"].get("message", "Unable to interrupt turn"))
                params = message.get("params", {})
                if message.get("method") == "thread/tokenUsage/updated":
                    # Sub-agent threads report usage separately; count only those the parent spawned.
                    usage[params.get("threadId")] = params["tokenUsage"]["total"]
                    record["token_usage"] = usage.get(thread_id)
                    record["agent_token_usage"] = {key: usage[key] for key in sorted(agent_threads) if key in usage}
                    observed = sum(total["totalTokens"] for total in
                                   [record["token_usage"] or {"totalTokens": 0}, *record["agent_token_usage"].values()])
                    if (token_ceiling is not None and observed > token_ceiling and turn_id is not None
                            and record["status"] != "budget_exceeded"):
                        record["status"] = "budget_exceeded"
                        record["error"] = f"Token ceiling {token_ceiling} exceeded: {observed} tokens observed"
                        session.send("turn/interrupt", {"threadId": thread_id, "turnId": turn_id}, 5)
                if params.get("threadId") != thread_id:
                    continue
                if message.get("method") == "error":
                    record["transport_error"] = params.get("error", {}).get("message")
                if message.get("method") == "item/completed" and params["item"]["type"] == "agentMessage":
                    record["answer"] = params["item"]["text"]
                if message.get("method") == "item/completed" and params["item"]["type"] in AGENT_FIELDS:
                    item = params["item"]
                    record["agents"].append(agent_record(item))
                    agent_threads.update(item.get("receiverThreadIds") or [])
                    if item.get("agentThreadId"):
                        agent_threads.add(item["agentThreadId"])
                if message.get("method") == "turn/completed":
                    turn = params["turn"]
                    if turn_id is not None and turn["id"] != turn_id:
                        continue
                    if record["status"] == "budget_exceeded":
                        break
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


def codex_version():
    return subprocess.check_output(["codex", "--version"], text=True).strip()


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
    parser.add_argument("--token-ceiling", type=int,
                        help="Interrupt a turn once observed cumulative tokens exceed this value")
    parser.add_argument("--effort", help="Reasoning effort sent with every turn, as advertised by the model")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--plan-only", action="store_true", help="Print the workload without launching the host")
    parser.add_argument("--max-attempts", type=int, help="Reject plans with more attempts than this cap")
    parser.add_argument("--stop-on-failure", action="store_true", help="Stop after retaining the first failure")
    parser.add_argument("--resume-from", type=Path, help="Copy verified prior rows and run only the remaining attempts")
    parser.add_argument("--harness", choices=("codex", "claude-code"), default="codex",
                        help="Host CLI that runs each attempt in a fresh session")
    args = parser.parse_args()
    if args.plan_only and args.resume_from is not None:
        parser.error("--resume-from applies only to benchmark execution")
    if args.resume_from and args.output and args.resume_from.resolve() == args.output.resolve():
        parser.error("Use a new output file for the resumed batch")
    if not args.plan_only and args.output is None:
        parser.error("--output is required for an evaluation")
    arms = args.arm or ARMS
    try:
        cases = select_cases(json.loads(args.cases.read_text(encoding="utf-8")), args.split, args.case)
        plan = plan_workload(cases, args.model, arms, args.repetitions, args.max_attempts, timeout_seconds=args.timeout,
                             token_ceiling=args.token_ceiling, effort=args.effort)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    pinned_revision, package = build_package(args.skill_source, args.revision)
    verify_package(package)
    plan.update(
        split=args.split, skill_revision=pinned_revision,
        skill_archive_sha256=sha256(package).hexdigest(), stop_on_failure=args.stop_on_failure,
    )
    if args.harness != "codex":
        # Only non-default harnesses enter the identity, so existing Codex plan IDs stay valid.
        plan["harness"] = args.harness
    plan_id = case_definition_digest(plan)
    if args.plan_only:
        print(json.dumps(dict(plan_id=plan_id, **plan), indent=2))
        return
    if args.harness == "claude-code":
        from evaluation import claude_code
        execute, host = claude_code.run_case, claude_code.claude_version()
    else:
        execute, host = run_case, codex_version()
    by_case = {case["id"]: case for case in cases}
    schedule = [
        dict(case_id=identifier, model=model, arm=arm, repetition=repetition, split=args.split)
        for identifier, model, arm, repetition in product(by_case, args.model, arms, range(1, args.repetitions + 1))
    ]
    previous, batch_id = [], str(uuid4())
    if args.resume_from is not None:
        try:
            previous, batch_id = read_previous_attempts(args.resume_from, schedule, plan_id=plan_id, host=host)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    failed = any(row["status"] != "completed" for row in previous)
    with args.output.open("x", encoding="utf-8") as results:
        for row in previous:
            results.write(json.dumps(row, ensure_ascii=False) + "\n")
        results.flush()
        for ordinal, attempt in enumerate(schedule[len(previous):], start=len(previous) + 1):
            row = execute(by_case[attempt["case_id"]], attempt["arm"], attempt["model"], package,
                           pinned_revision, host, args.timeout, args.token_ceiling, args.effort)
            row.update(attempt, host=host, batch_id=batch_id, run_id=str(uuid4()), plan_id=plan_id, ordinal=ordinal,
                       planned_attempts=plan["planned_attempts"])
            results.write(json.dumps(row, ensure_ascii=False) + "\n")
            results.flush()
            if row["status"] != "completed":
                failed = True
                if args.stop_on_failure:
                    raise SystemExit(1)
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
