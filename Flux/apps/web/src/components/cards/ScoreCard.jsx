import { Star, Trophy } from "lucide-react";
import { Card } from "../ui/Card";

export function ScoreCard({ score }) {
  return (
    <Card className="relative overflow-hidden">
      <div className="flex items-center gap-1.5 mb-3">
        <Star size={13} className="text-violet-500" fill="#FF5B00" />
        <span className="text-white/40 text-[10px] uppercase tracking-widest font-medium">
          Pontuação
        </span>
      </div>
      <p className="text-white text-3xl font-bold">
        {score.toLocaleString("pt-BR")}
      </p>
      {/* Watermark */}
      <div className="absolute bottom-2 right-3 opacity-8 pointer-events-none select-none">
        <Trophy size={52} className="text-white" />
      </div>
    </Card>
  );
}