from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.agent.graph import build_graph
from app.api.routes import router
from app.checkpoint import open_sqlite_checkpointer
from app.config import settings
from app.services.investigations import InvestigationService


@asynccontextmanager
async def lifespan(app: FastAPI):
    with open_sqlite_checkpointer(settings.db_path) as checkpointer:
        app.state.investigations = InvestigationService(build_graph(checkpointer))
        yield


app = FastAPI(title="Forensic Log Analysis Agent API", lifespan=lifespan)
app.include_router(router)
