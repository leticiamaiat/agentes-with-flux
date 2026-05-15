import { useEffect, useState, useRef } from "react";
import { useAgentStore } from "../../store/agentStore";
import { getSession, sendMessage, addFeedback } from "../../services/agentService";
import { MessageCircle, Send, ThumbsUp, ThumbsDown } from "lucide-react";

export function SessionDetail({ sessionId, onBack }) {
  const { currentSession, setCurrentSession, addMessageToSession, addFeedbackToSession, loading, error, setLoading, setError } = useAgentStore();
  const [input, setInput] = useState("");
  const [messageLoading, setMessageLoading] = useState(false);
  const [feedback, setFeedback] = useState({});
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (sessionId) {
      loadSession();
    }
  }, [sessionId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [currentSession?.messages]);

  async function loadSession() {
    setLoading(true);
    setError(null);
    try {
      const data = await getSession(sessionId);
      setCurrentSession(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleSendMessage(e) {
    e.preventDefault();
    if (!input.trim()) return;

    const content = input;
    setInput("");
    setMessageLoading(true);

    try {
      // Enviar mensagem e receber resposta do agente
      const result = await sendMessage(sessionId, content);

      // Adicionar ambas as mensagens (user e assistant)
      if (result.userMessage) {
        addMessageToSession(sessionId, result.userMessage);
      }
      if (result.assistantMessage) {
        addMessageToSession(sessionId, result.assistantMessage);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setMessageLoading(false);
    }
  }

  async function handleFeedback(messageId, rating) {
    try {
      const result = await addFeedback(sessionId, rating, null, messageId);
      addFeedbackToSession(sessionId, result);
      setFeedback({ ...feedback, [messageId]: rating });
    } catch (err) {
      setError(err.message);
    }
  }

  if (loading) {
    return <div className="p-4">Carregando sessão...</div>;
  }

  if (error) {
    return <div className="p-4 text-red-500">{error}</div>;
  }

  if (!currentSession) {
    return <div className="p-4">Sessão não encontrada</div>;
  }

  return (
    <div className="w-full h-full flex flex-col bg-white">
      {/* Header */}
      <div className="border-b p-4 flex items-center justify-between bg-gray-50">
        <div>
          <button
            onClick={onBack}
            className="text-blue-600 hover:text-blue-800 text-sm mb-2"
          >
            ← Voltar
          </button>
          <h2 className="text-lg font-semibold">{currentSession.title}</h2>
          <p className="text-xs text-gray-600">
            {currentSession.channel} • {currentSession.messages?.length || 0} mensagens
          </p>
        </div>
        <span className={`px-3 py-1.5 rounded text-sm font-semibold ${
          currentSession.status === "ACTIVE"
            ? "bg-green-100 text-green-700"
            : "bg-gray-100 text-gray-700"
        }`}>
          {currentSession.status}
        </span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {currentSession.messages && currentSession.messages.length > 0 ? (
          currentSession.messages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.role === "USER" ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                  msg.role === "USER"
                    ? "bg-orange-500 text-white rounded-br-none"
                    : "bg-gray-200 text-gray-900 rounded-bl-none"
                }`}
              >
                <p className="text-sm">{msg.content}</p>
                {msg.role === "ASSISTANT" && (
                  <div className="flex gap-2 mt-2">
                    <button
                      onClick={() => handleFeedback(msg.id, "LIKE")}
                      className={`text-xs p-1 rounded hover:bg-gray-300 ${
                        feedback[msg.id] === "LIKE" ? "bg-gray-300" : ""
                      }`}
                    >
                      <ThumbsUp size={14} />
                    </button>
                    <button
                      onClick={() => handleFeedback(msg.id, "DISLIKE")}
                      className={`text-xs p-1 rounded hover:bg-gray-300 ${
                        feedback[msg.id] === "DISLIKE" ? "bg-gray-300" : ""
                      }`}
                    >
                      <ThumbsDown size={14} />
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))
        ) : (
          <div className="text-center text-gray-500 py-8">Nenhuma mensagem ainda</div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="border-t p-4 bg-gray-50">
        <form onSubmit={handleSendMessage} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Digite uma mensagem..."
            disabled={currentSession.status === "CLOSED" || messageLoading}
            className="flex-1 px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-orange-500 disabled:bg-gray-100"
          />
          <button
            type="submit"
            disabled={messageLoading || !input.trim() || currentSession.status === "CLOSED"}
            className="px-4 py-2 bg-orange-500 text-white rounded-lg hover:bg-orange-600 disabled:bg-gray-400 flex items-center gap-2"
          >
            <Send size={18} />
          </button>
        </form>
      </div>
    </div>
  );
}

export default SessionDetail;
