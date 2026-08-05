# GraphMind AI — Graph-Based Memory & Multi-Agent Support System

A customer-support assistant that remembers users through a **knowledge graph**
instead of linear chat history. Every message is parsed for entities
("Dell laptop", "battery issue", "Python") and relationships (`OWNS`,
`HAS_ISSUE`, `USES`), which are written into a graph. Before every LLM call,
the graph is traversed from the user outward to build grounded context.

> **Scope note:** the original spec asked for a very large feature set
> (landing page, bookmarks, timeline replay, image export, etc.). This build
> prioritizes a genuinely working core — chat, graph memory, multi-agent
> pipeline, graph visualization, memory management, and analytics — over a
> long list of stubs. Lower-priority extras are listed under Roadmap below
> and are straightforward to add on top of the existing interfaces.

---

## 1. Architecture

```
┌─────────────┐      HTTP/JSON      ┌────────────────────────────────────┐
│   Frontend  │  ─────────────────▶ │              Backend                │
│ React + TS  │                     │             FastAPI                 │
│ Tailwind    │  ◀───────────────── │                                      │
│ React Flow  │                     │  ┌────────────────────────────────┐  │
└─────────────┘                     │  │  Multi-Agent Pipeline           │  │
                                     │  │  Router → Intent Detection      │  │
                                     │  │  → Retrieve Memory → Reasoning  │  │
                                     │  │  → Fact Verification            │  │
                                     │  │  → Safety Check                 │  │
                                     │  │  → Response Generator           │  │
                                     │  │  → Memory Update                │  │
                                     │  └────────────┬─────────────────────┘  │
                                     │               │                        │
                                     │  ┌────────────▼─────────────────────┐  │
                                     │  │  MemoryManager                    │  │
                                     │  │  (entity extraction + retrieval)  │  │
                                     │  └────────────┬─────────────────────┘  │
                                     │               │                        │
                                     │  ┌────────────▼─────────────────────┐  │
                                     │  │  GraphEngine (NetworkX)            │ │
                                     │  │  add/remove node & edge,           │ │
                                     │  │  search, neighbors, path,          │ │
                                     │  │  subgraph, save/load JSON          │ │
                                     │  └────────────┬─────────────────────┘  │
                                     │               │                        │
                                     │  ┌────────────▼─────────────────────┐  │
                                     │  │  SQLite (conversations, messages,  │ │
                                     │  │  analytics counters)               │ │
                                     │  └────────────────────────────────┘  │
                                     │                                      │
                                     │  services/llm_service.py             │
                                     │  → Gemini if GEMINI_API_KEY is set,  │
                                     │    else deterministic local fallback  │
                                     └────────────────────────────────────┘
```

### How graph memory works

1. User sends a message, e.g. *"I own a Dell laptop."*
2. `MemoryManager` extracts entities/relations (rule-based by default,
   or via Gemini if configured) → `Device: Dell Laptop`, relation `OWNS`.
3. `GraphEngine.add_node` / `add_edge` write `User --OWNS--> Dell Laptop`
   into a `networkx.MultiDiGraph`, persisted to `data/graph.json`.
4. Later: *"My battery is draining."* → creates `Issue: battery` and,
   because a `Device` was already mentioned in memory, automatically links
   `Dell Laptop --HAS_ISSUE--> battery`.
5. Later: *"Is my warranty still valid?"* → `MemoryManager` searches the
   graph, finds the `User` node, traverses 2 hops outward, and returns a
   context string like:
   ```
   User --OWNS--> Dell Laptop
   Dell Laptop --HAS_ISSUE--> battery
   ```
   This is injected into the LLM prompt instead of replaying the entire
   chat log — the assistant reasons over facts, not transcript.

Nodes are de-duplicated by `type:normalized_name` (e.g. `Device:dell laptop`),
so repeated mentions increment a `mention_count` instead of creating
duplicate nodes.

---

## 2. Folder structure

```
graphmind/
├── backend/
│   ├── app.py                    # FastAPI entrypoint, app.state wiring
│   ├── requirements.txt
│   ├── .env.example
│   ├── routes/
│   │   ├── chat.py                # POST /chat, GET /conversations
│   │   ├── memory.py               # /memory* CRUD + search
│   │   ├── graph.py                 # /graph, /graph/export, /graph/path
│   │   └── analytics.py             # /analytics
│   ├── agents/
│   │   └── pipeline.py             # 9-stage multi-agent pipeline
│   ├── memory/
│   │   ├── entity_extractor.py     # rule-based + LLM-pluggable extraction
│   │   └── memory_manager.py       # orchestrates extraction + graph writes
│   ├── graph/
│   │   ├── graph_engine.py         # NetworkX wrapper (the graph engine API)
│   │   └── neo4j_adapter_stub.py   # documents the future Neo4j swap-in
│   ├── database/
│   │   └── db.py                   # SQLite: conversations, messages, analytics
│   ├── services/
│   │   └── llm_service.py          # Gemini wrapper + offline fallback
│   ├── models/
│   │   └── schemas.py              # Pydantic request/response models
│   └── utils/                      # (reserved for shared helpers)
│
└── frontend/
    ├── package.json
    ├── vite.config.ts / tsconfig.json / tailwind.config.js
    ├── .env.example
    └── src/
        ├── main.tsx / App.tsx / index.css
        ├── types/index.ts          # shared TS types
        ├── services/api.ts         # typed fetch client
        ├── components/
        │   ├── Sidebar.tsx         # New Chat / History / nav
        │   ├── ChatWindow.tsx      # message list + input, auto-scroll
        │   ├── MessageBubble.tsx   # markdown, code highlighting, copy
        │   ├── GraphView.tsx       # React Flow graph (search/highlight/minimap)
        │   └── StatsCard.tsx
        └── pages/
            ├── ChatPage.tsx
            ├── GraphPage.tsx
            ├── MemoryPage.tsx
            ├── DashboardPage.tsx
            └── SettingsPage.tsx
```

---

## 3. Setup

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # optionally add GEMINI_API_KEY
uvicorn app:app --reload
```

Runs at `http://localhost:8000` (docs at `/docs`). **No API key required** —
without `GEMINI_API_KEY`, entity extraction and responses use a local
rule-based engine so the whole app works immediately.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env        # VITE_API_URL, defaults to http://localhost:8000
npm run dev
```

Runs at `http://localhost:5173`.

---

## 4. API reference

| Method | Path | Description |
|---|---|---|
| POST | `/chat` | Send a message, run the multi-agent pipeline, get a response |
| GET | `/conversations` | List conversations |
| GET | `/conversations/{id}/messages` | Get message history for a conversation |
| POST | `/memory/add` | Manually add a memory node/edge |
| GET | `/memory` | Graph stats (nodes, edges, most connected, recent) |
| GET | `/memory/search?q=` | Search nodes by name |
| DELETE | `/memory/node/{id}` | Delete a node (and its edges) |
| DELETE | `/memory/edge/{source}/{target}/{key}` | Delete a specific edge |
| GET | `/memory/neighbors/{id}` | Get a node's direct neighbors |
| GET | `/graph` | Full graph in React-Flow-friendly node/edge format |
| GET | `/graph/export` | Download the raw graph as JSON |
| GET | `/graph/path?source=&target=` | Shortest path between two nodes |
| GET | `/analytics` | Dashboard metrics |

### Sample request

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I own a Dell laptop."}'
```

```json
{
  "conversation_id": "b3f1...",
  "response": "Based on what I remember about you:\nUser --OWNS--> Dell Laptop\n\n...",
  "memory_hit": true,
  "created_entities": [
    {"entity_type": "Device", "name": "Dell Laptop", "relation": "OWNS", "node_id": "Device:dell laptop"}
  ],
  "pipeline_steps": [
    {"agent": "Router", "output": "Routed to support pipeline", "ts": 1785768638.8},
    {"agent": "Intent Detection", "output": "intent=fact_statement", "ts": 1785768638.8},
    {"agent": "Retrieve Memory", "output": "1 entities linked, memory_hit=True", "ts": 1785768638.8},
    {"agent": "Reasoning Agent", "output": "Draft response generated", "ts": 1785768638.8},
    {"agent": "Fact Verification", "output": "No contradictions detected against graph context.", "ts": 1785768638.8},
    {"agent": "Safety Check", "output": "passed", "ts": 1785768638.8},
    {"agent": "Response Generator", "output": "Final response ready", "ts": 1785768638.8},
    {"agent": "Memory Update", "output": "Graph now has updated context for 2 node(s)", "ts": 1785768638.8},
    {"agent": "Return Response", "output": "Sent to user", "ts": 1785768638.8}
  ]
}
```

### Sample conversation (verified against the running server)

```
User: I use Python and I also know FastAPI.
AI:   Based on what I remember about you:
      User --USES--> Python
      User --USES--> fastapi
      Regarding "I use Python and I also know FastAPI." - could you tell me
      a bit more about what you'd like help with?

User: My battery is draining.
AI:   Based on what I remember about you:
      User --OWNS--> Dell Laptop
      User --HAS_ISSUE--> battery
      ...

User: Is my warranty still valid?
AI:   Based on what I remember about you:
      User --OWNS--> Dell Laptop
      User --HAS_ISSUE--> battery
      Regarding "Is my warranty still valid?" - I don't have warranty
      information on file yet, but I can see your device and issue history.
```

---

## 5. UI

Kept intentionally minimal and standard, as requested — a dark, single-accent
(indigo) app shell rather than a marketing landing page:

- **Chat** — sidebar with New Chat / history / nav, ChatGPT-style bubbles,
  markdown + syntax-highlighted code, copy button, auto-scroll, typing
  indicator, memory-hit badges on responses.
- **Memory Graph** — React Flow canvas, color-coded by entity type, node
  search with dimming/highlighting, click-to-highlight relationships,
  MiniMap, zoom/pan controls, JSON export.
- **Memory** — node/edge stats, search, delete, recent nodes, top
  relationship types.
- **Dashboard** — conversations, messages, graph size, memory hit/miss
  counters, top relationships.
- Empty states, loading skeletons, and inline error banners (e.g. "backend
  unreachable") are implemented throughout rather than left blank.

---

## 6. Future roadmap

- **Neo4j** — `graph/neo4j_adapter_stub.py` documents the exact interface
  (`add_node`, `add_edge`, `search_node`, `get_neighbors`, `find_path`,
  `subgraph`, `stats`, `to_frontend_json`) a `Neo4jGraphEngine` would
  implement with Cypher `MERGE`/`MATCH`, as a drop-in swap for `GraphEngine`.
- **LangGraph** — the current `agents/pipeline.py` is a straightforward
  sequential pipeline; it maps cleanly onto a LangGraph `StateGraph` if
  conditional branching (e.g. skip reasoning on safety-blocked input) or
  parallel agents are needed later.
- **Redis** — swap SQLite's conversation cache for Redis if multi-instance
  deployment is needed; the `Database` class's public methods would stay
  the same.
- **Vector database** — entity/relationship text could be embedded and
  stored in a vector DB (e.g. pgvector, Pinecone) for semantic (not just
  substring) memory search, layered alongside the existing graph traversal.
- **Not yet built**: conversation replay/timeline view, memory confidence
  scoring, graph image export, bookmarks. These are additive UI features on
  top of the existing `/memory` and `/graph` endpoints and don't require
  backend redesign.

---

## 7. Screenshots (described)

- **Chat page**: left sidebar (indigo "New Chat" button, nav, history list)
  + right chat pane with dark bubbles, markdown-rendered assistant replies,
  a small green "Used graph memory" tag under grounded responses.
- **Graph page**: full-bleed dark canvas, colored circular-ish nodes grouped
  in rings by entity type, a floating search box top-left, MiniMap
  bottom-right, zoom controls bottom-left.
- **Memory page**: three stat cards (Nodes / Edges / Most Connected) above a
  search bar and a list of recent nodes with delete icons.
- **Dashboard**: a 3×2 grid of stat cards (conversations, nodes, edges,
  memory hits/misses, messages) plus a row of relationship-type pills.
