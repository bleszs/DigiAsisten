import { useEffect, useRef, useState } from "react";

import Admin from "./Admin.jsx";
import {
  auth,
  getConversation,
  getSession,
  listConversations,
  logoutAllSessions,
  logout as logoutSession,
} from "./api.js";
import Chat from "./Chat.jsx";
import { IconMenu, LogoMark } from "./icons.jsx";
import Login from "./Login.jsx";
import Settings from "./Settings.jsx";
import Sidebar from "./Sidebar.jsx";
import { useVoice } from "./useVoice.js";
import VoiceOverlay from "./VoiceOverlay.jsx";

export default function App() {
  const [session, setSession] = useState(undefined);
  const [view, setView] = useState("chat");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(
    () => window.localStorage.getItem("digiasisten:sidebar-collapsed") === "true",
  );
  const [conversations, setConversations] = useState([]);
  const [blocks, setBlocks] = useState([]);
  const conversationRef = useRef(null);
  const voice = useVoice();

  useEffect(() => {
    let active = true;
    getSession()
      .then((value) => active && setSession(value))
      .catch(() => active && setSession(null));
    const unauthorized = () => {
      auth.clear();
      setSession(null);
    };
    window.addEventListener("digiasisten:unauthorized", unauthorized);
    return () => {
      active = false;
      window.removeEventListener("digiasisten:unauthorized", unauthorized);
    };
  }, []);

  async function refreshConversations() {
    try {
      setConversations(await listConversations());
    } catch {
      setConversations([]);
    }
  }

  useEffect(() => {
    if (session) refreshConversations();
  }, [session]);

  function handleLoginSuccess(value) {
    auth.set(value);
    setSession(value);
  }

  function handleSessionChange(value) {
    auth.set(value);
    setSession(value);
  }

  function newConversation() {
    conversationRef.current = null;
    setBlocks([]);
    setView("chat");
    setSidebarOpen(false);
  }

  async function selectConversation(id) {
    try {
      const conversation = await getConversation(id);
      conversationRef.current = conversation.id;
      const paired = [];
      for (const message of conversation.messages) {
        if (message.role === "user") {
          paired.push({
            question: message.content,
            answer: "",
            citations: [],
            streaming: false,
          });
        } else if (paired.length) {
          const last = paired[paired.length - 1];
          last.answer = message.content;
          last.citations = message.citations || [];
          last.messageId = message.id;
        }
      }
      setBlocks(paired);
      setView("chat");
      setSidebarOpen(false);
    } catch {
      // Pertahankan tampilan saat ini bila riwayat gagal dimuat.
    }
  }

  async function logout() {
    voice.stop();
    await logoutSession().catch(() => {});
    setSession(null);
    setBlocks([]);
    setConversations([]);
    conversationRef.current = null;
    setView("chat");
  }

  async function logoutEverywhere() {
    await logoutAllSessions();
    voice.stop();
    setSession(null);
    setBlocks([]);
    setConversations([]);
    conversationRef.current = null;
    setView("chat");
  }

  function toggleSidebarCollapsed() {
    setSidebarCollapsed((current) => {
      const next = !current;
      window.localStorage.setItem("digiasisten:sidebar-collapsed", String(next));
      return next;
    });
  }

  if (session === undefined) {
    return (
      <div className="grid min-h-dvh place-items-center bg-surface" aria-label="Memuat DigiAsisten">
        <div className="flex items-center gap-3 text-sm text-muted">
          <LogoMark size={44} /> Menyiapkan DigiAsisten…
        </div>
      </div>
    );
  }
  if (!session) return <Login onSuccess={handleLoginSuccess} />;

  return (
    <div className="app-shell">
      <Sidebar
        open={sidebarOpen}
        collapsed={sidebarCollapsed}
        onToggleCollapsed={toggleSidebarCollapsed}
        onCloseMobile={() => setSidebarOpen(false)}
        view={view}
        setView={(nextView) => {
          setView(nextView);
          setSidebarOpen(false);
        }}
        conversations={conversations}
        activeId={conversationRef.current}
        onSelectConversation={selectConversation}
        onNewConversation={newConversation}
        onLogout={logout}
      />

      <div className="app-content">
        <header className="app-mobile-header">
          <button className="icon-button" onClick={() => setSidebarOpen(true)} aria-label="Buka menu">
            <IconMenu />
          </button>
          <LogoMark size={30} />
          <div>
            <p className="text-sm font-bold leading-tight">DigiAsisten</p>
            <p className="text-[11px] text-muted">Tanya KOMI</p>
          </div>
        </header>

        {view === "chat" ? (
          <Chat
            blocks={blocks}
            setBlocks={setBlocks}
            conversationRef={conversationRef}
            onConversationCreated={refreshConversations}
            voice={voice}
          />
        ) : view === "admin" ? (
          <Admin />
        ) : (
          <Settings
            session={session}
            onSessionChange={handleSessionChange}
            onLogoutAll={logoutEverywhere}
          />
        )}
      </div>

      <VoiceOverlay session={voice.session} onClose={voice.stop} onToggleMute={voice.toggleMute} />
    </div>
  );
}
