
import { MessageCircle, Files, BarChart3, Settings } from "lucide-react";

const NAV_ITEMS = [
  { id: "chat", label: "Chat", icon: MessageCircle },
  { id: "documents", label: "Documents", icon: Files },
  { id: "dashboard", label: "Dashboard", icon: BarChart3 },
  { id: "settings", label: "Settings", icon: Settings },
];

export default function Sidebar({ active, onChange }) {
  return (
    <nav
      className="w-16 shrink-0 bg-surface2 border-r border-border flex flex-col items-center py-5 gap-5"
      aria-label="Main navigation"
    >
      <div className="w-9 h-9 rounded-lg bg-accent text-white flex items-center justify-center font-semibold">
        R
      </div>

      <div className="w-full flex flex-col items-center gap-3 mt-5">
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => onChange(id)}
            title={label}
            aria-label={label}
            aria-current={active === id ? "page" : undefined}
            className={`p-3 rounded-xl transition-colors ${
              active === id
                ? "text-ink bg-surface"
                : "text-muted hover:text-ink hover:bg-surface"
            }`}
          >
            <Icon size={20} strokeWidth={1.75} />
          </button>
        ))}
      </div>
    </nav>
  );
}
