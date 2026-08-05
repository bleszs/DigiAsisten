import { useEffect, useMemo, useRef, useState } from "react";

import { auth } from "./api.js";
import {
  IconChat,
  IconFolder,
  IconLogout,
  IconPlus,
  IconSearch,
  IconSettings,
  IconSidebar,
  IconX,
  LogoMark,
} from "./icons.jsx";

const DAY_MS = 86400000;

function groupByDate(conversations) {
  const now = Date.now();
  const groups = { "Hari ini": [], "7 hari terakhir": [], "Lebih lama": [] };
  for (const c of conversations) {
    const age = now - new Date(c.created_at).getTime();
    if (age < DAY_MS) groups["Hari ini"].push(c);
    else if (age < 7 * DAY_MS) groups["7 hari terakhir"].push(c);
    else groups["Lebih lama"].push(c);
  }
  return Object.entries(groups).filter(([, items]) => items.length > 0);
}

function initialsOf(email) {
  if (!email) return "?";
  const name = email.split("@")[0];
  const parts = name.split(/[.\-_]/).filter(Boolean);
  return (
    parts.length > 1 ? parts[0][0] + parts[1][0] : name.slice(0, 2)
  ).toUpperCase();
}

export default function Sidebar({
  open,
  collapsed,
  onToggleCollapsed,
  onCloseMobile,
  view,
  setView,
  conversations,
  activeId,
  onSelectConversation,
  onNewConversation,
  onLogout,
}) {
  const isAdmin = auth.role === "admin";
  const [query, setQuery] = useState("");
  const [isDrawer, setIsDrawer] = useState(false);
  const asideRef = useRef(null);
  const closeRef = useRef(null);

  useEffect(() => {
    const media = window.matchMedia("(max-width: 1023px)");
    const update = () => setIsDrawer(media.matches);
    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    if (!isDrawer || !open) return undefined;
    const previousFocus = document.activeElement;
    document.body.classList.add("sidebar-drawer-open");
    closeRef.current?.focus();
    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        onCloseMobile();
        return;
      }
      if (event.key !== "Tab") return;
      const controls = [...asideRef.current.querySelectorAll(
        "button:not(:disabled), input:not(:disabled), a[href]",
      )];
      if (!controls.length) return;
      const current = controls.indexOf(document.activeElement);
      const next = event.shiftKey
        ? (current - 1 + controls.length) % controls.length
        : (current + 1) % controls.length;
      event.preventDefault();
      controls[next].focus();
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      document.body.classList.remove("sidebar-drawer-open");
      previousFocus?.focus?.();
    };
  }, [isDrawer, open, onCloseMobile]);

  const filtered = useMemo(() => {
    if (!query.trim()) return conversations;
    const q = query.trim().toLowerCase();
    return conversations.filter((c) => c.title.toLowerCase().includes(q));
  }, [conversations, query]);

  const groups = useMemo(() => groupByDate(filtered), [filtered]);

  const navItemCls = (active) => `sidebar-nav-item ${active ? "is-active" : ""}`;

  return (
    <>
      {open && (
        <div
          className="sidebar-backdrop"
          onClick={onCloseMobile}
          aria-hidden="true"
        />
      )}

      <aside
        ref={asideRef}
        className={`app-sidebar ${open ? "is-open" : ""} ${collapsed ? "is-collapsed" : ""}`}
        aria-label="Navigasi DigiAsisten"
        aria-hidden={isDrawer && !open}
        inert={isDrawer && !open ? true : undefined}
      >
        <div className="sidebar-brand">
          <span className="sidebar-brand-mark">
            <LogoMark size={32} />
          </span>
          <div className="sidebar-brand-copy">
            <p>DigiAsisten</p>
            <span>KOMI · BBLSDM Medan</span>
          </div>
          <button
            className="sidebar-collapse-button"
            onClick={onToggleCollapsed}
            title={collapsed ? "Perluas sidebar" : "Ciutkan sidebar"}
            aria-label={collapsed ? "Perluas sidebar" : "Ciutkan sidebar"}
            aria-expanded={!collapsed}
          >
            <IconSidebar />
          </button>
          <button
            ref={closeRef}
            className="sidebar-close-button"
            onClick={onCloseMobile}
            aria-label="Tutup menu"
          >
            <IconX />
          </button>
        </div>

        <div className="sidebar-actions">
          <button className="sidebar-new-chat" onClick={onNewConversation} title="Percakapan baru">
            <IconPlus size={18} />
            <span>Obrolan baru</span>
          </button>
        </div>

        <div className="sidebar-search-wrap">
          <div className="sidebar-search">
            <span className="text-muted">
              <IconSearch />
            </span>
            <input
              className="sidebar-search-input"
              placeholder="Cari percakapan..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              aria-label="Cari percakapan"
            />
          </div>
        </div>

        <nav className="sidebar-nav" aria-label="Menu utama">
          <p className="sidebar-section-label">Ruang kerja</p>
          <ul>
            <li>
              <button
                className={navItemCls(view === "chat")}
                onClick={() => setView("chat")}
                title="Tanya KOMI"
                aria-label="Tanya KOMI"
              >
                <IconChat /><span>Tanya KOMI</span>
              </button>
            </li>
            {isAdmin && (
              <li>
                <button
                  className={navItemCls(view === "admin")}
                  onClick={() => setView("admin")}
                  title="Administrasi"
                  aria-label="Administrasi"
                >
                  <IconFolder /><span>Administrasi</span>
                </button>
              </li>
            )}
            <li>
              <button
                className={navItemCls(view === "settings")}
                onClick={() => setView("settings")}
                title="Pengaturan"
                aria-label="Pengaturan"
              >
                <IconSettings /><span>Pengaturan</span>
              </button>
            </li>
          </ul>
        </nav>

        <div className="sidebar-history scroll-thin">
          {conversations.length > 0 && groups.length > 0 && (
            <p className="sidebar-section-label">Percakapan</p>
          )}
          {conversations.length === 0 ? (
            <p className="sidebar-empty-history">
              Belum ada percakapan.
            </p>
          ) : groups.length === 0 ? (
            <p className="sidebar-empty-history">
              Tidak ada percakapan yang cocok.
            </p>
          ) : (
            groups.map(([label, items]) => (
              <div key={label}>
                <p className="sidebar-history-label">
                  {label}
                </p>
                <ul className="sidebar-history-list">
                  {items.map((c) => (
                    <li key={c.id}>
                      <button
                        className={`sidebar-history-item ${
                          view === "chat" && activeId === c.id ? "is-active" : ""
                        }`}
                        title={c.title}
                        onClick={() => onSelectConversation(c.id)}
                      >
                        <IconChat size={15} />
                        <span>{c.title}</span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ))
          )}
        </div>

        <div className="sidebar-account">
          <div className="sidebar-account-row">
            <div className="sidebar-avatar">
              {initialsOf(auth.email)}
            </div>
            <button className="sidebar-account-copy" onClick={() => setView("settings")}>
              <p className="truncate text-[13px] font-medium">
                {auth.displayName || auth.email || "Pengguna"}
              </p>
              <p className="truncate text-[11px] text-muted">
                {isAdmin ? "Admin" : "Pegawai"}
              </p>
            </button>
            <button
              className="sidebar-logout"
              onClick={onLogout}
              title="Keluar"
              aria-label="Keluar"
            >
              <IconLogout size={16} />
            </button>
          </div>
        </div>
      </aside>
    </>
  );
}
