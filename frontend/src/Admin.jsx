import { useEffect, useState } from "react";

import {
  createInvitation,
  deactivateUser,
  deleteDocument,
  getAdminStatus,
  listAuditLogs,
  listDocuments,
  listInvitations,
  listUsers,
  reindexDocument,
  resetUserPassword,
  revokeInvitation,
  uploadDocument,
} from "./api.js";
import {
  IconCopy,
  IconFolder,
  IconHistory,
  IconRefresh,
  IconShield,
  IconTrash,
  IconUsers,
} from "./icons.jsx";

const CATEGORIES = [
  ["organization", "Organisasi"],
  ["personnel", "Direktori pegawai"],
  ["service", "Layanan"],
  ["training", "Pelatihan"],
  ["activity", "Kegiatan"],
  ["regulation", "Regulasi"],
  ["finance", "Keuangan/kinerja"],
  ["performance", "Laporan kinerja"],
  ["internal_sop", "SOP internal"],
  ["facilities", "Fasilitas"],
  ["faq", "FAQ"],
];

const CATEGORY_LABELS = Object.fromEntries(CATEGORIES);

const AUDIT_LABELS = {
  "auth.login_failed": "Login gagal",
  "auth.login_succeeded": "Login berhasil",
  "auth.registered": "Akun diaktifkan",
  "auth.all_sessions_revoked": "Semua sesi dicabut",
  "account.profile_updated": "Profil diperbarui",
  "account.password_changed": "Kata sandi diganti",
  "admin.user_created": "Akun dibuat admin",
  "admin.invitation_created": "Undangan dibuat",
  "admin.invitation_revoked": "Undangan dicabut",
  "admin.password_reset": "Kata sandi direset admin",
  "admin.user_deactivated": "Akun dinonaktifkan",
  "document.uploaded": "Dokumen ditambahkan",
  "document.reindexed": "Dokumen diindeks ulang",
  "document.deactivated": "Dokumen dinonaktifkan",
};

function formatDate(value) {
  return new Intl.DateTimeFormat("id-ID", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function auditSubject(event) {
  if (event.detail?.title) return event.detail.title;
  if (event.detail?.email) return event.detail.email;
  if (["account", "session"].includes(event.target_type) && event.actor?.email) {
    return event.actor.email;
  }
  return event.target_id || "—";
}

export default function Admin() {
  const [tab, setTab] = useState("documents");
  const [status, setStatus] = useState(null);
  const [docs, setDocs] = useState(null);
  const [users, setUsers] = useState(null);
  const [invitations, setInvitations] = useState(null);
  const [auditLogs, setAuditLogs] = useState(null);
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");
  const [busyId, setBusyId] = useState(null);

  const [mode, setMode] = useState("file");
  const [file, setFile] = useState(null);
  const [url, setUrl] = useState("");
  const [title, setTitle] = useState("");
  const [category, setCategory] = useState("organization");
  const [accessLevel, setAccessLevel] = useState("public");
  const [publishedDate, setPublishedDate] = useState("");
  const [confirmedNoSensitive, setConfirmedNoSensitive] = useState(false);
  const [uploading, setUploading] = useState(false);

  const [invitationEmail, setInvitationEmail] = useState("");
  const [createdInvitation, setCreatedInvitation] = useState(null);
  const [creatingInvitation, setCreatingInvitation] = useState(false);
  const [resetTarget, setResetTarget] = useState(null);
  const [resetPassword, setResetPassword] = useState("");

  async function refreshAll() {
    setError("");
    const results = await Promise.allSettled([
      getAdminStatus(),
      listDocuments(),
      listUsers(),
      listInvitations(),
      listAuditLogs(),
    ]);
    if (results[0].status === "fulfilled") setStatus(results[0].value);
    if (results[1].status === "fulfilled") setDocs(results[1].value);
    if (results[2].status === "fulfilled") setUsers(results[2].value);
    if (results[3].status === "fulfilled") setInvitations(results[3].value);
    if (results[4].status === "fulfilled") setAuditLogs(results[4].value);
    const failure = results.find((result) => result.status === "rejected");
    if (failure) setError(failure.reason?.message || "Data admin gagal dimuat.");
  }

  useEffect(() => {
    refreshAll();
  }, []);

  function flash(message) {
    setToast(message);
    window.setTimeout(() => setToast(""), 3500);
  }

  function navigateTabs(event) {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    const order = ["documents", "users", "audit"];
    let index = order.indexOf(tab);
    if (event.key === "Home") index = 0;
    else if (event.key === "End") index = order.length - 1;
    else index = (index + (event.key === "ArrowRight" ? 1 : -1) + order.length) % order.length;
    setTab(order[index]);
    document.getElementById(`admin-tab-${order[index]}`)?.focus();
  }

  async function submitDocument(event) {
    event.preventDefault();
    setError("");
    setUploading(true);
    try {
      await uploadDocument({
        title,
        category,
        accessLevel,
        publishedDate,
        confirmedNoSensitive,
        file: mode === "file" ? file : null,
        url: mode === "url" ? url : null,
      });
      setTitle("");
      setFile(null);
      setUrl("");
      setPublishedDate("");
      setConfirmedNoSensitive(false);
      event.currentTarget.reset();
      flash("Dokumen berhasil ditambahkan dan diindeks.");
      await refreshAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function reindex(id) {
    setBusyId(id);
    setError("");
    try {
      const result = await reindexDocument(id);
      flash(`Re-index selesai: ${result.chunks} bagian.`);
      await refreshAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  async function removeDocument(id, documentTitle) {
    if (!window.confirm(`Nonaktifkan dokumen “${documentTitle}” dari knowledge base?`)) return;
    setBusyId(id);
    try {
      await deleteDocument(id);
      flash("Dokumen dinonaktifkan.");
      await refreshAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  async function submitInvitation(event) {
    event.preventDefault();
    setCreatingInvitation(true);
    setError("");
    try {
      const invitation = await createInvitation(invitationEmail);
      setCreatedInvitation(invitation);
      setInvitationEmail("");
      flash("Kode undangan satu kali berhasil dibuat.");
      await refreshAll();
    } catch (err) {
      setError(err.message);
    } finally {
      setCreatingInvitation(false);
    }
  }

  async function copyInvitation() {
    if (!createdInvitation?.code) return;
    try {
      await navigator.clipboard.writeText(createdInvitation.code);
      flash("Kode undangan disalin.");
    } catch {
      setError("Kode tidak dapat disalin otomatis. Salin secara manual.");
    }
  }

  async function revoke(invitation) {
    if (!window.confirm(`Cabut undangan untuk ${invitation.email}?`)) return;
    try {
      await revokeInvitation(invitation.id);
      flash("Undangan dicabut.");
      await refreshAll();
    } catch (err) {
      setError(err.message);
    }
  }

  async function submitReset(event) {
    event.preventDefault();
    setError("");
    try {
      await resetUserPassword(resetTarget.id, resetPassword);
      setResetTarget(null);
      setResetPassword("");
      flash("Kata sandi berhasil diganti.");
    } catch (err) {
      setError(err.message);
    }
  }

  async function deactivate(user) {
    if (!window.confirm(`Nonaktifkan akses ${user.display_name}?`)) return;
    try {
      await deactivateUser(user.id);
      flash("Akun dinonaktifkan dan sesi berikutnya akan ditolak.");
      await refreshAll();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="flex-1 overflow-y-auto">
      <div className="mx-auto max-w-5xl px-5 py-8">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold tracking-[-0.02em]">Administrasi DigiAsisten</h1>
            <p className="mt-1 max-w-2xl text-sm leading-relaxed text-muted">
              Kelola sumber jawaban dan akun pegawai. Data sensitif, kredensial, dan dokumen rahasia tidak boleh dimasukkan.
            </p>
          </div>
          <button className="btn btn-secondary" onClick={refreshAll}>
            <IconRefresh /> Perbarui status
          </button>
        </div>

        {status && (
          <section className="status-strip mt-6" aria-label="Status sistem">
            <div>
              <span>AI lokal</span>
              <strong className={status.ollama_online ? "text-success" : "text-danger"}>
                {status.ollama_online && status.chat_model_installed && status.vision_model_installed && status.embedding_model_installed
                  ? "Siap"
                  : "Perlu setup"}
              </strong>
            </div>
            <div><span>Model</span><strong>{status.chat_model}</strong></div>
            <div><span>Vision</span><strong>{status.vision_model}</strong></div>
            <div><span>Dokumen</span><strong>{status.documents}</strong></div>
            <div><span>Akun aktif</span><strong>{status.employees}</strong></div>
            <div><span>Percakapan</span><strong>{status.conversations}</strong></div>
            <div><span>Feedback negatif</span><strong>{status.feedback_negative}</strong></div>
            <div><span>Audit</span><strong>{status.audit_events}</strong></div>
          </section>
        )}

        {error && <div className="alert alert-danger mt-5" role="alert">{error}</div>}

        <div className="tabs mt-7" role="tablist" aria-label="Menu administrasi">
          <button
            id="admin-tab-documents"
            role="tab"
            aria-selected={tab === "documents"}
            aria-controls="admin-panel-documents"
            tabIndex={tab === "documents" ? 0 : -1}
            className={tab === "documents" ? "is-active" : ""}
            onClick={() => setTab("documents")}
            onKeyDown={navigateTabs}
          >
            <IconFolder /> Dokumen
          </button>
          <button
            id="admin-tab-users"
            role="tab"
            aria-selected={tab === "users"}
            aria-controls="admin-panel-users"
            tabIndex={tab === "users" ? 0 : -1}
            className={tab === "users" ? "is-active" : ""}
            onClick={() => setTab("users")}
            onKeyDown={navigateTabs}
          >
            <IconUsers /> Akun pegawai
          </button>
          <button
            id="admin-tab-audit"
            role="tab"
            aria-selected={tab === "audit"}
            aria-controls="admin-panel-audit"
            tabIndex={tab === "audit" ? 0 : -1}
            className={tab === "audit" ? "is-active" : ""}
            onClick={() => setTab("audit")}
            onKeyDown={navigateTabs}
          >
            <IconHistory /> Audit log
          </button>
        </div>

        {tab === "documents" ? (
          <div
            id="admin-panel-documents"
            role="tabpanel"
            aria-labelledby="admin-tab-documents"
            className="mt-5 grid gap-6 lg:grid-cols-[minmax(280px,0.8fr)_1.4fr]"
          >
            <section className="admin-section">
              <h2 className="text-base font-semibold">Tambah dokumen</h2>
              <p className="mt-1 text-xs leading-relaxed text-muted">
                PDF digital, DOCX, XLSX, CSV, TXT, MD, atau URL dari domain resmi yang diizinkan.
              </p>
              <div className="segmented mt-4">
                <button className={mode === "file" ? "is-active" : ""} onClick={() => setMode("file")} type="button">Unggah file</button>
                <button className={mode === "url" ? "is-active" : ""} onClick={() => setMode("url")} type="button">Dari URL</button>
              </div>

              <form className="mt-4 flex flex-col gap-3.5" onSubmit={submitDocument}>
                <label className="field-label">Judul dokumen
                  <input className="field-input mt-1.5" required maxLength={180} value={title} onChange={(event) => setTitle(event.target.value)} />
                </label>
                <label className="field-label">Kategori
                  <select className="field-input mt-1.5" value={category} onChange={(event) => setCategory(event.target.value)}>
                    {CATEGORIES.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                  </select>
                </label>
                <label className="field-label">Level akses
                  <select className="field-input mt-1.5" value={accessLevel} onChange={(event) => setAccessLevel(event.target.value)}>
                    <option value="public">Publik</option>
                    <option value="internal">Internal pegawai</option>
                  </select>
                </label>
                <label className="field-label">Tanggal/periode dokumen
                  <input className="field-input mt-1.5" type="date" value={publishedDate} onChange={(event) => setPublishedDate(event.target.value)} />
                </label>
                {mode === "file" ? (
                  <label className="field-label">File, maksimal 50 MB
                    <input className="field-input mt-1.5" type="file" accept=".pdf,.docx,.xlsx,.csv,.txt,.md" required onChange={(event) => setFile(event.target.files?.[0] || null)} />
                  </label>
                ) : (
                  <label className="field-label">URL resmi
                    <input className="field-input mt-1.5" type="url" required placeholder="https://bpsdm.komdigi.go.id/…" value={url} onChange={(event) => setUrl(event.target.value)} />
                  </label>
                )}
                <label className="check-row">
                  <input type="checkbox" required checked={confirmedNoSensitive} onChange={(event) => setConfirmedNoSensitive(event.target.checked)} />
                  <span>Saya sudah memeriksa: dokumen tidak berisi data pribadi sensitif, kredensial, atau informasi rahasia.</span>
                </label>
                <button className="btn btn-primary" type="submit" disabled={uploading}>
                  {uploading ? "Memproses…" : "Tambahkan dan indeks"}
                </button>
              </form>
            </section>

            <section className="admin-section min-w-0">
              <h2 className="text-base font-semibold">Knowledge base</h2>
              {docs === null ? (
                <p className="mt-4 text-sm text-muted">Memuat daftar dokumen…</p>
              ) : docs.length === 0 ? (
                <div className="empty-state mt-4">
                  <IconFolder size={22} />
                  <p>Belum ada dokumen. Tambahkan dokumen resmi agar KOMI dapat menjawab.</p>
                </div>
              ) : (
                <div className="table-wrap mt-3">
                  <table>
                    <thead><tr><th>Dokumen</th><th>Kategori</th><th>Akses</th><th>Bagian</th><th><span className="sr-only">Aksi</span></th></tr></thead>
                    <tbody>
                      {docs.map((document) => (
                        <tr key={document.id}>
                          <td>
                            <p className="font-medium">{document.title}</p>
                            <p className="mt-0.5 max-w-xs truncate text-xs text-muted">{document.published_date || document.source_url || "Unggahan admin"}</p>
                          </td>
                          <td>{CATEGORY_LABELS[document.category] || document.category || "—"}</td>
                          <td><span className={`badge ${document.access_level === "internal" ? "badge-internal" : ""}`}>{document.access_level === "internal" ? "Internal" : "Publik"}</span></td>
                          <td>{document.chunks}</td>
                          <td className="whitespace-nowrap text-right">
                            <button className="icon-button" disabled={busyId === document.id} onClick={() => reindex(document.id)} aria-label={`Indeks ulang ${document.title}`} title="Indeks ulang"><IconRefresh /></button>
                            <button className="icon-button is-danger" disabled={busyId === document.id} onClick={() => removeDocument(document.id, document.title)} aria-label={`Hapus ${document.title}`} title="Nonaktifkan"><IconTrash /></button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </div>
        ) : tab === "users" ? (
          <div
            id="admin-panel-users"
            role="tabpanel"
            aria-labelledby="admin-tab-users"
            className="mt-5 grid gap-6 lg:grid-cols-[minmax(280px,0.8fr)_1.4fr]"
          >
            <section className="admin-section">
              <h2 className="text-base font-semibold">Undang pegawai</h2>
              <p className="mt-1 text-xs leading-relaxed text-muted">
                Kode terikat ke email, hanya berlaku satu kali, dan kedaluwarsa dalam 48 jam.
              </p>
              <form className="mt-4 flex flex-col gap-3.5" onSubmit={submitInvitation}>
                <label className="field-label">Email pegawai
                  <input
                    className="field-input mt-1.5"
                    required
                    type="email"
                    placeholder="nama@komdigi.go.id"
                    value={invitationEmail}
                    onChange={(event) => setInvitationEmail(event.target.value)}
                  />
                </label>
                <button className="btn btn-primary" disabled={creatingInvitation}>
                  {creatingInvitation ? "Membuat…" : "Buat kode undangan"}
                </button>
              </form>

              {createdInvitation && (
                <div className="invitation-result mt-4" role="status">
                  <p className="text-xs font-semibold">Salin kode sekarang</p>
                  <p className="mt-1 text-xs leading-relaxed text-muted">
                    Kode ini tidak ditampilkan lagi setelah halaman dimuat ulang.
                  </p>
                  <div className="mt-3 flex items-center gap-2">
                    <code className="min-w-0 flex-1 overflow-hidden text-ellipsis whitespace-nowrap">
                      {createdInvitation.code}
                    </code>
                    <button className="icon-button" type="button" onClick={copyInvitation} aria-label="Salin kode undangan">
                      <IconCopy />
                    </button>
                  </div>
                </div>
              )}

              <div className="alert alert-info mt-4">
                <IconShield /> Kirim kode hanya kepada pemilik email melalui kanal internal.
              </div>
            </section>

            <section className="admin-section min-w-0">
              <h2 className="text-base font-semibold">Akun terdaftar</h2>
              {invitations?.some((item) => item.status === "pending") && (
                <div className="pending-invitations mt-3">
                  <p className="text-xs font-semibold">Undangan menunggu aktivasi</p>
                  <ul className="mt-2 flex flex-col gap-1">
                    {invitations.filter((item) => item.status === "pending").map((invitation) => (
                      <li key={invitation.id} className="flex items-center gap-3 py-1.5 text-xs">
                        <span className="min-w-0 flex-1">
                          <span className="block truncate font-medium">{invitation.email}</span>
                          <span className="text-muted">Berlaku hingga {formatDate(invitation.expires_at)}</span>
                        </span>
                        <button className="text-button" type="button" onClick={() => revoke(invitation)}>Cabut</button>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {resetTarget && (
                <form className="reset-row mt-3" onSubmit={submitReset}>
                  <label className="field-label flex-1">Kata sandi baru untuk {resetTarget.display_name}
                    <input className="field-input mt-1.5" type="password" required minLength={12} autoComplete="new-password" value={resetPassword} onChange={(event) => setResetPassword(event.target.value)} />
                  </label>
                  <button className="btn btn-primary" type="submit">Simpan</button>
                  <button className="btn btn-secondary" type="button" onClick={() => setResetTarget(null)}>Batal</button>
                </form>
              )}
              {users === null ? (
                <p className="mt-4 text-sm text-muted">Memuat akun…</p>
              ) : (
                <div className="table-wrap mt-3">
                  <table>
                    <thead><tr><th>Nama</th><th>Role</th><th>Status</th><th><span className="sr-only">Aksi</span></th></tr></thead>
                    <tbody>
                      {users.map((user) => (
                        <tr key={user.id}>
                          <td><p className="font-medium">{user.display_name}</p><p className="text-xs text-muted">{user.email}</p></td>
                          <td>{user.role === "admin" ? "Admin" : "Pegawai"}</td>
                          <td><span className={`badge ${!user.is_active ? "badge-off" : ""}`}>{user.is_active ? "Aktif" : "Nonaktif"}</span></td>
                          <td className="whitespace-nowrap text-right">
                            <button className="text-button" onClick={() => { setResetTarget(user); setResetPassword(""); }}>Ganti sandi</button>
                            {user.role !== "admin" && user.is_active && <button className="text-button text-danger" onClick={() => deactivate(user)}>Nonaktifkan</button>}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </section>
          </div>
        ) : (
          <section
            id="admin-panel-audit"
            role="tabpanel"
            aria-labelledby="admin-tab-audit"
            className="admin-section mt-5 min-w-0"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold">Aktivitas keamanan terbaru</h2>
                <p className="mt-1 text-xs leading-relaxed text-muted">
                  Menampilkan hingga 100 peristiwa terbaru. Kata sandi, token, dan kode undangan tidak pernah dicatat.
                </p>
              </div>
              <span className="badge">{auditLogs?.length || 0} peristiwa</span>
            </div>

            {auditLogs === null ? (
              <div className="skeleton-stack mt-5" aria-label="Memuat audit log">
                <span /><span /><span />
              </div>
            ) : auditLogs.length === 0 ? (
              <div className="empty-state mt-4">
                <IconHistory size={22} />
                <p>Belum ada aktivitas keamanan yang tercatat.</p>
              </div>
            ) : (
              <div className="table-wrap mt-4">
                <table>
                  <thead>
                    <tr><th>Waktu</th><th>Peristiwa</th><th>Pelaku</th><th>Target</th><th>IP</th></tr>
                  </thead>
                  <tbody>
                    {auditLogs.map((event) => (
                      <tr key={event.id}>
                        <td className="whitespace-nowrap">{formatDate(event.created_at)}</td>
                        <td><span className="font-medium">{AUDIT_LABELS[event.action] || event.action}</span></td>
                        <td>
                          {event.actor ? (
                            <><span className="block">{event.actor.display_name}</span><span className="text-xs text-muted">{event.actor.email}</span></>
                          ) : (
                            <span className="text-muted">Sistem/tidak dikenal</span>
                          )}
                        </td>
                        <td><span className="block max-w-xs truncate" title={auditSubject(event)}>{auditSubject(event)}</span></td>
                        <td className="font-mono text-xs text-muted">{event.ip_address || "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}
      </div>

      {toast && <div className="toast" role="status">{toast}</div>}
    </main>
  );
}
