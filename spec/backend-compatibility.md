# ACP and deployment compatibility

| Surface | M1 baseline |
| --- | --- |
| Agent Client Protocol | ACP v1 over local stdio. JSON-RPC methods return replies, session updates are one-way notifications. |
| Harness UI | Version 1.8.0 with profile v2 and native local session persistence. The server supports Windows, macOS and Linux. Check both the executable's version and capabilities at the actual target. |
| a13n Service | Version 1.8.0. Native Inbox HTTP API wakes an eligible ordinary Personal Agent thread under a scoped Service Account. |

ACP provides portable conversation primitives. The a13n profile supplies the input-acceptance event and committed continuation reference used by the M1 adapter. Keep profile features optional in any future generic ACP adapter. [ACP v1](https://agentclientprotocol.com/protocol/v1/overview) · [Prompt turn](https://agentclientprotocol.com/protocol/v1/prompt-turn) · [Harness UI 1.8.0 ACP guide](https://github.com/converge-ai-labs/agent-foundation/blob/release/a13n-harness-ui-v1.8.0/docs/a13n-harness-ui/agent-client-protocol.md).

The Service App uses the standard entry-point and App definition. The channels App is a local reference for validating Service run identity, checking workspace and App enablement, and scheduling replica-safe work. [App plugin guide](https://a13n.dev/docs/a13n-service/app-plugins/) · [Service result association](https://a13n.dev/docs/a13n-service/stream-and-read-results/).

## Remote Envd research

Investigate using the existing `websocket_envd` provider, where an operator-managed Envd makes an outbound authenticated WebSocket connection to its Host. Envd exposes execution Environment operations and lifetime independently from ACP session IDs. The candidate design launches Harness UI on the designated Device through a scoped Environment session and forwards an ACP byte stream to the client.

Validate whether the Process APIs preserve independent stdin, stdout and stderr, message framing, backpressure and half-close semantics. Verify device enrollment, workspace-to-device grants, reconnect and revocation behavior, bounds on process lifetime after a link failure, and durable Harness UI session storage on the Device. Treat Envd execution reattachment and ACP conversation resume as separate operations. Choose the transport only after a real split-host probe verifies those properties. [Remote Envd](https://a13n.dev/docs/environments/remote-envd/) · [Envd session and output operations](https://a13n.dev/docs/a13n-envd/operations/).
