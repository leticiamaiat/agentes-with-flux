import AgentChat from "../components/agent/AgentChat";

export function PAPPage() {
  return (
    <div className="h-screen flex flex-col">
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-gray-900">Claro PAP</h1>
          <p className="text-gray-600">Programa de Atendimento ao Público</p>
        </div>
      </div>

      <div className="flex-1">
        <AgentChat channel="PAP" />
      </div>
    </div>
  );
}

export default PAPPage;
