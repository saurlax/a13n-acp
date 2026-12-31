# Delegation contract

## Identity and authority

The App records the origin when a Personal Agent dispatches work. A Service session groups threads; the original **Service thread** is the specific inbox destination. The **Service run** identifies the invocation that requested a dispatch or follow-up. A later run on the same thread can continue the task under current authorization.

The following are conceptual records. IDs exposed by tools are App-owned and opaque.

| Record | Identity and durable meaning |
| --- | --- |
| Task | `task_id` identifies one delegated objective. It retains the owning organization, workspace, Personal Agent, origin thread, initiating run and principal, and execution target. |
| Coding session | `session_id` identifies a reusable coding conversation. Its backend reference includes the target binding, Harness UI data root identity, and ACP session ID. M1 binds one task to one dedicated ACP session. |
| Turn | `turn_id` identifies one requested unit of work within that task and session. It records its ordinal, requesting Service run, immutable accepted input, write receipt and optional remote input and execution references. A turn has at most one committed outcome. |
| Result | Owned by its App turn. It records terminal outcome and evidence, a bounded text summary when available, and optional typed references such as a commit SHA, pull request URL, or backend conversation link. A missing summary is explicit. |
| Delivery | Owned by its App turn. It tracks the stable native submission key, inbox entry ID and optional run ID. An inbox entry can be pending before Service assigns a run. |

The App commits a turn outcome when backend evidence identifies the exact requested input and a terminal execution. Task status summarizes the current delegation and reports the latest turn outcome. Between turns the task is `ready` for another instruction, even after a failed turn when the session is usable. Turn success means the coding backend completed that execution. The Personal Agent evaluates whether the objective was met using the returned evidence. Repository changes, verification, publishing, and user-visible replies have their own authority.

## Harness tools

The App integration exposes three typed tools on the configured Personal Agent via an App-owned Harness plugin factory. The model supplies the objective or instruction and an opaque App identifier where applicable. The invocation supplies the calling identity, origin, and authorization context. The current operator entry point runs a single turn, saves its evidence and can deliver it to an explicitly bound origin. The factory and durable App orchestration are implementation steps after that slice.

| Tool | Inputs | Result |
| --- | --- | --- |
| `coding_dispatch` | Configured `target_id`, short `title`, `instruction`, `request_key` | Stable task, session, and first turn IDs; current acceptance state. |
| `coding_append` | `task_id`, `instruction`, `request_key` | Same task and session, new turn ID; current acceptance state. |
| `coding_status` | `task_id`, optional `turn_id` | Task and session availability, requested or latest turn and reason, result evidence summary, inbox delivery state, observation time and freshness. |

Dispatch and append acknowledge durable App acceptance and return without waiting for the Coding Agent. The worker later submits the write. The caller reuses its request key for a retry of the same intent and uses a fresh key for an intentional new turn. The App binds each key to workspace, origin thread, authorized caller and operation kind, and compares normalized arguments including the task or target. An identical replay returns the same IDs and current state, including after the original turn completes. A conflicting replay fails. Authorization precedes replay lookup. The status tool is read-only and can return last known state with a stale indicator.

M1 admits one unresolved turn per task at a time. An append against an unresolved turn returns `busy` and identifies that turn. A known unreachable target can leave an accepted write pending before outbound submission. A lost remote acknowledgement is reported as `unknown` until reconciled. Status distinguishes App acceptance, remote acknowledgement, running or waiting, terminal outcome, and inbox delivery. A definitive remote rejection is a terminal failure of the App turn with no execution reference. An unavailable or closed coding session blocks further append until its authoritative state is resolved.

## Adapter boundary

The ACP adapter boundary has three operations. Each operation receives the configured target or an already resolved session reference. The App supplies an immutable operation identity on writes.

| Operation | Contract |
| --- | --- |
| `start(target, input, operation_id)` | Opens a dedicated session and submits its first input. Returns known session and input references where available, or an explicit rejection or unknown outcome. Persist the ACP session ID before the first prompt write once the App owns dispatch. |
| `append(session, input, operation_id)` | Submits an ordinary follow-up for a new execution in the same session. The App calls this after the previous App turn resolves. The adapter uses a non-interrupting mode or reports busy when the runtime cannot safely admit it. |
| `inspect(session_or_start, turn_hint)` | Reads current state or reconciles an uncertain start. Returns observation freshness, session availability, and any attributable input, execution and terminal result evidence. A bounded read can return unknown. |

The shared result vocabulary distinguishes `rejected`, `unknown`, `accepted`, `running`, `waiting`, `succeeded`, `failed`, and `cancelled`. `waiting` covers a known block for input or approval and remains unresolved. Transient read failure changes observation freshness. An adapter can report an optional remote turn reference or receipt without asserting an outcome. One requested input can join an existing backend turn on some backends. An adapter must declare that behavior before supporting it and cannot present shared execution as a dedicated successful turn.

Capabilities are per verified target, including protocol version, Harness UI profile version and agent configuration. ACP request IDs correlate replies on the live transport. The a13n profile adds input and committed-result evidence. Neither supplies caller-keyed prompt replay. Cancellation, steering, human approvals, and replayable remote transport need separate capability and recovery contracts.
