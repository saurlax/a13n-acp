"""Exercise subprocess correlation and the native inbox request contract."""

import asyncio
import json
import sys
from io import BytesIO
from textwrap import dedent

from a13n_acp import __main__ as cli
from a13n_acp.acp import prompt


def test_followup_uses_exact_session_and_terminal_result(tmp_path):
    peer = dedent("""
        import json
        import sys

        def send(**frame):
            print(json.dumps({"jsonrpc": "2.0", **frame}), flush=True)

        for line in sys.stdin:
            message = json.loads(line)
            method, params = message["method"], message["params"]
            if method == "initialize":
                result = {"protocolVersion": 1, "_meta": {"dev.a13n.harness-ui": {"version": 2}}}
            elif method == "session/resume":
                assert params["sessionId"] == "saved"
                assert params["mcpServers"] == []
                result = {}
            else:
                assert method == "session/prompt"
                ids = params["_meta"]["dev.a13n.harness-ui"]
                send(method="session/update", params={"sessionId": "other", "update": {"sessionUpdate": "wrong"}})
                send(method="session/update", params={
                    "sessionId": "saved",
                    "update": {"sessionUpdate": "agent_message_chunk", "content": {"type": "text", "text": "live"}},
                })
                send(method="_a13n/input_accepted", params={
                    "sessionId": "saved", "turnId": ids["turnId"], "inputId": ids["inputIds"][0],
                })
                result = {"stopReason": "end_turn", "_meta": {"dev.a13n.harness-ui": {"finalOutput": "saved final"}}}
            send(id=message["id"], result=result)
        """)
    result = asyncio.run(prompt([sys.executable, "-c", peer], tmp_path, "continue", "saved", 10))
    assert result["session_id"] == "saved"
    assert result["input_accepted"] is True
    assert result["updates"] == {"agent_message_chunk": 1}
    assert result["stop_reason"] == "end_turn"
    assert result["final_output"] == "saved final"


def test_inbox_replay_uses_same_body_and_turn_key(monkeypatch):
    requests = []

    class Inbox:
        def open(self, request, *, timeout):
            requests.append(request)
            return BytesIO(b'{"thread":{"id":"th_1"},"entry":{"id":"entry_1"},"run":null}')

    monkeypatch.setattr(cli, "build_opener", lambda _: Inbox())
    turn = "f87a943e-877d-4b1e-8cd3-b130d35d4751"
    result = {
        "origin": {"workspace_id": "ws_1", "thread_id": "th_1", "agent_id": "agt_1", "agent_revision_id": "agr_1"},
        "turn_id": turn,
        "session_id": "acp_session",
        "stop_reason": "end_turn",
        "final_output": "done",
    }
    for _ in range(2):
        assert cli.notify("http://127.0.0.1:8000", "local-test-credential", result)["entry_id"] == "entry_1"
    assert (
        requests[0].get_header("Idempotency-key") == requests[1].get_header("Idempotency-key") == f"saurlax.acp:{turn}"
    )
    assert requests[0].data == requests[1].data
    assert requests[0].full_url.endswith("/api/v1/threads/th_1/inbox")
    body = json.loads(requests[0].data)
    assert body["delivery"] == "next_run"
    assert body["agent_revision_id"] == "agr_1"
    assert body["input"]["content"][1]["value"]["final_output"] == "done"
