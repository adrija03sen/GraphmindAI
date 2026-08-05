import { Link } from "react-router-dom";
import { ArrowLeft } from "lucide-react";

export default function SettingsPage() {
  return (
    <div className="min-h-screen">
      <header className="px-6 py-4 border-b border-surface-border flex items-center gap-3">
        <Link to="/" className="text-slate-400 hover:text-slate-200">
          <ArrowLeft size={18} />
        </Link>
        <h1 className="text-sm font-medium text-slate-300">Settings</h1>
      </header>
      <div className="p-6 max-w-2xl mx-auto space-y-4 text-sm text-slate-400">
        <div className="bg-surface-raised border border-surface-border rounded-xl p-4">
          <p className="text-slate-200 font-medium mb-1">LLM Provider</p>
          <p>
            Configured via the backend's <code className="text-slate-300">.env</code> file
            (<code className="text-slate-300">GEMINI_API_KEY</code>). Without a key, GraphMind
            runs on a local rule-based extractor and responder, so the app works out of the box.
          </p>
        </div>
        <div className="bg-surface-raised border border-surface-border rounded-xl p-4">
          <p className="text-slate-200 font-medium mb-1">API URL</p>
          <p>
            Set <code className="text-slate-300">VITE_API_URL</code> in the frontend's{" "}
            <code className="text-slate-300">.env</code> file to point at your backend
            (defaults to <code className="text-slate-300">http://localhost:8000</code>).
          </p>
        </div>
      </div>
    </div>
  );
}
