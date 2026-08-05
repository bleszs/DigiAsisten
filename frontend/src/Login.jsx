import { useState } from "react";

import { login, register } from "./api.js";
import { IconShield } from "./icons.jsx";

const INITIAL_REGISTER = {
  display_name: "",
  email: "",
  invitation_code: "",
  password: "",
  confirm_password: "",
};

export default function Login({ onSuccess }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [registration, setRegistration] = useState(INITIAL_REGISTER);
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function changeMode(nextMode) {
    setMode(nextMode);
    setError("");
    setShowPassword(false);
  }

  function navigateTabs(event) {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    event.preventDefault();
    const nextMode = event.key === "ArrowLeft" || event.key === "Home" ? "login" : "register";
    changeMode(nextMode);
    document.getElementById(`auth-tab-${nextMode}`)?.focus();
  }

  function updateRegistration(field, value) {
    setRegistration((current) => ({ ...current, [field]: value }));
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "login") {
        onSuccess(await login(email, password));
        return;
      }
      if (registration.password !== registration.confirm_password) {
        setError("Konfirmasi kata sandi belum sama.");
        return;
      }
      onSuccess(
        await register({
          display_name: registration.display_name,
          email: registration.email,
          invitation_code: registration.invitation_code,
          password: registration.password,
        }),
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const isRegister = mode === "register";

  return (
    <main className="auth-shell">
      <div className="auth-colorbar" aria-hidden="true" />
      <header className="auth-masthead">
        <img
          className="auth-institution-logo"
          src="/logo-komdigi-bblsdm-medan.jpeg"
          alt="Komdigi dan BBLSDM Komdigi Medan"
        />
        <div className="auth-product-lockup">
          <img src="/komdigi-app-icon.png" alt="" width="34" height="34" />
          <div>
            <p>DigiAsisten – Tanya KOMI</p>
            <span>BBLSDM KOMDIGI MEDAN</span>
          </div>
        </div>
      </header>

      <section className="auth-stage" aria-labelledby="auth-heading">
        <div className="auth-heading">
          <img
            src="/komdigi-app-icon.png"
            alt="Logo DigiAsisten"
            width="58"
            height="58"
          />
          <h1 id="auth-heading">{isRegister ? "Aktifkan akun pegawai" : "Selamat datang"}</h1>
          <p>
            {isRegister
              ? "Gunakan email dan kode undangan yang diberikan admin DigiAsisten."
              : "Masuk untuk bertanya kepada KOMI dan menelusuri dokumen kantor."}
          </p>
        </div>

        <div className="auth-panel">
          <div className="auth-tabs" role="tablist" aria-label="Masuk atau daftar">
            <button
              id="auth-tab-login"
              type="button"
              role="tab"
              aria-selected={!isRegister}
              aria-controls="auth-panel-login"
              tabIndex={!isRegister ? 0 : -1}
              className={!isRegister ? "is-active" : ""}
              onClick={() => changeMode("login")}
              onKeyDown={navigateTabs}
            >
              Masuk
            </button>
            <button
              id="auth-tab-register"
              type="button"
              role="tab"
              aria-selected={isRegister}
              aria-controls="auth-panel-register"
              tabIndex={isRegister ? 0 : -1}
              className={isRegister ? "is-active" : ""}
              onClick={() => changeMode("register")}
              onKeyDown={navigateTabs}
            >
              Daftar dengan undangan
            </button>
          </div>

          {error && (
            <div className="alert alert-danger mt-5" role="alert">
              {error}
            </div>
          )}

          <form
            id={isRegister ? "auth-panel-register" : "auth-panel-login"}
            role="tabpanel"
            aria-labelledby={isRegister ? "auth-tab-register" : "auth-tab-login"}
            className="auth-form"
            onSubmit={submit}
          >
            {isRegister && (
              <label className="field-label">
                Nama lengkap
                <input
                  className="field-input mt-1.5"
                  required
                  minLength={2}
                  maxLength={100}
                  autoComplete="name"
                  placeholder="Nama sesuai direktori pegawai"
                  value={registration.display_name}
                  onChange={(event) => updateRegistration("display_name", event.target.value)}
                />
              </label>
            )}

            <label className="field-label">
              Email pegawai
              <input
                className="field-input mt-1.5"
                required
                type="email"
                autoFocus
                autoComplete="username"
                placeholder="nama@komdigi.go.id"
                value={isRegister ? registration.email : email}
                onChange={(event) =>
                  isRegister
                    ? updateRegistration("email", event.target.value)
                    : setEmail(event.target.value)
                }
              />
            </label>

            {isRegister && (
              <label className="field-label">
                Kode undangan
                <input
                  className="field-input mt-1.5 font-mono"
                  required
                  autoCapitalize="none"
                  autoComplete="one-time-code"
                  spellCheck="false"
                  placeholder="KOMI-••••••••••••"
                  value={registration.invitation_code}
                  onChange={(event) => updateRegistration("invitation_code", event.target.value)}
                />
              </label>
            )}

            <div>
              <label className="field-label" htmlFor="auth-password">Kata sandi</label>
              <span className="password-field mt-1.5">
                <input
                  id="auth-password"
                  className="field-input"
                  required
                  type={showPassword ? "text" : "password"}
                  minLength={isRegister ? 12 : undefined}
                  autoComplete={isRegister ? "new-password" : "current-password"}
                  placeholder={isRegister ? "Minimal 12 karakter, huruf dan angka" : "Masukkan kata sandi"}
                  value={isRegister ? registration.password : password}
                  onChange={(event) =>
                    isRegister
                      ? updateRegistration("password", event.target.value)
                      : setPassword(event.target.value)
                  }
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((value) => !value)}
                  aria-label={showPassword ? "Sembunyikan kata sandi" : "Tampilkan kata sandi"}
                >
                  {showPassword ? "Sembunyikan" : "Lihat"}
                </button>
              </span>
            </div>

            {isRegister && (
              <label className="field-label">
                Ulangi kata sandi
                <input
                  className="field-input mt-1.5"
                  required
                  type={showPassword ? "text" : "password"}
                  minLength={12}
                  autoComplete="new-password"
                  placeholder="Ketik ulang kata sandi"
                  value={registration.confirm_password}
                  onChange={(event) => updateRegistration("confirm_password", event.target.value)}
                />
              </label>
            )}

            <button className="btn btn-primary auth-submit" type="submit" disabled={busy}>
              {busy ? "Memeriksa…" : isRegister ? "Aktifkan akun" : "Masuk ke DigiAsisten"}
            </button>
          </form>

          <div className="auth-security-note">
            <IconShield size={17} />
            <p>
              {isRegister
                ? "Kode hanya dapat digunakan sekali dan berlaku selama 48 jam."
                : "Portal internal. Percobaan masuk berulang akan dibatasi."}
            </p>
          </div>
        </div>
      </section>

      <footer className="auth-footer">
        <span>AI lokal • Dokumen kantor tetap di server DigiAsisten</span>
        <span>BBLSDM Komdigi Medan</span>
      </footer>
    </main>
  );
}
