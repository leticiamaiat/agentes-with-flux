import { apiRequest } from "./apiClient";

// Use variável de ambiente ou fallback para localhost
const CHATBOT_BASE = import.meta.env.VITE_CHATBOT_API_URL || "http://localhost:8000";
const CHATBOT_API = `${CHATBOT_BASE}/chat`;

export async function sendChatMessage(message, agentId = "FLUX") {
  try {
    const response = await fetch(CHATBOT_API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        agent_id: agentId
      }),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    return {
      success: true,
      reply: data.reply,
      agentName: data.agent_name,
    };
  } catch (error) {
    console.error("Chat API error:", error);
    return {
      success: false,
      error: error.message,
      reply: "Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente.",
    };
  }
}
