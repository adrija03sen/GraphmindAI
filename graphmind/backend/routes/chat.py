import uuid

from fastapi import APIRouter, Request

from agents.pipeline import run_pipeline
from models.schemas import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request):
    db = request.app.state.db
    memory_manager = request.app.state.memory_manager
    llm_service = request.app.state.llm_service

    conversation_id = req.conversation_id or str(uuid.uuid4())
    is_new = conversation_id not in {c["id"] for c in db.list_conversations()}
    if is_new:
        title = (req.message[:40] + "...") if len(req.message) > 40 else req.message
        db.create_conversation(conversation_id, title or "New conversation")

    recent = db.get_recent_message_texts(conversation_id)

    state = run_pipeline(
        message=req.message,
        memory_manager=memory_manager,
        llm_service=llm_service,
        recent_messages=recent,
        use_llm=req.use_llm,
    )

    db.add_message(conversation_id, "user", req.message, memory_hit=state["memory_result"]["memory_hit"])
    db.add_message(conversation_id, "assistant", state["final_response"], memory_hit=False)

    return ChatResponse(
        conversation_id=conversation_id,
        response=state["final_response"],
        memory_hit=state["memory_result"]["memory_hit"],
        created_entities=state["memory_result"]["created_entities"],
        pipeline_steps=state["steps"],
    )


@router.get("/conversations")
def list_conversations(request: Request):
    return request.app.state.db.list_conversations()


@router.get("/conversations/{conversation_id}/messages")
def get_messages(conversation_id: str, request: Request):
    return request.app.state.db.get_messages(conversation_id)
