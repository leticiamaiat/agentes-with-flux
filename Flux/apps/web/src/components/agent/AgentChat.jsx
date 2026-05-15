import { useState } from "react";
import { createSession } from "../../services/agentService";
import { useAgentStore } from "../../store/agentStore";
import SessionDetail from "./SessionDetail";
import { MessageCircle } from "lucide-react";

export function AgentChat({ channel = "PAP" }) {
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const { addSession, setSelectedChannel } = useAgentStore();

  const channelNames = {
    PAP: "Claro PAP",
    EMPRESAS: "Claro Empresas",
    DIAGNOSTICO: "Claro Diagnóstico",
  };

  async function handleStartChat() {
    setLoading(true);
    setError(null);

    try {
      const session = await createSession(channel);
      setSessionId(session.id);
      addSession(session);
      setSelectedChannel(channel);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  if (sessionId) {
    return (
      <SessionDetail
        sessionId={sessionId}
        onBack={() => setSessionId(null)}
      />
    );
  }

  return (
    <div className="w-full h-full flex flex-col items-center justify-center bg-gradient-to-b from-gray-50 to-white p-6">
      <div className="max-w-md text-center space-y-6">
        {/* Icon */}
        <div className="flex justify-center">
          <div className="w-16 h-16 bg-orange-100 rounded-full flex items-center justify-center">
            <MessageCircle size={32} className="text-orange-500" />
          </div>
        </div>

        {/* Title */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            {channelNames[channel]}
          </h1>
          <p className="text-gray-600">
            Converse com nosso agente especializado
          </p>
        </div>

        {/* Features */}
        <div className="bg-white rounded-lg border border-gray-200 p-4 space-y-3 text-left">
          <div className="flex gap-3">
            <div className="w-2 h-2 bg-orange-500 rounded-full mt-2 flex-shrink-0" />
            <p className="text-sm text-gray-700">
              Respostas personalizadas e rápidas
            </p>
          </div>
          <div className="flex gap-3">
            <div className="w-2 h-2 bg-orange-500 rounded-full mt-2 flex-shrink-0" />
            <p className="text-sm text-gray-700">
              Suporte especializado em {channelNames[channel]}
            </p>
          </div>
          <div className="flex gap-3">
            <div className="w-2 h-2 bg-orange-500 rounded-full mt-2 flex-shrink-0" />
            <p className="text-sm text-gray-700">
              Histórico salvo e acessível
            </p>
          </div>
        </div>

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-3">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}

        {/* Button */}
        <button
          onClick={handleStartChat}
          disabled={loading}
          className="w-full py-3 bg-orange-500 text-white rounded-lg font-semibold hover:bg-orange-600 disabled:bg-gray-400 transition-colors"
        >
          {loading ? "Iniciando..." : "Iniciar Conversa"}
        </button>

        <p className="text-xs text-gray-500">
          Sua conversa será salva no histórico
        </p>
      </div>
    </div>
  );
}

export default AgentChat;
