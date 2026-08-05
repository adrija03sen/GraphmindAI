"""
LLMService wraps the Gemini API. If no GEMINI_API_KEY is present, every
method falls back to a lightweight rule-based implementation so the whole
project runs end-to-end out of the box with zero external dependencies
or cost. Swap in a real key at any time via the .env file - no code
changes needed.
"""

import json
import os

_SYSTEM_PROMPT = """You are GraphMind AI, a customer support assistant with
access to a knowledge graph of remembered facts about the user. Use the
provided GRAPH CONTEXT to ground your answer. If the context doesn't
contain the answer, say so honestly rather than guessing. Be concise and
helpful."""


class LLMService:
    def __init__(self, api_key: str | None = None, model: str = "gemini-1.5-flash"):
        self.api_key = api_key
        self.model_name = model
        self._model = None
        if self.is_configured():
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._model = genai.GenerativeModel(self.model_name, system_instruction=_SYSTEM_PROMPT)
            except Exception:
                self._model = None

    def is_configured(self) -> bool:
        return bool(self.api_key) and self.api_key.strip() != ""

    # ------------------------------------------------------------------ #
    # Chat response generation
    # ------------------------------------------------------------------ #
    def generate_response(self, message: str, graph_context: str, recent_messages: list[str]) -> str:
        if self._model is not None:
            try:
                prompt = self._build_prompt(message, graph_context, recent_messages)
                result = self._model.generate_content(prompt)
                return result.text.strip()
            except Exception as e:
                return self._fallback_response(message, graph_context, error=str(e))
        return self._fallback_response(message, graph_context)

    def _build_prompt(self, message: str, graph_context: str, recent_messages: list[str]) -> str:
        history = "\n".join(recent_messages[-6:])
        return (
            f"GRAPH CONTEXT (remembered facts):\n{graph_context or '(none yet)'}\n\n"
            f"RECENT CONVERSATION:\n{history}\n\n"
            f"USER MESSAGE:\n{message}\n\n"
            f"Respond to the user, using GRAPH CONTEXT to personalize your answer "
            f"when relevant."
        )

    def _fallback_response(self, message: str, graph_context: str, error: str | None = None) -> str:
        """A deterministic, still-useful reply used when no Gemini key is
        configured (or a call fails). It surfaces graph context directly so
        the graph-memory concept is visible in the demo without needing an
        API key."""
        prefix = ""
        if error:
            prefix = "(LLM call failed, using local fallback)\n\n"
        if graph_context:
            return (
                f"{prefix}Based on what I remember about you:\n{graph_context}\n\n"
                f"Regarding \"{message.strip()}\" - could you tell me a bit more "
                f"about what you'd like help with? I've noted the details above "
                f"and will use them to assist you."
            )
        return (
            f"{prefix}Thanks for your message: \"{message.strip()}\". "
            f"I don't have any remembered context about you yet, but as we "
            f"chat I'll start building a memory graph of what you tell me "
            f"(devices, issues, preferences, etc.) so I can give more "
            f"personalized support over time."
        )

    # ------------------------------------------------------------------ #
    # Entity extraction (LLM mode)
    # ------------------------------------------------------------------ #
    def extract_entities(self, message: str):
        """Ask Gemini to return structured entity/relationship triples as
        JSON. Only called when is_configured() is True."""
        schema_hint = (
            "Return ONLY minified JSON, no markdown, no commentary, in this exact shape:\n"
            '{"triples": [{"entity_type": "Device", "name": "Dell Laptop", "relation": "OWNS"}], '
            '"links": []}\n'
            "Valid entity_type values: User, Product, Device, Issue, Company, Person, Skill, "
            "Language, Location, Subscription, Order, Preference, Project, Technology, Date.\n"
            "Valid relation values: OWNS, USES, WORKS_ON, HAS_ISSUE, LIKES, PREFERS, CONTACTED, "
            "PURCHASED, RELATED_TO, MENTIONED, LOCATED_IN."
        )
        prompt = f"Extract entities and relationships from this user message:\n\"{message}\"\n\n{schema_hint}"
        result = self._model.generate_content(prompt)
        text = result.text.strip().strip("`").replace("json\n", "")
        data = json.loads(text)
        return data.get("triples", []), data.get("links", [])


def build_llm_service_from_env() -> LLMService:
    return LLMService(
        api_key=os.getenv("GEMINI_API_KEY"),
        model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
    )
