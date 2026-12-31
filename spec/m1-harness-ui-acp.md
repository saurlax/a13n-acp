# M1 Harness UI ACP

M1 runs a coding turn through Harness UI 1.8.0 and delivers its outcome to the original Personal Agent thread in a13n Service 1.8.0. A follow-up reopens the saved Harness UI session and has its own input, result and inbox identity. The [delegation contract](delegation.md) defines the business identities.

## Local transport and evidence

Use an operator-selected executable and fixed workspace, profile, and data root. The App integration binds those settings to an approved workspace target. The host resolves filesystem confinement and provider/tool permissions before launching. Run with a dedicated OS identity and isolated configuration, checkout, and data root between untrusted workspaces. Access to a directory by pathname carries no authority.

Launch `a13n-harness-ui acp --unattended` with stdin and stdout pipes. The transport sends a UTF-8 JSON-RPC 2.0 object per line. Handle diagnostics on stderr and bound protocol frames and waits. Use stdout solely for protocol. One prompt runs at a time per coding session. Treat client callbacks that request permission, external input, local file access or terminal access as unsupported in the local unattended slice.

| Step | Protocol and authority |
| --- | --- |
| Negotiate | `initialize` negotiates ACP `protocolVersion: 1`. Require Harness UI profile `dev.a13n.harness-ui` version 2 for committed result evidence. |
| Create | `session/new` uses the absolute approved `cwd`. M1 supplies empty `mcpServers` and an empty unattended MCP allowlist. The result names the native `sessionId`. |
| Submit | `session/prompt` carries one text input. The profile metadata carries a fresh `turnId` and one `inputId`. |
| Observe | `session/update` is live progress. The profile's `_a13n/input_accepted` identifies when that input reached the primary model request. Consume only updates for the requested session. |
| Complete | The matching prompt response supplies `stopReason`. The profile supplies `finalOutput`, `finalOutputOmitted` and, when available, `finalMessage` with a continuation ID and position. Preserve these distinctions in the result. An RPC error or missing response provides no committed output. |
| Continue | `session/resume` reopens exactly the saved session using the same data root and first saved local root. Resend connection-local options. If resume fails, leave the session unresolved. |

`session/load` replays saved history. M1 uses `session/resume` to avoid mixing historical updates with the new prompt. The operator command starts a fresh subprocess for each turn, including follow-up. The saved result distinguishes the matching input acknowledgement, update counts, and the terminal response. A nonempty update stream carries no success guarantee.

## Notify the original Personal Agent

The operator captures the origin workspace, original Thread, Agent and revision before dispatch and records them with the terminal evidence. Persist that result before any inbox I/O. Use the same pinned IDs when delivering or retrying. In the App integration, derive those values from the authenticated active Service run and record its initiating principal and run ID.

Service 1.8.0 transaction-bound App submissions enforce App ownership of the target thread. For an ordinary existing Personal Agent thread, use the native authenticated `POST /api/v1/threads/{thread_id}/inbox` with a workspace Service Account and a pinned Agent revision. Submit `delivery: "next_run"`, a short App label, and bounded structured result evidence. The result is untrusted data from a separate execution. Scope a stable `Idempotency-Key` to the App turn and retain the same principal and body on every retry. Replaying the inbox request reuses its native entry, even when an earlier response was lost. The entry ID identifies inbox admission. Its consuming run can appear later when Service advances the original thread. [Pinned native submission code](https://github.com/converge-ai-labs/agent-foundation/blob/release/a13n-service-v1.8.0/packages/a13n-service/a13n_service/runs/submit.py) · [Pinned inbox contract](https://github.com/converge-ai-labs/agent-foundation/blob/release/a13n-service-v1.8.0/docs/a13n-service/agents-and-runs.md).

The App integration persists the turn and delivery intent, revalidates the originating principal and App enablement before dispatch and delivery, and retries Service admission using the same request body and key. Process-local workers carry ACP I/O outside database transactions. A paused or waiting Service thread follows native inbox eligibility. A removed thread, revoked credential, or mismatched workspace blocks delivery.

## Loss and acceptance

A timeout or process loss after possible prompt dispatch leaves the turn outcome unknown. ACP request IDs and a13n input IDs correlate evidence and do not provide an idempotent prompt resubmission API. The App integration claims work durably, persists the session ID before prompt I/O, and prevents concurrent writes to the same session while a prior effect is unknown. Reopen the saved session for inspection using the profile's transcript and saved-output reads. Commit an outcome only with evidence for the exact requested input. An absent or truncated read has limited evidentiary value.

| Acceptance case | Observable result |
| --- | --- |
| Native ACP | A real Harness UI subprocess negotiates v1/profile v2, creates a session, acknowledges the input, streams at least one update, and returns a terminal answer with committed evidence. |
| Resume | A second subprocess opens the same saved session and produces a different turn ID and answer using its earlier context. |
| Original inbox | The same bound Service thread receives one entry for each saved turn. An identical delivery replay returns the same entry. A Service run consumes the entry when eligible. |
| Failure and isolation | Invalid origin IDs or credentials stop inbox admission. Timeout or lost stdout causes no automatic re-prompt or success notification. An unauthorized ACP client callback receives a refusal. |

The operator command implements the local ACP connection, single-turn evidence and native inbox submission. App-owned Harness tool registration, durable task orchestration and unattended inbox recovery belong to the production integration.
