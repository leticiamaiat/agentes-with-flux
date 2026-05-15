import { env } from "../../config/env.js";

const CHATBOT_URL = env.CHATBOT_URL || "http://localhost:8000";

export async function callChatbotAgent(agentId: string, message: string): Promise<string> {
  try {
    const response = await fetch(`${CHATBOT_URL}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        agent_id: agentId,
      }),
    });

    if (!response.ok) {
      throw new Error(`Chatbot error: ${response.statusText}`);
    }

    const data = await response.json();
    return data.reply || data.message || "Desculpe, não consegui processar sua mensagem.";
  } catch (error) {
    console.error("Error calling chatbot:", error);
    return "Desculpe, estou com dificuldades no momento. Tente novamente.";
  }
}

export async function getAgentInfo(agentId: string) {
  try {
    const response = await fetch(`${CHATBOT_URL}/agents/${agentId}`);
    if (!response.ok) return null;
    return response.json();
  } catch {
    return null;
  }
}

export function mapChannelToAgentId(channel: string): string {
  const mapping: Record<string, string> = {
    PAP: "pap",
    EMPRESAS: "empresas",
    DIAGNOSTICO: "diagnostico",
  };
  return mapping[channel] || "pap";
}
