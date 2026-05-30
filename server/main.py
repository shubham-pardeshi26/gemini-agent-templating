"""FastAPI app: one server, three routers."""

from fastapi import FastAPI

from server.routers import incident, research, startup


app = FastAPI(
    title="GDC Agents v2",
    description="Three multi-agent pipelines: incident commander, research team, startup co-founder.",
    version="0.1.0",
)

app.include_router(incident.router, prefix="/incident", tags=["incident"])
app.include_router(research.router, prefix="/research", tags=["research"])
app.include_router(startup.router, prefix="/startup", tags=["startup"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
