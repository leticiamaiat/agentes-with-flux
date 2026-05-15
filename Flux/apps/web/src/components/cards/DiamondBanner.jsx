import { Trophy } from "lucide-react";

export function DiamondBanner() {
  return (
    <div
      className="rounded-2xl p-4 flex items-center gap-4"
      style={{ background: "#FF5B00" }}
    >
      <div
        className="w-11 h-11 rounded-full flex items-center justify-center flex-shrink-0"
        style={{ background: "rgba(0,0,0,0.2)" }}
      >
        <Trophy size={20} className="text-white" />
      </div>
      <div>
        <p className="text-white font-bold text-sm leading-snug">
          Caminho Diamante Disponível
        </p>
        <p className="text-white/75 text-xs mt-0.5 leading-snug">
          Ganhe mais 4.500 pontos para desbloquear o status Diamante 1.
        </p>
      </div>
    </div>
  );
}