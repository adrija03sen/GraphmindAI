import { useEffect, useRef, useState } from "react";
import { Send, Sparkles } from "lucide-react";
import MessageBubble from "./MessageBubble";
import type { ChatMessage } from "../types";

interface ChatWindowProps {
  messages: ChatMessage[];
  isThinking: boolean;
  onSend: (text: string) => void;
}

export default function ChatWindow({ messages, isThinking, onSend }: ChatWindowProps) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isThinking]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;
    onSend(input.trim());
    setInput("");
  };

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto px-6 py-6">
        {messages.length === 0 && (
          <div className="h-full flex flex-col items-center justify-center text-center text-slate-500">
            <Sparkles className="mb-3 text-indigo-400" size={28} />
            <p className="text-slate-300 font-medium">Start a conversation</p>
            <p className="text-sm mt-1 max-w-sm">
              Try: "I own a Dell laptop", then later "My battery is draining" -
              GraphMind will remember and connect the two.
            </p>
          </div>
        )}
        {messages.map((m) => (
          <MessageBubble key={m.id} message={m} />
        ))}
        {isThinking && (
          <div className="flex justify-start mb-4">
            <div className="bg-surface-raised border border-surface-border rounded-xl px-4 py-3">
              <div className="flex gap-1">
                <span className="w-1.5 h-1.5 rounded-full bg-slate-500 animate-bounce [animation-delay:-0.3s]" />
                <span className="w-1.5 h-1.5 rounded-full bg-slate-500 animate-bounce [animation-delay:-0.15s]" />
                <span className="w-1.5 h-1.5 rounded-full bg-slate-500 animate-bounce" />
              </div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSubmit} className="p-4 border-t border-surface-border">
        <div className="flex items-center gap-2 bg-surface-raised border border-surface-border rounded-xl px-3 py-2">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Message GraphMind AI..."
            className="flex-1 bg-transparent outline-none text-sm placeholder:text-slate-500"
          />
          <button
            type="submit"
            disabled={!input.trim()}
            className="p-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 disabled:hover:bg-indigo-600 transition-colors"
          >
            <Send size={14} />
          </button>
        </div>
      </form>
    </div>
  );
}
