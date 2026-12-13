from contextlib import asynccontextmanager

from fastapi import FastAPI
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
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



FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")

@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")