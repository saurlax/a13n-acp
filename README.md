# a13n-acp

[![CI](https://github.com/saurlax/a13n-acp/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/saurlax/a13n-acp/actions/workflows/build.yml)
[![Python](https://img.shields.io/badge/Python-3.13%2B-blue)](https://www.python.org/downloads/)

a13n-acp runs local coding turns in Harness UI 1.8.0 over Agent Client Protocol (ACP) v1 and sends saved results to the original a13n Service Personal Agent thread. The package registers the `saurlax.acp` Service App and provides an operator CLI for running, resuming, and delivering turns.

## Getting started

Install Python 3.13 and uv. Run these commands from the repository root to load the App through its Service entry point.

```sh
uv sync
uv run --with pytest python -m pytest tests -q
```

## Run a local ACP turn

Install and configure Harness UI 1.8.0 on the same host. The command launches `a13n-harness-ui acp --unattended` with the configured tool permissions. Use an approved checkout and select a dedicated configuration and data root as needed with `--config` and `--data-root`.

```sh
uv run python -m a13n_acp prompt --cwd . --text "Summarize this repository without editing files." --output first.json
uv run python -m a13n_acp prompt --cwd . --session-id SESSION_ID --text "Summarize the test entry points." --output second.json
```

Use the `session_id` from the first command for `SESSION_ID`. The JSON file records input acceptance, session update counts, the stop reason and committed final output when available. Keep the same Harness UI data root and workspace when reopening a saved session. A lost prompt response leaves the outcome uncertain. Inspect the saved Harness UI session before submitting again.

To deliver a result, supply `--workspace-id`, `--thread-id`, `--agent-id`, and `--agent-revision-id` from the original Personal Agent conversation when running `prompt`. With `A13N_ACP_SERVICE_API_KEY` set to a credential for that workspace, add `--notify-service SERVICE_ORIGIN` to deliver automatically after saving the result. To deliver or retry an existing result with the same Service Account, run:

```sh
uv run python -m a13n_acp notify --service-url SERVICE_ORIGIN --result first.json
```

## Run the Service App locally

For a local Service instance on Linux or macOS, install Make and Docker Compose with `start_interval` support and run `make dev`. Sign in at the printed Console URL. With workspace read access, request `GET /api/v1/apps/saurlax.acp/summary` to check the App registration.

## Configuration

On first startup, `plugins.bootstrap_enabled_apps` in `service.dev.toml` enables the App for the local organization. Manage subsequent changes in Console under Organization settings → App plugins.

## Development

| Command | Purpose |
| --- | --- |
| `uv run ruff check src tests scripts` | Lint Python sources |
| `uv run --with pytest python -m pytest tests -q` | Test package discovery, ACP correlation and inbox requests |
| `uv build --wheel --sdist` | Build both distributions |
| `make verify` | Check formatting, build and test the installed wheel on Linux or macOS |

## Technical references

- [App definition](src/a13n_acp/app.py)
- [a13n Service App plugins](https://a13n.dev/docs/a13n-service/app-plugins/)
- [Design and milestones](spec/README.md)
- [Harness UI ACP](https://a13n.dev/docs/a13n-harness-ui/agent-client-protocol/)
- [ACP v1](https://agentclientprotocol.com/protocol/v1/overview)
