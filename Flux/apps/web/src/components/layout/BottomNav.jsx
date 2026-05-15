import { NavLink } from "react-router-dom";
import { LayoutDashboard, Sparkles, FileText } from "lucide-react";

const tabs = [
  { to: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/", icon: Sparkles, label: "Agent" },
  { to: "/content", icon: FileText, label: "Conteúdo" },
];

export default function BottomNav() {
  return (
    <div className="fixed bottom-6 left-0 right-0 z-40 flex justify-center px-6">
      
      {/* Glow */}
      <div
        className="absolute bottom-0 left-1/2 -translate-x-1/2 w-72 h-12 pointer-events-none"
        style={{
          background: "#FF5B00",
          filter: "blur(28px)",
          opacity: 0.45,
          borderRadius: "50%",
        }}
      />

      <nav
        className="relative flex items-center w-full max-w-sm rounded-md overflow-hidden"
        style={{
          border: "1px solid #FF5B00",
          background: "rgba(20, 15, 10, 0.55)",
          backdropFilter: "blur(16px)",
          WebkitBackdropFilter: "blur(16px)",
        }}
      >
        {tabs.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `flex-1 flex items-center justify-center gap-2 py-3.5 text-sm font-medium transition-colors ${
                isActive
                  ? "text-violet-500"
                  : "text-white/35 hover:text-white/60"
              }`
            }
          >
            <Icon size={18} />
            <span>{label}</span>
          </NavLink>
        ))}

        {/* Divisores (agora 2, pq são 3 itens) */}
        <div className="absolute left-1/3 top-1/2 -translate-y-1/2 w-px h-5 bg-white/10" />
        <div className="absolute left-2/3 top-1/2 -translate-y-1/2 w-px h-5 bg-white/10" />
      </nav>
    </div>
  );
}
