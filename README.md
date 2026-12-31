# a13n-paseo

[![CI](https://github.com/saurlax/a13n-paseo/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/saurlax/a13n-paseo/actions/workflows/build.yml)
[![Python](https://img.shields.io/badge/Python-3.13%2B-blue)](https://www.python.org/downloads/)

a13n-paseo is a backend App for a13n Service 1.8.0. The starter package registers `saurlax.paseo` and exposes a workspace summary endpoint.

The planned integration lets a personal agent delegate coding tasks to Paseo and receive results in the original a13n thread. Task dispatch and completion callbacks are in design.

## Getting started

Install Python 3.13 and uv. Run these commands from the repository root to load the App through its Service entry point.

```sh
uv sync
uv run --with pytest python -m pytest tests -q
```

For a local Service instance on Linux or macOS, install Make and Docker Compose with `start_interval` support and run `make dev`. Sign in at the printed Console URL. With workspace read access, request `GET /api/v1/apps/saurlax.paseo/summary` to check the App registration.

## Configuration

On first startup, `plugins.bootstrap_enabled_apps` in `service.dev.toml` enables the App for the local organization. Manage subsequent changes in Console under Organization settings → App plugins.

## Development

| Command | Purpose |
| --- | --- |
| `uv run ruff check src tests scripts` | Lint Python sources |
| `uv run --with pytest python -m pytest tests -q` | Test discovery and workspace routing |
| `uv build --wheel --sdist` | Build both distributions |
| `make verify` | Check formatting, build and test the installed wheel on Linux or macOS |

## Technical references

- [App definition](src/a13n_paseo/app.py)
- [a13n Service App plugins](https://a13n.dev/docs/a13n-service/app-plugins/)
- [Paseo MCP server](https://github.com/getpaseo/paseo/blob/v0.22.4/public-docs/mcp.md)
- [Paseo plugin hooks](https://github.com/getpaseo/paseo/blob/v0.22.4/public-docs/reference/plugins.md)
