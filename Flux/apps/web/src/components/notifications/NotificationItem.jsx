import { Trash2, TrendingUp, FileText, Trophy, Zap, BookOpen, Bot } from "lucide-react";

const iconMap = {
  "trending-up": TrendingUp,
  "file-text": FileText,
  trophy: Trophy,
  zap: Zap,
  "book-open": BookOpen,
  bot: Bot,
};

function formatTime(isoString) {
  const diff = Math.floor((Date.now() - new Date(isoString)) / 1000 / 60);
  if (diff < 1) return "Agora mesmo";
  if (diff < 60) return `${diff}min atrás`;
  const hours = Math.floor(diff / 60);
  if (hours < 24) return `${hours}h atrás`;
  return `${Math.floor(hours / 24)}d atrás`;
}

// Destaca trechos entre ** como laranja
function HighlightedText({ text }) {
  const parts = text.split(/(\*\*.*?\*\*)/g);
  return (
    <span>
      {parts.map((part, i) =>
        part.startsWith("**") && part.endsWith("**") ? (
          <span key={i} style={{ color: "#FF5B00" }}>
            {part.slice(2, -2)}
          </span>
        ) : (
          <span key={i}>{part}</span>
        )
      )}
    </span>
  );
}

export default function NotificationItem({ notification, onDelete }) {
  const Icon = iconMap[notification.icon] ?? Zap;

  return (
    <div
      className="flex items-start gap-3 rounded-2xl p-4 transition-all"
      style={{
        background: "rgba(255,255,255,0.04)",
        border: `1px solid ${notification.read ? "rgba(255,255,255,0.06)" : "rgba(255,91,0,0.15)"}`,
      }}
    >
      {/* Ícone */}
      <div
        className="w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 mt-0.5"
        style={{ background: "rgba(255,91,0,0.12)" }}
      >
        <Icon size={18} style={{ color: "#FF5B00" }} />
      </div>

      {/* Conteúdo */}
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <p className="text-white text-sm font-semibold leading-snug">
            {notification.title}
          </p>
          <span className="text-white/30 text-xs flex-shrink-0 mt-0.5">
            {formatTime(notification.createdAt)}
          </span>
        </div>
        <p className="text-white/50 text-xs mt-1 leading-relaxed">
          <HighlightedText text={notification.description} />
        </p>
      </div>

      {/* Lixeira */}
      <button
        onClick={() => onDelete(notification.id)}
        className="text-white/20 hover:text-red-400 transition-colors flex-shrink-0 mt-0.5 p-1"
        aria-label="Remover notificação"
      >
        <Trash2 size={16} />
      </button>
    </div>
  );
}