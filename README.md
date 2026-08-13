# 🧠 GraphMindAI

GraphMindAI is an AI-powered conversational system that uses a **knowledge graph to store, connect, and retrieve contextual information** from conversations.

Unlike a basic chatbot that relies mainly on the latest conversation messages, GraphMindAI represents information as **entities and relationships**, allowing the system to retrieve relevant context and provide more informed responses.

## ✨ Features

* 🤖 AI-powered conversational interface
* 🧠 Knowledge graph-based memory
* 🔗 Entity and relationship extraction
* 🔍 Context-aware information retrieval
* 💬 Maintains relevant conversation context
* ❓ Query-specific context retrieval
* 🧩 Modular graph-based architecture
* 🔄 Supports continuous interaction with previously stored information

## 🏗️ How It Works

The system follows a graph-based approach:

```text
User Message
     ↓
Message Processing
     ↓
Entity / Relationship Identification
     ↓
Knowledge Graph
     ↓
Context Retrieval
     ↓
AI Response Generation
     ↓
Response to User
```

### 1. User Input

The user sends a message or question to the chatbot.

### 2. Message Processing

The `process_message` pipeline processes the input and determines which entities or pieces of information are relevant.

### 3. Knowledge Graph

Important information is represented as a graph consisting of:

* **Nodes** → entities such as people, places, concepts, or objects
* **Edges** → relationships between those entities
* **Properties** → additional information associated with entities

For example:

```text
        works_at
   ┌───────────────┐
   ↓               │
[Adrija] ───────→ [Company]
   │
   │ studies
   ↓
[Computer Science]
```

This structure makes it possible to connect information instead of treating every message as isolated text.

### 4. Context Retrieval

GraphMindAI retrieves information from the graph that is relevant to the current interaction.

The project contains a dedicated:

```python
retrieve_context_for_query()
```

method for query-specific retrieval.

The main conversational pipeline can also use:

```python
process_message()
```

to process the user's message and generate context around the entities involved.

### 5. Response Generation

The retrieved context is provided to the AI model, which uses it to generate a more relevant response.

---

## 🔍 Query-Based Retrieval

One of the important parts of GraphMindAI is its ability to retrieve context specifically for a user's question.

For example:

```text
User:
"Where does Adrija work?"

        ↓

Query Analysis

        ↓

Search Knowledge Graph

        ↓

[Adrija] ──works_at──> [Company]

        ↓

Relevant Context

        ↓

AI Generated Answer
```

This is different from simply sending the entire conversation history to an LLM.

---

## 🧠 Why a Knowledge Graph?

Traditional chatbots commonly rely on conversation history or vector-based retrieval.

A knowledge graph provides an additional structured layer where relationships between pieces of information are explicitly represented.

### Traditional approach

```text
Text → Embeddings → Similarity Search → Response
```

### GraphMindAI approach

```text
Text
 ↓
Entities + Relationships
 ↓
Knowledge Graph
 ↓
Graph-based Context Retrieval
 ↓
LLM
 ↓
Response
```

This makes relationship-based questions easier to handle.

---

## 🛠️ Technologies

The project is built around concepts from:

* **Python**
* **Large Language Models (LLMs)**
* **Knowledge Graphs**
* **Graph-based Retrieval**
* **Natural Language Processing (NLP)**
* **Context-aware AI**
* **Object-Oriented Programming**

> The exact model/provider configuration depends on the project's environment variables and implementation.

## 📂 Project Structure

A typical structure of the project is:

```text
GraphmindAI/
│
├── src/                 # Main application/source code
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables/API keys
├── .gitignore           # Ignored files and secrets
└── README.md            # Project documentation
```

The exact files may vary depending on the current version of the repository.

---

## ⚙️ Setup

### 1. Clone the repository

```bash
git clone https://github.com/adrija03sen/GraphmindAI.git
cd GraphmindAI
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add the API credentials required by the project, for example:

```env
OPENAI_API_KEY=your_api_key_here
```

Do **not** commit API keys to GitHub.

### 5. Run the application

Run the project's main Python entry point according to the files present in the repository.

For example:

```bash
python main.py
```

---

## 🔐 Environment Variables

Depending on the configured LLM and graph backend, the project may require environment variables such as:

```env
OPENAI_API_KEY=your_api_key_here
```

Keep `.env` inside `.gitignore`.

Never upload API keys or other credentials to GitHub.

---

## 💡 Example Use Case

Suppose the conversation contains:

```text
User: Adrija works at ABC Technologies.

User: Adrija is working as a software developer.
```

The system can represent this as:

```text
          works_at
[Adrija] ───────────> [ABC Technologies]
   │
   │ works_as
   ↓
[Software Developer]
```

Later, when the user asks:

```text
"Where does Adrija work?"
```

GraphMindAI can retrieve the relevant relationship from the graph and use it to answer the question.

---

## 🎯 Key Concepts Demonstrated

This project demonstrates practical understanding of:

* Knowledge Graphs
* Graph-based memory
* LLM integration
* NLP
* Entity extraction
* Relationship extraction
* Context retrieval
* Query-based retrieval
* Conversational AI
* Python OOP
* AI application architecture

## 🚀 Future Improvements

Possible improvements include:

* Add a graphical knowledge-graph visualization
* Improve entity resolution and duplicate detection
* Add persistent graph storage
* Support multiple LLM providers
* Add conversation history management
* Improve query-specific retrieval
* Add evaluation metrics for retrieval quality
* Add a web-based frontend
* Add authentication and user-specific graphs

## 👩‍💻 Author

**Adrija Sen**

GitHub: [@adrija03sen](https://github.com/adrija03sen)

Project: [GraphMindAI](https://github.com/adrija03sen/GraphmindAI)

## 📄 License

This project is intended for educational and development purposes.
