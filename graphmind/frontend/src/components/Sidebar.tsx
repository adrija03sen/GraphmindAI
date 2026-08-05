import { MessageSquarePlus, MessagesSquare, Share2, LayoutDashboard, Settings, Network } from "lucide-react";
import { NavLink } from "react-router-dom";
import type { Conversation } from "../types";

interface SidebarProps {
  conversations: Conversation[];
  activeConversationId?: string;
  onNewChat: () => void;
  onSelectConversation: (id: string) => void;
}

const navItem =
  "flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-colors";

export default function Sidebar({
  conversations,
  activeConversationId,
  onNewChat,
  onSelectConversation,
}: SidebarProps) {
  return (
    <aside className="w-64 shrink-0 h-full bg-surface-raised border-r border-surface-border flex flex-col">
      <div className="p-4 border-b border-surface-border">
        <div className="flex items-center gap-2 mb-4">
          <div className="w-7 h-7 rounded-md bg-indigo-500 flex items-center justify-center text-xs font-semibold">
            GM
          </div>
          <span className="font-semibold text-slate-100">GraphMind AI</span>
        </div>
        <button
          onClick={onNewChat}
          className="w-full flex items-center gap-2 justify-center px-3 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-sm font-medium transition-colors"
        >
          <MessageSquarePlus size={16} /> New Chat
        </button>
      </div>

      <nav className="p-3 space-y-1 border-b border-surface-border">
        <NavLink
          to="/graph"
          className={({ isActive }) =>
            `${navItem} ${isActive ? "bg-surface-border text-white" : "text-slate-400 hover:bg-surface-border/60"}`
          }
        >
          <Share2 size={16} /> Memory Graph
        </NavLink>
        <NavLink
          to="/memory"
          className={({ isActive }) =>
            `${navItem} ${isActive ? "bg-surface-border text-white" : "text-slate-400 hover:bg-surface-border/60"}`
          }
        >
          <Network size={16} /> Memory
        </NavLink>
        <NavLink
          to="/dashboard"
          className={({ isActive }) =>
            `${navItem} ${isActive ? "bg-surface-border text-white" : "text-slate-400 hover:bg-surface-border/60"}`
          }
        >
          <LayoutDashboard size={16} /> Dashboard
        </NavLink>
        <NavLink
          to="/settings"
          className={({ isActive }) =>
            `${navItem} ${isActive ? "bg-surface-border text-white" : "text-slate-400 hover:bg-surface-border/60"}`
          }
        >
          <Settings size={16} /> Settings
        </NavLink>
      </nav>

      <div className="flex-1 overflow-y-auto p-3 space-y-1">
        <p className="px-2 text-xs uppercase tracking-wide text-slate-500 mb-2">History</p>
        {conversations.length === 0 && (
          <p className="px-2 text-sm text-slate-500">No conversations yet</p>
        )}
        {conversations.map((c) => (
          <button
            key={c.id}
            onClick={() => onSelectConversation(c.id)}
            className={`w-full text-left flex items-center gap-2 px-2 py-2 rounded-lg text-sm truncate transition-colors ${
              c.id === activeConversationId
                ? "bg-surface-border text-white"
                : "text-slate-400 hover:bg-surface-border/60"
            }`}
          >
            <MessagesSquare size={14} className="shrink-0" />
            <span className="truncate">{c.title}</span>
          </button>
        ))}
      </div>
    </aside>
  );
}
