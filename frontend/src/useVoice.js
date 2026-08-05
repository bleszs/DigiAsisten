import { useCallback, useEffect, useRef, useState } from "react";

export function toSpeakable(markdown) {
  let text = markdown || "";
  const sumberIdx = text.search(/(^|\n)\s*(\*\*)?Sumber\s*:?/i);
  if (sumberIdx > 40) text = text.slice(0, sumberIdx);
  return text
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/\[([^\]]+)]\([^)]*\)/g, "$1")
    .replace(/\[[0-9]+]/g, "")
    .replace(/[#*_`>|]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function indonesianVoice() {
  const voices = window.speechSynthesis?.getVoices?.() || [];
  return (
    voices.find((voice) => voice.lang.toLowerCase() === "id-id") ||
    voices.find((voice) => voice.lang.toLowerCase().startsWith("id")) ||
    null
  );
}

export function useVoice() {
  const [session, setSession] = useState(null);
  const utteranceRef = useRef(null);
  const runIdRef = useRef(0);
  const pausedRef = useRef(false);
  const supported =
    typeof window !== "undefined" &&
    "speechSynthesis" in window &&
    "SpeechSynthesisUtterance" in window;

  const stop = useCallback(() => {
    // Naikkan ID sebelum cancel agar event error/onend dari audio lama diabaikan.
    runIdRef.current += 1;
    pausedRef.current = false;
    utteranceRef.current = null;
    window.speechSynthesis?.cancel();
    setSession(null);
  }, []);

  const beginConversation = useCallback(() => {
    const runId = runIdRef.current + 1;
    runIdRef.current = runId;
    pausedRef.current = false;
    utteranceRef.current = null;
    window.speechSynthesis?.cancel();
    setSession({
      mode: "conversation",
      status: "listening",
      label: "Silakan bicara. KOMI sedang mendengarkan.",
      transcript: "",
    });
    return runId;
  }, []);

  const updateConversation = useCallback((status, label = "", transcript = "") => {
    setSession((current) => {
      if (!current || current.mode !== "conversation") return current;
      return { ...current, status, label, transcript };
    });
  }, []);

  const failConversation = useCallback((message) => {
    setSession((current) => ({
      mode: current?.mode || "conversation",
      status: "error",
      label: message,
      transcript: current?.transcript || "",
    }));
  }, []);

  const speak = useCallback(
    (text, label, options = {}) => {
      const conversation = Boolean(options.conversation);
      const mode = conversation ? "conversation" : "playback";
      if (!supported) {
        setSession({
          mode,
          label: "Perangkat ini belum mendukung suara Bahasa Indonesia.",
          status: "error",
          transcript: "",
        });
        return;
      }

      const speakable = toSpeakable(text);
      if (!speakable) return;

      const runId = runIdRef.current + 1;
      runIdRef.current = runId;
      pausedRef.current = false;
      window.speechSynthesis.cancel();

      const utterance = new SpeechSynthesisUtterance(speakable);
      utterance.lang = "id-ID";
      utterance.rate = 0.96;
      utterance.pitch = 1;
      utterance.voice = indonesianVoice();
      utterance.onstart = () => {
        if (runIdRef.current !== runId) return;
        setSession({ mode, label, status: "speaking", transcript: label || "" });
      };
      utterance.onend = () => {
        if (runIdRef.current !== runId) return;
        utteranceRef.current = null;
        pausedRef.current = false;
        if (conversation) {
          setSession({
            mode,
            status: "listening",
            label: "Silakan lanjutkan. KOMI kembali mendengarkan.",
            transcript: "",
          });
          options.onEnd?.();
        } else {
          setSession(null);
        }
      };
      utterance.onerror = (event) => {
        if (runIdRef.current !== runId) return;
        utteranceRef.current = null;
        pausedRef.current = false;
        const intentionallyCancelled = event?.error === "canceled" || event?.error === "interrupted";
        if (intentionallyCancelled) return;
        setSession({
          mode,
          label: "Suara tidak dapat diputar pada perangkat ini.",
          status: "error",
          transcript: "",
        });
      };

      utteranceRef.current = utterance;
      setSession({ mode, label, status: "loading", transcript: label || "" });
      window.speechSynthesis.speak(utterance);
    },
    [supported],
  );

  const toggleMute = useCallback(() => {
    if (!utteranceRef.current) return;
    if (pausedRef.current) {
      window.speechSynthesis.resume();
      pausedRef.current = false;
      setSession((value) => value && { ...value, status: "speaking" });
    } else {
      window.speechSynthesis.pause();
      pausedRef.current = true;
      setSession((value) => value && { ...value, status: "muted" });
    }
  }, []);

  useEffect(() => stop, [stop]);

  return {
    session,
    speak,
    stop,
    toggleMute,
    beginConversation,
    updateConversation,
    failConversation,
    supported,
  };
}
