// src/api.js
const API = 'http://127.0.0.1:8000'; // change if your backend runs elsewhere

export async function ping() {
  const r = await fetch(`${API}/health`);
  if (!r.ok) return false;
  const j = await r.json();
  return !!j?.ok;
}

export async function saveText(text) {
  const fd = new FormData();
  fd.append('caption', text);
  const r = await fetch(`${API}/capture/text`, { method: 'POST', body: fd });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function uploadFile(file, caption = '') {
  const fd = new FormData();
  fd.append('file', file);
  if (caption) fd.append('text', caption); // optional caption to index
  const r = await fetch(`${API}/upload`, { method: 'POST', body: fd });
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function getTimeline() {
  const r = await fetch(`${API}/timeline`);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

export async function searchMemories(query, k = 5) {
  const r = await fetch(`${API}/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, k }),
  });
  if (!r.ok) throw new Error(await r.text());
  return r.json(); // [{ text, score, meta }]
}

export async function generateSummary({ start = null, end = null, tone = 'reflective' } = {}) {
  const r = await fetch(`${API}/replay/summary`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ start, end, tone }),
  });
  if (!r.ok) throw new Error(await r.text());
  const j = await r.json();
  // your backend returns { summary: string }
  return j.summary ?? j;
}
