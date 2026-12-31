"""A workspace-scoped App using Service-owned authentication and admission."""

from a13n_service.app_definitions import AppDefinition
from a13n_service.tenancy.app_plugins import app_router
from a13n_service.tenancy.requests import WorkspaceId
from pydantic import BaseModel

APP_ID = "saurlax.paseo"
router = app_router(APP_ID)


class Summary(BaseModel):
    workspace_id: str
    message: str


@router.get(
    "/summary",
    name="read_a13n_paseo_summary",
    openapi_extra={"x-a13n-mcp": True, "x-a13n-mcp-effect": "read"},
)
async def summary(workspace_id: WorkspaceId) -> Summary:
    return Summary(workspace_id=workspace_id, message="Your App backend is connected.")


def definition() -> AppDefinition:
    return AppDefinition(
        app_id=APP_ID,
        name="a13n Paseo",
        routers=(router,),
    )
