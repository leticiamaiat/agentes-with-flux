import { useNavigate } from "react-router-dom";
import { Bell } from "lucide-react";
import { useNotificationStore } from "../../store/useNotificationStore";
import { useAuthStore } from "../../store/useAuthStore";
import PerfilModal from "../modals/PerfilModal";
import FluxRF from "../../assets/FluxRF.svg";
import { useRef, useState } from "react";


// XP mockado por enquanto, no aguardo do backend
const USER_LEVEL = 5;
const USER_XP = 12450;

export default function Topbar() {
  const avatarRef = useRef(null);
  const [isPerfilOpen, setIsPerfilOpen] = useState(false);
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const notifications = useNotificationStore((s) => s.notifications);
  const unreadCount = notifications.filter((n) => !n.read).length;

  return (
    <header className="h-16 bg-[#111114] border-b border-white/5 flex items-center justify-between px-5 sticky top-0 z-30">

      {/* ── Esquerda: Logo ── */}
      <div className="flex items-center">
        <img
          src={FluxRF}
          alt="Flux Reframe"
          className="h-7 object-contain select-none"
          draggable={false}
          onClick={() => navigate("/home")}
        />
      </div>

      {/* ── Centro: Nome + XP ── */}
      <div className="flex flex-col items-center leading-tight">
        <span className="text-white text-sm font-semibold tracking-wide">
          {user?.name ?? "Usuário"}
        </span>
        <div className="flex items-center gap-1.5 mt-0.5">
          {/* Badge de nível */}
          <span className="bg-violet-500 text-white text-[10px] font-bold w-4 h-4 rounded-full flex items-center justify-center leading-none">
            {USER_LEVEL}
          </span>
          <span className="text-white/45 text-xs font-medium">
            {USER_XP.toLocaleString("pt-BR")} XP
          </span>
        </div>
      </div>

      {/* ── Direita: Sino + Avatar ── */}
      <div className="flex items-center gap-3">

        {/* Sino de notificações */}
        <button
          onClick={() => navigate("/notifications")}
          className="relative flex items-center justify-center w-9 h-9 rounded-full bg-white/5 hover:bg-white/10 transition-all"
          aria-label="Notificações"
        >
          <Bell size={18} className="text-white/60" />
          {unreadCount > 0 && (
            <span className="absolute top-0.5 right-0.5 w-2 h-2 bg-violet-500 rounded-full" />
          )}
        </button>

        {/* Avatar */}
      <button
        ref={avatarRef}
        onClick={() => setIsPerfilOpen((prev) => !prev)}
        className="w-9 h-9 rounded-full overflow-hidden border-2 border-white/10 hover:border-violet-500/60 transition-all"
        aria-label="Perfil"
      >
        <img
          src={user?.avatar}
          alt={user?.name}
          className="w-full h-full object-cover"
        />
      </button>

      {/* Modal */}
      <PerfilModal
        isOpen={isPerfilOpen}
        onClose={() => setIsPerfilOpen(false)}
        anchorRef={avatarRef}
      />
      </div>
    </header>
  );
}