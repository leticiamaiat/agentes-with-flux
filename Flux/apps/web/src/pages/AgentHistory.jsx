import { useState } from "react";
import SessionsList from "../components/agent/SessionsList";
import SessionDetail from "../components/agent/SessionDetail";

export function AgentHistory() {
  const [selectedSession, setSelectedSession] = useState(null);

  return (
    <div className="h-screen flex flex-col">
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-gray-900">Histórico de Agentes</h1>
          <p className="text-gray-600">Acompanhe suas conversas com agentes por canal</p>
        </div>
      </div>

      <div className="flex-1 flex overflow-hidden bg-gray-50">
        {/* Lista de sessões */}
        <div className="w-80 border-r bg-white overflow-hidden flex flex-col">
          <SessionsList
            channel={null}
            onSelectSession={(session) => setSelectedSession(session.id)}
          />
        </div>

        {/* Detalhe da sessão */}
        <div className="flex-1 overflow-hidden">
          {selectedSession ? (
            <SessionDetail
              sessionId={selectedSession}
              onBack={() => setSelectedSession(null)}
            />
          ) : (
            <div className="h-full flex items-center justify-center text-gray-500">
              <div className="text-center">
                <p className="text-lg font-medium mb-2">Selecione uma sessão</p>
                <p className="text-sm">Escolha uma conversa na lista ao lado para visualizar</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default AgentHistory;
