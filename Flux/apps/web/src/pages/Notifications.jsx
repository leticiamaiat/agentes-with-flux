import { useEffect } from "react";
import { useNotificationStore } from "../store/useNotificationStore";
import NotificationItem from "../components/notifications/NotificationItem";
import { Bell } from "lucide-react";

export default function Notifications() {
  const { notifications, loadNotifications, removeNotification } =
    useNotificationStore();

  useEffect(() => {
    loadNotifications();
  }, [loadNotifications]);

  const unread = notifications.filter((n) => !n.read);
  const read = notifications.filter((n) => n.read);

  const handleClearAll = () => {
    notifications.forEach((n) => removeNotification(n.id));
  };

  return (
    <div className="px-4 py-5 max-w-md mx-auto flex flex-col gap-5">

      {/* ── Cabeçalho da página ── */}
      <div className="flex items-center justify-between">
        <p className="text-white/50 text-sm">
          <span className="text-white font-semibold">{unread.length}</span>{" "}
          {unread.length === 1 ? "Não lida" : "Não lidas"}
        </p>
        {notifications.length > 0 && (
          <button
            onClick={handleClearAll}
            className="text-white/40 text-sm hover:text-white/70 transition-colors font-medium"
          >
            Limpar Tudo
          </button>
        )}
      </div>

      {/* ── Sem notificações ── */}
      {notifications.length === 0 && (
        <div className="flex flex-col items-center justify-center py-20 gap-3">
          <div
            className="w-14 h-14 rounded-full flex items-center justify-center"
            style={{ background: "rgba(255,255,255,0.05)" }}
          >
            <Bell size={24} className="text-white/20" />
          </div>
          <p className="text-white/30 text-sm">Nenhuma notificação</p>
        </div>
      )}

      {/* ── Novas ── */}
      {unread.length > 0 && (
        <div className="flex flex-col gap-3">
          <p
            className="text-xs font-bold uppercase tracking-widest"
            style={{ color: "#FF5B00" }}
          >
            Novas
          </p>
          {unread.map((n) => (
            <NotificationItem
              key={n.id}
              notification={n}
              onDelete={removeNotification}
            />
          ))}
        </div>
      )}

      {/* ── Anteriores ── */}
      {read.length > 0 && (
        <div className="flex flex-col gap-3">
          <p className="text-white/30 text-xs font-bold uppercase tracking-widest">
            Anteriores
          </p>
          {read.map((n) => (
            <NotificationItem
              key={n.id}
              notification={n}
              onDelete={removeNotification}
            />
          ))}
        </div>
      )}
    </div>
  );
}
