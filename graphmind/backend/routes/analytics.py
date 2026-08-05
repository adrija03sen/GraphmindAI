from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/analytics")
def analytics(request: Request):
    db = request.app.state.db
    graph = request.app.state.graph
    counters = db.analytics()
    graph_stats = graph.stats()
    return {
        "total_conversations": counters.get("total_conversations", 0),
        "total_messages": counters.get("total_messages", 0),
        "graph_nodes": graph_stats["total_nodes"],
        "graph_edges": graph_stats["total_edges"],
        "memory_hits": counters.get("memory_hits", 0),
        "memory_misses": counters.get("memory_misses", 0),
        "top_relationships": graph_stats["top_relationships"],
        "most_connected_node": graph_stats["most_connected_node"],
    }
