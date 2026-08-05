import { useState } from "react";

import { changePassword, updateProfile } from "./api.js";
import {
  IconEye,
  IconEyeOff,
  IconLogout,
  IconSettings,
  IconShield,
  IconUsers,
  LogoMark,
} from "./icons.jsx";

function initialsOf(name) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join("")
    .toUpperCase();
}

export default function Settings({ session, onSessionChange, onLogoutAll }) {
  const [displayName, setDisplayName] = useState(session.display_name);
  const [profileBusy, setProfileBusy] = useState(false);
  const [passwordBusy, setPasswordBusy] = useState(false);
  const [logoutBusy, setLogoutBusy] = useState(false);
  const [passwords, setPasswords] = useState({ current: "", next: "", confirm: "" });
  const [visiblePasswords, setVisiblePasswords] = useState({
    current: false,
    next: false,
    confirm: false,
  });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  function notify(message) {
    setError("");
    setSuccess(message);
  }

  async function saveProfile(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    setProfileBusy(true);
    try {
      const updated = await updateProfile(displayName);
      onSessionChange(updated);
      notify("Profil berhasil diperbarui.");
    } catch (err) {
      setError(err.message);
    } finally {
      setProfileBusy(false);
    }
  }

  async function savePassword(event) {
    event.preventDefault();
    setError("");
    setSuccess("");
    if (passwords.next !== passwords.confirm) {
      setError("Konfirmasi kata sandi baru belum sama.");
      return;
    }
    setPasswordBusy(true);
    try {
      await changePassword(passwords.current, passwords.next);
      setPasswords({ current: "", next: "", confirm: "" });
      setVisiblePasswords({ current: false, next: false, confirm: false });
      notify("Kata sandi berhasil diganti.");
    } catch (err) {
      setError(err.message);
    } finally {
      setPasswordBusy(false);
    }
  }

  async function revokeSessions() {
    if (!window.confirm("Keluar dari semua perangkat yang memakai akun ini?")) return;
    setError("");
    setLogoutBusy(true);
    try {
      await onLogoutAll();
    } catch (err) {
      setError(err.message);
      setLogoutBusy(false);
    }
  }

  const name = session.display_name || session.email;
  const roleLabel = session.role === "admin" ? "Administrator" : "Pegawai";
  const passwordMatches = passwords.next === passwords.confirm;
  const passwordMeetsMinimum = passwords.next.length >= 12
    && /\p{L}/u.test(passwords.next)
    && /\d/u.test(passwords.next);
  const canChangePassword = Boolean(passwords.current)
    && passwordMeetsMinimum
    && Boolean(passwords.confirm)
    && passwordMatches;

  function togglePasswordVisibility(field) {
    setVisiblePasswords((current) => ({ ...current, [field]: !current[field] }));
  }

  function passwordField(field, label, autoComplete) {
    const visible = visiblePasswords[field];
    return (
      <div>
        <label className="field-label" htmlFor={`settings-password-${field}`}>{label}</label>
        <span className="password-field password-field-icon">
          <input
            id={`settings-password-${field}`}
            className="field-input"
            required
            type={visible ? "text" : "password"}
            minLength={field === "current" ? undefined : 12}
            autoComplete={autoComplete}
            value={passwords[field]}
            onChange={(event) => setPasswords({ ...passwords, [field]: event.target.value })}
          />
          <button
            type="button"
            onClick={() => togglePasswordVisibility(field)}
            aria-label={`${visible ? "Sembunyikan" : "Tampilkan"} ${label.toLowerCase()}`}
            title={visible ? "Sembunyikan" : "Tampilkan"}
          >
            {visible ? <IconEyeOff /> : <IconEye />}
          </button>
        </span>
      </div>
    );
  }

  return (
    <main className="settings-page">
      <div className="settings-shell">
        <header className="settings-header">
          <div className="settings-title">
            <span className="settings-title-icon"><IconSettings size={20} /></span>
            <div>
              <p>Preferensi DigiAsisten</p>
              <h1>Pengaturan akun</h1>
              <span>Kelola profil, kata sandi, dan keamanan sesi Anda.</span>
            </div>
          </div>
          <div className="settings-account-summary">
            <div className="settings-avatar" aria-hidden="true">{initialsOf(name)}</div>
            <div>
              <strong>{name}</strong>
              <span>{session.email}</span>
            </div>
            <small>{roleLabel}</small>
          </div>
        </header>

        {error && <div className="alert alert-danger settings-alert" role="alert">{error}</div>}
        {success && <div className="alert alert-success settings-alert" role="status">{success}</div>}

        <div className="settings-grid">
          <section className="settings-card">
            <header className="settings-card-header">
              <span><IconUsers size={18} /></span>
              <div>
                <h2>Profil pengguna</h2>
                <p>Nama ini ditampilkan pada DigiAsisten dan aktivitas akun.</p>
              </div>
            </header>

            <div className="settings-profile-preview">
              <div className="settings-avatar settings-avatar-large" aria-hidden="true">
                {initialsOf(name)}
              </div>
              <div>
                <strong>{name}</strong>
                <span>Avatar memakai inisial agar foto pribadi tidak disimpan.</span>
              </div>
            </div>

            <form className="settings-form" onSubmit={saveProfile}>
              <label className="field-label">
                Nama tampilan
                <input
                  className="field-input"
                  required
                  minLength={2}
                  maxLength={100}
                  autoComplete="name"
                  value={displayName}
                  onChange={(event) => setDisplayName(event.target.value)}
                />
              </label>
              <label className="field-label">
                Email akun
                <input className="field-input settings-readonly" readOnly value={session.email} />
                <span className="settings-field-help">Perubahan email harus diverifikasi oleh administrator.</span>
              </label>
              <div className="settings-form-actions">
                <button className="btn btn-primary" disabled={profileBusy}>
                  {profileBusy ? "Menyimpan…" : "Simpan perubahan"}
                </button>
              </div>
            </form>
          </section>

          <section className="settings-card">
            <header className="settings-card-header">
              <span><IconShield size={18} /></span>
              <div>
                <h2>Kata sandi dan keamanan</h2>
                <p>Gunakan kata sandi unik agar akun kantor tetap terlindungi.</p>
              </div>
            </header>

            <form className="settings-form" onSubmit={savePassword}>
              {passwordField("current", "Kata sandi saat ini", "current-password")}
              {passwordField("next", "Kata sandi baru", "new-password")}
              {passwordField("confirm", "Ulangi kata sandi baru", "new-password")}
              <div
                className={`settings-password-note${passwords.confirm ? (passwordMatches ? " is-valid" : " is-invalid") : ""}`}
                role={passwords.confirm && !passwordMatches ? "alert" : undefined}
              >
                <IconShield size={15} />
                {passwords.confirm && !passwordMatches
                  ? "Kedua isian kata sandi baru belum sama."
                  : passwords.confirm && passwordMatches
                    ? "Kedua isian sudah sama. Pastikan minimal 12 karakter, huruf, dan angka."
                    : "Minimal 12 karakter dengan kombinasi huruf dan angka."}
              </div>
              <div className="settings-form-actions">
                <button className="btn btn-primary" disabled={passwordBusy || !canChangePassword}>
                  {passwordBusy ? "Mengganti…" : "Perbarui kata sandi"}
                </button>
              </div>
            </form>
          </section>

          <section className="settings-session-card">
            <div className="settings-session-copy">
              <span><LogoMark size={29} /></span>
              <div>
                <h2>Sesi dan perangkat</h2>
                <p>Keluar dari semua perangkat bila akun pernah dibuka pada komputer bersama atau Anda melihat aktivitas yang tidak dikenal.</p>
              </div>
            </div>
            <button
              className="btn btn-danger"
              type="button"
              disabled={logoutBusy}
              onClick={revokeSessions}
            >
              <IconLogout size={16} />
              {logoutBusy ? "Mencabut sesi…" : "Keluar dari semua perangkat"}
            </button>
          </section>
        </div>
      </div>
    </main>
  );
}
