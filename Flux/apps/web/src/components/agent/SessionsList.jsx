import { useState, useEffect } from "react";
import { useAgentStore } from "../../store/agentStore";
import { listSessions } from "../../services/agentService";
import { formatDistanceToNow } from "date-fns";
import { pt } from "date-fns/locale";
import { MessageCircle, Trash2 } from "lucide-react";

export function SessionsList({ channel, onSelectSession }) {
  const { sessions, loading, error, setSessions, setLoading, setError } = useAgentStore();
  const [filterChannel, setFilterChannel] = useState(channel);

  useEffect(() => {
    loadSessions();
  }, [filterChannel]);

  async function loadSessions() {
    setLoading(true);
    setError(null);
    try {
      const data = await listSessions(filterChannel || undefined);
      setSessions(data.sessions);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="w-full h-full flex flex-col">
      {/* Header com filtros */}
      <div className="border-b p-4">
        <h2 className="text-lg font-semibold mb-3">Histórico de Sessões</h2>
        <div className="flex gap-2">
          {["PAP", "EMPRESAS", "DIAGNOSTICO"].map((ch) => (
            <button
              key={ch}
              onClick={() => setFilterChannel(ch === filterChannel ? null : ch)}
              className={`px-3 py-1.5 rounded text-sm font-medium transition-colors ${
                filterChannel === ch
                  ? "bg-orange-500 text-white"
                  : "bg-gray-200 text-gray-700 hover:bg-gray-300"
              }`}
            >
              {ch}
            </button>
          ))}
        </div>
      </div>

      {/* Lista de sessões */}
      <div className="flex-1 overflow-y-auto">
        {loading ? (
          <div className="p-4 text-center text-gray-500">Carregando...</div>
        ) : error ? (
          <div className="p-4 text-red-500">{error}</div>
        ) : sessions.length === 0 ? (
          <div className="p-4 text-center text-gray-500">
            Nenhuma sessão encontrada
          </div>
        ) : (
          <div className="divide-y">
            {sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => onSelectSession(session)}
                className="p-4 border-l-4 border-gray-300 hover:bg-gray-50 cursor-pointer transition-colors hover:border-orange-500"
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{session.title}</p>
                    <p className="text-xs text-gray-500 mt-1">
                      Canal: <span className="font-semibold">{session.channel}</span>
                    </p>
                  </div>
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${
                    session.status === "ACTIVE"
                      ? "bg-green-100 text-green-700"
                      : "bg-gray-100 text-gray-700"
                  }`}>
                    {session.status}
                  </span>
                </div>

                <div className="flex items-center gap-2 text-xs text-gray-600 mb-2">
                  <MessageCircle size={14} />
                  <span>
                    {session.messages?.length || 0} mensagens
                  </span>
                </div>

                <p className="text-xs text-gray-500">
                  {formatDistanceToNow(new Date(session.startedAt), {
                    addSuffix: true,
                    locale: pt,
                  })}
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default SessionsList;
