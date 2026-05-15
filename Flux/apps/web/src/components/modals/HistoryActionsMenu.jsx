import { useEffect, useRef, useState, forwardRef } from "react";
import { useNavigate } from "react-router-dom";
import {
  MessageSquarePlus, // Ícone para Nova Conversa
  FolderPlus,
  Share2,
  ChevronRight,
} from "lucide-react";
import NewFolderModal from "./NewFolderModal.jsx";

// ── Item base ──────────────────────────────────────────────────
const MenuItem = forwardRef(({ icon: Icon, label, onClick, showArrow = false, danger = false, className = "" }, ref) => {
  return (
    <button
      ref={ref}
      onClick={onClick}
      className={`flex items-center gap-3 w-full px-4 py-3 text-sm font-medium transition-colors hover:bg-white/5 active:bg-white/8 ${className}`}
      style={{ color: danger ? "#FF5B00" : "rgba(255,255,255,0.85)" }}
    >
      <Icon size={18} style={{ color: "#FF5B00", flexShrink: 0 }} />
      <span className="flex-1 text-left">{label}</span>
      {showArrow && (
        <ChevronRight size={14} className="text-white/30 flex-shrink-0" />
      )}
    </button>
  );
});

function Divider() {
  return <div className="h-px mx-4" style={{ background: "rgba(255,255,255,0.06)" }} />;
}

// ── Menu principal do Histórico ────────────────────────────────
export default function HistoryActionsMenu({ isOpen, onClose, anchorRef }) {
  const menuRef = useRef(null);
  const [isFolderModalOpen, setIsFolderModalOpen] = useState(false);
  const navigate = useNavigate();

  // Fecha ao clicar fora
  useEffect(() => {
    if (!isOpen) return;
    const handleClickOutside = (e) => {
      if (
        menuRef.current && !menuRef.current.contains(e.target) &&
        anchorRef?.current && !anchorRef.current.contains(e.target)
      ) {
        onClose();
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [isOpen, onClose, anchorRef]);

  // Fecha no Escape
  useEffect(() => {
    if (!isOpen) return;
    const handleKey = (e) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [isOpen, onClose]);

  if (!isOpen && !isFolderModalOpen) return null;

  return (
    <>
      {isOpen && (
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
            icon={MessageSquarePlus}
            label="Nova conversa"
            onClick={() => { 
              onClose(); 
              navigate("/"); // Navega para a Home para criar nova conversa
            }}
          />
          <Divider />
          <MenuItem
            icon={FolderPlus}
            label="Nova pasta"
            onClick={() => { 
              onClose(); 
              setIsFolderModalOpen(true); 
            }}
            showArrow
          />
          <Divider />
          <MenuItem 
            icon={Share2} 
            label="Compartilhar" 
            onClick={() => { onClose(); }} 
          />
        </div>
      )}

      <NewFolderModal
        isOpen={isFolderModalOpen}
        onClose={() => setIsFolderModalOpen(false)}
      />
    </>
  );
}
