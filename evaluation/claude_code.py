"""Run one synthetic review case in a fresh headless Claude Code session."""
from io import BytesIO
import json
import os
import queue
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic
from pathlib import Path
from zipfile import ZipFile

from .run import ARMS, SKILL_NAME, ExecutionError, base_record, build_prompt

NATIVE_TOOLS = "Read,Glob,Grep"
AGENT_TOOLS = ("Agent", "Task")
USAGE_FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
MODEL_USAGE_FIELDS = ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens")
# Credentials that would bill the session through the API instead of the signed-in subscription.
API_ENVIRONMENT = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX",
                   "CLAUDE_CODE_USE_FOUNDRY")
TRACED_INPUTS = ("file_path", "path", "pattern", "subagent_type")


# --restricted ignores project skills, so the archive is loaded as a local plugin, whose skills are namespaced.
PLUGIN_SKILL = f"{SKILL_NAME}:{SKILL_NAME}"


def plugin_directory(cwd):
    # Inside the workspace, so the confined file tools can still read the packaged files.
    return cwd / ".claude" / "plugin"


def install_skill(package, cwd):
    plugin = plugin_directory(cwd)
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": SKILL_NAME}), encoding="utf-8")
    with ZipFile(BytesIO(package)) as archive:
        archive.extractall(plugin / "skills")
    return plugin / "skills" / SKILL_NAME / "SKILL.md"


def command(arm, model, prompt, effort=None, plugin=None):
    tools = NATIVE_TOOLS + (",Agent" if arm == "multiagent" else "")
    arguments = [
        "claude", "-p", prompt, "--model", model, "--output-format", "stream-json", "--verbose",
        # Project settings only: user plugins, hooks, MCP servers and CLAUDE.md stay out of the session.
        "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
        # Confines Read, Glob and Grep to the case workspace, so the answer key stays out of reach.
        "--restricted",
        "--tools", tools, "--allowed-tools", tools, "--permission-prompts", "none",
    ]
    if plugin is not None:
        arguments += ["--plugin-dir", str(plugin)]
    if effort is not None:
        arguments += ["--effort", effort]
    return arguments


def session_environment():
    return {name: value for name, value in os.environ.items() if name not in API_ENVIRONMENT}


def host_session(init):
    """Names only: what the host loaded into the session."""
    return dict(
        skills=init.get("skills") or [], tools=init.get("tools") or [],
        plugins=[plugin.get("name") for plugin in init.get("plugins") or []],
        mcp_servers=[server.get("name") for server in init.get("mcp_servers") or []],
        api_key_source=init.get("apiKeySource"), permission_mode=init.get("permissionMode"),
        additional_directories=init.get("additional_directories") or [],
    )


def tool_trace(content, parent_tool_use_id):
    """Tool names and the paths or patterns they targeted, never file contents."""
    return [dict(name=block.get("name"), parent_tool_use_id=parent_tool_use_id,
                 **{key: value for key, value in (block.get("input") or {}).items() if key in TRACED_INPUTS})
            for block in content if block.get("type") == "tool_use"]


class ClaudeProcess:
    def __init__(self, arguments, cwd, timeout):
        self.deadline = monotonic() + timeout
        self.messages = queue.Queue()
        self.process = subprocess.Popen(
            arguments, cwd=cwd, text=True, encoding="utf-8",
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=session_environment(),
        )
        self.reader = Thread(target=self.read_stdout, daemon=True)
        self.reader.start()

    def read_stdout(self):
        try:
            for line in self.process.stdout:
                if line.strip():
                    self.messages.put(line)
        finally:
            self.messages.put(None)

    def next_message(self):
        """Return the next event, or None once the session has ended."""
        remaining = self.deadline - monotonic()
        if remaining <= 0:
            raise ExecutionError("Timed out waiting for Claude Code")
        try:
            line = self.messages.get(timeout=remaining)
        except queue.Empty as error:
            raise ExecutionError("Timed out waiting for Claude Code") from error
        return None if line is None else json.loads(line)

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self.reader.join(timeout=2)
        self.process.stdout.close()


def total(usage, fields):
    return sum(usage.get(field) or 0 for field in fields)


def usage_record(usage):
    """Codex-compatible totals: cached input counts toward totalTokens, as in the app-server."""
    record = {
        "inputTokens": usage.get("input_tokens", 0),
        "cacheCreationInputTokens": usage.get("cache_creation_input_tokens", 0),
        "cachedInputTokens": usage.get("cache_read_input_tokens", 0),
        "outputTokens": usage.get("output_tokens", 0),
    }
    record["totalTokens"] = sum(record.values())
    return record


def agent_entry(message):
    """Keep host identifiers and states, never prompts, descriptions or agent text."""
    subtype = message.get("subtype")
    entry = {"type": subtype, "task_id": message.get("task_id"), "tool_use_id": message.get("tool_use_id")}
    if subtype == "task_started":
        entry.update(subagent_type=message.get("subagent_type"), task_type=message.get("task_type"))
    else:
        entry["status"] = message.get("status")
    return entry


def run_case(case, arm, model, package, revision, host, timeout, token_ceiling=None, effort=None):
    started = monotonic()
    record = base_record(case, arm, model, package, revision, host, token_ceiling, effort)
    with TemporaryDirectory(prefix="aap-case-") as directory:
        cwd = Path(directory) / "workspace"
        cwd.mkdir()
        session = None
        try:
            uses_skill = arm in ARMS[2:]
            if uses_skill:
                install_skill(package, cwd)
            prompt = build_prompt(arm, case["artifact"])
            if uses_skill:
                # Explicit invocation, the counterpart of the Codex structured skill input.
                prompt = f"/{PLUGIN_SKILL} " + prompt
            record["prompt"] = prompt
            plugin = plugin_directory(cwd) if uses_skill else None
            session = ClaudeProcess(command(arm, model, prompt, effort, plugin), cwd, timeout)
            parent, streamed, results, initialized = {}, {}, [], False
            record["tool_calls"] = []
            while True:
                message = session.next_message()
                if message is None:
                    break
                kind = message.get("type")
                if kind == "system" and message.get("subtype") == "init":
                    initialized = True
                    record["host_session"] = host_session(message)
                    if message.get("apiKeySource") != "none":
                        raise ExecutionError("Claude Code session would bill an API key: " + str(message.get("apiKeySource")))
                    listed = PLUGIN_SKILL in (message.get("skills") or [])
                    if listed != uses_skill:
                        raise ExecutionError("Isolated skill discovery did not match the assigned arm")
                    record["skill_discovered"] = listed
                    record["selected_model"] = message.get("model")
                    record["invocation_acknowledged"] = True
                elif kind == "system" and message.get("subtype") in ("task_started", "task_notification"):
                    record["agents"].append(agent_entry(message))
                elif kind == "assistant":
                    content = message["message"]
                    record["tool_calls"] += tool_trace(content["content"], message.get("parent_tool_use_id"))
                    # Each content block repeats its message usage; keep the largest value per message.
                    previous = streamed.get(content["id"], {})
                    streamed[content["id"]] = {field: max(previous.get(field, 0), content.get("usage", {}).get(field) or 0)
                                               for field in USAGE_FIELDS}
                    if message.get("parent_tool_use_id") is None:
                        parent[content["id"]] = streamed[content["id"]]
                        texts = [block["text"] for block in content["content"] if block.get("type") == "text"]
                        if texts:
                            record["answer"] = "\n".join(texts)
                    # Sub-agent messages stream too, so the live ceiling covers them.
                    observed = sum(total(usage, USAGE_FIELDS) for usage in streamed.values())
                    if token_ceiling is not None and observed > token_ceiling:
                        record["status"] = "budget_exceeded"
                        record["error"] = f"Token ceiling {token_ceiling} exceeded: {observed} tokens observed"
                        record["token_usage"] = usage_record(
                            {field: sum(usage[field] for usage in parent.values()) for field in USAGE_FIELDS})
                        if observed > record["token_usage"]["totalTokens"]:
                            record["agent_token_usage"] = {
                                "subagents": {"totalTokens": observed - record["token_usage"]["totalTokens"]}}
                        break
                elif kind == "result":
                    results.append(message)
            if record["status"] == "budget_exceeded":
                return record
            if not initialized:
                raise ExecutionError("Claude Code sent no init event, so skill discovery was not checked")
            if not results:
                raise ExecutionError("Claude Code exited without a result")
            # Background agents wake the parent again, so a session can emit several results.
            final = results[-1]
            record["token_usage"] = usage_record(
                {field: sum((result.get("usage") or {}).get(field) or 0 for result in results) for field in USAGE_FIELDS})
            overall = sum(total(usage, MODEL_USAGE_FIELDS) for usage in (final.get("modelUsage") or {}).values())
            if arm == "multiagent" and overall > record["token_usage"]["totalTokens"]:
                # The host reports sub-agent usage only inside the session total.
                record["agent_token_usage"] = {"subagents": {"totalTokens": overall - record["token_usage"]["totalTokens"]}}
            if final.get("is_error") or final.get("subtype") != "success":
                raise ExecutionError(str(final.get("result") or final.get("errors") or final.get("subtype")))
            record["answer"] = final.get("result")
            if not record["answer"]:
                raise ExecutionError("Session completed without an assistant answer")
            if token_ceiling is not None and overall > token_ceiling:
                record["status"] = "budget_exceeded"
                record["error"] = f"Token ceiling {token_ceiling} exceeded: {overall} tokens observed"
            else:
                record["status"] = "completed"
        except (ExecutionError, OSError, ValueError, KeyError) as error:
            record["error"] = str(error)
        finally:
            if session is not None:
                session.close()
            record["elapsed_seconds"] = round(monotonic() - started, 3)
    return record


def claude_version():
    return "claude-code " + subprocess.check_output(["claude", "--version"], text=True).split()[0]
