"""
Entity & relationship extraction.

Two modes:
1. Rule-based (default, no API key needed) - keyword/regex patterns map
   common support-chat phrasings to (entity_type, name, relation) triples.
   This keeps the whole project runnable offline/out-of-the-box.
2. LLM-based (optional) - if GEMINI_API_KEY is set, `llm_service.extract_entities`
   is used instead, asking Gemini to return structured JSON triples. This
   generalizes far better than regex but requires an API key.

Both paths return the same shape:
    [{"entity_type": "Device", "name": "Dell Laptop", "relation": "OWNS"}, ...]
so `memory_manager.py` doesn't need to know which mode produced them.
"""

import re

ENTITY_TYPES = [
    "User", "Product", "Device", "Issue", "Company", "Person", "Skill",
    "Language", "Location", "Subscription", "Order", "Preference",
    "Project", "Technology", "Date",
]

RELATIONSHIPS = [
    "OWNS", "USES", "WORKS_ON", "HAS_ISSUE", "LIKES", "PREFERS",
    "CONTACTED", "PURCHASED", "RELATED_TO", "MENTIONED", "LOCATED_IN",
]

# Ordered rule patterns: (regex, entity_type, relation)
# Applied against the lowercase message. Capture group 1 is the entity name.
_PATTERNS = [
    (r"\bi own (?:a |an |the )?([\w\s\-]+)", "Device", "OWNS"),
    (r"\bi (?:have|bought) (?:a |an |the )?([\w\s\-]+) laptop", "Device", "OWNS"),
    (r"\bi purchased (?:a |an |the )?([\w\s\-]+)", "Order", "PURCHASED"),
    (r"\bi (?:use|am using) ([\w\s\-\.]+)", "Technology", "USES"),
    (r"\bi know ([\w\s\-\.]+)", "Skill", "USES"),
    (r"\bi also know ([\w\s\-\.]+)", "Skill", "USES"),
    (r"\bmy ([\w\s]+) is (?:draining|broken|not working|faulty|dead)", "Issue", "HAS_ISSUE"),
    (r"\bissue with (?:my |the )?([\w\s]+)", "Issue", "HAS_ISSUE"),
    (r"\bi work on ([\w\s\-]+)", "Project", "WORKS_ON"),
    (r"\bi (?:like|love) ([\w\s\-]+)", "Preference", "LIKES"),
    (r"\bi prefer ([\w\s\-]+)", "Preference", "PREFERS"),
    (r"\bi speak ([\w\s]+)", "Language", "PREFERS"),
    (r"\bi(?:'m| am) (?:based |located )?in ([\w\s]+)", "Location", "LOCATED_IN"),
    (r"\bmy subscription(?: is| to)? ([\w\s]+)", "Subscription", "PURCHASED"),
    (r"\bi contacted ([\w\s]+)", "Company", "CONTACTED"),
    (r"\bi work at ([\w\s]+)", "Company", "WORKS_ON"),
]

_DEVICE_KEYWORDS = ["laptop", "phone", "macbook", "iphone", "tablet", "pc", "desktop"]


def _clean_entity_name(name: str) -> str:
    name = name.strip(" .,!?")
    # Trim trailing connector words a naive regex might over-capture
    for stop in [" and ", " but ", " so ", " because "]:
        if stop in name:
            name = name.split(stop)[0]
    return name[:60].strip()


def extract_entities_rule_based(message: str) -> list[dict]:
    text = message.lower()
    found = []
    for pattern, entity_type, relation in _PATTERNS:
        for match in re.finditer(pattern, text):
            name = _clean_entity_name(match.group(1))
            if not name:
                continue
            # Bump generic "laptop"/"phone" mentions to Device type
            if entity_type == "Skill" and any(k in name for k in _DEVICE_KEYWORDS):
                entity_type = "Device"
            found.append({
                "entity_type": entity_type,
                "name": name.title() if entity_type in ("Device", "Technology", "Company", "Location") else name,
                "relation": relation,
            })

    # Also link device -> issue automatically if both appear in same message
    devices = [f for f in found if f["entity_type"] == "Device"]
    issues = [f for f in found if f["entity_type"] == "Issue"]
    links = []
    for d in devices:
        for i in issues:
            links.append({"source_name": d["name"], "source_type": "Device",
                           "target_name": i["name"], "target_type": "Issue",
                           "relation": "HAS_ISSUE"})

    return found, links


def extract_entities(message: str, use_llm: bool = False, llm_service=None):
    """Main extraction entry point. Falls back to rule-based automatically
    if no llm_service/key is configured."""
    if use_llm and llm_service is not None and llm_service.is_configured():
        try:
            return llm_service.extract_entities(message)
        except Exception:
            pass  # graceful fallback
    return extract_entities_rule_based(message)
