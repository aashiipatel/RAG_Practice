const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: options.body instanceof FormData ? undefined : { "Content-Type": "application/json" },
    ...options,
  });

  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // response had no JSON body
    }
    throw new Error(detail);
  }

  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  health: () => request("/health"),
  stats: () => request("/stats"),

  listDocuments: () => request("/documents"),
  uploadDocument: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/documents/upload", { method: "POST", body: form });
  },
  deleteDocument: (docId) => request(`/documents/${docId}`, { method: "DELETE" }),

  sendMessage: (question, topK) =>
    request("/chat", { method: "POST", body: JSON.stringify({ question, top_k: topK }) }),
  getHistory: () => request("/chat/history"),
  clearHistory: () => request("/chat/history", { method: "DELETE" }),
};
