
import { useState } from "react";
import Sidebar from "./components/Sidebar";
import Chat from "./components/Chat";
import Documents from "./components/Documents";
import Dashboard from "./components/Dashboard";
import Settings from "./components/Settings";

const VIEWS = {
  chat: Chat,
  documents: Documents,
  dashboard: Dashboard,
  settings: Settings,
};

export default function App() {
  const [view, setView] = useState("chat");
  const Active = VIEWS[view];

  return (
    <div className="flex w-full h-screen overflow-hidden bg-bg text-ink">
      <Sidebar active={view} onChange={setView} />

      <main className="flex-1 min-w-0 h-full overflow-hidden">
        <Active />
      </main>
    </div>
  );
}
