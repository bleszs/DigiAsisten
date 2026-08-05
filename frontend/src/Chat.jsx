import DOMPurify from "dompurify";
import { marked } from "marked";
import { useEffect, useMemo, useRef, useState } from "react";

import { sendFeedback, streamChat } from "./api.js";
import {
  IconBook,
  IconGlobe,
  IconImage,
  IconMic,
  IconSend,
  IconSpeaker,
  IconStop,
  IconThumbDown,
  IconThumbUp,
  IconWaveform,
  IconX,
  LogoMark,
} from "./icons.jsx";

marked.setOptions({ breaks: true });

const SUGGESTIONS = [
  "Siapa Kepala BBLSDM Komdigi Medan?",
  "Apa tugas dan fungsi BBLSDM Komdigi Medan?",
  "Apa saja layanan yang tersedia pada tahun 2026?",
  "Berapa anggaran dan capaian kinerja kantor pada laporan terbaru?",
];

const md = (text) => ({
  __html: DOMPurify.sanitize(marked.parse(text || ""), {
    USE_PROFILES: { html: true },
  }),
});

function domainOf(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return "";
  }
}

function SourceList({ citations }) {
  if (!citations?.length) return null;
  return (
    <details className="message-sources">
      <summary>
        <span className="message-sources-icon"><IconBook size={15} /></span>
        {citations.length} sumber rujukan
        <span className="message-sources-hint">Lihat sumber</span>
      </summary>
      <div className="message-source-list" aria-label="Sumber jawaban">
        {citations.map((citation, index) => {
          const body = (
            <>
              <span className="flex items-start gap-2">
                <span className="source-number">{index + 1}</span>
                <span className="line-clamp-2 text-[13px] font-medium leading-snug text-foreground">
                  {citation.doc_title}
                </span>
              </span>
              <span className="mt-1.5 flex items-center gap-1.5 pl-7 text-xs text-muted">
                <IconGlobe />
                {citation.source_url ? domainOf(citation.source_url) : "dokumen kantor"}
                {citation.published_date && ` · ${citation.published_date}`}
                {citation.access_level === "internal" && " · internal"}
              </span>
            </>
          );
          const className = "source-item";
          return citation.source_url ? (
            <a
              key={`${citation.doc_title}-${index}`}
              className={className}
              href={citation.source_url}
              target="_blank"
              rel="noreferrer"
            >
              {body}
            </a>
          ) : (
            <div key={`${citation.doc_title}-${index}`} className={className}>
              {body}
            </div>
          );
        })}
      </div>
    </details>
  );
}

function Feedback({ messageId }) {
  const [given, setGiven] = useState(0);
  if (!messageId) return null;
  async function give(rating) {
    if (given) return;
    setGiven(rating);
    try {
      await sendFeedback(messageId, rating);
    } catch {
      setGiven(0);
    }
  }
  return (
    <>
      <button
        className={`icon-button ${given === 1 ? "is-selected" : ""}`}
        title="Jawaban membantu"
        aria-label="Jawaban membantu"
        onClick={() => give(1)}
      >
        <IconThumbUp />
      </button>
      <button
        className={`icon-button ${given === -1 ? "is-danger" : ""}`}
        title="Jawaban kurang tepat"
        aria-label="Jawaban kurang tepat"
        onClick={() => give(-1)}
      >
        <IconThumbDown />
      </button>
    </>
  );
}

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error("Gambar gagal dibaca."));
    reader.readAsDataURL(file);
  });
}

async function prepareImage(file) {
  if (!/^image\/(png|jpeg|webp)$/.test(file.type)) {
    throw new Error("Gunakan gambar PNG, JPEG, atau WebP.");
  }
  if (file.size > 5 * 1024 * 1024) {
    throw new Error("Ukuran gambar maksimal 5 MB.");
  }
  if (!("createImageBitmap" in window)) return readFileAsDataUrl(file);

  const bitmap = await createImageBitmap(file);
  // 1024 px cukup untuk OCR/logo, tetapi jauh lebih cepat untuk model vision lokal.
  const maxEdge = 1024;
  const scale = Math.min(1, maxEdge / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(bitmap.width * scale));
  canvas.height = Math.max(1, Math.round(bitmap.height * scale));
  canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  return canvas.toDataURL("image/webp", 0.82);
}

export default function Chat({
  blocks,
  setBlocks,
  conversationRef,
  onConversationCreated,
  voice,
}) {
  const [input, setInput] = useState("");
  const [imageDataUrl, setImageDataUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [dictating, setDictating] = useState(false);
  const scrollRef = useRef(null);
  const textareaRef = useRef(null);
  const fileRef = useRef(null);
  const recognitionRef = useRef(null);
  const abortRef = useRef(null);
  const voiceConversationRef = useRef(false);

  const recognitionSupported = useMemo(
    () => Boolean(window.SpeechRecognition || window.webkitSpeechRecognition),
    [],
  );
  const conversationSupported = recognitionSupported && voice.supported;

  useEffect(() => {
    const element = scrollRef.current;
    if (element) element.scrollTop = element.scrollHeight;
  }, [blocks]);

  useEffect(
    () => () => {
      abortRef.current?.abort();
      recognitionRef.current?.stop();
    },
    [],
  );

  useEffect(() => {
    if (voice.session) return;
    voiceConversationRef.current = false;
    setDictating(false);
    if (recognitionRef.current) {
      const recognition = recognitionRef.current;
      recognitionRef.current = null;
      recognition.abort?.();
    }
  }, [voice.session]);

  function stopGeneration() {
    abortRef.current?.abort();
  }

  async function ask(question, { speakReply = false, conversationVoice = false } = {}) {
    const q = question.trim() || (imageDataUrl ? "Analisis gambar ini dalam konteks BBLSDM." : "");
    if (!q || busy) return;
    const attachedImage = imageDataUrl;
    if (dictating) {
      recognitionRef.current?.abort?.();
      recognitionRef.current = null;
      setDictating(false);
    }
    setError("");
    setInput("");
    if (textareaRef.current) textareaRef.current.style.height = "auto";
    setImageDataUrl("");
    setBusy(true);
    if (conversationVoice) {
      voice.updateConversation("thinking", "KOMI sedang memeriksa sumber yang relevan.", q);
    }
    setBlocks((current) => [
      ...current,
      {
        question: q,
        answer: "",
        streaming: true,
        imagePreview: attachedImage,
        statusText: attachedImage
          ? "KOMI sedang membaca gambar…"
          : "KOMI sedang menelusuri dokumen…",
      },
    ]);

    const controller = new AbortController();
    abortRef.current = controller;
    let fullAnswer = "";
    let pending = "";
    let frame = 0;
    const flush = () => {
      frame = 0;
      if (!pending) return;
      const addition = pending;
      pending = "";
      setBlocks((current) => {
        const copy = [...current];
        const last = { ...copy[copy.length - 1] };
        last.answer += addition;
        copy[copy.length - 1] = last;
        return copy;
      });
    };

    try {
      const done = await streamChat({
        question: q,
        conversationId: conversationRef.current,
        imageDataUrl: attachedImage,
        signal: controller.signal,
        onDelta: (delta) => {
          fullAnswer += delta;
          pending += delta;
          if (!frame) frame = requestAnimationFrame(flush);
        },
        onReplace: (answer) => {
          if (frame) cancelAnimationFrame(frame);
          frame = 0;
          pending = "";
          fullAnswer = answer;
          setBlocks((current) => {
            const copy = [...current];
            copy[copy.length - 1] = { ...copy[copy.length - 1], answer };
            return copy;
          });
        },
        onStatus: (statusText) => {
          setBlocks((current) => {
            const copy = [...current];
            copy[copy.length - 1] = { ...copy[copy.length - 1], statusText };
            return copy;
          });
        },
      });
      if (frame) cancelAnimationFrame(frame);
      flush();
      if (done?.conversation_id && !conversationRef.current) {
        conversationRef.current = done.conversation_id;
        onConversationCreated?.();
      }
      setBlocks((current) => {
        const copy = [...current];
        const last = { ...copy[copy.length - 1] };
        last.streaming = false;
        last.messageId = done?.message_id;
        last.citations = done?.citations || [];
        last.notFound = done?.not_found;
        last.outOfScope = done?.out_of_scope;
        copy[copy.length - 1] = last;
        return copy;
      });
      if (conversationVoice && fullAnswer && voiceConversationRef.current) {
        voice.speak(fullAnswer, q, {
          conversation: true,
          onEnd: beginVoiceListening,
        });
      } else if (speakReply && fullAnswer) {
        voice.speak(fullAnswer, q);
      }
    } catch (err) {
      if (frame) cancelAnimationFrame(frame);
      flush();
      if (err.name === "AbortError") {
        setBlocks((current) => {
          const copy = [...current];
          const last = { ...copy[copy.length - 1], streaming: false };
          if (!last.answer) last.answer = "Jawaban dihentikan oleh pengguna.";
          copy[copy.length - 1] = last;
          return copy;
        });
      } else {
        setBlocks((current) => current.slice(0, -1));
        setError(err.message || "Terjadi gangguan. Coba lagi.");
        if (conversationVoice && voiceConversationRef.current) {
          voice.failConversation(err.message || "KOMI belum dapat menjawab. Silakan tutup dan coba lagi.");
        }
      }
    } finally {
      abortRef.current = null;
      setBusy(false);
      textareaRef.current?.focus();
    }
  }

  function beginVoiceListening() {
    if (!voiceConversationRef.current || busy) return;
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      voice.failConversation("Browser ini belum mendukung percakapan suara. Gunakan Microsoft Edge atau Google Chrome terbaru.");
      return;
    }
    const recognition = new Recognition();
    recognitionRef.current = recognition;
    recognition.lang = "id-ID";
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;
    recognition.continuous = false;
    let heard = "";
    let failed = false;
    recognition.onstart = () => {
      if (voiceConversationRef.current) {
        voice.updateConversation("listening", "Silakan bicara. KOMI sedang mendengarkan.", "");
      }
    };
    recognition.onresult = (event) => {
      heard = Array.from(event.results)
        .map((result) => result[0].transcript)
        .join(" ")
        .trim();
      if (heard) {
        voice.updateConversation("listening", "Saya mendengar pertanyaan Anda…", heard);
      }
    };
    recognition.onerror = (event) => {
      if (!voiceConversationRef.current || event.error === "aborted") return;
      if (event.error === "no-speech") return;
      failed = true;
      voice.failConversation("Mikrofon tidak dapat digunakan. Periksa izin mikrofon pada browser.");
    };
    recognition.onend = () => {
      if (recognitionRef.current === recognition) recognitionRef.current = null;
      if (!voiceConversationRef.current || failed) return;
      const command = heard.replace(/^(halo|tanya)\s+komi[\s,:-]*/i, "").trim();
      if (command) {
        ask(command, { conversationVoice: true });
      } else {
        window.setTimeout(() => {
          if (voiceConversationRef.current) beginVoiceListening();
        }, 300);
      }
    };
    setError("");
    try {
      recognition.start();
    } catch {
      voice.failConversation("Mikrofon sedang dipakai aplikasi lain atau belum diizinkan.");
    }
  }

  function startVoiceConversation() {
    if (busy) return;
    if (dictating) {
      recognitionRef.current?.abort?.();
      recognitionRef.current = null;
      setDictating(false);
    }
    voiceConversationRef.current = true;
    voice.beginConversation();
    if (!conversationSupported) {
      voice.failConversation("Percakapan suara memerlukan izin mikrofon dan dukungan suara pada browser.");
      return;
    }
    window.setTimeout(beginVoiceListening, 0);
  }

  function toggleDictation() {
    if (dictating) {
      recognitionRef.current?.stop?.();
      return;
    }
    if (!recognitionSupported) {
      setError("Dikte belum didukung browser ini. Gunakan Microsoft Edge atau Google Chrome terbaru.");
      return;
    }

    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new Recognition();
    const prefix = input.trim();
    let transcript = "";
    recognitionRef.current = recognition;
    recognition.lang = "id-ID";
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;
    recognition.continuous = false;
    recognition.onstart = () => {
      setError("");
      setDictating(true);
    };
    recognition.onresult = (event) => {
      transcript = Array.from(event.results)
        .map((result) => result[0].transcript)
        .join(" ")
        .trim();
      setInput([prefix, transcript].filter(Boolean).join(" "));
      window.requestAnimationFrame(() => {
        const textarea = textareaRef.current;
        if (!textarea) return;
        textarea.style.height = "auto";
        textarea.style.height = `${Math.min(textarea.scrollHeight, 144)}px`;
      });
    };
    recognition.onerror = (event) => {
      if (event.error !== "aborted" && event.error !== "no-speech") {
        setError("Dikte tidak dapat digunakan. Periksa izin mikrofon pada browser.");
      }
    };
    recognition.onend = () => {
      if (recognitionRef.current === recognition) recognitionRef.current = null;
      setDictating(false);
      textareaRef.current?.focus();
    };
    try {
      recognition.start();
    } catch {
      setError("Mikrofon sedang dipakai aplikasi lain atau belum diizinkan.");
      setDictating(false);
    }
  }

  async function chooseImage(event) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    try {
      setError("");
      setImageDataUrl(await prepareImage(file));
    } catch (err) {
      setError(err.message);
    }
  }

  function onKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      ask(input);
    }
  }

  function onInputChange(event) {
    setInput(event.target.value);
    event.target.style.height = "auto";
    event.target.style.height = `${Math.min(event.target.scrollHeight, 144)}px`;
  }

  return (
    <main className={`chat-main ${blocks.length === 0 ? "is-empty" : ""}`}>
      <div className="chat-topbar">
        <div className="chat-topbar-title">
          <LogoMark size={24} />
          <span>
            <strong>Tanya KOMI</strong>
            <small>Asisten internal BBLSDM Komdigi Medan</small>
          </span>
        </div>
        <span className="chat-local-status">
          <span /> AI lokal
        </span>
      </div>

      <div ref={scrollRef} className="chat-scroll">
        {blocks.length === 0 ? (
          <div className="chat-empty">
            <div className="chat-empty-mark"><LogoMark size={54} /></div>
            <p className="chat-empty-eyebrow">Tanya KOMI</p>
            <h1>KOMI siap kapan pun Anda siap.</h1>
            <p className="chat-empty-description">
              Cari informasi kantor, analisis dokumen atau gambar, maupun mulai percakapan suara dengan asisten internal BBLSDM Komdigi Medan.
            </p>
          </div>
        ) : (
          <div className="chat-thread">
            {blocks.map((block, index) => (
              <article key={index} className="chat-exchange">
                <div className="user-message">
                  {block.imagePreview && (
                    <img
                      src={block.imagePreview}
                      className="chat-upload-preview"
                      alt="Gambar yang dianalisis"
                    />
                  )}
                  <div className="user-bubble">{block.question}</div>
                </div>
                <div className="assistant-message">
                  <div className="assistant-avatar" aria-hidden="true">
                    <LogoMark size={23} />
                  </div>
                  <section className="assistant-content">
                    <p className="assistant-name">KOMI</p>
                  {block.streaming && !block.answer ? (
                    <div className="chat-thinking" role="status">
                      <span className="typing-dots text-muted" aria-hidden="true"><i /><i /><i /></span>
                      <span>{block.statusText || "KOMI sedang menyusun jawaban…"}</span>
                    </div>
                  ) : (
                    <div
                      className="md-answer assistant-answer"
                      dangerouslySetInnerHTML={md(block.answer)}
                    />
                  )}
                    {!block.streaming && <SourceList citations={block.citations} />}
                    {!block.streaming && (
                  <div className="assistant-actions">
                    <button
                      className="text-button"
                      onClick={() => voice.speak(block.answer, block.question)}
                      title="Dengarkan jawaban dengan suara perangkat"
                    >
                      <IconSpeaker size={16} /> Dengarkan
                    </button>
                    <Feedback messageId={block.messageId} />
                    {(block.notFound || block.outOfScope) && (
                      <span className="answer-scope-note">
                        {block.outOfScope ? "Di luar ruang lingkup DigiAsisten" : "Bukti di knowledge base belum cukup"}
                      </span>
                    )}
                  </div>
                    )}
                  </section>
                </div>
              </article>
            ))}
          </div>
        )}
      </div>

      <div className="chat-composer-area">
        {error && (
          <div className="alert alert-danger chat-composer-width mb-3" role="alert">
            {error}
          </div>
        )}
        <div className="composer chat-composer-width">
          {imageDataUrl && (
            <div className="composer-image">
              <img src={imageDataUrl} alt="Pratinjau gambar" />
              <button className="icon-button" onClick={() => setImageDataUrl("")} aria-label="Hapus gambar">
                <IconX size={15} />
              </button>
            </div>
          )}
          <div className="composer-layout">
            <textarea
              ref={textareaRef}
              rows={1}
              className="composer-input"
              placeholder={imageDataUrl ? "Tanyakan sesuatu tentang gambar…" : "Tanya KOMI tentang BBLSDM Medan…"}
              value={input}
              onChange={onInputChange}
              onKeyDown={onKeyDown}
              disabled={busy}
              aria-label="Pertanyaan untuk KOMI"
            />
            <input
              ref={fileRef}
              className="sr-only"
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={chooseImage}
              tabIndex={-1}
            />
            <button
              className="composer-button"
              onClick={() => fileRef.current?.click()}
              title="Lampirkan gambar"
              aria-label="Lampirkan gambar untuk dianalisis"
              disabled={busy}
            >
              <IconImage /><span>Gambar</span>
            </button>
            <button
              className={`composer-button ${dictating ? "is-listening" : ""}`}
              onClick={toggleDictation}
              title={dictating ? "Hentikan dikte" : "Dikte ke kotak pertanyaan"}
              aria-label={dictating ? "Hentikan dikte" : "Mulai dikte suara"}
              disabled={busy}
            >
              <IconMic /><span>{dictating ? "Hentikan dikte" : "Dikte"}</span>
            </button>
            <button
              className="composer-conversation-button"
              onClick={startVoiceConversation}
              title="Mulai percakapan suara berkelanjutan dengan KOMI"
              aria-label="Bicara dengan KOMI"
              disabled={busy}
            >
              <IconWaveform /><span>Bicara dengan KOMI</span>
            </button>
            <button
              className="composer-send"
              aria-label={busy ? "Hentikan jawaban" : "Kirim pertanyaan"}
              disabled={!busy && !input.trim() && !imageDataUrl}
              onClick={busy ? stopGeneration : () => ask(input)}
            >
              {busy ? <IconStop size={16} /> : <IconSend size={16} />}
            </button>
          </div>
        </div>
        <p className="chat-composer-hint">
          KOMI dapat keliru. Periksa kembali jawaban penting melalui sumber yang disertakan.
        </p>
        {blocks.length === 0 && (
          <div className="chat-quick-actions chat-composer-width" aria-label="Contoh pertanyaan">
            {SUGGESTIONS.map((suggestion) => (
              <button key={suggestion} className="suggestion" onClick={() => ask(suggestion)}>
                <span>{suggestion}</span>
                <IconSend size={15} />
              </button>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
