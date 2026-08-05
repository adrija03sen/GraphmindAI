import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import ChatWindow from "../components/ChatWindow";
import { api } from "../services/api";
import type { ChatMessage, Conversation } from "../types";

export default function ChatPage() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | undefined>(undefined);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isThinking, setIsThinking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadConversations = async () => {
    try {
      const convos = await api.listConversations();
      setConversations(convos);
    } catch {
      // Backend not reachable yet - fine, chat still usable once it is
    }
  };

  useEffect(() => {
    loadConversations();
  }, []);

  const handleNewChat = () => {
    setActiveId(undefined);
    setMessages([]);
  };

  const handleSelectConversation = async (id: string) => {
    setActiveId(id);
    try {
      const msgs = await api.getMessages(id);
      setMessages(
        msgs.map((m, i) => ({
          id: `${id}-${i}`,
          role: m.role as "user" | "assistant",
          content: m.content,
          memory_hit: !!m.memory_hit,
        }))
      );
    } catch (e: any) {
      setError(e.message);
    }
  };

  const handleSend = async (text: string) => {
    const userMsg: ChatMessage = { id: crypto.randomUUID(), role: "user", content: text };
    setMessages((prev) => [...prev, userMsg]);
    setIsThinking(true);
    setError(null);
    try {
      const res = await api.sendMessage(text, activeId);
      setActiveId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: res.response,
          memory_hit: res.memory_hit,
          created_entities: res.created_entities,
          pipeline_steps: res.pipeline_steps,
        },
      ]);
      loadConversations();
    } catch (e: any) {
      setError(
        "Couldn't reach the GraphMind backend. Make sure the FastAPI server is running on the configured VITE_API_URL."
      );
    } finally {
      setIsThinking(false);
    }
  };

  return (
    <div className="flex h-screen">
      <Sidebar
        conversations={conversations}
        activeConversationId={activeId}
        onNewChat={handleNewChat}
        onSelectConversation={handleSelectConversation}
      />
      <main className="flex-1 flex flex-col">
        <header className="px-6 py-4 border-b border-surface-border">
          <h1 className="text-sm font-medium text-slate-300">GraphMind AI Assistant</h1>
        </header>
        {error && (
          <div className="mx-6 mt-3 text-xs text-red-400 bg-red-950/40 border border-red-900 rounded-lg px-3 py-2">
            {error}
          </div>
        )}
        <ChatWindow messages={messages} isThinking={isThinking} onSend={handleSend} />
      </main>
    </div>
  );
}
