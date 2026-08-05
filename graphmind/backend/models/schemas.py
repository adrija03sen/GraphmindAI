from typing import Optional

from pydantic import BaseModel


class ChatRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str
    use_llm: bool = False


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    memory_hit: bool
    created_entities: list[dict]
    pipeline_steps: list[dict]


class AddMemoryRequest(BaseModel):
    entity_type: str
    name: str
    relation: str
    target_type: Optional[str] = None
    target_name: Optional[str] = None


class SearchQuery(BaseModel):
    query: str
