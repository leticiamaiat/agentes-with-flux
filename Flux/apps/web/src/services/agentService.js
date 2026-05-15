const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:3000";

const USER_ID = localStorage.getItem("userId") || "demo-user-123";

export async function createSession(channel) {
  const response = await fetch(`${API_BASE}/agent/sessions`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-user-id": USER_ID,
    },
    body: JSON.stringify({ channel }),
  });

  if (!response.ok) throw new Error("Failed to create session");
  return response.json();
}

export async function listSessions(channel = null, limit = 50, offset = 0) {
  const params = new URLSearchParams({ limit: limit.toString(), offset: offset.toString() });
  if (channel) params.append("channel", channel);

  const response = await fetch(`${API_BASE}/agent/sessions?${params}`, {
    headers: { "x-user-id": USER_ID },
  });

  if (!response.ok) throw new Error("Failed to list sessions");
  return response.json();
}

export async function getSession(sessionId) {
  const response = await fetch(`${API_BASE}/agent/sessions/${sessionId}`, {
    headers: { "x-user-id": USER_ID },
  });

  if (!response.ok) throw new Error("Failed to get session");
  return response.json();
}

export async function sendMessage(sessionId, content) {
  const response = await fetch(`${API_BASE}/agent/sessions/${sessionId}/messages`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-user-id": USER_ID,
    },
    body: JSON.stringify({ content, role: "USER" }),
  });

  if (!response.ok) throw new Error("Failed to send message");
  return response.json();
}

export async function sendAssistantMessage(sessionId, content) {
  const response = await fetch(`${API_BASE}/agent/sessions/${sessionId}/messages`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-user-id": USER_ID,
    },
    body: JSON.stringify({ content, role: "ASSISTANT" }),
  });

  if (!response.ok) throw new Error("Failed to send assistant message");
  return response.json();
}

export async function addFeedback(sessionId, rating, comment = null, messageId = null) {
  const response = await fetch(`${API_BASE}/agent/feedback`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-user-id": USER_ID,
    },
    body: JSON.stringify({
      sessionId,
      messageId,
      rating,
      comment,
    }),
  });

  if (!response.ok) throw new Error("Failed to add feedback");
  return response.json();
}

export async function closeSession(sessionId) {
  const response = await fetch(`${API_BASE}/agent/sessions/${sessionId}/close`, {
    method: "POST",
    headers: { "x-user-id": USER_ID },
  });

  if (!response.ok) throw new Error("Failed to close session");
  return response.json();
}
