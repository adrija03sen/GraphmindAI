from fastapi import APIRouter, HTTPException, Request

from models.schemas import AddMemoryRequest

router = APIRouter()


@router.post("/memory/add")
def add_memory(req: AddMemoryRequest, request: Request):
    graph = request.app.state.graph
    user_id = graph.add_node("User", "User")
    entity_id = graph.add_node(req.entity_type, req.name)
    graph.add_edge(user_id, entity_id, req.relation)

    if req.target_type and req.target_name:
        target_id = graph.add_node(req.target_type, req.target_name)
        graph.add_edge(entity_id, target_id, "RELATED_TO")

    return {"node_id": entity_id, "status": "created"}


@router.get("/memory")
def get_memory(request: Request):
    return request.app.state.graph.stats()


@router.get("/memory/search")
def search_memory(q: str, request: Request):
    return request.app.state.graph.search_node(q)


@router.delete("/memory/node/{node_id}")
def delete_node(node_id: str, request: Request):
    ok = request.app.state.graph.remove_node(node_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Node not found")
    return {"status": "deleted", "node_id": node_id}


@router.delete("/memory/edge/{source_id}/{target_id}/{key}")
def delete_edge(source_id: str, target_id: str, key: int, request: Request):
    ok = request.app.state.graph.remove_edge(source_id, target_id, key)
    if not ok:
        raise HTTPException(status_code=404, detail="Edge not found")
    return {"status": "deleted"}


@router.get("/memory/neighbors/{node_id}")
def neighbors(node_id: str, request: Request):
    return request.app.state.graph.get_neighbors(node_id)
