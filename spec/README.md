# Coding agent delegation

Status: design draft · 2026-12-31

A Personal Agent running in a13n Service delegates coding work to Harness UI through Agent Client Protocol. The App design tracks each delegation and delivers attributable outcomes to the same Service thread through its native inbox. M1 uses Harness UI's native ACP v1 server over local stdio.

- [Delegation contract](delegation.md) owns task, session, and turn identity, the Harness tools, and the adapter boundary.
- [M1 Harness UI ACP](m1-harness-ui-acp.md) owns the ACP mapping, execution, delivery, and acceptance criteria.
- [Transport compatibility](backend-compatibility.md) records the version baseline and the Envd reverse-connection research boundary.

Service owns the Personal Agent thread, run, and inbox. The App owns delegation identities, authorization bindings, correlation, and delivery records. Harness UI owns execution, coding conversation history, and repository state. The App uses `saurlax.acp` on a13n Service 1.8.0.
