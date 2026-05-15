import { Card } from "../ui/Card";

export function UserLevelCard({ user, stats, onProfileClick }) {
  const xpPercent = Math.round((stats.xp / stats.xpNext) * 100);
  const xpRemaining = (stats.xpNext - stats.xp).toLocaleString("pt-BR");

  return (
    <Card>
      <div className="flex items-center gap-3">
        <img src={user?.avatar} alt={user?.name} className="w-11 h-11 rounded-full border-2 border-white/10" />
        <span className="flex-1 text-white font-semibold text-base">
          Olá, {user?.name?.split(" ")[0] ?? "usuário"}
        </span>
        <button onClick={onProfileClick} className="text-violet-500 text-sm font-semibold hover:text-violet-450 transition-colors">
          Perfil
        </button>
      </div>

      <div className="h-px bg-white/6 my-4" />

      <div className="flex items-start justify-between mb-3">
        <div>
          <p className="text-white/40 text-[10px] uppercase tracking-widest mb-0.5">Nível atual</p>
          <p className="text-violet-500 text-2xl font-bold">{stats.level}</p>
        </div>
        <div className="text-right">
          <p className="text-white/40 text-[10px] uppercase tracking-widest mb-0.5">Próxima meta</p>
          <p className="text-violet-500 text-sm font-semibold">{stats.levelNext}</p>
        </div>
      </div>

      <div className="w-full h-2 bg-white/8 rounded-full overflow-hidden mb-2">
        <div 
          className="h-full rounded-full transition-all duration-700" 
          style={{ width: `${xpPercent}%`, background: "linear-gradient(90deg, #FF5B00, #ff8c00)" }} 
        />
      </div>

      <div className="flex justify-between">
        <span className="text-violet-500 text-xs font-semibold">{stats.xp.toLocaleString("pt-BR")} XP</span>
        <span className="text-white/35 text-xs">{xpRemaining} XP PARA SUBIR</span>
      </div>
    </Card>
  );
}