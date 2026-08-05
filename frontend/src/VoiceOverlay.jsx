import { useEffect, useRef } from "react";

import { IconMic, IconSpeaker, IconStop, IconX, LogoMark } from "./icons.jsx";

const STATUS_TEXT = {
  loading: "Menyiapkan suara KOMI",
  listening: "KOMI sedang mendengarkan",
  thinking: "KOMI sedang mencari jawaban",
  speaking: "KOMI sedang berbicara",
  muted: "Jawaban dijeda",
  error: "Mode suara mengalami gangguan",
};

export default function VoiceOverlay({ session, onClose, onToggleMute }) {
  const dialogRef = useRef(null);
  const closeRef = useRef(null);
  const active = Boolean(session);

  useEffect(() => {
    if (!active) return undefined;
    const previousFocus = document.activeElement;
    document.body.classList.add("voice-mode-open");
    closeRef.current?.focus();

    function handleKeyDown(event) {
      if (event.key === "Escape") {
        event.preventDefault();
        onClose();
        return;
      }
      if (event.key !== "Tab") return;
      const controls = [...(dialogRef.current?.querySelectorAll("button:not(:disabled)") || [])];
      if (!controls.length) return;
      const current = controls.indexOf(document.activeElement);
      const next = event.shiftKey
        ? (current - 1 + controls.length) % controls.length
        : (current + 1) % controls.length;
      event.preventDefault();
      controls[next].focus();
    }

    window.addEventListener("keydown", handleKeyDown);
    return () => {
      document.body.classList.remove("voice-mode-open");
      window.removeEventListener("keydown", handleKeyDown);
      previousFocus?.focus?.();
    };
  }, [active, onClose]);

  if (!session) return null;
  const { mode = "playback", status, label, transcript } = session;
  const isConversation = mode === "conversation";

  return (
    <div
      ref={dialogRef}
      className="voice-backdrop"
      role="dialog"
      aria-modal="true"
      aria-labelledby="voice-status"
    >
      <header className="voice-header">
        <div className="voice-brand">
          <span><LogoMark size={28} /></span>
          <div>
            <strong>{isConversation ? "Percakapan suara" : "Dengarkan jawaban"}</strong>
            <small>KOMI · BBLSDM Komdigi Medan</small>
          </div>
        </div>
        <button
          ref={closeRef}
          className="voice-close"
          aria-label="Tutup mode suara"
          onClick={onClose}
        >
          <IconX size={19} />
        </button>
      </header>

      <div className="voice-stage">
        <div className="voice-visual" data-state={status} aria-hidden="true">
          <span className="voice-core"><LogoMark size={48} /></span>
          <span className="voice-wave">
            <i /><i /><i /><i /><i />
          </span>
        </div>

        <div className="voice-copy">
          <p className="voice-kicker">{isConversation ? "Percakapan aktif" : "Pembacaan jawaban"}</p>
          <h1 id="voice-status">{STATUS_TEXT[status] || "KOMI siap"}</h1>
          <p className="voice-description">
            {status === "error"
              ? label || "Periksa izin suara pada browser dan perangkat Anda."
              : label || "Silakan mulai berbicara setelah indikator menyala."}
          </p>
          {transcript && status !== "error" && (
            <div className="voice-transcript">
              <span>{status === "speaking" ? "Pertanyaan Anda" : "Terdengar"}</span>
              <p>{transcript}</p>
            </div>
          )}
        </div>

        <div className="voice-controls">
          {(status === "speaking" || status === "muted") && (
            <button
              className="voice-control"
              data-active={status === "speaking"}
              aria-label={status === "muted" ? "Lanjutkan suara" : "Jeda suara"}
              onClick={onToggleMute}
            >
              {status === "muted" ? <IconSpeaker /> : <IconStop />}
              <span>{status === "muted" ? "Lanjutkan" : "Jeda"}</span>
            </button>
          )}
          {isConversation && status === "listening" && (
            <div className="voice-listening-badge" aria-hidden="true">
              <IconMic size={17} /> Mikrofon aktif
            </div>
          )}
          <button className="voice-end" onClick={onClose}>
            <IconX size={18} /> {isConversation ? "Akhiri percakapan" : "Tutup"}
          </button>
        </div>
      </div>

      <p className="voice-privacy">Suara diproses oleh fitur perangkat dan jawaban tetap dibatasi pada BBLSDM Komdigi Medan.</p>
    </div>
  );
}
