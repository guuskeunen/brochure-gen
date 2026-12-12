async function request(path, { method = "GET", body, signal, as = "json" } = {}) {
  const res = await fetch(`/api${path}`, {
    method,
    signal,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data.detail === "string") message = data.detail;
      else if (Array.isArray(data.detail)) message = data.detail.map((d) => d.msg).join(", ");
    } catch {
      /* not JSON */
    }
    throw new Error(message);
  }
  if (as === "text") return res.text();
  if (as === "blob") return res.blob();
  return res.json();
}

export const api = {
  config: () => request("/config"),
  demo: () => request("/demo"),
  extract: (url) => request("/extract", { method: "POST", body: { url } }),
  enhance: (listing) => request("/enhance", { method: "POST", body: listing }),
  preview: (payload, signal) => request("/preview", { method: "POST", body: payload, signal, as: "text" }),
  pdf: (payload) => request("/pdf", { method: "POST", body: payload, as: "blob" }),
};
