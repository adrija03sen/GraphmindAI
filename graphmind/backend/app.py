import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.db import get_db
from graph.graph_engine import GraphEngine
from memory.memory_manager import MemoryManager
from routes import analytics, chat, graph as graph_routes, memory
from services.llm_service import build_llm_service_from_env

load_dotenv()

app = FastAPI(title="GraphMind AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    app.state.db = get_db(os.getenv("DB_PATH", "./data/graphmind.db"))
    app.state.graph = GraphEngine(os.getenv("GRAPH_PATH", "./data/graph.json"))
    app.state.memory_manager = MemoryManager(app.state.graph)
    app.state.llm_service = build_llm_service_from_env()


app.include_router(chat.router, tags=["chat"])
app.include_router(memory.router, tags=["memory"])
app.include_router(graph_routes.router, tags=["graph"])
app.include_router(analytics.router, tags=["analytics"])


@app.get("/")
def root():
    return {
        "name": "GraphMind AI",
        "status": "running",
        "llm_configured": app.state.llm_service.is_configured(),
        "docs": "/docs",
    }
