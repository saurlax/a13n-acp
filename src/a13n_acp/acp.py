"""Single-turn ACP v1 client for a local Harness UI subprocess."""

import asyncio
import json
from collections import Counter
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Any
from uuid import uuid4

PROFILE = "dev.a13n.harness-ui"
FRAME_LIMIT = 4 * 1024 * 1024


class ACPError(Exception):
    """A local transport or ACP protocol failure."""


class ACPClient:
    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self.reader = reader
        self.writer = writer
        self.request_id = 0

    async def write(self, message: dict[str, Any]) -> None:
        encoded = json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False).encode()
        self.writer.write(encoded + b"\n")
        await self.writer.drain()

    async def request(
        self, method: str, params: dict[str, Any], on_update: Callable[[dict[str, Any]], None] | None = None
    ) -> dict[str, Any]:
        self.request_id += 1
        request_id = self.request_id
        try:
            await self.write({"id": request_id, "method": method, "params": params})
            while True:
                line = await self.reader.readline()
                if not line:
                    raise ACPError(f"Harness UI exited while awaiting {method}")
                frame = json.loads(line)
                if not isinstance(frame, dict) or frame.get("jsonrpc") != "2.0":
                    raise ACPError("Expected a JSON-RPC 2.0 frame from Harness UI")
                if "method" in frame:
                    if "id" in frame:
                        await self.reject_client_request(frame)
                    elif on_update is not None:
                        on_update(frame)
                    continue
                if frame.get("id") != request_id:
                    raise ACPError(f"Unexpected response ID while awaiting {method}")
                if "error" in frame:
                    error = frame["error"]
                    raise ACPError(f"{method}: ACP error {error.get('code')}: {error.get('message')}")
                result = frame.get("result")
                if not isinstance(result, dict):
                    raise ACPError(f"{method}: expected a result object")
                return result
        except (OSError, ValueError) as error:
            raise ACPError(f"{method}: {type(error).__name__} in ACP transport") from error

    async def reject_client_request(self, frame: dict[str, Any]) -> None:
        if frame["method"] == "session/request_permission":
            await self.write({"id": frame["id"], "result": {"outcome": {"outcome": "cancelled"}}})
            return
        await self.write(
            {
                "id": frame["id"],
                "error": {"code": -32601, "message": "Client capability unavailable"},
            }
        )


@asynccontextmanager
async def harness_ui(command: list[str], env: dict[str, str] | None = None) -> AsyncIterator[ACPClient]:
    process = await asyncio.create_subprocess_exec(
        *command, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, limit=FRAME_LIMIT, env=env
    )
    assert process.stdin is not None and process.stdout is not None
    try:
        yield ACPClient(process.stdout, process.stdin)
    finally:
        process.stdin.close()
        try:
            async with asyncio.timeout(5):
                await process.communicate()
        except TimeoutError:
            with suppress(ProcessLookupError):
                process.kill()
            await process.communicate()


async def prompt(
    command: list[str],
    cwd: Path,
    text: str,
    session_id: str | None,
    timeout: float,
    *,
    env: dict[str, str] | None = None,
    on_open: Callable[[str, str], None] | None = None,
) -> dict[str, Any]:
    """Open or resume one session, await the prompt response, and return its evidence."""
    turn_id, input_id = str(uuid4()), str(uuid4())
    async with harness_ui(command, env) as client, asyncio.timeout(timeout):
        hello = await client.request(
            "initialize",
            {
                "protocolVersion": 1,
                "clientInfo": {"name": "a13n-acp", "version": "0.1.0"},
                "clientCapabilities": {"_meta": {PROFILE: {"version": 2}}},
            },
        )
        if hello.get("protocolVersion") != 1 or hello.get("_meta", {}).get(PROFILE, {}).get("version") != 2:
            raise ACPError("Harness UI must advertise ACP v1 and a13n profile v2")

        params: dict[str, Any] = {
            "cwd": str(cwd),
            "mcpServers": [],
            "_meta": {PROFILE: {"version": 2, "unattendedSafeMcpServers": []}},
        }
        if session_id is None:
            opened = await client.request("session/new", params)
            session_id = opened.get("sessionId")
            if not isinstance(session_id, str) or not session_id:
                raise ACPError("Harness UI did not return a session ID")
        else:
            await client.request("session/resume", {**params, "sessionId": session_id})
        if on_open is not None:
            on_open(session_id, turn_id)

        counts: Counter[str] = Counter()
        accepted = False

        def observe(frame: dict[str, Any]) -> None:
            nonlocal accepted
            update = frame.get("params", {})
            if update.get("sessionId") != session_id:
                return
            if frame["method"] == "session/update":
                counts[update["update"]["sessionUpdate"]] += 1
            elif frame["method"] == "_a13n/input_accepted":
                accepted |= update.get("turnId") == turn_id and update.get("inputId") == input_id

        response = await client.request(
            "session/prompt",
            {
                "sessionId": session_id,
                "prompt": [{"type": "text", "text": text}],
                "_meta": {PROFILE: {"version": 2, "turnId": turn_id, "inputIds": [input_id]}},
            },
            observe,
        )
        stop_reason = response.get("stopReason")
        if not isinstance(stop_reason, str) or not stop_reason:
            raise ACPError("Harness UI did not return a prompt stop reason")

    profile = response.get("_meta", {}).get(PROFILE, {})
    return {
        "session_id": session_id,
        "turn_id": turn_id,
        "input_id": input_id,
        "input_accepted": accepted,
        "updates": dict(counts),
        "stop_reason": stop_reason,
        "final_output": profile.get("finalOutput"),
        "final_output_omitted": profile.get("finalOutputOmitted", False),
        "final_message": profile.get("finalMessage"),
        "agent_info": hello.get("agentInfo"),
    }
