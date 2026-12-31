"""Exercise the installed distribution, never a sys.path-injected source tree."""

import asyncio
import tomllib
from importlib import metadata
from pathlib import Path

from a13n_service.app_definitions import discover_apps
from packaging.version import Version

PROJECT = tomllib.loads(Path("pyproject.toml").read_text())["project"]


def test_entry_point_discovery():
    installed = metadata.distribution(PROJECT["name"])
    entry = next(item for item in installed.entry_points if item.group == "a13n_service.app_plugins")
    app = entry.load()()
    assert installed.name == "a13n-acp"
    assert entry.name == app.app_id == "saurlax.acp"
    assert app.app_id in PROJECT["entry-points"]["a13n_service.app_plugins"]
    assert Version(installed.version) == Version(PROJECT["version"])
    assert any(item.distribution == installed.name and item.app_id == app.app_id for item in discover_apps())
    assert app.frontend is None


def test_summary_uses_the_supplied_workspace():
    installed = metadata.distribution(PROJECT["name"])
    entry = next(item for item in installed.entry_points if item.group == "a13n_service.app_plugins")
    app = entry.load()()
    route = next(route for router in app.routers for route in router.routes if route.path.endswith("/summary"))
    result = asyncio.run(route.endpoint(workspace_id="wsp_test"))
    assert result.workspace_id == "wsp_test"
    assert result.message == "Your App backend is connected."
    assert route.openapi_extra["x-a13n-mcp"] is True
    assert route.openapi_extra["x-a13n-mcp-effect"] == "read"
