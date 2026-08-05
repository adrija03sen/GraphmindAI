import networkx as nx
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

router = APIRouter()


@router.get("/graph")
def get_graph(request: Request):
    return request.app.state.graph.to_frontend_json()


@router.get("/graph/export")
def export_graph(request: Request):
    data = nx.node_link_data(request.app.state.graph.graph, edges="edges")
    return JSONResponse(content=data, headers={
        "Content-Disposition": "attachment; filename=graphmind_export.json"
    })


@router.get("/graph/path")
def graph_path(source: str, target: str, request: Request):
    path = request.app.state.graph.find_path(source, target)
    return {"path": path}
