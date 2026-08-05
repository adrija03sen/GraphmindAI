import type {
  Analytics,
  ChatMessage,
  Conversation,
  GraphData,
  MemoryStats,
} from "../types";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API error ${res.status}: ${text}`);
  }
  return res.json();
}

export const api = {
  sendMessage: (message: string, conversationId?: string, useLlm = false) =>
    request<{
      conversation_id: string;
      response: string;
      memory_hit: boolean;
      created_entities: ChatMessage["created_entities"];
      pipeline_steps: ChatMessage["pipeline_steps"];
    }>("/chat", {
      method: "POST",
      body: JSON.stringify({ message, conversation_id: conversationId, use_llm: useLlm }),
    }),

  listConversations: () => request<Conversation[]>("/conversations"),

  getMessages: (conversationId: string) =>
    request<{ role: string; content: string; created_at: number; memory_hit: number }[]>(
      `/conversations/${conversationId}/messages`
    ),

  getGraph: () => request<GraphData>("/graph"),

  getMemoryStats: () => request<MemoryStats>("/memory"),

  searchMemory: (query: string) => request<any[]>(`/memory/search?q=${encodeURIComponent(query)}`),

  deleteNode: (nodeId: string) =>
    request(`/memory/node/${encodeURIComponent(nodeId)}`, { method: "DELETE" }),

  deleteEdge: (sourceId: string, targetId: string, key: number) =>
    request(
      `/memory/edge/${encodeURIComponent(sourceId)}/${encodeURIComponent(targetId)}/${key}`,
      { method: "DELETE" }
    ),

  getAnalytics: () => request<Analytics>("/analytics"),

  exportGraphUrl: () => `${BASE_URL}/graph/export`,
};
