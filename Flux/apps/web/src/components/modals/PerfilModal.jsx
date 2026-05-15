import React, { useEffect, useRef } from "react";
import { User, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../../store/useAuthStore";

// ── Item base ──────────────────────────────────────────────────
const MenuItem = React.forwardRef(
  ({ icon: Icon, label, onClick, danger = false }, ref) => {
    return (
      <button
        ref={ref}
        onClick={onClick}
        className="flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors hover:bg-white/5 active:bg-white/8"
        style={{
          color: danger ? "#FF5B00" : "rgba(255,255,255,0.85)",
        }}
      >
        <Icon size={18} style={{ color: "#FF5B00", flexShrink: 0 }} />
        <span className="flex-1 text-left">{label}</span>
      </button>
    );
  }
);

function Divider() {
  return (
    <div
      className="h-px mx-4"
      style={{ background: "rgba(255,255,255,0.06)" }}
    />
  );
}

// ── Menu principal ─────────────────────────────────────────────
export default function PerfilModal({ isOpen, onClose, anchorRef }) {
  const menuRef = useRef(null);
  const navigate = useNavigate();
  const logout = useAuthStore((state) => state.logout);

  // Fecha ao clicar fora
  useEffect(() => {
    if (!isOpen) return;
    const handleClickOutside = (e) => {
      if (
        menuRef.current &&
        !menuRef.current.contains(e.target) &&
        anchorRef?.current &&
        !anchorRef.current.contains(e.target)
      ) {
        onClose();
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [isOpen, onClose, anchorRef]);

  // Fecha no ESC
  useEffect(() => {
    if (!isOpen) return;
    const handleKey = (e) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div
      ref={menuRef}
      className="absolute right-0 top-full mt-2 z-50 rounded-2xl min-w-[200px] py-1"
      style={{
        background: "#1a1a20",
        border: "1px solid rgba(255,255,255,0.08)",
        boxShadow: "0 8px 32px rgba(0,0,0,0.5)",
      }}
    >
      <MenuItem
        icon={User}
        label="Perfil"
        onClick={() => {
          onClose();
          navigate("/profile");
        }}
      />

      <Divider />

      <MenuItem
        icon={LogOut}
        label="Sair"
        danger
        onClick={() => {
          logout();
          onClose();
          navigate("/login"); // temporário para testar a navegação
        }}
      />
    </div>
  );
}
