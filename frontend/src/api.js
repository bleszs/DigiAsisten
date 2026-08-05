// Klien API DigiAsisten. Sesi autentikasi disimpan di cookie HttpOnly oleh server.

let currentSession = null;

export const auth = {
  get role() {
    return currentSession?.role || null;
  },
  get email() {
    return currentSession?.email || null;
  },
  get displayName() {
    return currentSession?.display_name || null;
  },
  set(session) {
    currentSession = session;
  },
  clear() {
    currentSession = null;
  },
};

async function request(path, options = {}) {
  const res = await fetch(path, {
    ...options,
    credentials: "same-origin",
    headers: { ...(options.headers || {}) },
  });
  if (res.status === 401) {
    auth.clear();
    window.dispatchEvent(new CustomEvent("digiasisten:unauthorized"));
    throw new Error("Sesi berakhir, silakan masuk kembali.");
  }
  if (!res.ok) {
    let detail = `Terjadi kesalahan (${res.status})`;
    try {
      const body = await res.json();
      if (body.detail) {
        detail =
          typeof body.detail === "string"
            ? body.detail
            : JSON.stringify(body.detail);
      }
    } catch {
      // Pertahankan pesan umum bila server tidak mengirim JSON.
    }
    throw new Error(detail);
  }
  return res;
}

export async function getSession() {
  const res = await request("/api/auth/me");
  const data = await res.json();
  auth.set(data);
  return data;
}

export async function login(email, password) {
  const res = await fetch("/api/auth/login", {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || "Email atau kata sandi salah");
  }
  const data = await res.json();
  auth.set(data);
  return data;
}

export async function register(payload) {
  const res = await fetch("/api/auth/register", {
    method: "POST",
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || "Pendaftaran akun gagal");
  }
  const data = await res.json();
  auth.set(data);
  return data;
}

export async function updateProfile(displayName) {
  const res = await request("/api/auth/profile", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ display_name: displayName }),
  });
  const data = await res.json();
  auth.set(data);
  return data;
}

export async function changePassword(currentPassword, newPassword) {
  const res = await request("/api/auth/password", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      current_password: currentPassword,
      new_password: newPassword,
    }),
  });
  return res.json();
}

export async function logoutAllSessions() {
  await request("/api/auth/logout-all", { method: "POST" });
  auth.clear();
}

export async function logout() {
  await fetch("/api/auth/logout", {
    method: "POST",
    credentials: "same-origin",
  });
  auth.clear();
}

export async function streamChat({
  question,
  conversationId,
  imageDataUrl,
  onDelta,
  onReplace,
  onStatus,
  signal,
}) {
  const res = await request("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      conversation_id: conversationId || null,
      image_data_url: imageDataUrl || null,
    }),
    signal,
  });

  if (!res.body) throw new Error("Browser tidak mendukung respons streaming.");
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let doneEvent = null;

  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop();
    for (const raw of events) {
      const line = raw.trim();
      if (!line.startsWith("data:")) continue;
      const payload = JSON.parse(line.slice(5));
      if (payload.type === "delta") onDelta(payload.text);
      else if (payload.type === "replace") onReplace?.(payload.text);
      else if (payload.type === "status") onStatus?.(payload.text);
      else if (payload.type === "done") doneEvent = payload;
      else if (payload.type === "error") throw new Error(payload.detail);
    }
  }
  return doneEvent;
}

export async function listConversations() {
  const res = await request("/api/conversations");
  return res.json();
}

export async function getConversation(id) {
  const res = await request(`/api/conversations/${id}`);
  return res.json();
}

export async function sendFeedback(messageId, rating) {
  await request("/api/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message_id: messageId, rating }),
  });
}

export async function listDocuments() {
  const res = await request("/api/documents");
  return res.json();
}

export async function uploadDocument({
  file,
  url,
  title,
  category,
  accessLevel,
  publishedDate,
  confirmedNoSensitive,
}) {
  const form = new FormData();
  form.append("title", title);
  form.append("category", category);
  form.append("access_level", accessLevel);
  form.append("published_date", publishedDate || "");
  form.append("confirmed_no_sensitive", String(confirmedNoSensitive));
  if (file) form.append("file", file);
  if (url) form.append("url", url);
  const res = await request("/api/documents", { method: "POST", body: form });
  return res.json();
}

export async function reindexDocument(id) {
  const res = await request(`/api/documents/${id}/reindex`, {
    method: "POST",
  });
  return res.json();
}

export async function deleteDocument(id) {
  const res = await request(`/api/documents/${id}`, { method: "DELETE" });
  return res.json();
}

export async function getAdminStatus() {
  const res = await request("/api/admin/status");
  return res.json();
}

export async function listAuditLogs(limit = 100) {
  const res = await request(`/api/admin/audit-logs?limit=${limit}`);
  return res.json();
}

export async function listUsers() {
  const res = await request("/api/users");
  return res.json();
}

export async function listInvitations() {
  const res = await request("/api/users/invitations");
  return res.json();
}

export async function createInvitation(email) {
  const res = await request("/api/users/invitations", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email }),
  });
  return res.json();
}

export async function revokeInvitation(id) {
  const res = await request(`/api/users/invitations/${id}`, {
    method: "DELETE",
  });
  return res.json();
}

export async function resetUserPassword(id, password) {
  const res = await request(`/api/users/${id}/password`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  });
  return res.json();
}

export async function deactivateUser(id) {
  const res = await request(`/api/users/${id}`, { method: "DELETE" });
  return res.json();
}
